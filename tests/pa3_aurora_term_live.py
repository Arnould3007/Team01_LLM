"""Run the isolated Aurora baseline with the production PA3 pipeline."""

import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from time import perf_counter
from types import SimpleNamespace
from unittest.mock import patch

from pa3_aurora_term_experiment import synthetic_section
from src import pa3
from src.pipeline import sections

QUESTIONS = (
    "What is the initial contract term for Aurora Cloud Systems?",
    "What is the initial contract term for Aurora Cloud Systems under CTR-001?",
    "What is the initial contract term for Aurora Cloud Systems under CTR-006?",
)


def import_embeddings(db, path):
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as source:
        rows = source.execute("SELECT key, response FROM requests WHERE json_type(response) = 'array'")
        db.executemany("INSERT OR IGNORE INTO requests VALUES (?, ?)", rows)
        db.commit()


def run(client, db):
    import faiss

    usage_records = []
    similarities = []
    index_factory = faiss.IndexFlatIP
    production_request = pa3.request

    class RecordingIndex:
        def __init__(self, dimensions):
            self.index = index_factory(dimensions)

        def add(self, vectors):
            self.index.add(vectors)

        def search(self, queries, k):
            scores, ids = self.index.search(queries, k)
            similarities.extend(scores.tolist())
            return scores, ids

    def measured_request(db, client, operation, **payload):
        key = hashlib.sha256(json.dumps(
            [str(client.base_url), operation, payload], sort_keys=True
        ).encode()).hexdigest()
        cached = db.execute("SELECT 1 FROM requests WHERE key = ?", (key,)).fetchone() is not None
        record = {"operation": operation, "cache_hit": cached, "latency_ms": None, "usage": None}

        def measure(create):
            def call(**kwargs):
                start = perf_counter()
                response = create(**kwargs)
                record["latency_ms"] = round((perf_counter() - start) * 1000, 2)
                if response.usage is not None:
                    record["usage"] = response.usage.model_dump(exclude_none=True)
                if operation == "chat":
                    record["raw_answer"] = response.choices[0].message.content
                return response
            return call

        proxy = SimpleNamespace(
            base_url=client.base_url,
            embeddings=SimpleNamespace(create=measure(client.embeddings.create)),
            chat=SimpleNamespace(completions=SimpleNamespace(create=measure(client.chat.completions.create))),
        )
        result = production_request(db, proxy, operation, **payload)
        if cached:
            saved = db.execute("SELECT evidence FROM telemetry WHERE key = ?", (key,)).fetchone()
            if saved:
                record.update(json.loads(saved[0]))
                record["cache_hit"] = True
        else:
            db.execute("INSERT OR REPLACE INTO telemetry VALUES (?, ?)", (key, json.dumps(record)))
            db.commit()
        usage_records.append(record)
        return result

    corpus = sections()
    assert len(corpus) == 25 and all(row["contract_id"] != "CTR-006" for row in corpus)
    corpus = [*corpus, synthetic_section()]
    with patch.object(faiss, "IndexFlatIP", RecordingIndex):
        ranked = pa3.semantic_top_three(
            corpus, QUESTIONS, lambda text: measured_request(
                db, client, "embedding", model=pa3.EMBED_MODEL, input=text, encoding_format="float"
            )
        )
    cases = []
    for question, top, scores in zip(QUESTIONS, ranked, similarities, strict=True):
        with patch.object(pa3, "request", measured_request):
            answer = pa3.grounded_answer(db, client, pa3.MODEL, question, top)
        ids = [row["source_id"] for row in top]
        telemetry = usage_records[-1]
        cases.append({
            "question": question,
            "retrieved_sections": [
                {"source_id": row["source_id"], "text": row["text"], "cosine_similarity": score}
                for row, score in zip(top, scores, strict=True)
            ],
            "raw_answer": telemetry.get("raw_answer", answer),
            "citations": pa3.CITATION.findall(answer),
            "citation_status": pa3.citation_status(answer, ids),
            "generation": {key: value for key, value in telemetry.items() if key != "raw_answer"},
        })
    embeddings = [row for row in usage_records if row["operation"] == "embedding"]
    return {
        "mode": "live",
        "embedding_model": pa3.EMBED_MODEL,
        "generation_model": pa3.MODEL,
        "embedding_requests": [
            {"input": identifier, **record}
            for identifier, record in zip([row["source_id"] for row in corpus] + list(QUESTIONS),
                                          embeddings, strict=True)
        ],
        "new_request_count": sum(not row["cache_hit"] for row in usage_records),
        "estimated_free_tier_cost_usd": 0.0,
        "cases": cases,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, required=True, help="Separate experiment SQLite file")
    parser.add_argument("--reuse-embeddings", type=Path, help="Read an existing PA3 cache without changing it")
    args = parser.parse_args()
    base_url = os.getenv("OPENAI_BASE_URL", pa3.BASE_URL)
    if base_url.rstrip("/") != pa3.BASE_URL.rstrip("/"):
        parser.error("Use the original Gemini Developer API endpoint with a free-tier project.")
    if args.reuse_embeddings and args.cache.resolve() == args.reuse_embeddings.resolve():
        parser.error("The original PA3 cache and the experiment cache must be different files.")
    client = pa3.live_client()
    with closing(sqlite3.connect(args.cache)) as db:
        db.execute("CREATE TABLE IF NOT EXISTS requests (key TEXT PRIMARY KEY, response TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS telemetry (key TEXT PRIMARY KEY, evidence TEXT)")
        if args.reuse_embeddings:
            import_embeddings(db, args.reuse_embeddings)
        result = run(client, db)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
