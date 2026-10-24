# Agent Status

Last updated: 2026-10-24

## Current Work
- PR #353: https://github.com/jravinder/hd-research-agent/pull/353. Implementation commit `6474400` pushed. Final full Python run: 210 passed. Source/packaged homepage and packaged navigation checks passed. Await review; no merge/deployment performed.
- Active: issue #352, branch `codex/research-first-home-352`, managed worktree `research-first-home`. Research-first homepage includes the earlier #326 spacing work and current main.
- Five separate views, searchable indexed papers, real passage previews, compact mobile spacing, consistent footer gaps. Header matches the shared navigation controller.
- Local preview: http://127.0.0.1:8815/. Not deployed. Latest checks: 10 renderer tests, 10 packaged navigation checks, packaged links, diff check pass. Earlier full Python run: 210 pass. Source and packaged homepage browser acceptance pass at 320/390/768/1440px, including all five views.
- Screenshots: `docs/evidence/research-first-352/`. CI account billing failure remains external to this work. Do not claim remote CI passed.
- Issue #325 / PR #326: homepage quick-start card flow, duplicate mobile gutters and hero separation. Fix commit `722b0d1` pushed; awaiting merge.
- Branch `codex/homepage-spacing-325`; worktree `/private/tmp/hd-spacing-325`.
- Source spacing passed at 320/390/768/1024/1440px; navigation 10 passed; shoe 28 passed; chat rendering passed; source/packaged links and workspace checks passed.
- Final verification: all 194 Python tests passed; packaged spacing passed at all five widths. See issue #325 for the PR state before merging.
- Screenshots and exact commands: `docs/evidence/spacing-325/README.md`.
- Next: review the spacing PR, then verify production after an approved merge. No production spacing deployment claimed yet.
- Primary checkout/user files untouched. Analytics remains disabled; research content unchanged.
## Experiment Design Consistency (#346)
- Branch: `codex/experiment-design-346`; worktree: `/Users/red/.codex/worktrees/experiment-design/hd-research-agent`.
- Shared experiment stylesheet and static return navigation cover the catalog and all 24 reports.
- Index layout tightened; mobile list stays visible. Study content and saved artifacts preserved.
- Evidence and test commands: `docs/evidence/experiment-design-346/README.md`.
- Preview: `http://127.0.0.1:8812/research.html`. Not deployed.
- Six design-contract tests, 38 site checks, workspace Chromium and all-page layout checks pass.
- Shoe verification: 12 model/static tests and 32 browser checks pass. Final color/spacing pass adds blue source links, amber selection and wider section spacing.
- PR #347: https://github.com/jravinder/hd-research-agent/pull/347. Implementation commit: `6451115`. Issue #346 remains in progress pending review/merge.
- Final packaged browser check passed all 25 pages at 390/1440px. Screenshot and test-result evidence is committed under `docs/evidence/experiment-design-346/`.
- Next: review PR/CI, then merge and verify deployment when authorized. Not published to production.
- Telegram readiness receipt sent via Homenest; review handoff is complete.
=======
## EXP-009 Claims Correction (#348)
- Branch: `codex/experiment-claims-348`; worktree: `/Users/red/.codex/worktrees/experiment-claims/hd-research-agent`.
- PR #349: https://github.com/jravinder/hd-research-agent/pull/349. Implementation: `d97d2c6`. Telegram readiness/blocker receipt delivered.
- Public report and registry now distinguish model output, uncalibrated scores, overlapping runs and unperformed lab tests. Original research artifacts/hashes preserved.
- Ten claim tests and 39 site/package checks pass; workspace fresh; desktop/mobile browser checks and three packaged evidence links pass.
- Evidence: `docs/evidence/experiment-claims-348/`. Preview: `http://127.0.0.1:8813/experiment-9.html`.
- Separate design PR #347 covers visual consistency. Remote Actions is blocked by account billing/spending before steps run. No production deployment.
- Next: review claims PR; whole-site goal still needs research-first homepage, citation grounding and reproducibility gates from #333.
>>>>>>> origin/codex/experiment-claims-348
=======
## Citation Grounding (#350)
- Branch: `codex/citation-grounding-350`; worktree: `/Users/red/.codex/worktrees/citation-grounding/hd-research-agent`.
- PR #351: https://github.com/jravinder/hd-research-agent/pull/351. Implementation commit `4812423`; Telegram readiness receipt delivered.
- Backend rejects unsupported paper citations and text answers without retrieved evidence; final translation must preserve citation IDs. Browser links only returned paper IDs.
- 75 chat tests, 38 site checks, leak-backstop and Chromium rendering fixtures pass. Independent review incorporated. Tests mock providers; not a live-model evaluation.
- Evidence: `docs/evidence/citation-grounding-350/`. Preview: `http://127.0.0.1:8814/chat.html` (static preview has no live API).
- Checks establish provenance membership, not claim entailment. Whole-site goal #333 remains active; research-first homepage, reproducibility and deployed verification remain.
- Remote Actions cannot start due to account billing/spending. No merge/deployment performed.
>>>>>>> origin/codex/citation-grounding-350

Last updated: 2026-10-08
=======
- PR #355: https://github.com/jravinder/hd-research-agent/pull/355; implementation `46ac39f` pushed. Awaiting review, not merged/deployed. Full Python run: 211 passed before final two review tests; final recency suite: 13 passed. Remote Actions billing blocker remains.
- Issue #354, branch `codex/paper-recency-354`: publication-date intervals for latest-paper retrieval; preserved precision and uncertainty; unknown/future backfill excluded. No corpus changes.
- Focused checks: 13 recency tests and 33 evidence retrieval tests pass. Initial red run reproduced 4 failures and 5 errors; review edge cases are covered. Evidence: `docs/evidence/paper-recency-354.md`.
- No production deployment. Citation grounding PR #351 and research-first homepage PR #353 remain separate review branches.
>>>>>>> origin/codex/paper-recency-354
=======
- PR #357: https://github.com/jravinder/hd-research-agent/pull/357; implementation `53b0d6e` pushed. Awaiting review, not merged/deployed. Local test evidence is committed; remote CI billing blocker remains.
- Issue #356; branch `codex/hybrid-retrieval-356`: combine local and semantic ranked evidence without short-circuiting local matches. Preserve distinct passages, provenance and labeled raw scores.
- Focused evidence suite: 44 pass; full Python suite: 211 pass; diff check passes. Independent review found no blockers. Evidence: `docs/evidence/hybrid-retrieval-356.md`.
- Known limits: older truncated vectors may not deduplicate against longer local passages; top results may still concentrate on one paper. No broad relevance or scientific-validity claim.
- No merge/deployment. Other readiness fixes remain in PRs #347, #349, #351, #353 and #355.
>>>>>>> origin/codex/hybrid-retrieval-356
=======
- PR #359: https://github.com/jravinder/hd-research-agent/pull/359; implementation `2e21633` pushed. Await review; no merge/deployment. Remote CI billing blocker remains.
- Issue #358; branch `codex/notebook-repro-358`: repaired actual notebook JSON tool parsing, registry allowlist and turn-limit composition. Synthetic figure prompt and reproduction claims corrected.
- 14 focused tests pass both normally and with `python3 -I`; all notebook code cells parse. Full Python suite: 214 passed. Independent review found no remaining blockers. Evidence: `docs/evidence/notebook-repro-358.md`.
- No GPU/live inference or full notebook execution verified. No production merge/deployment. Licensing and private-LAN runner portability remain open readiness gates.
>>>>>>> origin/codex/notebook-repro-358
=======
- PR #361: https://github.com/jravinder/hd-research-agent/pull/361; implementation `f3c2364` pushed. Await review, not merged/deployed; remote CI billing blocker remains.
- Issue #360; branch `codex/portable-experiment`: configurable local Ollama runner, preflight, bounded reruns and new output directories. Archived artifacts/registry unchanged.
- Final focused suite: 12 pass, including real CLI/local HTTP stub. Full suite: 211 pass before final empty-abstract/default-output adjustments; focused run covers them. Source links and mobile/desktop reproduction block verified.
- Evidence: `docs/evidence/portable-experiment-360/README.md`. Preview: http://127.0.0.1:8816/experiment-1.html.
- No actual model inference, scientific reproduction, merge or deployment claimed. Bundled empty abstract is retained as an explicit failed analysis, not sent to the model.
>>>>>>> origin/codex/portable-experiment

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
