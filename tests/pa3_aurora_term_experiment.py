"""Run the PA3 Aurora contract test offline and emit the observed evidence as JSON."""

import json
import re
from pathlib import Path
from unittest.mock import patch

from src.pa3 import CITATION, citation_status, grounded_answer
from src.pipeline import rank, sections

FIXTURE = Path(__file__).parent / "fixtures" / "pa3" / "CTR-006_Aurora_Cloud_SYNTHETIC.txt"
TERM_PATTERN = re.compile(r"initial (?:contract )?term is (\d+) months", re.IGNORECASE)
CLARIFICATION = "Which Aurora Cloud Systems contract do you mean, CTR-001 or CTR-006?"
TERMS = {"CTR-001::TERM": 24, "CTR-006::TERM": 48}


def synthetic_section():
    header, clause = FIXTURE.read_text(encoding="utf-8").splitlines()
    contract_id, supplier = re.fullmatch(
        r"CONTRACT ID: (CTR-\d+)\. Supplier: (.+?)\. Service: synthetic offline test\.", header
    ).groups()
    return {
        "contract_id": contract_id,
        "supplier": supplier,
        "section": "TERM",
        "source_id": f"{contract_id}::TERM",
        "text": clause.removeprefix("SECTION 1 — TERM. "),
    }


def simulate_generation(_db, _client, operation, *, model, temperature, messages):
    assert (operation, model, temperature) == ("chat", "offline-first-term", 0)
    payload = json.loads(messages[-1]["content"])
    excerpt = next(row for row in payload["excerpts"] if row["source_id"].endswith("::TERM"))
    months = TERM_PATTERN.search(excerpt["text"])[1]
    contract_id = excerpt["source_id"].split("::")[0]
    return f"The initial term is {months} months for {contract_id} [{excerpt['source_id']}]."


def satisfies_criteria(answer, retrieved_ids, target):
    if target is None and answer == CLARIFICATION:
        return True
    expected = TERMS if target is None else {target: TERMS[target]}
    claims = re.findall(r"(\d+) months for (CTR-\d+) \[(CTR-\d+::TERM)\]", answer)
    return (
        citation_status(answer, retrieved_ids) == "VALID"
        and set(CITATION.findall(answer)) == expected.keys()
        and len(claims) == len(expected)
        and all(source == f"{contract_id}::TERM" and int(months) == expected.get(source)
                for months, contract_id, source in claims)
    )


def main():
    original = sections()
    assert len(original) == 25 and not any(row["contract_id"] == "CTR-006" for row in original)
    corpus = [*original, synthetic_section()]
    scenarios = [
        ("What is the initial contract term for Aurora Cloud Systems?", None),
        ("What is the initial contract term for Aurora Cloud Systems under CTR-001?", "CTR-001::TERM"),
        ("What is the initial contract term for Aurora Cloud Systems under CTR-006?", "CTR-006::TERM"),
    ]
    evidence = []
    for question, target in scenarios:
        top = rank(question, corpus)
        ids = [row["source_id"] for row in top]
        with patch("src.pa3.request", side_effect=simulate_generation):
            answer = grounded_answer(None, None, "offline-first-term", question, top)
        evidence.append({
            "question": question,
            "requested_source_id": target,
            "retrieved_sections": [
                {"source_id": row["source_id"], "text": row["text"]} for row in top
            ],
            "simulated_answer": answer,
            "citations": CITATION.findall(answer),
            "citation_status": citation_status(answer, ids),
            "result": "PASS" if satisfies_criteria(answer, ids, target) else "FAIL",
        })
    print(json.dumps({"mode": "offline lexical retrieval and simulated generation", "cases": evidence},
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
