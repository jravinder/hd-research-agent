# Agent Status

## #567 · feat/hd-claim-tree · 22 Dec 2026
- Local doer commit for Claude review. Reviewer handles push. No HN posts or GitHub issues created.
- Edit only data/claim_programmes.json. Daily scripts/refresh_claims.py saves registry and Europe PMC records, then scripts/build_claims.py renders offline with data/data.json. A failed fetch retains the previous check date.
- Review revision: earliest verified announcement sets the cutoff, with first registration as fallback. Prior matches rank by citations. Abstract matches identify the alias, including Clinical Trials Corner where eligible. Journal developments require title matches. All 13 trial statuses seeded, second refresh recorded zero transitions.
- AMT-130 sources distinguish the Sep 2025 topline, Nov 2026 review and Dec 2026 publication. The local installed hook is stale, so the commit uses the tracked scripts/guardrail-check.sh as a one-time hook.
- Verified 70 Python test files, JS/browser suite including shoe, workspace, static output and links. Playwright evidence in docs/evidence/claim-tree/ at 1440 and 390.

## Chief Codex audit — 2026-12-02
- Branch: `codex/chief-pending-hypotheses-20261202`, based on `origin/main` at `4cf6bc8`.
- Confirmed: a pending hypothesis with `scores: []` raises `IndexError` before the refiner reaches later hypotheses. The refiner now leaves pending entries unchanged and continues scored entries.
- Verification: new regression failed before the fix; focused suite 14 passed, 7 subtests; offline broad suite 392 passed, 268 subtests. Socket-binding suites cannot run in this sandbox. Receipt: `docs/evidence/chief-pending-hypotheses-20261202/tests.txt`.
- Next: review the PR; no merge or deployment performed.

Prior handoff updated: 2026-11-22

## EXP-019 artifact safety (2026-12-02)
- PR #550: https://github.com/jravinder/hd-research-agent/pull/550 on `codex/chief-exp019-artifacts-20261202`; commit `c404cd6` stages results and report before publication.
- Regression: serialization and replacement failures preserve both published artifacts. Evidence: `docs/evidence/chief-exp019-artifacts-20261202/` (3 focused tests; 392 offline tests and 268 subtests passed).
- Next: review PR #550 alongside EXP-019 evidence PR #498. No merge or deployment occurred. Telegram omitted per user instruction; no issue is linked to this PR.

## Nightly CI fix (PR #405, open)
- Cause: ubuntu-latest = 26.04; Playwright 1.60 has no Chromium for it. Tests failed at "Check browser behavior", so Daily Data Refresh failed (run 45040435667) and auto/improve-20261028 failed.
- Fix: runs-on ubuntu-24.04 in all three workflows. Tests run 45044318655 green. PR: https://github.com/jravinder/hd-research-agent/pull/405
- guardrail-check.sh now scans tracked files only. 16 experiment reports still have no Limitations section (pre-existing).
- Routine "Research Scout and Distill" (trig_01TLB5vDDNm7dfLTtbNoce66) now runs daily 17:30 UTC: one new auto/improve-YYYYMMDD PR per day, with screenshot, max 3 open, no auto-merge.
- Open: data-refresh PRs #385 to #404 pile up unmerged; PR #381 is the old rolling improve PR. AlphaGenome worktree has an uncommitted local draft (drafts-only instruction from 11 Nov); not pushed.

## Round 12 critique fixes (2026-11-24)
- Branch `codex/r12-fixes` in `/Users/red/.personalos/critiques/wt/hd-r12`; verification is in `docs/evidence/r12-critique-2026-11-24.md`. The PR link is in `/Users/red/.personalos/critiques/hd-codex-r12.md`.
- Five proposed fixes: limit public chat messages, publish only registered data artifacts, reject partial PubMed detail fetches, reject unsupported digest citations, and stop other-condition trials increasing HD evidence scores.
- Main checkout was not edited. Do not merge or deploy from this handoff; review the PR and regenerate ranked research artifacts after the older correction PRs land.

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
