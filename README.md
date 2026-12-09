# Team 01 — LLM Fundamentals: PA2, PA3, PA4

**Team:** Arnould, Gio, Susanna
**Course:** LLM Fundamentals: Prompting & API Integration, Albert School, MSc 1
**Due:** Friday 11 December 2026, end of day (moved from 10 December)
**Model for all labs:** Google Gemini (free tier), called through the OpenAI-compatible endpoint. One model for everything, because PA3's output feeds PA4.

PA1 is individual and submitted separately by each member.

## Who does what
| Lab | Owner | Main output |
|---|---|---|
| PA2 — Structured extraction | Arnould | `outputs/pa2_r1b_live.jsonl`, `outputs/pa2_r1b_demo_evidence.json`, `reports/PA2_TECHNICAL_REPORT_R1B.md` |
| PA3 — RAG with citations | Susanna | `outputs/pa3_answers.jsonl` (needed by PA4) |
| PA4 — Evaluation, cost, guardrails | Gio | `pa4_standalone/` work + evaluation of PA3 output |
| Final presentation | Arnould (structure), everyone (own lab slides) | shared deck |

## Repository map
| Path | Content |
|---|---|
| `data/` | Shared dataset: 5 synthetic contracts, 50 clauses, 25 sections, 25 golden questions. **Never rename or edit IDs.** |
| `src/pa2_r1b.py` | PA2 extractor (Pydantic schema, provenance checks, retries) |
| `src/pipeline.py` | Integrated pipeline, used for PA3 (`python -m src.pipeline pa3 ...`) and PA4 integrated scoring |
| `pa4_standalone/` | Standalone PA4 package from the school (runs without any API) |
| `guides/` | Step-by-step guides PA1 to PA4 |
| `outputs/` | Result files (deliverables, committed on purpose) |
| `reports/` | Written reports |
| `README_package_original.md` | Original README from the school package |

## Setup (once per machine)
**Windows PowerShell**
```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```
**macOS**
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```
Note: one provided test (`test_bounded_timeout_attempts`) already fails in the original school package. It is being fixed as part of PA2.

## Gemini API key (free)
1. Go to aistudio.google.com with your **school** Google account.
2. API keys → Create API key. **Do not click "Set up billing"**: stay on the free tier.
3. Set it as an environment variable, **never in a file**:

**Windows PowerShell** (current terminal)
```powershell
$env:OPENAI_API_KEY="YOUR_GEMINI_KEY"
$env:OPENAI_BASE_URL="https://generativelanguage.googleapis.com/v1beta/openai/"
$env:OPENAI_MODEL="gemini-3.5-flash-lite"
```
**macOS**
```bash
export OPENAI_API_KEY="YOUR_GEMINI_KEY"
export OPENAI_BASE_URL="https://generativelanguage.googleapis.com/v1beta/openai/"
export OPENAI_MODEL="gemini-3.5-flash-lite"
```
The OpenAI SDK reads `OPENAI_BASE_URL` automatically, so the code talks to Gemini without changes. `gemini-3.5-flash-lite` was tested in PA1. Avoid `gemini-4-hydrogen`: it reasons internally and returned empty answers with small token limits.

The free tier has a per-minute limit: if you get `RateLimitError`, wait and re-run only the failed rows.

## Team rules
- **No API key, `.env` or real contract in the repo.** Check before every commit.
- **Same model and settings for PA2 to PA4.**
- **Never invent results.** If something could not run, write `NOT RUN` and why.
- **Label every number:** observed (real API), simulated (fixture/offline), or estimated.
- Work on your own branch or folder and pull before you push.
