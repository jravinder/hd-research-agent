# Narrower shoe concept: October 7 follow-up

User feedback: the 174 mm base looked unnecessarily large. The default visual
concept now uses 115 mm (95 + 2 * 10), with 174 mm available as "Archived width".
The narrower width is an illustrative choice, not an evidence-based target or
fit recommendation. No clearance, balance, comfort or manufacturing benefit
is established. The archive's model functions, report and figures are unchanged.

Preset selection, custom sliders and readouts share the same state. Reset
assumptions restores the revised width; Reset view only restores the camera
and inspection state, preserving model dimensions. The negative-margin caveat
also remains visible without JavaScript. The updated poster was rendered from
the scene, visually reviewed and hash-registered.

## Evidence

Final results: 40 packaged browser checks, 3 lifecycle checks and 194 Python
tests passed. Workspace, packaging and local link checks passed. Full-style
mobile captures separately assert stacked preset labels at 320/390px.

- `desktop-stage.png`: revised geometry with full site styles.
- `mobile-320.png` and `mobile-390.png`: revised shape and stacked preset labels.
- `archived-width-mobile.png`: deliberately wider comparison preset.
- Final test-output excerpts: `verification.txt`.

New browser regressions cover 320/390/1440px initial width, both presets,
custom selection state, camera reset versus model reset, canvas changes and
label bounds. Original unit tests continue to check the archival function
defaults. Comparison checks exercise 60 then 0 mm/side with the original
pixel-change threshold; a 10-to-0 transition in the cutaway did not cross it.

Real-style review caught a shared mobile flex-button rule running preset labels
together. Explicit block layout fixes that; a browser assertion covers it.
No-JavaScript tests assert the specific visible caveat, not a nonunique style
class. Prior intermediate failed runs are superseded by the final receipt.

Verification commands:

```sh
PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright SHOE_STATIC_ROOT=public node tests/test_shoe_concept.mjs --browser
node --experimental-vm-modules tests/test_shoe_scene_lifecycle.mjs
python3 -m unittest discover -s tests -p 'test_*.py'
python3 scripts/build_research_workspace.py --check
python3 scripts/check_site_links.py --local .
python3 scripts/prepare_vercel_static.py
```

Publication retrieval with query `115` returns the revised summary and explicit
fit limitation. PR #328 remains the review vehicle; production deployment is
not claimed.
