# PA2: Technical Report · R1B

**Team / students:** Team 01: Arnould Leveque de Vilmorin (PA2 owner), Giovanni Piardi, Susanna
**Repository / commit:** github.com/Arnould3007/Team01_LLM, branch `arnould/pa2` (commit hash: see `git log`)
**Date, OS, Python, SDK and model:** 10 Dec 2026 · Windows 11 Pro · Python 3.13.17 · openai 2.54.0 · pydantic 2.14.4 · `gemini-3.5-flash-lite` through Google's OpenAI-compatible endpoint (free tier, school Google AI Studio key, USD 0 billed)

## 1. Success criteria and environment
- **Test command and result:** `python -m unittest discover -s tests -v`: **35 tests, all OK** (the 24 R1B tests plus 11 PA4 kit tests added by Gio). Log: `outputs/pa2_unittest_output.txt`.
  - Before our fix, `test_bounded_timeout_attempts` failed (1 attempt instead of 3). See section 4.
- **Offline fixture status (NOT model quality):** `python -m src.pa2_r1b --mode offline` gives 25 input rows, 25 output rows, 25 `ok`, `origin=fixture_not_llm`. It only proves the plumbing (IDs kept, one row per input). The fixture copies the reference `section` label and uses a regex, so it says nothing about extraction quality.
- **Live model pilot outcome:**
  - 3-row pilot: 3/3 `ok` (`outputs/pa2_r1b_live_pilot3.jsonl`).
  - Full batch: **25/25 `ok`, 0 `review`, 0 `error`**, `origin=api` (`outputs/pa2_r1b_live.jsonl`).
  - Latency per row (including retries): median 1.2 s, mean 4.9 s, max 38.4 s. 28 attempts for 25 rows: 2 rows needed a retry and succeeded.
  - "25 ok" means every record passed Pydantic and the provenance checks. It does **not** mean every extraction is semantically right (see section 3).

### Changes we made to the school code (all in `src/pa2_r1b.py`, marked "Team01")
| Change | Why |
|---|---|
| `retryable()` checks Python's built-in `TimeoutError` / `ConnectionError` first | Bug: those were only checked when the `openai` import failed, so an injected timeout was never retried |
| Gemini uses `client.chat.completions.parse(..., response_format=ClauseExtraction)` | Google's OpenAI-compatible endpoint has no Responses API: `responses.parse` returned **404**. `PA2_API=responses` restores the original path for an OpenAI key |
| Timeout 25 s to 60 s (`PA2_TIMEOUT`) | Free-tier calls took up to 38 s; with 25 s they would have timed out |
| Optional pause between live rows (`PA2_SLEEP`, we used 5 s) | Free-tier per-minute rate limits. Not used offline or in tests |
| `temperature=0` on the chat path | Reduce run-to-run variation (it does not remove it, see section 3) |

## 2. Schema and provenance
- **Fields and five legal categories:**
  - Identifiers `source_id`, `contract_id`, `section`, `supplier`.
  - `category` is a `Literal` limited to `TERM`, `FEES`, `SERVICE LEVEL`, `SECURITY`, `TERMINATION`: any other value raises a `ValidationError`.
  - Also `amount_mentioned`, `percentage_mentioned` (string or null), `key_obligation`, `evidence_quote`, `requires_review`, `review_reason`.
  - `extra='forbid'` rejects unknown fields. A model validator enforces: `requires_review=true` needs a non-empty reason, `false` needs `null`, and obligation and quote must be non-empty.
- **How are source IDs matched?** `check_provenance()` compares the four identifiers returned by the model with the input record, field by field, as exact strings. One mismatch raises `Provenance mismatch` and the row becomes `error`: we never "repair" an ID.
- **How are verbatim evidence quotes checked?** `evidence_quote in source['text']`: an exact, case-sensitive substring test. A paraphrase or an invented sentence fails.
- **What can still be factually wrong after Pydantic succeeds?** Everything that is interpretation:
  - an amount or percentage that is real but is the wrong one;
  - a field filled with the wrong kind of value;
  - an obligation that leaves out an important condition;
  - a missing review flag.

  The quote can be genuine while the claim built on it is wrong. All of these appear in our live run (section 3).

## 3. Five manually audited records
One record per category. **Reviewer:** Arnould. Claude prepared the side-by-side comparison of each source text and extraction; verdicts checked by Arnould.

| source_id | returned category | quote matches source? | semantic issue? | disposition |
|---|---|---|---|---|
| CTR-001::TERM | TERM (correct) | Yes (full section) | `amount_mentioned = "24 months"`: a duration in a field meant for money. Other rows are inconsistent: CTR-002::TERM leaves it null, CTR-003::TERM puts a bare `"36"` | Accept the obligation. Flag the field-definition problem |
| CTR-001::SERVICE_LEVEL | SERVICE LEVEL (correct) | Yes | The text has two percentages (99.90% target, 5% credit) but the schema allows one, so the model picks one of the two arbitrarily: **the pilot returned 99.90%, the full run returned 5%**, for the same input at temperature 0 | Schema limitation plus non-determinism. Human check needed on any number used downstream |
| CTR-003::FEES | FEES (correct) | Yes, but partial: the quote stops before "No explicit annual escalation cap is included." | `amount_mentioned` keeps EUR 95,000 and drops EUR 2,000 per extra site. The obligation leaves out the missing escalation cap, which is a cost risk | Partially correct. Should go to review |
| CTR-004::SECURITY | SECURITY (correct) | Yes (full section) | None: "inform Customer within 24 hours of confirming a personal-data breach" matches the text, and the nulls are right | Accept |
| CTR-005::TERMINATION | TERMINATION (correct) | Yes (full section) | The source is vague: it doesn't say who may terminate or whether notice is needed. The model copied the sentence and set `requires_review=false` | Correct quote, but a missed review flag. Should be `review` |

**Other observations across the 25 live rows:**
- **Categories:** 25/25 match the reference `section` label. Easy here, because each section covers a single topic.
- **Quotes:** 25/25 pass the exact-substring check. In 3 rows the quote stops before a sentence that matters:
  - CTR-002::SECURITY: EEA processing left out;
  - CTR-003::FEES: no escalation cap;
  - CTR-004::SERVICE_LEVEL: "No monthly uptime commitment is defined".
- **Review flags:** **0 rows were flagged for review**, even though CTR-005::FEES (no cap on variable charges) and CTR-005::TERMINATION (vague wording) are reasonable candidates. When we sent the S2 demo text to the live model, it did flag it (see section 5). So the flag works on obviously ambiguous text, but not on risky text that is clearly written.
- **Copy-paste:** `key_obligation` is often a near-verbatim copy of the source, so it adds little summary value.

## 4. Reliability and retries
- **Eligible transient errors:** the SDK's `RateLimitError` (429), `APITimeoutError`, `APIConnectionError`, `InternalServerError` (5xx), plus Python's built-in `TimeoutError` and `ConnectionError`.
  - **Bug fixed:** the original code only tested the built-in errors inside `except ImportError`. Since `openai` is installed, a plain `TimeoutError` was never retried: `test_bounded_timeout_attempts` failed (1 attempt instead of 3), and the S3 demo, which goes through the same function, would also have stopped after 1 attempt. After the fix, S3 shows 3 attempts and 35/35 tests pass.
- **Non-retryable errors:** `ValueError`, provenance mismatch, a quote that isn't in the source, Pydantic `ValidationError`, refusal or unparsed output, 400/401/403/404 errors. Sending the same request again would fail the same way: we saw this with the 404 from the Responses API.
- **Maximum attempts, delay and logging:**
  - 3 attempts in total, with a 1 s then 2 s backoff (capped at 4 s). SDK retries are off (`max_retries=0`) so retries are not counted twice.
  - Each row records `attempts`, `elapsed_s`, and `error_type` / `error_message` on failure.
  - **Limitation:** when a retry ends in success, the type of the earlier failed attempts is not logged. We know CTR-001::SERVICE_LEVEL took 3 attempts and CTR-002::TERMINATION 2, but not why (probably 429 or a timeout).
- **What happens to previously valid output rows?** `process()` writes exactly one row per input, in input order, including `error` rows. A failure on row *n* never removes or changes the other rows. Note that each run overwrites `pa2_r1b_<mode>.jsonl`, so we kept the pilot in a separate file.

## 5. Mandatory S1–S3 demonstrations
Command: `python -m src.pa2_r1b --demo` writes `outputs/pa2_r1b_demo_evidence.json` (`mode: offline_simulation_not_llm`). Live evidence is added for S1 and S2.

| Scenario | Expected | Observed | Demo file / command | Explanation |
|---|---|---|---|---|
| S1 · successful extraction | Valid typed record, source quote | Offline: `ok`, CTR-001::FEES. **Live:** CTR-001::FEES `ok` in 1 attempt (EUR 120,000, 3%, full-section quote) | `--demo`, plus `outputs/pa2_r1b_live.jsonl` row 2 | Pydantic accepts it, the IDs match, the quote is an exact substring. The offline fixture leaves a trailing comma ("EUR 120,000,"); the live model doesn't |
| S2 · requires review | Flag true and reason | Offline: `review`. **Live** (same demo-only text): `review`, reason "Deadlines for notification and service restoration are completely undefined…" | `--demo`, plus `outputs/pa2_r1b_live_s2_probe.json` | "Promptly" and "unspecified period" give no measurable deadline, so a human must decide. This text is not one of the 25 canonical sections |
| S3 · controlled timeout | Bounded attempts and error | `error`, `TimeoutError`, 3 attempts, `handled: true` | `--demo` | The simulated timeout is retried within the limit, then recorded as an error. Nothing is made up. It is injected on purpose, not a real outage |

## 6. Recommendation and limitations
- **Can we put this prototype into production? No.**
  - All 25 rows pass the structural checks, but 4 of the 5 audited records have a content problem (only CTR-004::SECURITY is fully right). The sample is small, and we chose records where a problem seemed likely, so this is not an error rate.
  - The review flag fired 0 times on real sections, and the same input gave a different percentage in two runs at temperature 0.
  - n = 25 synthetic sections, one model, no ground truth for the extracted fields, and the field definitions are unclear (`amount_mentioned`).
  - **Before any pilot:**
    1. Define each field strictly, for example money only in `amount_mentioned`, and allow lists for several values.
    2. Add rule-based checks that force `review`, for example when the text contains "no cap", "unspecified" or "not defined".
    3. Build a labelled set to measure field-level accuracy.
    4. Log every failed attempt.
    5. Keep a human reviewer on every record.
- **What exactly will PA3 add?** Retrieval over the same 25 `source_id`s, so the system can answer questions instead of extracting fields, and citation checks so every answer must point to a retrieved section. PA3 (Susanna) and PA4 (Gio) reuse the IDs that PA2 keeps intact.
- **Student contributions and individual learning evidence:**
  - Arnould: PA2 setup, Gemini adaptation, retry bug fix, live runs, audit and this report, with AI assistance (Claude) for code changes and drafting; results and audit verdicts checked by Arnould.
  - Susanna: PA3 retrieval and answers.
  - Gio: PA4 evaluation.
  - Each member is expected to explain S1, S2 and S3 at the oral.
