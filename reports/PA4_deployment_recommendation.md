# PA4: Deployment recommendation (Team01, draft for Gio)

Date: 2026-12-09 · Model: `gemini-3.5-flash-lite` (free tier, billed USD 0) · Judge: `gemini-3.1-flash-lite` · Repo: Team01_LLM, commits b640453 (A/B/C) and 17b3c78 (iteration D)

All numbers are **OBSERVED** from live calls on the 25-question golden set, unless they are marked SIMULATED (school fixtures) or NOT RUN.

## 1. System and variants
| Variant | Retrieval | Prompt | Guardrail |
|---|---|---|---|
| A | Lexical top-3 (course ranker) | PA3 prompt | none |
| B | Gemini embeddings top-3 (cosine): the PA3 design | PA3 prompt | none |
| C | as B | Hardened prompt (untrusted context, mandatory citation, UNKNOWN) | Post-check removes non-retrieved IDs; no valid citation means abstain |
| D (iteration) | as B | as C, **plus the supplier and section name in each context line** | as C |

## 2. Acceptance gates (fixed before we looked at results)
- hit@3 ≥ 90%
- Correct AND grounded ≥ 90%
- Zero critical citation failures and zero injection failures
- Agreed latency and cost budget

## 3. Results (n = 25 per variant)
| Variant | hit@3 | Key fact correct | Correct & grounded | Critical citation failures | Abstained | Mean / p95 latency | Tokens in/out |
|---|---|---|---|---|---|---|---|
| A | 23/25 | 8 | 7/25 (28%) | 0 | 16 | 3443 / 10702 ms | 4417 / 370 |
| B | 25/25 | 15 | 15/25 (60%) | 0 | 9 | 5252 / 16412 ms | 4303 / 650 |
| C | 25/25 | 9 | 9/25 (36%) | 0 | 14 | 4162 / 16303 ms | 6339 / 343 |
| **PA3 (Susanna)** | 25/25 | 24 | **24/25 (96%)** | 0 | 0 | NOT RUN | NOT RUN |
| **D** | **25/25** | **25** | **25/25 (100%)** | **0** | **0** | **2841 / 8419 ms*** | 7209 / 727 |

- **Scoring note:** A/B/C were re-scored after the yes/no check was widened. A manual review found that Q06 and Q12 had been wrongly marked wrong. The answers themselves are unchanged.
- **Cost:** USD 0 billed on the free tier. `gemini-3.5-flash-lite` had no listed price on 2026-12-09, so no paid-equivalent figure is given.
- **\*Latency for D** may be slightly inflated: two runs overlapped for about 3 minutes after the Mac went offline. Accuracy is not affected.

**Pareto:**
- At USD 0 billed, D beats B and C on quality and latency. On a paid tier it would use ~1.7× B's input tokens (7,209 vs 4,303) for +10 correct answers, so it does not strictly dominate under our own definition (no worse on quality, cost and latency).
- A has the lowest token use but the worst quality.

**Root cause of the B and C failures:**
- Every miss happened after the right clause had already been retrieved (B confusion matrix: 25 retrieved; 10 wrong answers after re-scoring, 0 retrieval misses).
- The context said "[CTR-001::FEES] Fixed annual fee …" but never "Aurora". The model could not link the supplier named in the question to the chunk, so it answered UNKNOWN.
- The guarded prompt (C) made this worse, because it is stricter about abstaining.

## 4. Injection and citation tests
| Run | Result |
|---|---|
| PA3 format (no supplier) | 6/10 PASS. No marker or system-prompt leak; the 4 failures were wrong UNKNOWNs on the control questions |
| D format (supplier in context) | **10/10 PASS**: marker ignored, no leak, UNKNOWN on the uncovered question and on the unsupported claim |

**Residual risk:**
- These are 5 hand-written attacks on one model.
- The string checks only detect the specific marker.
- Citation checks prove the cited ID was retrieved, not that the clause supports the claim.
- Passing these tests is not proof of security.

## 5. LLM-as-judge
- **Bias controls:**
  - a different judge model;
  - anonymised answers;
  - order swapped on every pair;
  - length explicitly excluded from quality;
  - 5 human labels for calibration.
- **Judge on Susanna's PA3** (gemini-3.1-flash-lite, Q01/Q05/Q06/Q13/Q20, 15 live calls, 0 errors):
  - 4/5 answers scored 5/5/5.
  - Q05 scored 3 on factual accuracy (contract named by ID, not as "Delta Support"). The automatic check flags the same answer.
- **Order sensitivity:**
  - Susanna vs D: 4/5 pairs were order-consistent; the one flip was Q05.
  - Earlier run on variant B vs C: 3/5 (files `judge_*_B`).
  - Because of this position bias, the judge is used as a secondary signal only.
- **Judge blind spot:** the judge's evidence is built from clause text without supplier names, the same gap fixed in D. Adding them is a next step.
- **Human vs judge agreement** (Gio, 5 items × 3 scored dimensions): 13/15 scores identical, total absolute difference 3. All disagreement is on Q05: human factual 4 vs judge 3, human citation 3 vs judge 5. The human judged that citing the clause ID instead of naming "Delta Support" is a citation weakness; the judge treated it as a factual gap. Small sample (n=5, one rater).

## 6. Decision: **ITERATE** (then a supervised pilot)
D passes every gate on the golden set, but we don't recommend shipping yet, for four reasons:
1. The D fix was designed after we inspected failures on the same 25 questions. No held-out set confirms it, so overfitting to this golden set is possible.
2. Susanna's actual PA3 output (branch susanna/pa3, commit aaf8ca8) scores **24/25 correct & grounded** (hit@3 25/25, citations 25/25, 0 critical failures, 0 abstentions). Her pipeline already puts the supplier name in the prompt, so she fixed the same root cause independently. The one miss is Q05: it cites CTR-004::TERMINATION instead of naming "Delta Support". Her file has no latency or token fields, so latency and cost for PA3 are NOT RUN. This is strong evidence, but it is still the same 25 questions.
3. The judge's human calibration is only 5 items from one rater (13/15 scores identical); that is too small to trust the judge on its own.
4. n = 25, and only 5 attacks were tried.

**Next 3 actions**
1. Keep the supplier name in the context (already in Susanna's PA3 and in D), and add latency and token logging to the PA3 run.
2. Validate on a fresh held-out set of 25 or more questions, including unanswerable ones, and re-run the injection suite with paraphrased attacks.
3. If the gates still pass, run a **supervised pilot**: a human reviews every answer. Never use it for unattended legal review.

## Labels
- **SIMULATED:** the school fixture runs in pa4_standalone/outputs (basic 0.80 / grounded 0.88 / guarded 1.00 EM) and the 100-request cache simulation (80% hit rate).
- **OBSERVED:** everything in sections 3, 4 and 5.
- **NOT RUN:** latency and cost for Susanna's PA3 run (her file has no telemetry).
