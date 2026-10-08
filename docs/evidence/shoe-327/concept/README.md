# Concept-first presentation

2026-10-08. Issue #327, PR #328.

User approved the object-first sketch with an exploded-view option. The page uses the existing Three.js model, not the generated sketch as a substitute for interaction.

- Removed history, old-width preset, archived gallery and repeated explanatory copy.
- Kept short component labels, camera views, fastening, cutaway and comparison controls.
- Moved the numeric model and sources into a closed native disclosure.
- Kept original research artifacts and corrections in the research workspace.
- Added asset version queries so existing preview tabs receive the updated styles and controller.

Full-style captures at 390px and 1440px were visually inspected. Browser tests also exercise 320px, reduced motion, no-JavaScript fallback, WebGL failure, clipping, geometry changes, resets and disclosure navigation.

The earlier two-option sketch was design guidance, not a validated shoe specification. No production deployment is claimed.

## Verification

- `node tests/test_shoe_concept.mjs --browser`: 44/44 source checks passed.
- `SHOE_STATIC_ROOT=public node tests/test_shoe_concept.mjs --browser`: 44/44 packaged checks passed.
- `node --test tests/test_shoe_copy.mjs`: 1/1 passed.
- `node --experimental-vm-modules tests/test_shoe_scene_lifecycle.mjs`: 3/3 passed.
- `python3 -m unittest discover -s tests -p 'test_*.py'`: 194 passed with localhost permissions. Initial sandbox run could not bind test servers.
- `python3 scripts/prepare_vercel_static.py`: passed.
- `python3 scripts/check_site_links.py --local .`: passed.
- `python3 scripts/build_research_workspace.py --check`: current.
- Read-only source/copy review: no actionable issues.

The link checker cannot run against `public/` alone because it also expects the sibling API routes. Its source-root check passed; packaged browser tests passed separately.
