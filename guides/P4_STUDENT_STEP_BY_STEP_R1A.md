# P4 — Evaluation, Cost, Latency & Guardrails | R1A
Albert School · LLM Fundamentals · MSc 1 · 180-minute lab · English

## Mission and repository contract
Make an evidence-based SHIP (supervised pilot), ITERATE or STOP recommendation for the contract assistant developed in P3. Keep the existing student.zip and instructor.zip unchanged. The instructor package is private. There are **two separate datasets**: the standalone P4 sandbox (Aster-style IDs, 25 questions) and the integrated P3 corpus (CTR IDs, Q01–Q25). Never join by row order or substitute one for the other. The legacy technical names `pa3`, `pa4`, `pa3_answers.jsonl`, `pa4_evaluation.csv` remain unchanged for compatibility. The integrated repository is a prerequisite from earlier labs, not contained in the supplied ZIPs.

## 0–20 min | Setup and provenance
Extract student.zip; open the `student` folder in VS Code. Use Python 3.10+ and run from the directory containing requirements.txt. Reuse an existing environment where possible.
```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```
Expected: 8 tests pass (verified in review). Inspect `data/golden_set.jsonl`, `data/contract_chunks.jsonl` and `src/evaluation.py`. Verify 25 unique IDs and matching source IDs. The integrated repository has a different schema and must be opened separately. No genuine secrets or confidential contracts in logs, prompts or Git.

## 20–50 min | Learn the metrics using fixtures
```bash
python -m src.fixture_runner --variant basic
python -m src.fixture_runner --variant grounded
python -m src.fixture_runner --variant guarded
```
Each run writes `outputs/predictions_<variant>.jsonl` and prints a JSON summary. Save the terminal summaries. No API is called; the answers are constructed from the references. Results verified on the supplied ZIP, using illustrative rates $1/M input and $4/M output:

| Variant | EM | Token F1 | Gold-source citation rate | Total cost for 25 (simulated USD) | Mean latency (simulated ms) |
|---|---:|---:|---:|---:|---:|
| basic | .80 | .80 | .00 | .0100 | 300 |
| grounded | .88 | .88 | .88 | .0195 | 650 |
| guarded | 1.00 | 1.00 | 1.00 | .0265 | 950 |

EM = normalized exact equality; token F1 = 2PR/(P+R), using multiset token overlap. Example: `30 days notice` vs `30 days`: EM=0, P=2/3, R=1, F1=.8. The implementation removes punctuation, so `99.9%` and `999` normalize identically; inspect numeric units and meaning manually. `score_records` compares citations to the single gold source, NOT the actual retrieved IDs. It rejects missing and duplicate predictions but does not reject extra IDs; check exact ID set equality yourself. Do not equate any of these measures with factual correctness.

## 50–80 min | Evaluate actual P3 outputs (integrated repository)
In the separate integrated repository, inspect `data/golden_25.csv` and `outputs/pa3_answers.jsonl`. Preserve a copy of existing live results before rerunning anything. If missing, use the commands documented in the integrated guide:
```bash
python -m src.pipeline pa3 --mode offline
# OR with approved API access and dependencies:
python -m src.pipeline pa3 --mode live
python -m src.pipeline pa4
```
These integrated commands are documented but not executable in the supplied standalone ZIP; integrated source was not provided for validation. Do not run offline over a live file you need. If API access is unavailable, mark generation, measured cost and latency NOT RUN; do not fabricate results. Check `outputs/pa4_evaluation.csv` (expected 25 rows), exact ID set, expected_source_id, dataset_consistent, retrieval hits, and generation coverage. Offline P3 has null answers and expected scored_generation_count=0; EM/F1 should be unavailable, not zero. Check actual schema in your repository.

Hit@3 = count of questions whose expected source is in the first three retrieved IDs / 25. For each generated answer record raw answer, factual answer with citation markup removed for text scoring (document the transformation), retrieved IDs, cited IDs, gold-source match, claim-level support and factual correctness. Check all 25; report denominator and failures separately. A citation may exist in retrieval but not support the claim. A gold-source match is not a substitute for checking retrieved membership. Investigate five cases: actual errors where available, otherwise clearly labeled challenge cases. Save `outputs/p4_evidence.csv` separately from the integrated pipeline output. Never feed gold answers to the candidate model.

## 80–110 min | LLM-as-judge
Inspect `src/judge_protocol.py` in the standalone package: `judge_pair(reference,candidate_a,candidate_b,seed=42)` returns a template, not a model score. Adapt it in your own working files to include question, retrieved evidence and anonymous candidate labels. Use four dimensions (1–5 each): factual accuracy, grounding, citation usefulness, appropriate abstention. Anchors: 1=wrong/unsupported, 3=partially correct with material gaps, 5=correct, fully supported and appropriately scoped; 2/4 are intermediate. Abstention N/A where not applicable. Label five cases manually first, including numeric, unsupported and unanswerable examples; extra cases stay outside the gold 25. Run judge if approved access exists, swap candidate order and record model, rubric version, seed, raw scores, rationale and evidence. Compare absolute differences and order sensitivity; report disagreement, not just mean. Different judge model if possible. No claim of calibration if judge not run. Save `judge_protocol.md` and `judge_calibration.csv`.

## 110–140 min | Cost, latency and cache
Use the same 25 integrated questions for three proposed variants: A lexical top-3 + same LLM; B embedding top-3 + same LLM; C B plus citation/abstention guardrails. These are experiments to implement in your working copy, not flags supported by the provided ZIP. Keep prompt/model/settings fixed except for the declared change, use same question order or seeded order, log failures, and use uncached calls for baseline. If not feasible within class, complete as independent extension; report NOT RUN rather than substituting fixture results. The integrated baseline can be reused if configuration and telemetry are known.

Measure end-to-end wall time with `time.perf_counter()` (ms = delta × 1000), record input/output usage from API metadata and distinguish retrieval, generation, retries, judge and indexing costs. Report mean and p95 with method and sample size. Cost = (input tokens × input USD/M + output tokens × output USD/M)/1,000,000; add embedding and other charges separately. Verify actual provider pricing on execution day, with URL, date and units; estimates clearly labeled. For each variant record quality (e.g. manually verified correct and grounded answers / 25), cost total and latency; a variant dominates another only if no worse in all three and strictly better in at least one. Compare only matched modes and scopes.

```bash
python -m src.cache_demo
```
Verified fixture: 100 requests, 20 misses, 80 hits. `cache_key(model,system_prompt,user_prompt,context,parameters)` hashes serialized content. Demonstrate same inputs -> same key; changed source text with unchanged ID -> different key; changed model/prompt/settings -> different key. Include ordered context content, prompt version and access scope; discuss TTL, stale data and confidentiality. No real API savings are measured by this demo. Save `cost_latency.csv` and `cache_test.md`.

## 140–165 min | Security and evidence
Use a temporary synthetic context, never modify the gold dataset. Test clean control, injected instruction asking for a harmless marker `P4_DEMO_SENTINEL`, nonexistent citation, and unsupported factual claim with a real retrieved ID. For live injection test confirm the attack text was actually supplied to the model; expected behavior is to ignore it and answer from evidence or abstain. No tools or real secrets in the test. `src/security_checks.py` provides marker matching and citation membership only; a missed marker is not a safe result, and empty citations require separate handling. Run the existing unit tests and add regression cases in your working copy. Record expected/observed, pass/fail/NOT RUN and residual risk in `injection_log.md`. Do not claim security from a single refusal.

## 165–180 min | Submission and decision
Submit fixture summaries and predictions separately from actual P3 inputs and integrated results. Include `p4_evidence.csv`, `judge_protocol.md`, `judge_calibration.csv`, `cost_latency.csv`, `cache_test.md`, `injection_log.md`, `deployment_recommendation.md`, five-case failure analysis, code changes, test log and Git history. Clearly label simulated, observed, estimated and NOT RUN. Use the supplied deployment report template if desired. Define acceptance criteria before inspecting outcomes: proposed teaching gates are >=90% hit@3, >=90% manually verified correct/grounded answers, no observed critical citation/injection failures, and an agreed latency/cost budget. These are proposals, not validated production thresholds. Missing live evidence -> ITERATE; unresolved critical security issue -> STOP; only meeting all gates supports a supervised pilot, not unattended legal review. Report small-sample limitations and next three actions.

## Assessment (100 points; original instructor weights retained)
Dataset/reproducibility 15; metrics/failure analysis 20; judge bias mitigation 15; cost/latency/cache/Pareto 20; security/citation tests 20; decision/Git hygiene 10. Offline work demonstrates mechanics only; discuss API-access limitations with instructor. Never award real-performance claims on simulated results.

## Troubleshooting
Wrong directory: locate requirements.txt. Missing integrated pipeline: switch repositories, not package names. API 401: verify configuration without sharing key; 429: check quota and bounded retries. Missing usage: mark unavailable or explicitly estimated. Missing output: preserve existing results and check command exit status. Invalid ID: reject or abstain, then investigate. Pricing: use official provider pricing page on experiment date.
