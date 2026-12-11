"""Generate PA3 comparison, citation audit, and a retrieval chart."""

import json

from .pa3 import CITATION, citation_status
from .pipeline import DATA, OUT, rows, write_csv

BASELINE_NOTES = {
    "Q04": "Expected Aurora SECURITY is retrieved alongside Cedar and Delta SECURITY. "
           "Live retrieval still included Delta SECURITY. The answer cited Aurora and preserved both timing qualifiers.",
    "Q15": "Aurora supplier match boosted all five sections. The exact TERMINATION "
           "heading tied FEES on word overlap and sorted later. Semantic retrieval ranked TERMINATION first.",
    "Q20": "Cedar supplier match boosted all five sections. Boilerplate matches like "
           "'the' or 'of' tied or outranked the heading. Semantic retrieval ranked TERMINATION first.",
}


def load(path):
    if not path.exists():
        return {}
    records = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    result = {record["question_id"]: record for record in records}
    golden = {q["question_id"]: q for q in rows(DATA / "golden_25.csv")}
    if len(records) != len(golden) or set(result) != set(golden):
        raise ValueError(f"{path.name}: expected all canonical question IDs exactly once")
    for key, record in result.items():
        if any(record[field] != golden[key][field] for field in ("question", "expected_source_id")):
            raise ValueError(f"{path.name}: dataset mismatch for {key}")
    return result


def build(out=OUT):
    lexical = load(out / "pa3_lexical.jsonl")
    semantic = load(out / "pa3_semantic.jsonl")
    answers = load(out / "pa3_answers.jsonl")
    if not lexical:
        raise SystemExit("Run the lexical baseline first.")
    manual_file = out / "pa3_manual_review.csv"
    manual = {r["question_id"]: r for r in rows(manual_file)} if manual_file.exists() else {}
    comparison, audit, review_queue = [], [], []
    for key, baseline in lexical.items():
        expected = baseline["expected_source_id"]
        live = semantic.get(key, {})
        gen = answers.get(key, {})
        ids = live.get("retrieved_ids", [])
        answer = gen.get("answer")
        if gen and (gen["mode"] != "live" or gen["retrieved_ids"] != ids or not answer):
            raise ValueError(f"{key}: canonical answers and semantic retrieval do not agree")
        # A manual judgment is usable only for the exact answer and evidence reviewed.
        review = manual.get(key, {})
        if review.get("answer") != answer or review.get("retrieved_ids") != json.dumps(ids):
            review = {}
        support = review.get("claim_level_support") or ("PENDING MANUAL REVIEW" if answer else "NOT RUN")
        notes = " ".join(filter(None, (BASELINE_NOTES.get(key), review.get("review_notes"))))
        validity = citation_status(answer, ids)
        verification = review.get("verification_status") or ("PENDING" if answer else "NOT RUN")
        comparison.append(dict(question_id=key, expected_source_id=expected,
                               lexical_top_three=baseline["retrieved_ids"],
                               lexical_hit=expected in baseline["retrieved_ids"],
                               semantic_top_three=ids, semantic_hit=expected in ids if live else "NOT RUN",
                               generated_answer=answer, citation_id_validity=validity,
                               claim_level_support=support, verification_status=verification,
                               error_analysis_notes=notes))
        audit.append(dict(question_id=key, answer=answer, retrieved_ids=ids,
                          cited_ids=CITATION.findall(answer or ""), citation_id_validity=validity,
                          raw_answer=gen.get("raw_answer"), raw_citation_status=gen.get("raw_citation_status"),
                          claim_level_support=support, review_notes=review.get("review_notes"),
                          supporting_excerpt=review.get("supporting_excerpt"),
                          review_origin=review.get("review_origin"),
                          verification_status=verification,
                          human_verification=review.get("human_verification")))
        review_queue.append(dict(question_id=key, answer=answer, retrieved_ids=ids,
                                 claim_level_support=review.get("claim_level_support"),
                                 review_notes=review.get("review_notes"),
                                 supporting_excerpt=review.get("supporting_excerpt"),
                                 review_origin=review.get("review_origin"),
                                 verification_status=verification,
                                 human_verification=review.get("human_verification")))
    write_csv(out / "pa3_comparison.csv", comparison)
    write_csv(out / "pa3_citation_audit.csv", audit)
    if answers and not manual_file.exists():
        write_csv(manual_file, review_queue)
    metrics = {}
    for method, records in (("lexical", lexical), ("semantic", semantic)):
        count = len(records)
        hits = sum(r["expected_source_id"] in r["retrieved_ids"] for r in records.values())
        metrics[method] = {"status": "OBSERVED" if count else "NOT RUN",
                           "n": count, "hits": hits if count else None,
                           "hit_at_3": hits / count if count else None}
    if semantic:
        metrics["hit_at_3_gain_percentage_points"] = round(
            100 * (metrics["semantic"]["hit_at_3"] - metrics["lexical"]["hit_at_3"]), 2
        )
    reviewed = [r for r in audit if r["claim_level_support"] not in ("NOT RUN", "PENDING MANUAL REVIEW")]
    metrics["generation"] = {"status": "OBSERVED" if answers else "NOT RUN",
                             "n": len(answers),
                             "citation_status_counts": {
                                 status: sum(r["citation_id_validity"] == status for r in audit)
                                 for status in sorted({r["citation_id_validity"] for r in audit})
                             } if answers else None,
                             "claim_reviewed": len(reviewed),
                             "claim_support_counts": {
                                 status: sum(r["claim_level_support"] == status for r in reviewed)
                                 for status in sorted({r["claim_level_support"] for r in reviewed})
                             },
                             "ai_verified": sum(r["verification_status"] == "AI_VERIFIED" for r in reviewed),
                             "human_verified": sum(r["human_verification"] == "VERIFIED" for r in reviewed)}
    (out / "pa3_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    return metrics


def plot(metrics, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7, 2.5), layout="constrained")
    for position, (label, record) in enumerate((key, metrics[key]) for key in ("lexical", "semantic")):
        rate = record["hit_at_3"]
        if rate is None:
            ax.text(2, position, "NOT RUN", va="center")
        else:
            ax.barh(position, 100 * rate, color="#16687f", height=.5)
            ax.text(2 if rate >= .25 else 100 * rate + 2, position,
                    f"{record['hits']}/{record['n']} ({rate:.0%})",
                    color="white" if rate >= .25 else "black", va="center")
    ax.set(yticks=[0, 1], yticklabels=["Lexical", "Semantic"], xlim=(0, 100), ylim=(1.5, -.5),
           xlabel="Expected source in top three (%)", title="PA3 retrieval on the 25 golden questions")
    fig.savefig(path, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    metrics = build()
    print(json.dumps(metrics, indent=2))
    plot(metrics, OUT / "pa3_hit_at_3.png")
