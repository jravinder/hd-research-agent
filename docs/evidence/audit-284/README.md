# Audit Fixes: Issue 284

September 13, 2026. Scope approved after the live layout, freshness and usage audit.

## Changes

- Mobile/tablet navigation closes after selection, announces state and supports Escape with focus return.
- One language widget and reading-level selector move between desktop and compact navigation. Start Here consistently targets the homepage persona section.
- Homepage loads its controller and supplies a main landmark for the skip link.
- Open Targets counts come from the saved source. Attempts and successes remain distinct; legacy dates retain an unknown-timezone label.
- One analytics initializer replaces duplicate page/shared configuration. Fixed workflow events omit content, source URLs, experiment IDs and persona values.
- Collection is disabled by default until GA automatic-collection settings are verified. Local and preview origins never deliver analytics. Existing page views are paused too.
- Privacy copy describes hosted chat processing and avoids claims of fully anonymous collection.

## Evidence

- 186 Python unittest-discovery tests passed; final source-freshness suite passes eight tests including the new main-landmark regression.
- Nine analytics tests pass: default-off gate, origin guard, idempotence, allowlists, sensitive-field exclusion and unchanged chat request data.
- Existing chat and research-workspace browser regressions pass; all 28 shoe-model/browser checks pass.
- Full-page navigation tests cover actual source/packaged HTML, mobile/tablet/desktop transitions, preferences, Escape, anchors and a missing-script negative control.
- Native browser: homepage/chat at 390px; homepage at 1024/1440px; no page overflow. Screenshots in this directory.
- Local static link and packaging checks pass.
- Independent review found a missing main landmark; regression reproduced and fixed, reviewer confirmed resolution.

## Limits

No real-user analytics counts or GA receipt verification. No hosted chat request was sent during this change. No source refresh was performed; September 12 saved news matched HDBuzz in the preceding audit. Production verification is recorded in the linked PR/issue after release.

## Exact Commands

```sh
python3 -m unittest discover -s tests -p 'test_*.py'
python3 tests/test_source_freshness.py
python3 tests/test_analytics_integration.py
node tests/test_workflow_analytics.js
PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright node tests/test_mobile_navigation.js
python3 scripts/prepare_vercel_static.py
PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright NAV_STATIC_ROOT=public node tests/test_mobile_navigation.js
PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright node tests/test_chat_rendering.js --browser
PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright node tests/test_research_workspace.js --browser
PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright node tests/test_shoe_concept.mjs --browser
python3 scripts/check_site_links.py --local .
git diff --check
```

Captured test output: `analytics-tests.txt`, `freshness-tests.txt`. Native browser screenshots: `mobile-chat-menu.png`, `desktop-home.png`.

## Release Blocker

Implementation commit `1040e12` pushed to `codex/audit-fixes-284`. GitHub branch comparison confirms one commit ahead of main and none behind. PR creation failed through GraphQL twice, then REST returned HTTP 500 with an empty body at 08:58:26 UTC (request `E0CE:24BB1D:1700BD0:4ADECA7:6AA665B0`). Read-only PR queries after uncertain requests found no matching PR. No merge or production change was made. Retry PR creation after recovery, then require CI/Vercel and production checks.

Recovery: GitHub accepted PR #286 at approximately 15:55 UTC. Vercel preview succeeded; exact-head CI and production verification remain release gates. See issue #284 for the final deployment receipt.
