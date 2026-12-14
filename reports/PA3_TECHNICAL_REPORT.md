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

## Contract identity and supplier names

The five original contract headers have unique contract IDs and unique supplier names. All 25 indexed sections agree with those headers on supplier, contract ID and source file. Each section has a unique source ID composed of the contract ID and section type. The original corpus therefore lets a full supplier name identify one contract. That is a property of this dataset.

| Contract ID | Supplier |
|---|---|
| CTR-001 | Aurora Cloud Systems |
| CTR-002 | Boreal Analytics Ltd |
| CTR-003 | Cedar Networks GmbH |
| CTR-004 | Delta Support Services |
| CTR-005 | Evergreen AI Solutions |

**Retrieval and validation.** Lexical ranking uses supplier name, contract ID, section heading and text as token inputs. A full supplier-name or contract-ID match adds a bonus. The bonus can apply to multiple contracts because ranking has no contract filter. The live semantic retriever embeds supplier name, heading and clause text. Its indexed document string omits the contract ID, and FAISS ranks globally without an ID filter. Generation sees the retrieved text, supplier name and exact source ID. Citation validation checks bracketed contract-and-section IDs for exact membership in the retrieved set. It does not check the supplier name, contract scope of the question or whether the claim follows from the cited clause.

### Separate synthetic offline test

The fixture uses two invented contracts for Example Hosting with conflicting fixed annual fees. CTR-901 charges EUR 100, and CTR-902 charges EUR 200. It uses the existing lexical ranker and citation validator in memory. It does not change the original source files, corpus, outputs or live metrics.

| Check | Observed offline result |
|---|---|
| Ask for the supplier's annual fee by name | Both fee clauses tie. The source-ID tie-break orders CTR-901 before CTR-902 even when the fixture order is reversed. |
| Ask for the annual fee of CTR-902 by ID | CTR-902 ranks first, but CTR-901 remains in the retrieved set. |
| Cite CTR-901 and its EUR 100 fee in an answer to the CTR-902 question | Citation status is VALID while both contracts are retrieved. It is INVALID when only CTR-902 is allowed. |
| Cite CTR-902 with its EUR 200 fee, or use a supplier name in brackets | The exact CTR-902 source ID passes. The bracketed supplier name fails. |

**Limitations and recommendation.** This fixture isolates a lexical ranking and citation membership failure mode. Its hand-written answer does not measure live generation or Gemini embedding behavior with duplicate suppliers. The original live benchmark did not exercise duplicate supplier names. Resolve explicit contract IDs to metadata before ranking. When a supplier name maps to multiple contracts, request the contract ID or another identifying detail, such as an effective date. Filter retrieval and allowed citations to the resolved contract IDs, and check claim support within that scope. For an explicit comparison, allow all requested IDs.

Reproduce with `python -m unittest discover -s tests -p test_pa3_supplier_identity.py -v`. [Offline checks](../tests/test_pa3_supplier_identity.py)

### Aurora term experiment with an additional synthetic contract

The original five contract IDs map strictly one-to-one to five different suppliers. A separate offline fixture adds CTR-006 for Aurora Cloud Systems, with a 48-month initial term versus 24 months for CTR-001. The fixture exists only in the test and leaves the original five contracts, golden questions, corpus and live results intact. The pass criteria were defined before running the experiment.

The supplier-only question retrieved both TERM clauses within the top three. The first-TERM simulator returned only **48 months** with `[CTR-006::TERM]`. Citation membership passed, but the answer **failed** the ambiguity criterion because it omitted the 24-month term and did not ask which contract the user meant. The two explicit-ID questions **passed**, returning 24 months for CTR-001 and 48 months for CTR-006 with their exact TERM citations. The simulator always selected the first retrieved TERM section, predetermining the single-term failure in the ambiguous case. This demonstrates that citation membership does not check completeness. The simulation does not establish how Gemini would answer. [Protocol, questions and results](PA3_AURORA_TERM_TEST.md)

**Live follow-up: 3/3 passed with valid citations.** With no contract ID, Gemini returned both cited terms. For the explicit CTR-001 question, FAISS ranked CTR-006 first (cosine 0.8140) and CTR-001 second (0.7729), but Gemini selected CTR-001 and returned 24 months with its correct citation. The CTR-006 question returned 48 months with its correct citation. The run recorded 29 embedding and three generation requests. Generation used 723 prompt and 141 completion tokens. Embedding token usage was unavailable, and estimated free-tier cost was USD 0.00. The original live benchmark remains separate. These three cases used one synthetic duplicate contract, and both relevant clauses appeared in all three top-three lists. They do not establish behavior when retrieval misses a relevant contract or the model needs to ask for clarification. [Live results and limitations](PA3_AURORA_TERM_TEST.md#observed-live-baseline) · [Raw live evidence](../outputs/pa3_aurora_term_live.json)

### Semantic retrieval and the contract scope it needs

In live PA3, Gemini embeddings convert each question and each document's supplier name, heading and clause text into vectors. The code L2-normalizes both sets to unit length, then FAISS uses `IndexFlatIP` to rank by inner product, which equals cosine similarity on unit vectors. PA3 takes up to the three highest-scoring sections and passes their text, supplier names and exact source IDs to generation. FAISS ranks similarity to the question. It has no rule for deciding which of a supplier's contracts the user intends, and a global top three provides no assurance that every matching contract is represented. Resolve contract identity before ranking, filter retrieved sections and allowed citations by contract ID, and ask for clarification or present both cited terms when the user gives only an ambiguous supplier name.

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
