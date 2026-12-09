# PA4 kit: evaluation, cost/latency, guardrails (Team01)

Lives at the root of Team01_LLM (files `src/pa4_*.py`, `src/gemini_client.py`, `src/pricing.py`, `tests/test_pa4_kit.py`), so it reads `data/` and PA3's `outputs/pa3_answers.jsonl` directly. Standard library only.
The Gemini key is read from `OPENAI_API_KEY` (as in the team README), `GEMINI_API_KEY`, or the macOS Keychain item `GEMINI_API_KEY` (`security add-generic-password -a "$USER" -s GEMINI_API_KEY -w`). Never write it in a file.
Calls go to the native Gemini endpoint so token usage (incl. thinking tokens) is recorded.

| Step | Command | Needs API? | Output |
|---|---|---|---|
| 1. Tests | `python -m unittest tests.test_pa4_kit -v` | no | test log |
| 2. Score Susanna's PA3 | `python -m src.pa4_eval --answers outputs/pa3_answers.jsonl --label pa3` | no | `p4_evidence_pa3.csv`, `pa4_eval_pa3.md` |
| 3. Cache test | `python -m src.pa4_cache_test` | no | `cache_test.md` |
| 4. Injection tests | `python -m src.pa4_injection` | yes (10 calls) | `injection_log.md`, `injection_results.json` |
| 5. Variants A/B/C | `python -m src.pa4_variants --variants A B C` | yes (~75 calls + 2 embedding batches) | `pa4_variant_{A,B,C}.jsonl` |
| 6. Score variants | `python -m src.pa4_eval --answers outputs/pa4_variant_A.jsonl --label A` (same for B, C) | no | evidence + report per variant |
| 7. Judge | `python -m src.pa4_judge --answers outputs/pa3_answers.jsonl --compare outputs/pa4_variant_C.jsonl` | yes (~15 calls) | `judge_results.jsonl`, `judge_calibration.csv` |

Model settings (env vars): `OPENAI_MODEL`/`GEMINI_MODEL` (generator, default `gemini-3.5-flash-lite` = team model),
`JUDGE_MODEL` (default `gemini-3.1-flash-lite`, deliberately different), `GEMINI_EMBED_MODEL` (default `gemini-embedding-001`),
`PA4_SLEEP` (seconds between calls, default 6, for free-tier rate limits). `pa4_variants` resumes where it stopped after a 429.

Integrity: anything that could not run is written as NOT RUN with the reason. Free tier means USD 0 billed; the
"paid-equivalent" cost uses list prices from https://ai.google.dev/gemini-api/docs/pricing (checked 2026-12-09). `gemini-3.5-flash-lite` had no listed price that day, so its cost is reported as unavailable (tokens are still measured).
Text metrics strip `[CTR-…]` citation markup first (documented in each report).
