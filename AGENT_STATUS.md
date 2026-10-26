# Agent Status

Last updated: 2026-10-26

## Active
- Goal: whole-site Show HN readiness, not complete.
- Branch `codex/show-hn-integration-362`; draft PR #363; integration issue #362; umbrella #333.
- Work only in managed worktree `show-hn-integration`. Primary checkout has unrelated user files.
- Latest: #377 shoe inspection workspace, component closeups and visible width control. Homepage/Papers unchanged. Evidence: `docs/evidence/shoe-377/`; 47 acceptance, 4 scene and 1 copy tests pass. Local preview rebuilt; no production deployment.
- Preview: http://127.0.0.1:8817/ . Production/main untouched; no HN submission.
- #377 follow-up: restored visible concept introduction, sourced gait motivation, feature rationale and next prototype steps. "No history" does not mean no purpose or explanation. Copy and 320/390/1440px reading-flow checks pass; updated evidence `intro-*.png` in the same folder.

## Verified Locally
- #376 mobile fix: collapsed picker on valid phone loads/selection, filter changes reopen results, desktop resize restores sidebar. Compact two-row filters and disclaimer below study on phones. New failing-then-passing first-screen test (<600px title), catalog suite across eight widths, mobile screenshots in `docs/evidence/mobile-376/`. Homepage unchanged.
- #375 refinement: closer Stitch proportions with a compact neutral filter band, 250px outlined browser, Source Serif headings and IBM Plex Sans content. Homepage and shared header untouched. Catalog behavior at eight widths and shared-frame checks passed. Updated screenshots: `docs/evidence/stitch-375-refined/`.
- #375: Stitch-inspired editorial study titles, clearer selected record/actions, neutral toolbar and reduced-motion-aware hover transitions, scoped to experiment-design.css. Homepage/Papers/shared chrome unchanged. Shared-frame checks at 320/390/1440 and catalog browser tests passed; screenshots in `docs/evidence/stitch-375/`.
- #374: removed cream shared surfaces in favor of white/neutral gray; body/header color assertions and shared frame/chat-reader checks pass at 320/390/1440. Screenshots: `docs/evidence/neutral-374/`. Local preview rebuilt; not production.
- #373: 446 Python tests; shared frame and chat-to-Papers reader at 320/390/1440; homepage, catalog, Studio, navigation, reading-level, chat, 25 experiments and links passed. Broad audit hit Targets' 8s load limit twice; standalone load measured 9.291s. No full audit pass claimed for #373.
- Final #372 pass: 446 Python tests; 43 packaged pages at 390/1440; reading-level keyboard, ten mobile-nav regressions, homepage/chat workflows and links. Evidence: `docs/evidence/reading-level-372/`.
- Reader: all 69 saved passages for PMID 41770933 match corpus at 320/390/1440; error/retry/empty/escaping/focus.
- Targets: five real structures render, drag and recover from injected failures; five profiles cite selected primary studies.
- Ingestion: isolated actual PMID 41639620 / PMC12964631 Methods/Results retrieval. Not a production corpus refresh.
- Reproduction: two actual bounded one-paper Gemma runs, including clean source/fresh environment. Local example works.
- Fresh Kaggle GPU execution and historical Llama parity remain unverified; public reproduction instructions explicitly limit their claims.
- Intent matrix and synthetic preview redirects verified; provider-backed research answer acceptance is still pending.

## Remaining Gates
- Local #372 checks complete. Remaining whole-site acceptance: `docs/SHOW_HN_ACCEPTANCE.md`.
- License decision: README Apache 2.0 versus MIT page statements; no root grant added without owner choice.
- Preview provider credential authorization: preview has no configured provider variables. Do not copy production secrets.
- Actions billing: run 40077638973 at `4e17e87` never started; Vercel built that preview. Revalidate before release.
- Explicit production merge/deploy authorization and exact-revision deployed routes, artifacts and realistic research-chat acceptance.
- Reproduction gate uses the supported bounded local example. #358 requires honest notebook limits, not a GPU run; fresh Kaggle execution remains unverified and must not be claimed.
- Show HN title/comment remain unpublished in `docs/SHOW_HN_DRAFT.md`; posting requires separate authorization.

## Evidence
- `docs/evidence/paper-reader-371/`, `target-profiles-368/`, `targets-370/`, `public-access-369/`.
- `docs/evidence/reproduction-360/`, `ingestion-366/`, `intent-365/`, `claims-368/`, `outlook-368/`, `catalog-364/`.
- Historical integration receipts: `docs/evidence/integration-362/HANDOFF_HISTORY_2026-10-24.md` (superseded status, not current gates).
- Preserve archived `data/` and unrelated work. Tests/screenshots do not establish scientific or clinical validity.
