# Agent Status

Last updated: 2026-12-07

## Pair state (read first)
- Rule: doer + reviewer, see "Pair work" in CLAUDE.md (AGENTS.md links to it).
- Reviewer: Claude session "hd". Doer: Chief Codex (agy has no HD session yet).
- Chief is the Claude session github-46 (in ~/github). The session named "chief" in ListAgents is personalos; do not message it for HD.
- Doer work under review: Chief Codex PRs #503 to #561 and daily PRs #563, #564 (60 PRs).
- Batch check 2026-12-07 (all 60 merged on main ef... in a worktree, local CI steps): 52 merge together; main alone is green.
- Fixes sent to the doer:
  1. 15 new tests import `src.` without adding the repo root to `sys.path`, so `python tests/<file>.py` (how CI runs them) fails on each branch: #505, #509, #512, #521, #527, #529, #532, #534, #540, #543, #551, #553, #556, #557, #561. Use the same path setup as the existing tests.
  2. #514 (media allowlist) breaks tests/test_site_checks.py on its own: fixture media/figure.png is not allowlisted (5 errors).
  3. tests/test_local_preview_backend.py fails in the batch with `No module named scripts` (likely #530).
  4. Code conflicts between PRs in the batch: scripts/prepare_vercel_static.py (#515, #528), tests/test_data_resilience.py (#516, #520), src/agents/run_all.py (#517, #544), api/chat.py (#537, #549).
- GitHub Actions starts no jobs: "recent account payments have failed or your spending limit needs to be increased". Every red CI check is noise until Ravi fixes billing. Verify locally.
- CI minutes: PR #565 cuts Actions minutes about 3x per PR (cancel superseded PR runs, docs-only PRs skip Tests, shoe WebGL test once and only when it changes, incremental preprint scan, daily smoke). Supersedes #344. Not measured on Actions yet (billing block).
- Next action: when the doer pushes fixes, rerun the batch merge and the local CI steps; then review each PR's diff.

## Fix PRs merged (2026-11-25)
- Main is `ea623a8`. Chief merged 30 reviewed fix PRs in this order: #408, #406, #409, #411, #413 to #422, #425, #412, #427 to #436, #438 to #441. Earlier merges: #405 (ubuntu-24.04 runners, with #426), #423, #424, #437.
- Before the merge, each branch got main merged in and the known conflict fixes. AGENT_STATUS.md edits were left to main. The fully merged state passed 426 Python tests, the browser tests, links, workspace and the Vercel static build.
- #439 re-pinned 27 reviewed source hashes for the pages that #406 and #409 changed. Run `python3 scripts/pin_reviewed_sources.py <files>` after an approved edit to a reviewed page.
- Live: https://hdresearch.xyz returns 200 after the deploy.
- GitHub Actions minutes are used up until 2026-12-01. CI and the daily data refresh do not run until then. Run the CI steps locally: `python3 tests/<file>.py` for each test file, `scripts/check_site_links.py --local .`, `scripts/build_research_workspace.py --check`.
- Closed: #410 (the 2026-11-23 data refresh; #442 merged the 2026-11-24 refresh).
- Still open, decisions for Ravi: #363 (bundle of nine older PRs), #381 (rolling improve PR), #407 (canonical and sitemap domain), #344 (CI minutes), whether a daily catalog subtask failure fails the refresh, whether to turn on GA4.

## Active Shoe Goal
- User approved concept-first presentation: object first, exploded view on selection, short STE copy, no shoe history. Implemented with existing interactive geometry; no change to scientific model or original artifacts.
- Model/sources and component notes now start closed. Old-width preset and history/gallery removed from this page. Research workspace retains source corrections. One concise concept safety note remains alongside the site-wide footer.
- Full-style desktop/mobile evidence: `docs/evidence/shoe-327/concept/`. Browser regression suite updated for disclosures, custom width and resets. No production merge/deployment this session.
- Current verification: 44/44 source and 44/44 packaged browser checks; 194 Python tests; 3 lifecycle tests; 1 copy test; source links, static build, workspace freshness and diff checks pass. Read-only source review found no issues.
- Issue #327; branch `codex/shoe-design-327`; worktree `/private/tmp/hd-shoe-design-327`.
- PR #328: https://github.com/jravinder/hd-research-agent/pull/328. Initial implementation: `40086e6`; narrower-width follow-up is on the same branch. Local preview: http://127.0.0.1:8811/experiment-11.html. Telegram readiness receipt sent.
- User goal: latest Twitter printing/modelling research applied to an improved shoe design.
- Default illustration uses 115 mm total width (10 mm added per side). This is not a fit recommendation. Original equations and reports remain unchanged.
- Narrow-base evidence: `docs/evidence/shoe-327/revised/`. Reset assumptions restores 115 mm; Reset view preserves selected dimensions. The updated fallback poster is `concept-poster-v3.png`.
- Follow-up verification: 40 packaged browser checks passed, 3 lifecycle checks, 194 Python tests; links, workspace and publication retrieval passed. Full-style screenshots checked at 320/390/1440px. No production merge/deployment performed.
- Research completed across three recent X searches and primary CAD/printing sources. Search coverage is incomplete; recent marketing claims are not engineering evidence.
- Evidence and proposed scope: `docs/shoe-design-research-2026-10-06.md`.
- User clarified "not about CAD" and authorized building. Earlier CAD approval gate is superseded.
- Implemented wider straps, pull loops, open fastening and illustrative cutaway cells. Numeric model and original report remain unchanged. No manufacturing/clinical validation claimed.
- Browser suites: 37 source and 37 packaged checks; lifecycle: 3; Python: 194. Links, packaging and workspace checks passed. Evidence: `docs/evidence/shoe-327/README.md`.
- Reviewed real-style mobile/desktop captures and fallback poster. Fixed independently reported 320px tab-label overflow. Next: PR review and merge/deployment verification; not deployed in this session.
- Separate homepage spacing PR #326 remains unrelated to this branch.

## Completed
- PR #302 (2026-09-22): Daily Data Refresh failed every run since 2026-09-13. Cause: Vercel returns BLOCKED for refresh commits authored by `bot@hdresearchhub.dev` (not a Vercel team member); the #284 release-check step now requires that status. Fix: workflow commits as the repo owner. Evidence: `docs/evidence/vercel-blocked-302.txt`. After merge: close stale `auto/data-refresh-*` PRs; PR #192 still needs a rebase or close.
- Issue #284: mobile navigation, source freshness and aggregate workflow instrumentation.
- Branch `codex/audit-fixes-284`; worktree `/private/tmp/hd-audit-fixes-284`.
- PR #286 merged normally as `2e5b5d3525d7edb389616928d9219fe6c1cba826`; exact production revision and route/API checks passed. Issue #284 closed.
- CI run 34767146145 passed on final PR head `1774424`; all ten live navigation checks passed. Production screenshots/test output are in `docs/evidence/audit-284/`.
- Mobile/tablet navigation exposes language/reading controls and closes on selection. Homepage now loads the shared controller and has a main landmark.
- Source attempts and successes are distinct; counts no longer borrow unrelated rankings.
- Analytics wired but disabled by default, including prior page views. Verify GA automatic collection settings before separate reviewed enablement. No usage counts obtained.
- Evidence: `docs/evidence/audit-284/README.md`; analytics contract: `docs/analytics.md`.
- Prior shoe PR #282 merged as `e3bb9d1` and all ten passes completed; retain its scientific guardrails.

## Next
1. No implementation remains for issue #284. Completion evidence is a documentation-only branch follow-up; deployed code remains `2e5b5d3`.
2. Retain the full-page source and packaged navigation checks for future shared-header edits.
3. Do not enable analytics until property settings and outgoing requests are verified.

## Guardrails
- The shoe is illustrative, unbuilt, unvalidated and not for wear.
- Source audit found a retracted citation and overstated model claims; current page and publication metadata explicitly correct them.
- Original report, six figures, PDF and renderer are unchanged. New neutral poster was visually reviewed and explicitly hash-registered.
- Primary checkout and unrelated user artifacts remain untouched.
- Credential rotation #273 remains separate; no credentials changed. Broader roadmap #222 remains open.
