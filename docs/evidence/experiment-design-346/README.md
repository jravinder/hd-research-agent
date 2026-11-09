# Experiment Design Consistency

Issue: #346. Branch: codex/experiment-design-346.

## Scope

The experiment catalog and all 24 linked reports share a white reading surface,
Inter typography, compact headings, zero letter spacing, and restrained source
links. Reports have static All experiments and Publication record navigation.
The shoe retains its full-width canvas, controls and scientific model.

The final color pass uses charcoal text, blue source links, amber selection,
and separate green/rose run-status treatments on white. Wider desktop report
gutters and consistent section spacing add breathing room without enlarging
the shoe controls or its heading.

Newer reports previously used utility classes without loading their stylesheet.
They now load the same navigation dependencies as the other reports, with a
standalone shared report stylesheet for typography and spacing.

No experiment findings, saved artifacts, equations or source references changed.
The index retains search, filters, sorting, history, retry and empty states.
The mobile list remains open; source artifacts open in a separate tab.

## Verification

- Six Python design-contract tests cover every report, publication navigation,
  stylesheet ordering, shoe preservation and deployment packaging.
- 38 site-check tests passed.
- Existing Chromium workspace tests passed: selection/history, filtering,
  empty/retry states, escaping and 320/390/1440px layout.
- New Chromium suite checks all 25 pages at 390px and 1440px: white surfaces,
  matching title sizes, document/report overflow and return navigation.
- New suite is wired into CI against the packaged deployment output.
- Static build, local link validation and workspace freshness checks passed.
- Independent source review found no concrete regressions.
- Shoe verification passed: 12 model/static tests and 32 browser acceptance
  checks, including visible canvas pixels, interaction and 320/390/1440px layout.
  An initial run exposed a compact-control font fallback regression; restoring
  the original sans-serif fallback fixed it without weakening the tests.

Screenshots in this folder show the index, an older report, a newer report and
the shoe at desktop/mobile sizes. This is preview evidence, not production.

## Recheck

```sh
python3 -B tests/test_experiment_design.py
python3 -B -m unittest discover -s tests -p 'test_site_checks.py'
python3 scripts/prepare_vercel_static.py
python3 scripts/check_site_links.py --local public --source-root . --skip-api
EXPERIMENT_STATIC_ROOT=public node tests/test_experiment_layout.cjs
node tests/test_research_workspace.js --browser
node tests/test_shoe_concept.mjs --browser
```

Browser commands require Playwright and Chromium. Set PLAYWRIGHT_MODULE when
using an existing installation outside this repository.
