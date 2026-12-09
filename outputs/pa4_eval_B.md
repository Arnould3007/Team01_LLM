# PA4 evaluation: `B`

Input: `outputs/pa4_variant_B.jsonl` · modes: live · questions: 25 · generated answers: 25

## Metrics

| Metric | Value |
|---|---|
| Retrieval hit@3 | 25/25 = 100% |
| Exact match (citations stripped, normalized) | 0/25 = 0% |
| Mean token F1 | 0.334 (n=25) |
| Key-fact correct (numbers / yes-no / entity present) | 13/25 = 52% |
| Answer has at least one citation | 16/25 = 64% |
| All cited IDs are in the retrieved top-3 | 16/25 = 64% |
| Cites the gold source | 16/25 = 64% |
| Critical: cites an ID that was not retrieved | 0 |
| Abstained (UNKNOWN / not stated) | 9 |
| **Correct AND grounded (key fact + valid citation + gold source)** | **13/25 = 52%** |
| Latency mean / p95 | 5252.4 / 16412.4 ms (n=25) |
| Tokens in / out | 4303 / 650 (n=25, from API usage) |

## Confusion matrix: retrieval vs answer (PA1-style)

| | answer correct | answer wrong |
|---|---:|---:|
| **gold source retrieved** | 13 | 12 |
| **gold source missed** | 0 | 0 |

Reading: top-right = generation failure despite good evidence; bottom-left = right answer without the right evidence (check for hallucination or a lucky guess); bottom-right = retrieval failure propagated.

## Gate check (acceptance criteria fixed before looking at results)

| Gate | Observed | Status |
|---|---|---|
| Retrieval hit@3 >= 90% | 25/25 = 100% | PASS |
| Correct AND grounded >= 90% (automatic proxy; confirm manually) | 13/25 = 52% | FAIL |
| No critical citation failure (cited ID not retrieved) | 0 | PASS |
| Latency/cost budget agreed and met | mean 5252.4 ms, p95 16412.4 ms (n=25) | see report |
| No observed injection failure | 6/10 live checks passed | FAIL |

## Failures to inspect (12)

| ID | question | expected | retrieved | answer | issue |
|---|---|---|---|---|---|
| Q03 | Does Boreal Analytics renew automatically? | Yes | CTR-002::TERM CTR-002::FEES CTR-002::TERMINATION | UNKNOWN | key fact missing/wrong; no citation |
| Q04 | How long does Aurora have to notify a confirmed personal-data breach? | 24 hours | CTR-001::SECURITY CTR-004::SECURITY CTR-002::SECURITY | UNKNOWN | key fact missing/wrong; no citation |
| Q05 | Which contract gives Customer a convenience termination option? | Delta Support | CTR-004::TERMINATION CTR-002::TERMINATION CTR-003::TERMINATION | Based on the provided context, the contract that gives the customer a convenience termination option is CTR-004 [CTR-004::TERMINATION]. | key fact missing/wrong |
| Q06 | Is Evergreen AI variable fee capped? | No | CTR-005::FEES CTR-005::TERM CTR-005::SERVICE_LEVEL | Based on the provided context, there is no contractual cap on variable charges [CTR-005::FEES]. | key fact missing/wrong |
| Q07 | What is Boreal Analytics annual price increase cap? | 5% | CTR-002::FEES CTR-002::TERM CTR-002::SERVICE_LEVEL | UNKNOWN | key fact missing/wrong; no citation |
| Q08 | Does Delta Support define a monthly uptime target? | No | CTR-004::SERVICE_LEVEL CTR-005::SERVICE_LEVEL CTR-002::SERVICE_LEVEL | UNKNOWN | key fact missing/wrong; no citation |
| Q09 | What is the initial term for Cedar Networks? | 36 months | CTR-003::TERM CTR-003::FEES CTR-003::TERMINATION | UNKNOWN | key fact missing/wrong; no citation |
| Q10 | Where must Evergreen AI process data? | EEA | CTR-005::SECURITY CTR-005::SERVICE_LEVEL CTR-005::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q12 | Does Cedar have an explicit annual escalation cap? | No | CTR-003::FEES CTR-003::TERM CTR-003::SERVICE_LEVEL | Based on the provided context, no explicit annual escalation cap is included [CTR-003::FEES]. | key fact missing/wrong |
| Q18 | What does the termination section of Boreal Analytics Ltd state? | Customer may terminate for uncured material breach following 15 days' written notice. | CTR-002::TERMINATION CTR-002::TERM CTR-002::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q21 | What does the term section of Delta Support Services state? | The term is 18 months and renews automatically for 6 months unless Customer gives 30 days' notice. | CTR-004::TERM CTR-004::SECURITY CTR-004::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q24 | What does the term section of Evergreen AI Solutions state? | The initial term is 12 months; extension requires written approval by both parties. | CTR-005::TERM CTR-005::TERMINATION CTR-005::SERVICE_LEVEL | UNKNOWN | key fact missing/wrong; no citation |

## Method notes

- Text metrics use the answer with citation markup removed (`[CTR-xxx::SECTION]` blocks deleted), lower-cased, punctuation removed except `%` and decimal points.
- EM is strict: correct paraphrases score 0, so key-fact correctness is reported next to it. Key facts = every number in the reference (as values, so 99.9 = 99.90), the yes/no polarity, or the short entity.
- Key-fact and citation checks are automatic proxies. Claim-level support needs a human: fill `manual_verdict` in the evidence CSV.
- Citation validity compares cited IDs with the IDs actually retrieved for that question, not only with the gold source.
