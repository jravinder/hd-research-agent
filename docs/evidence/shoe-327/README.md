# Shoe concept revision: October 7, 2026

Issue: #327. Branch: `codex/shoe-design-327`.

## Delivered

Broader closure bands (28/24 mm), pull loops, hinged open-fastening inspection,
and an illustrative cutaway exposing different heel/forefoot cell spacing.
The cutaway works with the 95 mm reference comparison and 0-60 mm/side flare.
Its clipping plane follows each comparison shoe. Automatic rotation pauses in
cutaway; manual inspection remains available. Reset closes the fastenings.

No new CAD toolchain, physical prototype, material simulation, human testing or
clinical claim. The original report, figures, equations and retraction notice
are unchanged. Updated publication metadata is available to the existing
`get_experiment_findings` chatbot tool.

## Verification

- `PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright node tests/test_shoe_concept.mjs --browser`: 37 passing checks. Nine new regressions first failed on absent controls before implementation.
- `SHOE_STATIC_ROOT=public PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright node tests/test_shoe_concept.mjs --browser`: 37 passing packaged checks at 320/390/1440px, including canvas changes, framing, reset, reduced motion, fallback and label bounds.
- `node --experimental-vm-modules tests/test_shoe_scene_lifecycle.mjs`: 3 passing checks.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: 194 passing tests after rebuilding the stale homepage catalog.
- `python3 scripts/prepare_vercel_static.py`: passed, including packaged link validation.
- `python3 scripts/check_site_links.py --local .`: passed.
- `python3 scripts/build_research_workspace.py --check`: passed.
- Direct `get_experiment_findings(experiment='EXP-011', query='fastening')` returned the revised summary.

## Visual Review

- `desktop-preview.png`: full styling and fonts, default concept.
- `desktop-cutaway.png`: full styling and fonts, visible interior cells.
- `mobile-preview.png`: full styling and fonts at 320px, cutaway and controls.
- `shoe-open-fastening-390-stage.png`: opened straps, isolated/offline-font test.
- `shoe-compare-cutaway-flare-60-320-stage.png`: narrow-screen comparison.

Additional isolated browser screenshots are local QA output, not all committed.
Those tests deliberately block third-party fonts/styles; actual-style captures
above verify that icon fonts and the shared header render correctly.

Independent review caught the 320px Exploded label crossing its button edge.
Content-aware tab sizing fixes it; text-range bounds now have a regression check.
The revised fallback poster was rendered from the scene, visually reviewed and
explicitly hash-registered. The previous poster remains available as an archive.

Production merge/deployment verification remains separate. No production change
is claimed by this receipt.
