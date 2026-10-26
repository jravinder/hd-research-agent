# Publication recency, issue #354

## Reproduction

`python3 -m unittest discover -s tests -p test_latest_papers.py`

Before the fix: 9 tests ran, 4 failed and 5 errored. Date-only and naive ISO values raised `TypeError: can't compare offset-naive and offset-aware datetimes`. PubMed month dates were classified as unknown and returned in insertion order, including old backfill.

## Contract

- Parse ISO timestamps, ISO days/months, PubMed abbreviated/full named months, numeric months and years.
- Compare UTC intervals with inclusive boundaries. Timezone-free timestamps are interpreted as UTC.
- Preserve original publication dates and precision. Month-start is only a sorting bound, not an asserted publication day.
- Label intervals wholly inside the window `within_window`; label partial overlap `overlaps_window`. The latter are candidates, not confirmed recent publications.
- Unknown dates and wholly future intervals are excluded and counted, never backfilled as recent.
- Return UTC `as_of` and `window_start`. Put uncertainty definitions before results and per-paper recency before identity/prose so model truncation cannot strip a visible paper's classification.
- Sort by earliest possible publication date. Ties retain corpus order; they do not imply finer chronological knowledge.
- Publication dates do not establish discovery/ingestion time or full-text coverage.

## Verification

- `python3 -m unittest discover -s tests`: 211 tests passed in 64.961s before the two final review regressions were added; the final focused run below covers those changes.

- `python3 -m unittest discover -s tests -p test_latest_papers.py`: 13 pass, including actual model-formatter truncation.
- `python3 -m unittest discover -s tests -p test_evidence_retrieval.py`: 33 pass.
- `git diff --check`: pass.
- Probe against the committed 186-paper corpus returned 8 October 2026 candidates, all explicitly `overlaps_window`, with 0 unknown and 6 future-dated records excluded. No corpus data changed.
- Independent read-only review found two edge cases (unpadded numeric months and per-row truncation); both fixed with regression tests.

No UI changes, live model call, deployment, or claim of current ingestion. Source cards currently do not display date precision; the tool payload exposes it to the answer model. Broader citation-grounding changes remain in PR #351.
