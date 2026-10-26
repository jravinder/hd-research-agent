# Target profiles, issue #368

Reviewed 2026-10-24 on `codex/show-hn-integration-362`, draft PR #363.

The Targets page uses unframed white sections, a consistent reading measure,
responsive evidence/structure columns and a collapsed historical AI screen.
Each profile separates a finding from its limits and links its primary paper.
The review is selected, not comprehensive or a live development tracker.

## Primary sources

- MSH3: https://pubmed.ncbi.nlm.nih.gov/38267530/
- FAN1: https://pubmed.ncbi.nlm.nih.gov/38607933/
- PMS1: https://pubmed.ncbi.nlm.nih.gov/38609352/
- MLH1: https://pubmed.ncbi.nlm.nih.gov/41480639/
- LIG1: https://pubmed.ncbi.nlm.nih.gov/41770933/

The saved model counts are from EXP-004-V2,
`data/experiment_004_somatic_cag_results.json`: 75 analysis rows, 68 parsed.
The table distinguishes target mentions from distinct PMIDs. Its score is
explicitly uncalibrated and is not a treatment efficacy probability.
Tests recompute the displayed counts and score from the original artifact.
Archived scientific data was not edited.

## Verification

Final results: 444 Python tests passed; 43 packaged pages passed at 390/1440
(titles, headings, skip focus, overflow and visible images); packaged links
passed. Studio and live structure tests below passed at all three widths.
`git diff --check` and the archived `data/` unchanged check passed.

`tests/test_target_structures.cjs --live` captures all five real structures at
320, 390 and 1440 pixels, checks nonblank pixels and drag response, and checks
keyboard opening/closing of the archive. The screenshots and `pixels.json`
are evidence of rendering, not biological validation.

`tests/test_studio_responsive.cjs` checks embedded target headings and navigation
at all three widths. Its new heading assertion failed before the content
header wrappers were corrected, then passed after the fix.

`tests/test_target_guide_claims.py` guards source scope, key limitations and
archive provenance. Browser tests also cover failed downloads, malformed
structures, missing viewer library, retries and stale-attempt disposal.

These checks do not establish complete accessibility, clinical validity,
production deployment or Show HN launch readiness.
