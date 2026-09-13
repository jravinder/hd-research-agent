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
