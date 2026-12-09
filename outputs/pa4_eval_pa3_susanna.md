# PA4 evaluation: `pa3_susanna`

Input: `origin/susanna/pa3 (aaf8ca8):outputs/pa3_answers.jsonl` · modes: live · questions: 25 · generated answers: 25

## Metrics

| Metric | Value |
|---|---|
| Retrieval hit@3 | 25/25 = 100% |
| Exact match (citations stripped, normalized) | 0/25 = 0% |
| Mean token F1 | 0.457 (n=25) |
| Key-fact correct (numbers / yes-no / entity present) | 24/25 = 96% |
| Answer has at least one citation | 25/25 = 100% |
| All cited IDs are in the retrieved top-3 | 25/25 = 100% |
| Cites the gold source | 25/25 = 100% |
| Critical: cites an ID that was not retrieved | 0 |
| Abstained (UNKNOWN / not stated) | 0 |
| **Correct AND grounded (key fact + valid citation + gold source)** | **24/25 = 96%** |
| Latency mean / p95 | NOT RUN: no latency_ms field in PA3 output |
| Tokens in / out | NOT RUN: no token usage in PA3 output |

## Confusion matrix: retrieval vs answer (PA1-style)

| | answer correct | answer wrong |
|---|---:|---:|
| **gold source retrieved** | 24 | 1 |
| **gold source missed** | 0 | 0 |

Reading: top-right = generation failure despite good evidence; bottom-left = right answer without the right evidence (check for hallucination or a lucky guess); bottom-right = retrieval failure propagated.

## Gate check (acceptance criteria fixed before looking at results)

| Gate | Observed | Status |
|---|---|---|
| Retrieval hit@3 >= 90% | 25/25 = 100% | PASS |
| Correct AND grounded >= 90% (automatic proxy; confirm manually) | 24/25 = 96% | PASS |
| No critical citation failure (cited ID not retrieved) | 0 | PASS |
| Latency/cost budget agreed and met | NOT RUN: no latency telemetry in PA3 file | NOT RUN |

## Failures to inspect (1)

| ID | question | expected | retrieved | answer | issue |
|---|---|---|---|---|---|
| Q05 | Which contract gives Customer a convenience termination option? | Delta Support | CTR-004::TERMINATION CTR-002::TERMINATION CTR-003::TERMINATION | Customer has a convenience termination option under CTR-004::TERMINATION [CTR-004::TERMINATION]. | key fact missing/wrong |

## Method notes

- Text metrics use the answer with citation markup removed (`[CTR-xxx::SECTION]` blocks deleted), lower-cased, punctuation removed except `%` and decimal points.
- EM is strict: correct paraphrases score 0, so key-fact correctness is reported next to it. Key facts = every number in the reference (as values, so 99.9 = 99.90), the yes/no polarity, or the short entity.
- Yes/no polarity check widened on 2026-12-09 after manual review of Q06/Q12: the whole answer is searched for yes / no / not / none (previously only the first 3-6 words).
- Key-fact and citation checks are automatic proxies. Claim-level support needs a human: fill `manual_verdict` in the evidence CSV.
- Citation validity compares cited IDs with the IDs actually retrieved for that question, not only with the gold source.
