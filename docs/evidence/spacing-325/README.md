# Homepage spacing, issue #325

## Changes

- Removed the global mobile flex layout from links/buttons; components retain their own layout. Navigation and table links explicitly retain large tap targets.
- Homepage sections own their gutters, avoiding extra main padding.
- Quick start follows the hero with 24px mobile / 32px desktop separation instead of an 8px / 16px overlap.
- Added geometry checks to source and packaged CI runs: stacked card children, gutters, section separation, inline disclaimer links, CTA/trial touch targets and overflow at 320, 390, 768, 1024 and 1440px.
- Navigation tests allow 60 seconds for external page resources while keeping interaction assertions at five seconds.

## Evidence

`before/` contains screenshots from the unmodified page. The new spacing test initially reported 20 failures. `after/` contains viewport and quick-start captures from the fixed page. Mobile quick-start and desktop hero screenshots were visually inspected.

## Verification commands

```sh
python3 src/build_site.py --no-deploy
python3 -m unittest discover -s tests -p 'test_*.py'
export PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright
node tests/test_homepage_spacing.js
node tests/test_mobile_navigation.js
node tests/test_shoe_concept.mjs --browser
node tests/test_chat_rendering.js --browser
python3 scripts/check_site_links.py --local .
python3 scripts/build_research_workspace.py --check
python3 scripts/prepare_vercel_static.py
NAV_STATIC_ROOT=public node tests/test_homepage_spacing.js
python3 scripts/check_site_links.py --local public --source-root . --skip-api
git diff --check
```

Source and packaged spacing: zero failures at five widths each. Python: all 194 tests passed. Navigation: 10 passed; the first run timed out loading external resources in eight cases, before the load timeout adjustment. Shoe: 28 passed. Chat: both browser checks passed. Link and workspace checks passed.

The first Python run had one literal-markup assertion failure after adding a class to main; its assertion now accepts additional attributes while requiring the same main landmark ID. No research data was refreshed. Generated relative activity dates change naturally on rebuilding.
