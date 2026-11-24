# Local chat freshness repair

Base: `2513935b1a663b0abe85b7f8a48ed177d53bfd34` (main verified before isolation). Separate branch `codex/chat-freshness-20261017`; visual branch `codex/research-elegance-20261017` remains unchanged at `8ed2684a04259258da8b7e283962b35072a6e5d5`.

## Confirmed faults and bounded changes

1. Latest papers accepted ISO timestamps only, treated `2026 Oct` as undated, backfilled oldest insertion-order records, and could compare timezone-naive timestamps with aware UTC. The repair recognizes year, month, day and ISO timestamp precision; retains original date strings; uses internal intervals for window overlap; normalizes naive timestamps to UTC; excludes unknown/invalid/future dates instead of calling them latest. Sorting uses earliest possible publication date descending, with deterministic PMID ties. Partial intervals are explicitly marked possible when they only overlap the window. No publication day is invented.
2. Successful semantic retrieval bypassed current corpus abstracts. Search now interleaves semantic passages with relevance-matched corpus abstracts, retains independent score kinds, deduplicates equivalent passage keys, and uses publication recency for equal-score corpus matches. The keyword fallback also reserves space for corpus matches. Retrieval source, publication precision, corpus run time, and unknown vector-index freshness are explicit. There are no additional remote queries and no model calls.
3. Drug lookup consulted only June 30 historical hypothesis validation. It now matches names directly in the shipped daily trial title/intervention subset, deduplicates NCT IDs, returns source-specific last-success timestamps and source status, and retains separately dated historical evidence. Whole-term matching prevents tetrabenazine/deutetrabenazine collisions. Grouped hypotheses are not treated as synonym maps: NR trials are not assigned to NMN. The previous inference from trial existence to human safety data was removed. No match is explicitly non-exhaustive; trial presence does not establish approval, efficacy, or safety.

## Verification

All seven initial regression cases failed or errored before implementation. Final checks passed:

- 13 new offline freshness regressions.
- 33 evidence retrieval tests.
- 7 chat source tests.
- 14 chat security tests.
- 12 chat completion tests.
- Existing drug-trial script: five test functions, nine checks.
- Python syntax and `git diff --check`.

Total: 79 unittest cases plus the five-function drug-trial script. Tests use saved fixtures and mocked provider/vector I/O. No paid model jobs, source refreshes, data regeneration, CI dispatch, or publication occurred. Saved-data smoke inspection returns October paper dates, current dated deutetrabenazine evidence, and historical dated metformin evidence.

## KB audit correction

Actual saved KB: 1,571 chunks covering 45 unique PMIDs, including 15 full-text PMIDs. Its stored stats say 46 papers / 20 full-text / 26 abstract-only and are inconsistent with contents. The March 29 `built` value may itself be stale and is not proof that all content is old. The workspace's 1,001 **distinct** passages are a deduplicated measure, not the raw chunk count. This repair does not rewrite research data or metadata.

## Limits and follow-up

- This fixes selection/provenance, not evidence completeness or clinical correctness. An official FDA/EMA ingestion design remains a separate recommendation, not implemented.
- Partial publication periods cannot establish within-month ordering; unsupported date forms remain unknown. Unknown dates are omitted from latest-paper results with a count.
- Interleaving is a bounded retrieval policy, not a validated relevance model. `top_k=1` returns the primary semantic/keyword result; fresh abstracts may not be full text. Index update time remains unknown.
- Current trial data is a capped active-trial subset. Historical completed trials remain available; unverified brand/generic aliases are not inferred. Daily subset selection precedence is not a promise that its timestamp is newer; both snapshots are disclosed. No live exhaustive trial or regulatory search is performed.
- Existing model-output character caps still apply; freshness/uncertainty notes precede rows so they survive truncation. No live end-to-end model-answer evaluation was run.
- No frontend changes or production behavior change until separately reviewed and published.
