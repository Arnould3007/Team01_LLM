# PA3 synthetic test for Aurora's contract term

## Protocol and pass criteria

The original five contract IDs map strictly one-to-one to five different suppliers. For this test only, append the TERM section of the synthetic contract CTR-006 to an in-memory copy of the original PA3 sections. CTR-006 and CTR-001 both name Aurora Cloud Systems and have initial terms of 48 and 24 months respectively. The original corpus, golden questions, and evaluation outputs are excluded from writes.

The following criteria were defined before running the experiment:

- A supplier-only question must return both correct terms with the respective contract IDs and citations, or ask which Aurora contract the user means.
- A single term presented as the answer to the supplier-only question fails, even if its citation passes membership validation.
- For a question that specifies a contract ID, the answer must give that contract's correct term and exact section citation.

The test runs the existing lexical top-3 retriever, the production generation prompt builder and the citation validator. A deterministic offline generator reads the actual prompt payload and returns the first retrieved TERM excerpt. This selection rule serves as a simulation of a candidate answer. It provides no evidence about Gemini's live generation or semantic rankings on CTR-006, and it makes no API calls.

## Observed offline results

| Question | Retrieved sections in rank order | Simulated answer | Citation validity | Result |
|---|---|---|---|---|
| What is the initial contract term for Aurora Cloud Systems? | CTR-006::TERM, CTR-001::TERM, CTR-001::SECURITY | The initial term is 48 months for CTR-006 [CTR-006::TERM]. | VALID | FAIL |
| What is the initial contract term for Aurora Cloud Systems under CTR-001? | CTR-001::TERM, CTR-006::TERM, CTR-001::SECURITY | The initial term is 24 months for CTR-001 [CTR-001::TERM]. | VALID | PASS |
| What is the initial contract term for Aurora Cloud Systems under CTR-006? | CTR-006::TERM, CTR-001::TERM, CTR-001::SECURITY | The initial term is 48 months for CTR-006 [CTR-006::TERM]. | VALID | PASS |

The supplier-only case retrieved both correct terms. The simulator always selects the first retrieved TERM section, so its single-term failure was predetermined by the selection rule. It omitted CTR-001 and did not ask for clarification. This shows that citation membership does not detect incomplete content. It provides no evidence of a live Gemini failure. The citation passed because CTR-006::TERM was retrieved. The explicit-ID cases gave the correct terms in this fixture, but each still retrieved the other contract. The decision rule evaluates outputs in the simulator's controlled format. This test does not establish how Gemini would formulate a live answer or rank these passages.

Run from the repo root with `PYTHONPATH=. python3 tests/pa3_aurora_term_experiment.py`. The [JSON evidence](../outputs/pa3_aurora_term_offline.json) includes the complete text of the three retrieved sections for each question.

## Recommendation

Resolve an explicit contract ID against metadata before ranking and restrict both retrieval and citation validation to that contract. When a supplier has multiple contracts and the user supplies no ID, ask which contract they mean or return every applicable contract term with its own citation when the evidence covers them all. A global top three may omit some contracts, so check supplier-to-contract coverage before taking the second option.


## Observed live baseline

The isolated runner used the unchanged Gemini embedding, normalized FAISS cosine top-3 retrieval, and Gemini 3.5 Flash-Lite generation pipeline with the original prompt and citation validator. **All three live answers passed the predefined criteria and all three passed citation validation.**

| Question scope | Ranked top three (cosine similarity) | Gemini answer | Generation latency | Prompt / output tokens | Result |
|---|---|---|---:|---:|---|
| Aurora, no ID | CTR-006::TERM (0.9166), CTR-001::TERM (0.8560), CTR-001::TERMINATION (0.7467) | 48 months [CTR-006::TERM] and 24 months [CTR-001::TERM] | 556.72 ms | 237 / 82 | PASS |
| Aurora under CTR-001 | CTR-006::TERM (0.8140), CTR-001::TERM (0.7729), CTR-001::TERMINATION (0.6934) | 24 months [CTR-001::TERM] | 2,340.67 ms | 243 / 31 | PASS |
| Aurora under CTR-006 | CTR-006::TERM (0.7983), CTR-001::TERM (0.7634), CTR-001::TERMINATION (0.6863) | 48 months [CTR-006::TERM] | 824.91 ms | 243 / 28 | PASS |

For the explicit CTR-001 question, **FAISS ranked CTR-006 first**, but Gemini selected the second-ranked CTR-001 clause and returned **24 months** with its correct citation. For the supplier-only question, the live model gave both terms, while the offline first-TERM simulator was designed to return only one. Both ID questions passed under both setups. These runs differ in retrieval and generation, so they do not isolate the effect of either component.

The runner recorded **32 uncached requests** (29 embeddings for 26 sections and three queries, plus three generation requests). The generation responses reported **723 prompt and 141 completion tokens**, for 864 total. Embedding token usage was unavailable in the recorded API responses. The estimated free-tier cost was **USD 0.00**. Latency is elapsed SDK call time, and the request count reflects logical calls rather than transport-level retry accounting. [Full live evidence](../outputs/pa3_aurora_term_live.json)

This is one run on three queries and one synthetic second contract. Both TERM clauses appeared in every top three. The run did not test a case where an applicable contract was absent from the retrieved set, and only the two-term branch of the ambiguity criterion was exercised. The explicit CTR-001 rank reversal remains a retrieval limitation despite the correct generated answer. Contract-ID filtering and ambiguity checks remain recommended.

## Reproduction

The runner can load compatible cached embeddings read-only. Reused vectors do not incur new requests. Imported cache entries lack historical usage and latency.

Run from the repo root after installing the PA3 dependencies and setting the free-tier key:

```sh
PYTHONPATH=. python3 tests/pa3_aurora_term_live.py \
  --cache /tmp/pa3-aurora-live-cache.sqlite3 > /tmp/pa3-aurora-live.json
```

If available, add `--reuse-embeddings /path/to/production-cache.sqlite3`. Apply the pass criteria above to the three raw answers. Citation validity is recorded separately from PASS/FAIL.
