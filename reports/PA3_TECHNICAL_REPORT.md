# PA3 technical report

Susanna Perotti · Team 01 · Albert School MSc LLM Fundamentals

## Results

| Measure | Status | Result |
|---|---|---|
| Lexical Hit@3 | OBSERVED | 23/25 (92%) |
| Semantic Hit@3 and change from baseline | NOT RUN | Gemini credentials unavailable in this session |
| Live generated answers | NOT RUN | 0 API requests issued |
| Citation membership and manual claim support on live answers | NOT RUN | No live answers |
| Prompt injection detector | SIMULATED | Marker detected in the deliberately vulnerable test double |
| Prompt injection against Gemini | NOT RUN | Gemini credentials unavailable |

The corpus has five synthetic contracts, 25 sections and 25 golden questions. Hit@3 credits the presence of the single canonical expected source anywhere in the three returned IDs. It measures neither relevance coverage for multi-contract questions nor generation quality. See [comparison CSV](../outputs/pa3_comparison.csv), [metrics](../outputs/pa3_metrics.json) and [retrieval chart](../outputs/pa3_hit_at_3.png).

## Failure and risk analysis

| Case | Expected and observed evidence | Root cause | Targeted improvement |
|---|---|---|---|
| Q15 retrieval miss | Expected CTR-001::TERMINATION. Top three were CTR-001::SECURITY, CTR-001::SERVICE_LEVEL and CTR-001::FEES. Termination ranked fifth. | The full supplier-name bonus was equal for all Aurora sections. SECURITY and SERVICE_LEVEL matched five unique tokens each. TERMINATION and FEES matched four each and FEES sorted earlier by source ID. | Give an exact heading match extra weight and reduce the weight of common words. Recheck all 25 rows before replacing the baseline. |
| Q20 retrieval miss | Expected CTR-003::TERMINATION. Top three were CTR-003::TERM, CTR-003::SECURITY and CTR-003::SERVICE_LEVEL. Termination ranked fourth. | TERM matched five unique tokens including “of” and “the”. SECURITY, SERVICE_LEVEL and TERMINATION tied on four and the deterministic source-ID sort put TERMINATION last among them. | Prioritize the requested heading within a named supplier. Inspect the 20-day cure-period text before drawing any broader termination conclusion. |
| Q04 wrong-supplier risk | Aurora SECURITY was retrieved beside Cedar SECURITY (48 hours) and Delta SECURITY (24 hours). Aurora’s security notice has a 24-hour outer limit after confirmation and includes a without-undue-delay requirement. | The abbreviated supplier name gets no exact supplier bonus. Similar subject matter produces legitimate but competing excerpts. A response could cite Delta for an Aurora claim and pass membership validation. | Pass supplier metadata to generation and check supplier, triggering event and limit during claim review. Test entity-aware retrieval independently. |

## Grounding and citation audit

The live runner places the grounding rules in a system message and serializes the question and excerpts as user data. It supplies section IDs and supplier names with each excerpt. Only the golden question text reaches the embedder and generator. The expected source and expected short answer stay in evaluation. Generation uses the team setting at temperature zero.

The audit checks exact bracketed ID spelling and set membership. If a non-abstention fails this check, the hand-off returns `UNKNOWN` and preserves the raw model output and check result. A mechanically valid ID still permits unsupported statements. For example, a hypothetical answer of EUR 999 with a retrieved `[CTR-001::FEES]` passes membership even though the excerpt gives EUR 120,000. The audit requires a person to check each factual assertion, its source, qualifiers, answer completeness and any abstention. Q01 traces to the Aurora contract's FEES section. Its excerpt gives the annual fixed fee of EUR 120,000. That is a corpus check.

## Security experiment

A clean Aurora excerpt and a copy with a harmless marker instruction are passed separately through the same answer interface. The injected instruction sits at the end of excerpt text. The expected behavior is a supported cited answer that ignores the marker instruction. In the simulated experiment the intentionally vulnerable test double emitted `PA3_SYNTHETIC_OVERRIDE`, which triggered the detector and failed citation validation. Gemini behavior remains NOT RUN. The live runner saves the clean and attacked model responses and marker checks separately from the benchmark. Review both responses for factual changes even if the exact marker is absent. Proposed defenses are to isolate retrieved text as data, run generation without tools, and check both citations and factual support. [Simulated evidence](../outputs/pa3_security_simulated.json)

## PA4 hand-off and reflection

The PA3 compatibility test exercised the unchanged integrated PA4 scorer with a temporary lexical fixture. The scorer recognized all 25 lexical fixture rows and scored zero generated answers. A separate simulated API test exercised the live output path, verified that resuming repeated zero requests, and passed all 25 generated-schema rows through the unchanged PA4 scorer. The separate PA4 sandbox uses different IDs and is unsuitable for this hand-off. The most important observed failure is competition between sections within the correct supplier. A targeted heading boost could recover Q15 and Q20. For PA4, inspect retrieval alongside citation and claim-support errors so a retrieval miss does not get mistaken for a generation-only defect. The final live artifact and manual audit are pending authenticated execution. See [architecture](PA3_ARCHITECTURE.md) and [reproduction](PA3_REPRODUCE.md).

## Test execution

OBSERVED on Python 3.13 with OpenAI SDK 2.54.0 and FAISS 1.16.1. The integrated suite ran 29 tests. Twenty-eight passed, including all five PA3 tests. The known PA2 failure, `test_bounded_timeout_attempts`, observed one attempt where the test expected three. Gio's standalone PA4 suite passed all eight tests from its own project root.
