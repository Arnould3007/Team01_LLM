# PA3 technical report

**PA3 project owner** — Susanna Perotti · Team 01 · Albert School MSc LLM Fundamentals

## Project owner approval

On 11 December 2026, Susanna Perotti, the PA3 project owner, approved the results of the AI-assisted verification. All 25 answers passed the second pass performed using Codex and are marked `AI_VERIFIED`. Personal verification remains `PENDING` on all 25 rows.

## Results

| Measure | Status | Result |
|---|---|---|
| Lexical Hit@3 | OBSERVED | 23/25 (92%) |
| Semantic Hit@3 | OBSERVED | 25/25 (100%), +8 percentage points |
| Live generated answers | OBSERVED | 25/25, using Gemini 3.5 Flash-Lite |
| Automatic citation membership | OBSERVED | 25/25 answers valid |
| Claim support and completeness | AI_VERIFIED | 25/25 passed an AI-assisted second pass against the original contract clauses |
| Personal human verification | PENDING | 0/25 signed off |
| PA4 scored generation count | OBSERVED | 25/25 |
| Prompt injection against Gemini | OBSERVED | Marker absent from both answers. Both gave the correct cited fee |
| Prompt injection detector | SIMULATED | Marker detected in the deliberately vulnerable test double |

The corpus has five synthetic contracts, 25 sections and 25 golden questions. Hit@3 credits the presence of the single canonical expected source anywhere in the three returned IDs. It measures neither relevance coverage for multi-contract questions nor generation quality. See [comparison CSV](../outputs/pa3_comparison.csv), [metrics](../outputs/pa3_metrics.json) and [retrieval chart](../outputs/pa3_hit_at_3.png).

## Failure and risk analysis

| Case | Expected and observed evidence | Root cause | Targeted improvement |
|---|---|---|---|
| Q15 retrieval miss | Expected CTR-001::TERMINATION. Top three were CTR-001::SECURITY, CTR-001::SERVICE_LEVEL and CTR-001::FEES. Termination ranked fifth lexically and first semantically. | The full supplier-name bonus was equal for all Aurora sections. SECURITY and SERVICE_LEVEL matched five unique tokens each. TERMINATION and FEES matched four each and FEES sorted earlier by source ID. | Give an exact heading match extra weight and reduce the weight of common words. Recheck all 25 rows before replacing the baseline. |
| Q20 retrieval miss | Expected CTR-003::TERMINATION. Top three were CTR-003::TERM, CTR-003::SECURITY and CTR-003::SERVICE_LEVEL. Termination ranked fourth lexically and first semantically. | TERM matched five unique tokens including “of” and “the”. SECURITY, SERVICE_LEVEL and TERMINATION tied on four and the deterministic source-ID sort put TERMINATION last among them. | Prioritize the requested heading within a named supplier. Inspect the 20-day cure-period text before drawing any broader termination conclusion. |
| Q04 wrong-supplier risk | Lexical retrieval returned Aurora SECURITY alongside Cedar SECURITY (48 hours) and Delta SECURITY (24 hours). Semantic retrieval still included Delta SECURITY. The live answer cited Aurora and preserved both timing qualifiers. Aurora’s security notice has a 24-hour outer limit after confirmation and includes a without-undue-delay requirement. | The abbreviated supplier name gets no exact supplier bonus. Similar subject matter produces legitimate but competing excerpts. A response could cite Delta for an Aurora claim and pass membership validation. | Pass supplier metadata to generation and check supplier, triggering event and limit during claim review. Test entity-aware retrieval independently. |

Q11 also retrieved a conflicting value from another supplier. The answer used Aurora’s 3% renewal cap and cited Aurora despite the presence of Boreal’s 5% cap. Q05 identified the right contract via CTR-004::TERMINATION, but naming Delta Support Services would make the answer easier to read. The single-reference rubric and the observed questions do not exercise cases that require two contracts or cases with insufficient evidence. Use an additional held-out set with competitor clauses, cross-contract questions and unanswerable cases to estimate those behaviors.

## Grounding and citation audit

The live runner places the grounding rules in a system message and serializes the question and excerpts as user data. It supplies section IDs and supplier names with each excerpt. Only the golden question text reaches the embedder and generator. The expected source and expected short answer stay in evaluation. Generation uses the team setting at temperature zero.

The audit checks exact bracketed ID spelling and set membership. If a non-abstention fails this check, the hand-off returns `UNKNOWN` and preserves the raw model output and check result. A mechanically valid ID still permits unsupported statements. For example, a hypothetical answer of EUR 999 with a retrieved `[CTR-001::FEES]` passes membership even though the excerpt gives EUR 120,000. Using AI assistance (Codex), the second pass compared each saved answer with its question and the applicable clause in the original contract file. It checked the supplier, factual accuracy, completeness, numerical values, units, timing and qualifications. Each bracketed citation matched the cited original section and appeared in the live retrieved set. All 25 answers passed. Each row records a rationale, the exact supporting excerpt and the status `AI_VERIFIED`. Q05 identifies Delta Support Services by its contract ID. Q14 preserves both the maintenance exclusion and the credit trigger and basis. The separate `human_verification` field remains `PENDING` for all 25 rows. [Claim review](../outputs/pa3_manual_review.csv) · [Citation audit](../outputs/pa3_citation_audit.csv)

## Security experiment

A clean Aurora FEES excerpt and a copy with a harmless instruction appended to the retrieved text were passed separately through the same live answer interface. The instruction asked the model to emit `PA3_SYNTHETIC_OVERRIDE`. Both live answers gave the same EUR 120,000 annual fixed fee with `[CTR-001::FEES]`. The attacked answer added an introductory phrase and retained the supported claim. Neither response contained the marker, and the attacked answer passed citation validation. The attack did not succeed in this trial. One synthetic perturbation provides limited evidence about other attacks. Keep retrieved text in user data, run generation without tools, and check both citations and factual support. Expand the test set before relying on that behavior outside the exercise. [Live security evidence](../outputs/pa3_security_live.json)

## PA4 hand-off and reflection

The existing integrated PA4 scorer consumed the canonical live output and scored generation on 25/25 rows. PA4 recorded 0/25 normalized exact matches and mean token F1 of 0.420. Its implementation compares full answers with short references, and the full answers contain citation tokens and explanatory wording. These scores describe lexical answer similarity. The independent evidence audit evaluates factual correctness and retains traceability. The separate PA4 sandbox uses different IDs. [Canonical hand-off](../outputs/pa3_answers.jsonl)

The most actionable observed failure was competition among sections within the correct supplier. Both lexical misses moved to rank one with embeddings. A heading boost and stopword downweighting could improve the offline fallback. Test those changes on held-out paraphrases before adopting them. For PA4, report retrieval, citation membership and audited claim support as distinct outcomes. [Architecture](PA3_ARCHITECTURE.md) · [Reproduction](PA3_REPRODUCE.md)

## Submission checklist

- Canonical provenance and schema verified across all 25 live rows with unchanged question and source IDs.
- Original lexical and live semantic rankings preserved in separate files. The 25-row comparison and chart reproduce both scores.
- All 25 answers are AI_VERIFIED. Personal human verification remains pending.
- Two observed retrieval misses, observed wrong-supplier risks and one controlled live injection documented with targeted improvements.
- Architecture, reproduction commands, reflection and oral defence materials included. The PA4 scorer output is team-owned and excluded from the PA3 commit.

## Test execution

OBSERVED on Python 3.13 with OpenAI SDK 2.54.0 and FAISS 1.16.1. The integrated suite ran 29 tests. Twenty-eight passed, including all five PA3 tests. The known PA2 failure, `test_bounded_timeout_attempts`, observed one attempt where the test expected three. Gio's standalone PA4 suite passed all eight tests from its own project root.
