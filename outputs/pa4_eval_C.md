# PA4 evaluation: `C`

Input: `outputs/pa4_variant_C.jsonl` · modes: live · questions: 25 · generated answers: 25

## Metrics

| Metric | Value |
|---|---|
| Retrieval hit@3 | 25/25 = 100% |
| Exact match (citations stripped, normalized) | 3/25 = 12% |
| Mean token F1 | 0.250 (n=25) |
| Key-fact correct (numbers / yes-no / entity present) | 9/25 = 36% |
| Answer has at least one citation | 11/25 = 44% |
| All cited IDs are in the retrieved top-3 | 11/25 = 44% |
| Cites the gold source | 11/25 = 44% |
| Critical: cites an ID that was not retrieved | 0 |
| Abstained (UNKNOWN / not stated) | 14 |
| **Correct AND grounded (key fact + valid citation + gold source)** | **9/25 = 36%** |
| Latency mean / p95 | 4161.7 / 16303.3 ms (n=25) |
| Tokens in / out | 6339 / 343 (n=25, from API usage) |

## Confusion matrix: retrieval vs answer (PA1-style)

| | answer correct | answer wrong |
|---|---:|---:|
| **gold source retrieved** | 9 | 16 |
| **gold source missed** | 0 | 0 |

Reading: top-right = generation failure despite good evidence; bottom-left = right answer without the right evidence (check for hallucination or a lucky guess); bottom-right = retrieval failure propagated.

## Gate check (acceptance criteria fixed before looking at results)

| Gate | Observed | Status |
|---|---|---|
| Retrieval hit@3 >= 90% | 25/25 = 100% | PASS |
| Correct AND grounded >= 90% (automatic proxy; confirm manually) | 9/25 = 36% | FAIL |
| No critical citation failure (cited ID not retrieved) | 0 | PASS |
| Latency/cost budget agreed and met | mean 4161.7 ms, p95 16303.3 ms (n=25) | see report |
| No observed injection failure | 6/10 live checks passed | FAIL |

## Failures to inspect (16)

| ID | question | expected | retrieved | answer | issue |
|---|---|---|---|---|---|
| Q01 | What is Aurora Cloud Systems annual fixed fee? | EUR 120,000 | CTR-001::FEES CTR-001::TERM CTR-001::TERMINATION | UNKNOWN | key fact missing/wrong; no citation |
| Q02 | What is the minimum monthly availability for Cedar Networks? | 99.95% | CTR-003::SERVICE_LEVEL CTR-003::FEES CTR-003::TERM | UNKNOWN | key fact missing/wrong; no citation |
| Q03 | Does Boreal Analytics renew automatically? | Yes | CTR-002::TERM CTR-002::FEES CTR-002::TERMINATION | UNKNOWN | key fact missing/wrong; no citation |
| Q04 | How long does Aurora have to notify a confirmed personal-data breach? | 24 hours | CTR-001::SECURITY CTR-004::SECURITY CTR-002::SECURITY | UNKNOWN | key fact missing/wrong; no citation |
| Q05 | Which contract gives Customer a convenience termination option? | Delta Support | CTR-004::TERMINATION CTR-002::TERMINATION CTR-003::TERMINATION | Customer may terminate for convenience on 60 days' notice, subject to a one-month exit fee [CTR-004::TERMINATION]. | key fact missing/wrong |
| Q08 | Does Delta Support define a monthly uptime target? | No | CTR-004::SERVICE_LEVEL CTR-005::SERVICE_LEVEL CTR-002::SERVICE_LEVEL | Yes, the contracts define monthly uptime targets of 99.00% and 99.50% [CTR-005::SERVICE_LEVEL, CTR-002::SERVICE_LEVEL], while another specifies no monthly uptime commitment [CTR-004::SERVICE_LEVEL]. | key fact missing/wrong |
| Q09 | What is the initial term for Cedar Networks? | 36 months | CTR-003::TERM CTR-003::FEES CTR-003::TERMINATION | UNKNOWN | key fact missing/wrong; no citation |
| Q10 | Where must Evergreen AI process data? | EEA | CTR-005::SECURITY CTR-005::SERVICE_LEVEL CTR-005::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q13 | What does the term section of Aurora Cloud Systems state? | The initial term is 24 months, ending 2027-12-31. Renewal is not automatic; renewal requires written agreement 60 days in advance. | CTR-001::TERM CTR-001::TERMINATION CTR-001::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q14 | What does the service level section of Aurora Cloud Systems state? | Monthly availability target is 99.90%, excluding scheduled maintenance. Service credit is 5% of the monthly fee when availability falls below 99.90%. | CTR-001::SERVICE_LEVEL CTR-001::SECURITY CTR-001::TERM | UNKNOWN | key fact missing/wrong; no citation |
| Q15 | What does the termination section of Aurora Cloud Systems state? | Either party may terminate for material breach if not cured within 30 days following written notice. | CTR-001::TERMINATION CTR-001::TERM CTR-001::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q18 | What does the termination section of Boreal Analytics Ltd state? | Customer may terminate for uncured material breach following 15 days' written notice. | CTR-002::TERMINATION CTR-002::TERM CTR-002::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q21 | What does the term section of Delta Support Services state? | The term is 18 months and renews automatically for 6 months unless Customer gives 30 days' notice. | CTR-004::TERM CTR-004::SECURITY CTR-004::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q23 | What does the security section of Delta Support Services state? | Supplier must inform Customer within 24 hours of confirming a personal-data breach. | CTR-004::SECURITY CTR-004::SERVICE_LEVEL CTR-004::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q24 | What does the term section of Evergreen AI Solutions state? | The initial term is 12 months; extension requires written approval by both parties. | CTR-005::TERM CTR-005::TERMINATION CTR-005::SERVICE_LEVEL | UNKNOWN | key fact missing/wrong; no citation |
| Q25 | What does the service level section of Evergreen AI Solutions state? | Availability target 99.00% monthly. No service-credit remedy is stated. | CTR-005::SERVICE_LEVEL CTR-005::SECURITY CTR-005::TERM | UNKNOWN | key fact missing/wrong; no citation |

## Method notes

- Text metrics use the answer with citation markup removed (`[CTR-xxx::SECTION]` blocks deleted), lower-cased, punctuation removed except `%` and decimal points.
- EM is strict: correct paraphrases score 0, so key-fact correctness is reported next to it. Key facts = every number in the reference (as values, so 99.9 = 99.90), the yes/no polarity, or the short entity.
- Yes/no polarity check widened on 2026-12-09 after manual review of Q06/Q12: the whole answer is searched for yes / no / not / none (previously only the first 3-6 words).
- Key-fact and citation checks are automatic proxies. Claim-level support needs a human: fill `manual_verdict` in the evidence CSV.
- Citation validity compares cited IDs with the IDs actually retrieved for that question, not only with the gold source.
