# Reproduce PA3

From the repository root, use a Python environment with supported FAISS wheels. The branch includes the completed live artifacts. To rebuild the comparison, audit export and chart without calling the API, use `python -m src.pa3_evidence`. Run `python -m src.pipeline pa4` to score the saved hand-off locally. That command writes a PA4 file and is outside the PA3 deliverables.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt 'matplotlib>=3.8,<4'
python -m unittest discover -s tests -p test_pa3.py -v
python -m src.pipeline pa3 --mode offline
python -m src.pa3_evidence
```

For a fresh live run, use a school account and a Gemini project on the free tier to create a key in Google AI Studio. On macOS zsh, enter the key at the hidden prompt below. The exports apply to this terminal. [Google AI Studio API keys](https://aistudio.google.com/apikey)

```zsh
read -rs 'OPENAI_API_KEY?Gemini API key (hidden): '
echo
export OPENAI_API_KEY
export OPENAI_BASE_URL='https://generativelanguage.googleapis.com/v1beta/openai/'
export OPENAI_MODEL='gemini-3.5-flash-lite'
export EMBED_MODEL='gemini-embedding-001'
python -m src.pipeline pa3 --mode live
python -m src.pa3_evidence
python -m src.pipeline pa4
unset OPENAI_API_KEY
```

The first uncached embedding request tests access for this key, model and endpoint. The first generation request tests access to the generation model. If quota interrupts the run, wait for the quota to reset and rerun the same command. Completed requests are cached in ignored `outputs/.pa3_resume.sqlite3`. Keep that file for resumption and use one runner at a time. Expect up to 50 embedding requests, 25 generation requests and two security requests before retries. The SDK retries transient errors up to twice per call. The console logs an error class and HTTP status if the live run stops.

The evidence command creates `outputs/pa3_manual_review.csv` after the first complete answer run. The submitted CSV contains a second-pass audit performed using AI assistance (Codex). Rows that passed have `verification_status=AI_VERIFIED` and include the exact excerpt from the original contract. The evidence command carries that status into the citation audit and comparison and counts it as `generation.ai_verified` in the metrics. The separate `human_verification` field records personal sign-off. For each row, compare the answer with its cited excerpt, update the judgment if needed, and set `human_verification` to `VERIFIED` after your review. Use `claim_level_support` with `SUPPORTED`, `PARTIAL`, `UNSUPPORTED`, `JUSTIFIED ABSTENTION` or `UNJUSTIFIED ABSTENTION`. In `review_notes` enumerate the claims with the supporting or contradicting excerpt and explain missing qualifications or evidence. Rerun the evidence command to import the manual judgments. Review rows again if the answer or retrieved IDs change. Preserve the completed audit before starting a fresh run and rebuild a new review queue for changed answers.

Verify the full integrated suite with `python -m unittest discover -s tests -v`. The top-level README documents the existing PA2 timeout-test failure. Running `python -m src.pipeline all --mode offline` now skips PA4 because offline PA3 writes a separate artifact. The PA3 and integrated tests exercise the offline file and the PA4 fixture contract without writing a fixture to the shared canonical hand-off path.
