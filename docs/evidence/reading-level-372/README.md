# Reading-level keyboard interaction

Issue #372, integration PR #363, 2026-10-24. Not production deployed.

Final checks: 446 Python tests; 43 packaged pages at 390/1440; reading-level
keyboard and ten existing mobile-navigation cases; homepage and full chat
lifecycle; packaged links, whitespace and unchanged archived-data checks pass.

The existing listbox now has an accessible name and trigger/popup association.
Opening focuses the selected option. Arrow keys and Home/End move focus without
changing the preference; Enter/Space and pointer selection commit once. Escape
returns to the trigger without closing the mobile parent menu. Tab/Shift+Tab
leave the component. Breakpoint moves preserve usable focus and clear child
popup state; closing the mobile parent also closes its reading-level popup.

`tests/test_reading_level.cjs` runs real homepage/subpage scripts at 390/1440,
including 1279/1280 breakpoint crossings via desktop/mobile viewport changes.
The new test first reproduced missing opening focus, then body focus after
reparenting. Both production fixes are covered, along with selected-state
reopening, single commit events, outside dismissal, native button selection,
and nested Escape. Screenshots retain the existing menu appearance.

The source and packaged checks are in CI. DOM focus/ARIA behavior is verified;
actual screen-reader speech and comprehensive accessibility are not claimed.
Existing ten full-page mobile-navigation tests also pass.

```sh
PLAYWRIGHT_MODULE=/path/to/playwright NAV_STATIC_ROOT=public EVIDENCE_DIR=docs/evidence/reading-level-372 node tests/test_reading_level.cjs
PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_mobile_navigation.js --browser
```
