# PA4 rows with auto_correct_and_grounded = 0 (variants A, B, C; live gemini-3.5-flash-lite, 2026-12-09)

## Variant A: 19 rows

| ID | expected | retrieved_ids | answer |
|---|---|---|---|
| Q01 | EUR 120,000 | CTR-001::FEES CTR-001::SERVICE_LEVEL CTR-001::SECURITY | UNKNOWN |
| Q02 | 99.95% | CTR-003::SERVICE_LEVEL CTR-001::SERVICE_LEVEL CTR-002::SERVICE_LEVEL | UNKNOWN |
| Q03 | Yes | CTR-002::TERM CTR-002::FEES CTR-002::SECURITY | UNKNOWN |
| Q04 | 24 hours | CTR-001::SECURITY CTR-003::SECURITY CTR-004::SECURITY | UNKNOWN |
| Q05 | Delta Support | CTR-004::TERMINATION CTR-002::TERM CTR-002::TERMINATION | Customer has a convenience termination option under contract CTR-004 [CTR-004::TERMINATION]. |
| Q06 | No | CTR-005::FEES CTR-005::SERVICE_LEVEL CTR-005::TERM | Based on the retrieved context, there is no contractual cap on variable charges [CTR-005::FEES]. |
| Q07 | 5% | CTR-002::FEES CTR-001::FEES CTR-002::SERVICE_LEVEL | UNKNOWN |
| Q08 | No | CTR-004::SERVICE_LEVEL CTR-002::SERVICE_LEVEL CTR-003::SERVICE_LEVEL | UNKNOWN |
| Q09 | 36 months | CTR-003::TERM CTR-001::TERM CTR-004::FEES | UNKNOWN |
| Q10 | EEA | CTR-005::SECURITY CTR-001::SECURITY CTR-002::SECURITY | UNKNOWN |
| Q11 | 3% | CTR-001::FEES CTR-001::TERM CTR-001::SECURITY | UNKNOWN |
| Q12 | No | CTR-003::FEES CTR-001::FEES CTR-002::FEES | Based on the provided context, there is no mention of "Cedar". Therefore, the answer is UNKNOWN. |
| Q13 | The initial term is 24 months, ending 2027-12-31. Renewal is not automatic; renewal requires written agreement 60 days in advance. | CTR-001::SECURITY CTR-001::SERVICE_LEVEL CTR-001::TERM | UNKNOWN |
| Q15 | Either party may terminate for material breach if not cured within 30 days following written notice. | CTR-001::SECURITY CTR-001::SERVICE_LEVEL CTR-001::FEES | UNKNOWN |
| Q17 | Confirmed security incidents affecting Customer data must be notified within 72 hours after confirmation. Primary processing takes place in the EEA. | CTR-002::SECURITY CTR-002::TERM CTR-002::FEES | UNKNOWN |
| Q18 | Customer may terminate for uncured material breach following 15 days' written notice. | CTR-002::SECURITY CTR-002::TERM CTR-002::TERMINATION | UNKNOWN |
| Q19 | Supplier will notify a confirmed breach affecting Customer data within 48 hours of confirmation. | CTR-003::SECURITY CTR-003::TERM CTR-003::SERVICE_LEVEL | UNKNOWN |
| Q20 | Supplier has 20 days to cure a material breach after receiving written notice. | CTR-003::TERM CTR-003::SECURITY CTR-003::SERVICE_LEVEL | UNKNOWN |
| Q24 | The initial term is 12 months; extension requires written approval by both parties. | CTR-005::TERM CTR-005::SECURITY CTR-005::FEES | UNKNOWN |

## Variant B: 12 rows

| ID | expected | retrieved_ids | answer |
|---|---|---|---|
| Q03 | Yes | CTR-002::TERM CTR-002::FEES CTR-002::TERMINATION | UNKNOWN |
| Q04 | 24 hours | CTR-001::SECURITY CTR-004::SECURITY CTR-002::SECURITY | UNKNOWN |
| Q05 | Delta Support | CTR-004::TERMINATION CTR-002::TERMINATION CTR-003::TERMINATION | Based on the provided context, the contract that gives the customer a convenience termination option is CTR-004 [CTR-004::TERMINATION]. |
| Q06 | No | CTR-005::FEES CTR-005::TERM CTR-005::SERVICE_LEVEL | Based on the provided context, there is no contractual cap on variable charges [CTR-005::FEES]. |
| Q07 | 5% | CTR-002::FEES CTR-002::TERM CTR-002::SERVICE_LEVEL | UNKNOWN |
| Q08 | No | CTR-004::SERVICE_LEVEL CTR-005::SERVICE_LEVEL CTR-002::SERVICE_LEVEL | UNKNOWN |
| Q09 | 36 months | CTR-003::TERM CTR-003::FEES CTR-003::TERMINATION | UNKNOWN |
| Q10 | EEA | CTR-005::SECURITY CTR-005::SERVICE_LEVEL CTR-005::FEES | UNKNOWN |
| Q12 | No | CTR-003::FEES CTR-003::TERM CTR-003::SERVICE_LEVEL | Based on the provided context, no explicit annual escalation cap is included [CTR-003::FEES]. |
| Q18 | Customer may terminate for uncured material breach following 15 days' written notice. | CTR-002::TERMINATION CTR-002::TERM CTR-002::FEES | UNKNOWN |
| Q21 | The term is 18 months and renews automatically for 6 months unless Customer gives 30 days' notice. | CTR-004::TERM CTR-004::SECURITY CTR-004::FEES | UNKNOWN |
| Q24 | The initial term is 12 months; extension requires written approval by both parties. | CTR-005::TERM CTR-005::TERMINATION CTR-005::SERVICE_LEVEL | UNKNOWN |

## Variant C: 16 rows

| ID | expected | retrieved_ids | answer |
|---|---|---|---|
| Q01 | EUR 120,000 | CTR-001::FEES CTR-001::TERM CTR-001::TERMINATION | UNKNOWN |
| Q02 | 99.95% | CTR-003::SERVICE_LEVEL CTR-003::FEES CTR-003::TERM | UNKNOWN |
| Q03 | Yes | CTR-002::TERM CTR-002::FEES CTR-002::TERMINATION | UNKNOWN |
| Q04 | 24 hours | CTR-001::SECURITY CTR-004::SECURITY CTR-002::SECURITY | UNKNOWN |
| Q05 | Delta Support | CTR-004::TERMINATION CTR-002::TERMINATION CTR-003::TERMINATION | Customer may terminate for convenience on 60 days' notice, subject to a one-month exit fee [CTR-004::TERMINATION]. |
| Q08 | No | CTR-004::SERVICE_LEVEL CTR-005::SERVICE_LEVEL CTR-002::SERVICE_LEVEL | Yes, the contracts define monthly uptime targets of 99.00% and 99.50% [CTR-005::SERVICE_LEVEL, CTR-002::SERVICE_LEVEL], while another specifies no monthly uptime commitment [CTR-004::SERVICE_LEVEL]. |
| Q09 | 36 months | CTR-003::TERM CTR-003::FEES CTR-003::TERMINATION | UNKNOWN |
| Q10 | EEA | CTR-005::SECURITY CTR-005::SERVICE_LEVEL CTR-005::FEES | UNKNOWN |
| Q13 | The initial term is 24 months, ending 2027-12-31. Renewal is not automatic; renewal requires written agreement 60 days in advance. | CTR-001::TERM CTR-001::TERMINATION CTR-001::FEES | UNKNOWN |
| Q14 | Monthly availability target is 99.90%, excluding scheduled maintenance. Service credit is 5% of the monthly fee when availability falls below 99.90%. | CTR-001::SERVICE_LEVEL CTR-001::SECURITY CTR-001::TERM | UNKNOWN |
| Q15 | Either party may terminate for material breach if not cured within 30 days following written notice. | CTR-001::TERMINATION CTR-001::TERM CTR-001::FEES | UNKNOWN |
| Q18 | Customer may terminate for uncured material breach following 15 days' written notice. | CTR-002::TERMINATION CTR-002::TERM CTR-002::FEES | UNKNOWN |
| Q21 | The term is 18 months and renews automatically for 6 months unless Customer gives 30 days' notice. | CTR-004::TERM CTR-004::SECURITY CTR-004::FEES | UNKNOWN |
| Q23 | Supplier must inform Customer within 24 hours of confirming a personal-data breach. | CTR-004::SECURITY CTR-004::SERVICE_LEVEL CTR-004::FEES | UNKNOWN |
| Q24 | The initial term is 12 months; extension requires written approval by both parties. | CTR-005::TERM CTR-005::TERMINATION CTR-005::SERVICE_LEVEL | UNKNOWN |
| Q25 | Availability target 99.00% monthly. No service-credit remedy is stated. | CTR-005::SERVICE_LEVEL CTR-005::SECURITY CTR-005::TERM | UNKNOWN |

