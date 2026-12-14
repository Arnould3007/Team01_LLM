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


## Live baseline status

**NOT RUN** — The production client stopped before issuing a request because `OPENAI_API_KEY` was unavailable. No compatible production cache was found locally. There are no live retrieval scores, answers, token counts, latencies, costs or PASS/FAIL judgments for these three questions.

The isolated runner reuses the protocol above and calls `semantic_top_three`, `grounded_answer` and `citation_status` from the existing PA3 implementation. It records FAISS's returned cosine scores, the raw Gemini responses, the original validator's result, SDK call latency and provider-reported token usage when available. The latency includes SDK retries. A compatible production cache can be provided read-only. Reused vectors do not incur new requests, and imported cache entries do not contain historical usage or latency. Without a compatible cache, the planned run uses 29 embedding requests (26 sections and three questions) and three generation requests, before SDK retries. Run only with an authorized Gemini Developer API free-tier project. The reported free-tier estimate applies to those requests.

Run from the repo root after installing the PA3 dependencies and setting the free-tier key:

```sh
PYTHONPATH=. python3 tests/pa3_aurora_term_live.py \
  --cache /tmp/pa3-aurora-live-cache.sqlite3 > /tmp/pa3-aurora-live.json
```

If available, add `--reuse-embeddings /path/to/production-cache.sqlite3`. Apply the pass criteria above to the three raw answers. Citation validity is recorded separately from PASS/FAIL.
