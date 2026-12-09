# PA1 R1A — Prompt Engineering: Contract Clause Classification
**Albert School · LLM Fundamentals · Individual laboratory and homework · English**

## Your assignment
Classify **50 synthetic supplier clauses** with three prompt variants: `zero_shot`, `few_shot`, `guided`. Compare observed predictions and submit an individual evidence-based recommendation. This is PA1 of a cumulative four-part project. **The data are shared with PA2–PA4.** Do not rename contract IDs, clause IDs or source IDs.

### Learning outcomes
1. Distinguish tokens, context, prompts and model responses.
2. Explain zero-shot, few-shot and guided decision criteria.
3. Run a small API pilot, then a controlled experiment.
4. Calculate classification accuracy, inspect errors and discuss costs.
5. Report evidence without exposing credentials or pretending offline fixtures are LLM results.

## Organisation and time
- **Individual work and submission.** You may help classmates with installation or general debugging, but experiment interpretation and the reflection report must be your own.
- **Presential (90 min):** 0–10 mission & dataset, 10–30 setup and tests, 30–45 inspect prompts, 45–60 offline test and compare, 60–80 API pilot if provisioned, 80–90 checkpoint.
- **Independent follow-up (~60–90 min, variable with setup and API quota):** three complete runs, scoring, error analysis, reflection and submission. The follow-up estimate is not additional scheduled contact teaching.
- Confirm with your instructor what API account to use. Avoid real confidential contracts.

## Dataset contract — use these exact labels
| Label | Interpretation | Typical clauses |
|---|---|---|
| `TERM` | Original term, duration or renewal | Renewal requires written agreement |
| `FEES` | Invoicing, charges, fees or price adjustments | Annual fee billed quarterly |
| `SERVICE LEVEL` | Uptime, response/restore targets, service credits | Monthly availability 99.9% |
| `SECURITY` | Security controls and incident/breach notification | Breach must be reported within 24 hours |
| `TERMINATION` | Contract exit, termination rights and notice | Either party may terminate for cause |

**Important:** this is **not** the older five-label PDF taxonomy `payment / liability / confidentiality / other`. The correct R1A source of truth is `data/clauses_50.csv`, whose 50 rows carry `clause_id`, `contract_id`, `section` (gold label), `clause_text`, and `source_id`. Read `section` for scoring only; **never send `section` as input to the LLM**.

## Step 1 — Unpack and open the correct project (5 min)
1. Extract the **PA1 R1A Student Package** ZIP to a writable folder.
2. In VS Code select **File → Open Folder** and choose `AlbertSchool_LLM_Integrated_R1A` (contains `requirements.txt`).
3. Open **Terminal → New Terminal** and run `python --version` (or `py -3 --version` on Windows). Python 3.10+ recommended.
4. Check `data/clauses_50.csv`, `data/contracts`, and `prompts/pa1/` exist.
**Checkpoint:** 50 clause rows, 5 contracts `CTR-001` through `CTR-005`, 5 allowed labels.

## Step 2 — Create an isolated Python environment (10–15 min)
**Windows PowerShell**:
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
If activation is blocked, use `.venv\Scripts\python.exe` instead of `python` in subsequent commands (or use Command Prompt activation). **Do not change machine-wide security policies.**

**macOS/Linux**:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```
Run `python -m unittest discover -s tests -v`. **Expected: 12 tests passing**. If tests fail, stop and investigate rather than moving to paid calls.

## Step 3 — Inspect the prompts (10 min)
Open:
- `prompts/pa1/zero_shot.txt` — categories and a single unlabeled query.
- `prompts/pa1/few_shot.txt` — **five instructor-created examples outside the scored dataset**.
- `prompts/pa1/guided.txt` — clear operational category definitions and a single label.
The literal marker `{{CLAUSE}}` is filled with the clause text at run time. Nothing in these templates includes the record's `section` / gold label. All three are evaluated on identical rows.
**Student question:** what is the main difference between these prompts, and what should stay constant in the comparison?

## Step 4 — Run the OFFLINE pipeline test without API credits (10 min)
```bash
python -m src.pa1_experiment --variant all --mode offline --limit 3
```
Inspect `results/pa1/zero_shot_predictions.csv` (and the other two files). You should see 3 distinct rows per variant, with `origin=keyword_heuristic_not_llm` and **no token/latency measurement from a model**. The offline output comes from a keyword heuristic, not GPT. Its three prompt variants will return the **same predictions** because offline heuristics do not read prompts. It tests the file pipeline, not the experimental hypotheses.

## Step 5 — Configure credentials and execute a LIVE pilot (10–15 min)
Only if your instructor has authorised API access and an appropriate budget. Confirm model support and current pricing using the provider's documentation.
**Windows PowerShell**:
```powershell
$env:OPENAI_API_KEY="YOUR_PRIVATE_KEY"
$env:OPENAI_MODEL="YOUR_ENABLED_MODEL"
```
**macOS/Linux**:
```bash
export OPENAI_API_KEY="YOUR_PRIVATE_KEY"
export OPENAI_MODEL="YOUR_ENABLED_MODEL"
```
Never commit a key, share it in screenshots, or store it in source. The program **reads environment variables directly**; `.env` is not automatically loaded.
Run:
```bash
python -m src.pa1_experiment --variant zero_shot --mode live --limit 3
```
Check: `origin=api`, `status=ok`, `predicted_label` is one of the five labels, token fields and latency populated for successful calls. If the model does not support specified sampling parameters, choose a compatible model with the instructor; do not silently change settings between variants. If credentials are missing or quota is exhausted, stop live execution and report that blocker.

## Step 6 — Execute the controlled experiment (homework / remaining lab time)
```bash
python -m src.pa1_experiment --variant zero_shot --mode live
python -m src.pa1_experiment --variant few_shot --mode live
python -m src.pa1_experiment --variant guided --mode live
```
Each command writes a distinct CSV file with 50 rows, giving **150 expected live requests** in total, before any retries. Use the same `OPENAI_MODEL`, prompt files, dataset and model settings; log the date, model and prompt versions. **The default model name is illustrative; your enabled model is configured through `OPENAI_MODEL`.** Do not use any references to 150 additional prompts as if they were separate examples.

## Step 7 — Score only real results (10–20 min)
```bash
python -m src.pa1_experiment --compare
```
Expected: `results/pa1/comparison.csv` with accuracy, invalid output count and API error count for the three variants. **If offline outputs are present, this comparison will warn that the figures are not LLM performance.** It will reject mixing offline and live files. Confirm all three outputs contain the same 50 `clause_id` values and each record carries `contract_id` and `source_id`.

## Step 8 — Analyse failures and recommend a strategy (20 min)
Inspect **at least three actual cases**: one incorrect category, one ambiguity between neighbouring topics (e.g. `TERM` vs `TERMINATION`, or `SECURITY` vs `SERVICE LEVEL`), and one invalid/failed response if available. If there are no invalid responses, report zero and use a third genuine classification error or interesting near-miss. For each, include the `clause_id`, full clause, gold and predicted labels, failure hypothesis and one concrete improvement. Do not edit the gold labels to favour your model. Discuss comparative accuracy, extra prompt tokens, and variation/limitations (50 synthetic samples are not a production benchmark).

## Step 9 — Submit your INDIVIDUAL evidence pack
Upload a ZIP or Git repository containing:
1. `prompts/pa1/*.txt` and **your prompt revision history** if altered.
2. Three `results/pa1/*_predictions.csv` files, **origin=api** for genuine live results.
3. `results/pa1/comparison.csv` with 50 evaluated rows per strategy.
4. `reports/PA1_REFLECTION.md` (use the template): method, accuracy table, at least three annotated cases, recommendation and limitations.
5. Reproduction instructions, model name and versions, sanitized error logs and `python -m unittest` output.
**Do not upload credentials, `.env`, private documents or invented metrics.** If the API was unavailable, submit a clearly labelled partial deliverable and describe the blocker.

## Completion rubric / self-check
- [ ] Correct 50-row integrated dataset and five labels.
- [ ] Environment checks pass with 12 tests.
- [ ] Three prompt designs are understood and saved.
- [ ] 3-call pilot is validated before 150 live requests.
- [ ] Three genuine 50-row files produced (or genuine blocker noted).
- [ ] Metrics and errors interpreted independently.
- [ ] Individual reflection and traceability identifiers included.

## Troubleshooting
| Symptom | Likely action |
|---|---|
| `ModuleNotFoundError` | Confirm `.venv` and `python -m pip install -r requirements.txt` |
| `401 AuthenticationError` | Verify environment key and project access. Do not post keys. |
| `429 RateLimitError` | Check whether rate limit or exhausted quota; bounded retries do not fix lack of credit. |
| Unsupported parameter | Check endpoint/model capabilities, preserve fairness between variants. |
| `FileNotFoundError` | Run from the repository root and verify prompt paths. |
| Wrong categories | Use labels `TERM`, `FEES`, `SERVICE LEVEL`, `SECURITY`, `TERMINATION`. |
| Offline accuracy seems high | An offline heuristic is *not* an LLM score. |

**Next lab, PA2:** reuse the same five contracts and clause/source IDs to create validated structured extraction, with controlled errors and human review.
