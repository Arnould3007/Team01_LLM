# Albert School — LLM Fundamentals Integrated Project (PA1 R1A)

**What changed:** PA1 documentation, slides and runner are now aligned with the **shared** five-contract dataset and PA2–PA4 source IDs. Earlier standalone PA1 instructions with categories `payment`, `liability`, `confidentiality`, `other` are obsolete for this release. PA2–PA4 remain available in the repository as earlier versions and are not independently revised here.

## First steps
1. Read `guides/PA1_STUDENT_STEP_BY_STEP_R1A_EN.md`.
2. Run `python -m pip install -r requirements.txt` inside a virtual environment.
3. Run `python -m unittest discover -s tests -v` (12 tests expected).
4. Run `python -m src.pa1_experiment --variant all --mode offline --limit 3` (file test only).
5. With instructor-approved provider key, run three live variants and `python -m src.pa1_experiment --compare`.

## Integrated data
`data/clauses_50.csv` retains 50 rows and original `contract_id`, `source_id`, and five labels: `TERM`, `FEES`, `SERVICE LEVEL`, `SECURITY`, `TERMINATION`. `data/sections_25.jsonl`, `data/golden_25.csv` and `src/pipeline.py` are carried forward for PA2–PA4.

**Never submit `.env`, API keys, private supplier contracts or unlabeled offline metrics as LLM outputs.**


## PA2 R1B — the current practice 2 release
Read `guides/PA2_STUDENT_STEP_BY_STEP_R1B_EN.md` and execute `python -m src.pa2_r1b --mode offline`, then `python -m src.pa2_r1b --demo`. This distribution supersedes earlier standalone PA2 and Integrated v2 slide instructions, **without changing the original PA1 R1A**. All canonical data remain unchanged. Live API usage requires an instructor-authorised key and compatible model. Do not treat generated offline fixtures as LLM accuracy.
