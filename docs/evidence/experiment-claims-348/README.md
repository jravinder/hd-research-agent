# EXP-009 Presentation Correction

Issue #348, part of Show HN readiness #333. This is a correction to the public
presentation, not a new research result or validation of the underlying claims.

- Removed probability-like confidence and independent-replication framing.
- Labeled the cascade and candidate assessments as model interpretations.
- Distinguished proposed laboratory tests from completed literature analysis.
- Clarified the 40,000-character paper-input cap and source character count.
- Preserved the original report/results and their reviewed hashes.
- Published the linked methodology document in the static package.

## Verification

```sh
python3 -B tests/test_experiment_9_claims.py -v
python3 -B -m unittest discover -s tests -p test_site_checks.py
python3 scripts/build_research_workspace.py --check
python3 scripts/prepare_vercel_static.py
python3 scripts/check_site_links.py --local public --source-root . --skip-api
python3 -m http.server 8813 --bind 127.0.0.1 --directory public
# In another terminal, with Playwright available:
EVIDENCE_DIR=docs/evidence/experiment-claims-348 node tests/test_experiment_9_browser.cjs http://127.0.0.1:8813
git diff --check
```

Set PLAYWRIGHT_MODULE to an installed Playwright module when it is outside the
repository. Screenshots show the packaged local page at 390 and 1440 pixels.
This branch does not include the separate visual design PR #347.

Remote CI is currently unavailable: GitHub Actions reports an account billing
or spending-limit failure before any test steps start. Local checks are not a
substitute for claiming remote CI passed. No merge/deployment has occurred.
