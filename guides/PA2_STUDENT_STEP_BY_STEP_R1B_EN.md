# PA2 — API Integration & Structured Outputs · R1B
**Albert School · LLM Fundamentals · MSA-DATI07-08 · Student Guide · English**

## Why this lab exists
In PA1 you compared three prompts on 50 synthetic clauses. In PA2, turn those prompts into an auditable integration that extracts typed facts from **25 canonical contract sections** while preserving contract and source IDs. **Do not create a new dataset.** PA3 will reuse these same source texts and IDs.

## Learning outcomes and assessment evidence
After this lab you should demonstrate an authenticated API request, Pydantic schema constraints, source evidence verification, error-safe batch processing, and bounded retries. The compulsory **three-scenario demonstration** must show (S1) successful extraction, (S2) a case requiring human review, and (S3) a controlled technical failure. A demo may include reproducible offline injection for S2/S3, but **S1 must additionally be supported by a real LLM call when provisioned**. Do not treat simulated outputs as evidence of actual model performance.

## When to complete it
**95 minutes supervised within Chapter 2**: 0–10 recap and success criteria; 10–25 dataset and environment; 25–45 offline test and Pydantic; 45–65 live 3-row pilot (if enabled); 65–85 error and review demos; 85–95 checkpoint and hand-off. **Independent follow-up:** finish 25 sections, test validation and retry policy, write report and rehearse demo. The full standalone lab pathway is approximately 180 minutes including the supervised work, not an additional 3-hour class.

**Team recommendation:** pairs may share a repository and divide initial coding tasks, but both members must explain all three scenarios. Teacher confirmation of group/individual submission takes precedence.

## Dataset: the canonical contract
- `data/contracts/CTR-001_...` through `CTR-005_...`: five synthetic contracts.
- `data/clauses_50.csv`: PA1 clause snippets and `clause_id` values.
- `data/sections_25.jsonl`: **25 canonical sections**. Each record has `source_id`, `contract_id`, `section`, `supplier`, `text`.
- Valid categories: `TERM`, `FEES`, `SERVICE LEVEL`, `SECURITY`, `TERMINATION` (exact capitalisation).
- Example: `CTR-001::FEES` is one source section. Its PA1 clause fragments have IDs ending in `::01` and `::02`.
- `section` in the canonical dataset is a reference annotation. Do not describe a copy of that label in the offline fixture as a model prediction.

## Step 1 — Open the repository and prepare Python (10 minutes)
Open the `AlbertSchool_LLM_Integrated_R1B` folder in VS Code; it contains `requirements.txt`.

**Windows PowerShell**
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
**macOS / Linux**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```
If activation fails, use the `.venv` Python executable directly. **Do not weaken OS security settings.**

**Checkpoint:** `python -m unittest discover -s tests -v` should report **24 passing tests** in this distribution. Other versions of the repository may have different test counts; check you opened R1B.

## Step 2 — Inspect one real section (5 minutes)
Open `data/sections_25.jsonl`. Locate `CTR-001::FEES`, read its entire `text`, and compare it with the original supplier contract. Inspect two PA1 fragments with the same `source_id`. **Checkpoint:** the contract and source IDs match, and every source ID is unique among 25 sections.

## Step 3 — Run a no-cost offline pipeline check (10 minutes)
```bash
python -m src.pa2_r1b --mode offline --limit 3
python -m src.pa2_r1b --mode offline
```
Open `outputs/pa2_r1b_offline.jsonl`; verify exactly 25 records, preserved IDs, `origin=fixture_not_llm`, and a `status` for each input row. This is a deterministic fixture (metadata and regex), **not LLM performance** and not proof of semantic correctness.

## Step 4 — Read the structured output schema (10 minutes)
Open `src/pa2_r1b.py` and inspect `ClauseExtraction`. Required identifiers: `source_id`, `contract_id`, `section`, `supplier`. Other fields: `category`, `amount_mentioned`, `percentage_mentioned`, `key_obligation`, `evidence_quote`, `requires_review`, `review_reason`.

**Three rules to explain:**
1. A category must belong to the five-item enum.
2. If `requires_review=true`, `review_reason` must be a non-empty string; otherwise it is `null`.
3. `evidence_quote` must be a **verbatim substring** of the source; IDs must exactly match the input.

**Checkpoint:** change the category to `INVALID` in a copied test object and observe `ValidationError`; restore the original input. Never edit the canonical dataset to make a test pass.

## Step 5 — Inspect the actual LLM integration (10 minutes)
In `live_extract()`, `OpenAI(max_retries=0)` disables SDK retry duplication. `client.responses.parse(model=..., instructions=..., input=..., text_format=ClauseExtraction)` requests structured parsing. The returned object is not blindly trusted: `check_provenance()` checks source identifiers and the verbatim evidence quote.

**Important:** response schema compliance does not verify the legal meaning, numerical interpretation or factual truth of the extraction. An exact quote can be genuine while the associated claim is wrong.

## Step 6 — Run a real API pilot, only with permission (10–20 minutes)
Ask the instructor for an authorised API account, compatible Responses API model and spending limit. OpenAI API billing is separate from ChatGPT subscriptions.

**Windows PowerShell (current session only)**
```powershell
$env:OPENAI_API_KEY="YOUR_PRIVATE_KEY"
$env:OPENAI_MODEL="YOUR_ENABLED_MODEL"
python -m src.pa2_r1b --mode live --limit 3
```
**macOS / Linux**
```bash
export OPENAI_API_KEY="YOUR_PRIVATE_KEY"
export OPENAI_MODEL="YOUR_ENABLED_MODEL"
python -m src.pa2_r1b --mode live --limit 3
```
**Checkpoint:** inspect `outputs/pa2_r1b_live.jsonl`; verify 3 records, `origin=api`, statuses and evidence; inspect each section manually. An `error` row is not a successful extraction. If no key exists, record the blocker rather than faking model results. The live path is **not validated by the distributed offline tests**.

## Step 7 — Understand error handling (10 minutes)
The lab retries eligible transient errors only (timeout, connection, rate limit, server transient) up to **three total attempts**. It does not retry `ValueError`, mismatched source IDs, invalid quotes, invalid schemas or malformed requests without changing the request. The provider may return other errors. Actual provider retry hints and exception patterns depend on SDK/version.

The `process()` function retains **one output row per input row**, including errors. `status` is `ok`, `review` or `error`, with `error_type`, `error_message` and `attempts` when applicable. It does not silently drop inputs.

## Step 8 — Compulsory demonstration of three scenarios (15 minutes)
Execute the reproducible classroom demo:
```bash
python -m src.pa2_r1b --demo
```
Open `outputs/pa2_r1b_demo_evidence.json` and explain:
- **S1 — Success**: a source clause is extracted into a Pydantic model and passes exact-source checks. This demonstration is OFFLINE; supplement it with an authorised live API pilot as proof of integration.
- **S2 — Human review**: an ambiguous **demonstration-only text** sets `requires_review=true` and supplies a review reason. This illustrative text is not part of the 25 canonical sections.
- **S3 — Technical failure**: a **simulated timeout** triggers up to three bounded attempts and ends as a controlled error, never a fabricated success.

**Demo format (3–5 minutes per pair):** show the original input or injected scenario; show the observed output and relevant file; explain why the result was accepted, flagged or rejected; show its status/log. Every student must be able to answer one follow-up question independently.

## Step 9 — Finish the batch and audit five records (homework)
```bash
python -m src.pa2_r1b --mode live
```
Only do this after instructor authorisation and successful three-row pilot. Audit at least five records across different categories: verify source IDs, evidence quote, numbers, category and review status. Record suspected semantic errors even when Pydantic passed. The exported live file is `outputs/pa2_r1b_live.jsonl`.

## Step 10 — Submit reproducible evidence
- `src/pa2_r1b.py` and any team modifications, `tests/`, dependency versions and Git commits.
- `outputs/pa2_r1b_live.jsonl` where a real API was used (otherwise a clearly labelled blocker and offline file).
- `outputs/pa2_r1b_demo_evidence.json` with all three scenario outputs.
- A completed `reports/PA2_TECHNICAL_REPORT_R1B.md`: validation explanation, five audited records, retry policy and limitations.
- A brief demo record: S1/S2/S3, expected and actual status, source location, members and individual responsibilities.
- **Do not upload** API keys, `.env`, confidential contracts or invented quality metrics.

## Completion self-check
- [ ] 24 local unit tests pass; 25 shared source IDs are intact.
- [ ] One output record exists for every processed input, even on failure.
- [ ] Pydantic accepts valid structured objects and rejects forbidden categories.
- [ ] Exact evidence substring and source ID checks are demonstrated.
- [ ] `requires_review` includes a nonempty reason and no fabricated obligation.
- [ ] Three demos S1/S2/S3 are reproducible and labelled mock/live correctly.
- [ ] At least one real API call is documented if access was provisioned.
- [ ] A short engineering report analyses limitations and human oversight.

## Common errors
| Symptom | Correct action |
|---|---|
| `ModuleNotFoundError` | Activate `.venv`, install requirements and use the repository root |
| `401 AuthenticationError` | Correct your project/key without disclosing it |
| `429 RateLimitError` | Distinguish temporary throttling from missing quota; retries cannot buy credits |
| `ValidationError` | Inspect field names/types and the `review_reason` rule |
| `Provenance mismatch` | Do not accept a wrong source ID; compare input/output metadata |
| `Evidence quote is not an exact source substring` | Compare the verbatim quote with the original input |
| `OPENAI_MODEL` not set | Select a compatible provisioned model; do not assume arbitrary defaults |

## Technical references
- OpenAI Python SDK structured parsing: https://github.com/openai/openai-python/blob/main/examples/responses/structured_outputs.py
- OpenAI structured outputs: https://platform.openai.com/docs/guides/structured-outputs
- Pydantic validators: https://docs.pydantic.dev/latest/concepts/validators/
- Python virtual environments: https://docs.python.org/3/library/venv.html
