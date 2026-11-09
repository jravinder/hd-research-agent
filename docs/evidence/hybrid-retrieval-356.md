# Hybrid paper retrieval, issue #356

## Reproduction

`python3 -m unittest discover -s tests -p test_evidence_retrieval.py`

Before implementation: 39 tests ran, with 4 failures and 2 errors. A nonempty weak vector response hid an exact local title match; duplicate vector rows consumed result slots; empty rows suppressed usable local evidence.

## Implementation

Both local keyword and semantic retrieval run. Reciprocal-rank fusion uses `1 / (60 + rank)` per unique passage per backend. Raw keyword counts and semantic similarities remain labeled and are never compared numerically with each other. Local-first ties are deterministic; local provenance wins when both backends identify the same passage.

Each backend is deduplicated before contributing a rank. Passage identity uses normalized PMID and SHA-256 of normalized available text before excerpt generation. Distinct passages are retained even if their displayed prefixes match. Internal hashes are not exposed to the model.

Results are bounded to 1-20 with a candidate budget twice the requested count. Empty queries do not call the vector backend. Empty/nonstring passages and invalid PMIDs do not participate. Expected local-cache failures preserve available vector results, and vector HTTP failure preserves local results.

## Verification

- `python3 -m unittest discover -s tests`: `Ran 211 tests in 65.644s`, `OK`.
- Independent read-only review: no blocking correctness findings. Semantic-outage diagnostics remain incomplete because the existing vector helper returns an empty list on failure; local fallback is verified.

- Final focused run: `python3 -m unittest discover -s tests -p test_evidence_retrieval.py`: 44 tests passed.
- `git diff --check`: passed.
- Committed-corpus probe, query `somatic CAG expansion`, stubbed weak vector PMID 99999999: old short-circuit would return only 99999999. Hybrid returns saved passages for PMID 41295902 alongside the vector candidate.
- Regression coverage: exact-local/weak-vector, semantic-only fallback, raw score scale independence, shared passage fusion, duplicate spam, empty rows, normalized PMID/whitespace, long passage excerpts, shared-prefix distinct passages, input bounds, deterministic order and independent backend failures.

## Limits

This is a retrieval-correctness fix, not a general relevance benchmark or validation of research claims. The corpus probe still returns several passages from one paper. Keyword matching remains lexical, with no claim of calibrated semantic quality.

Older remote vectors store at most 1,500 characters. When local text is longer, exact identity cannot be established from the remote prefix, so such records may remain separate. No remote reindex or vector-schema migration was performed.

No UI, dataset, live-model, merge or deployment changes. Backend-only work has test evidence, not new visual screenshots. Citation-grounding PR #351 and recency PR #355 remain separate.
