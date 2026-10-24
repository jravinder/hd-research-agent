# Combined integration evidence

Local integration for issue #362, 2026-10-24. Not a production deployment or scientific rerun.

## Scope

- PR #353 (including #326): research-first homepage.
- #347: shared experiment layout, color and spacing.
- #349: experiment claim boundaries and supporting sources.
- #351: citation grounding and source rendering.
- #355: publication date intervals and recency.
- #357: hybrid rank fusion and passage identity.
- #359: notebook parser and reproducibility fixes.
- #361: portable experiment runner.
- Selected behavior from older drafts #339/#340: filter reopening, packaged browser coverage, dated trial evidence, provenance, corpus reservation. Their older styles and ranking implementation were not substituted for the newer work.

Original PRs remain unchanged. All integration work is on `codex/show-hn-integration-362`.

## Verified locally

Browser commands use `PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright`.

- `python3 -m unittest discover -s tests -p 'test_*.py'`: 327 passed.
- Exact CI-style loop running each `tests/test_*.py` with `python3`: all files passed, exit 0. Generated timestamp changes were excluded.
- `python3 src/build_site.py --no-deploy`: passed.
- `python3 scripts/prepare_vercel_static.py`: passed.
- `python3 scripts/build_research_workspace.py --check`: current.
- `python3 scripts/check_site_links.py --local public --source-root . --skip-api`: passed.
- `RESEARCH_STATIC_ROOT=public node tests/test_research_workspace.js --browser`: passed, including collapsed-browser filter reopening.
- `EXPERIMENT_STATIC_ROOT=public node tests/test_experiment_layout.cjs`: 25 pages at 390px and 1440px, no overflow or JavaScript errors, return navigation passed.
- `SHOE_STATIC_ROOT=public node tests/test_shoe_concept.mjs --browser`: 44 passed, including rendered canvas changes, mobile framing, reduced motion and WebGL fallback.
- `HOME_STATIC_ROOT=public node tests/test_home_workspace.cjs`: passed.
- `NAV_STATIC_ROOT=public node tests/test_mobile_navigation.js --browser`: passed, including missing-script negative control.
- `node tests/test_chat_rendering.js --browser`: passed. Suite reads source; source and packaged chat HTML hashes match.
- Independent read-only retrieval review: no actionable findings; 79 focused tests passed.

`home-source/` contains 20 screenshots and a geometry record for five homepage views at four viewport widths. Root screenshots show the packaged homepage, catalog and EXP-009 at mobile/desktop widths.

## Limits

GitHub Actions did not start because of account billing/spending limits (check run 120795422731). Local passes are not remote CI success. No production merge or deployment performed.

Still open under issue #333: catalog separation of internal repository notes, whole-site scientific claims review, benign research intent boundaries, ingestion-to-passage coverage, real model/GPU reproduction, licensing decision and exact-revision live verification. Citation membership does not prove entailment. Fixture execution does not validate scientific results.
