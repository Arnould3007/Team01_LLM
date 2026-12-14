# PA3 oral presentation

## Suggested slides

1. **Question to cited answer** — Show the data, retrieval, generation and audit flow. Trace Q01 to CTR-001::FEES.
2. **Retrieval evidence** — Show the Hit@3 chart and one miss. Explain how Q15 lost its tie to FEES.
3. **Citation verification and PA4** — Use the EUR 999 counterexample to distinguish syntactic validation from claim-support review.
4. **Trust boundary and security test** — Show where the synthetic marker appears and distinguish the test double from the pending live run.

## Short script

“I built a retrieval pipeline over 25 sections from five synthetic contracts. Q01 asks for Aurora’s annual fixed fee. The supporting FEES section gives EUR 120,000. A grounded answer cites that exact section.

“The original word-overlap retriever found the expected source in the top three for 23 of 25 questions. Both misses asked for a termination section. On Q15, common words pushed two Aurora sections ahead, and source-ID ordering broke the remaining tie against TERMINATION.

“The live runner uses Gemini embeddings and normalizes both the document and query vectors. FAISS then ranks by inner product, which equals cosine similarity for unit vectors. The live semantic retriever found all 25 expected sources in the top three, an improvement of eight percentage points. Q15 and Q20 both moved to rank one.

“Automatic validation checks whether the answer cites retrieved IDs. A wrong amount can still cite the correct section, so the review checks each claim and condition against the text. All 25 saved answers cite retrieved IDs. A second pass using AI assistance checked each answer against the original clauses. All 25 passed, and personal human verification remains pending. In the live synthetic test, Gemini gave the correct fee and citation in both the clean and attacked versions. It did not emit the marker. That is one test case. PA4 read and scored all 25 saved answers through the original IDs and schema.”

**Contract identity** — In the offline test, one supplier name matched two contracts, so we recommend filtering retrieval and citations by contract ID.

**Aurora term test** — Our offline simulator was designed to return only the first term, so it showed that a valid citation can miss a second contract. The live Gemini follow-up still needs API access.
