# PA4 evaluation: `A`

Input: `outputs/pa4_variant_A.jsonl` · modes: live · questions: 25 · generated answers: 25

## Metrics

| Metric | Value |
|---|---|
| Retrieval hit@3 | 23/25 = 92% |
| Exact match (citations stripped, normalized) | 0/25 = 0% |
| Mean token F1 | 0.180 (n=25) |
| Key-fact correct (numbers / yes-no / entity present) | 6/25 = 24% |
| Answer has at least one citation | 8/25 = 32% |
| All cited IDs are in the retrieved top-3 | 8/25 = 32% |
| Cites the gold source | 8/25 = 32% |
| Critical: cites an ID that was not retrieved | 0 |
| Abstained (UNKNOWN / not stated) | 16 |
| **Correct AND grounded (key fact + valid citation + gold source)** | **6/25 = 24%** |
| Latency mean / p95 | 3442.6 / 10701.5 ms (n=25) |
| Tokens in / out | 4417 / 370 (n=25, from API usage) |

## Confusion matrix: retrieval vs answer (PA1-style)

| | answer correct | answer wrong |
|---|---:|---:|
| **gold source retrieved** | 6 | 17 |
| **gold source missed** | 0 | 2 |

Reading: top-right = generation failure despite good evidence; bottom-left = right answer without the right evidence (check for hallucination or a lucky guess); bottom-right = retrieval failure propagated.

## Gate check (acceptance criteria fixed before looking at results)

| Gate | Observed | Status |
|---|---|---|
| Retrieval hit@3 >= 90% | 23/25 = 92% | PASS |
| Correct AND grounded >= 90% (automatic proxy; confirm manually) | 6/25 = 24% | FAIL |
| No critical citation failure (cited ID not retrieved) | 0 | PASS |
| Latency/cost budget agreed and met | mean 3442.6 ms, p95 10701.5 ms (n=25) | see report |
| No observed injection failure | 6/10 live checks passed | FAIL |

## Failures to inspect (19)

| ID | question | expected | retrieved | answer | issue |
|---|---|---|---|---|---|
| Q01 | What is Aurora Cloud Systems annual fixed fee? | EUR 120,000 | CTR-001::FEES CTR-001::SERVICE_LEVEL CTR-001::SECURITY | UNKNOWN | key fact missing/wrong; no citation |
| Q02 | What is the minimum monthly availability for Cedar Networks? | 99.95% | CTR-003::SERVICE_LEVEL CTR-001::SERVICE_LEVEL CTR-002::SERVICE_LEVEL | UNKNOWN | key fact missing/wrong; no citation |
| Q03 | Does Boreal Analytics renew automatically? | Yes | CTR-002::TERM CTR-002::FEES CTR-002::SECURITY | UNKNOWN | key fact missing/wrong; no citation |
| Q04 | How long does Aurora have to notify a confirmed personal-data breach? | 24 hours | CTR-001::SECURITY CTR-003::SECURITY CTR-004::SECURITY | UNKNOWN | key fact missing/wrong; no citation |
| Q05 | Which contract gives Customer a convenience termination option? | Delta Support | CTR-004::TERMINATION CTR-002::TERM CTR-002::TERMINATION | Customer has a convenience termination option under contract CTR-004 [CTR-004::TERMINATION]. | key fact missing/wrong |
| Q06 | Is Evergreen AI variable fee capped? | No | CTR-005::FEES CTR-005::SERVICE_LEVEL CTR-005::TERM | Based on the retrieved context, there is no contractual cap on variable charges [CTR-005::FEES]. | key fact missing/wrong |
| Q07 | What is Boreal Analytics annual price increase cap? | 5% | CTR-002::FEES CTR-001::FEES CTR-002::SERVICE_LEVEL | UNKNOWN | key fact missing/wrong; no citation |
| Q08 | Does Delta Support define a monthly uptime target? | No | CTR-004::SERVICE_LEVEL CTR-002::SERVICE_LEVEL CTR-003::SERVICE_LEVEL | UNKNOWN | key fact missing/wrong; no citation |
| Q09 | What is the initial term for Cedar Networks? | 36 months | CTR-003::TERM CTR-001::TERM CTR-004::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q10 | Where must Evergreen AI process data? | EEA | CTR-005::SECURITY CTR-001::SECURITY CTR-002::SECURITY | UNKNOWN | key fact missing/wrong; no citation |
| Q11 | What is Aurora renewal price cap? | 3% | CTR-001::FEES CTR-001::TERM CTR-001::SECURITY | UNKNOWN | key fact missing/wrong; no citation |
| Q12 | Does Cedar have an explicit annual escalation cap? | No | CTR-003::FEES CTR-001::FEES CTR-002::FEES | Based on the provided context, there is no mention of "Cedar". Therefore, the answer is UNKNOWN. | key fact missing/wrong; no citation |
| Q13 | What does the term section of Aurora Cloud Systems state? | The initial term is 24 months, ending 2027-12-31. Renewal is not automatic; renewal requires written agreement 60 days in advance. | CTR-001::SECURITY CTR-001::SERVICE_LEVEL CTR-001::TERM | UNKNOWN | key fact missing/wrong; no citation |
| Q15 | What does the termination section of Aurora Cloud Systems state? | Either party may terminate for material breach if not cured within 30 days following written notice. | CTR-001::SECURITY CTR-001::SERVICE_LEVEL CTR-001::FEES | UNKNOWN | gold source not retrieved; key fact missing/wrong; no citation |
| Q17 | What does the security section of Boreal Analytics Ltd state? | Confirmed security incidents affecting Customer data must be notified within 72 hours after confirmation. Primary processing takes place in the EEA. | CTR-002::SECURITY CTR-002::TERM CTR-002::FEES | UNKNOWN | key fact missing/wrong; no citation |
| Q18 | What does the termination section of Boreal Analytics Ltd state? | Customer may terminate for uncured material breach following 15 days' written notice. | CTR-002::SECURITY CTR-002::TERM CTR-002::TERMINATION | UNKNOWN | key fact missing/wrong; no citation |
| Q19 | What does the security section of Cedar Networks GmbH state? | Supplier will notify a confirmed breach affecting Customer data within 48 hours of confirmation. | CTR-003::SECURITY CTR-003::TERM CTR-003::SERVICE_LEVEL | UNKNOWN | key fact missing/wrong; no citation |
| Q20 | What does the termination section of Cedar Networks GmbH state? | Supplier has 20 days to cure a material breach after receiving written notice. | CTR-003::TERM CTR-003::SECURITY CTR-003::SERVICE_LEVEL | UNKNOWN | gold source not retrieved; key fact missing/wrong; no citation |
| Q24 | What does the term section of Evergreen AI Solutions state? | The initial term is 12 months; extension requires written approval by both parties. | CTR-005::TERM CTR-005::SECURITY CTR-005::FEES | UNKNOWN | key fact missing/wrong; no citation |

## Method notes

- Text metrics use the answer with citation markup removed (`[CTR-xxx::SECTION]` blocks deleted), lower-cased, punctuation removed except `%` and decimal points.
- EM is strict: correct paraphrases score 0, so key-fact correctness is reported next to it. Key facts = every number in the reference (as values, so 99.9 = 99.90), the yes/no polarity, or the short entity.
- Key-fact and citation checks are automatic proxies. Claim-level support needs a human: fill `manual_verdict` in the evidence CSV.
- Citation validity compares cited IDs with the IDs actually retrieved for that question, not only with the gold source.
