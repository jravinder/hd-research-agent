# Research-first homepage, issue #352

Local preview: http://127.0.0.1:8815/. No production deployment claimed.

The homepage opens into indexed research. Trials, news, experiments and concepts have separate views. Coverage comes from saved passages, not discovery counts. Mobile spacing is compact around controls and consistent between records; controls retain 44px minimum targets. The header uses the shared navigation controller.

## Verification

- `python3 -m unittest discover -s tests`: 210 passed on the final renderer.

- `python3 src/build_site.py --no-deploy`: passed.
- `python3 scripts/prepare_vercel_static.py`: passed.
- `python3 -m unittest discover -s tests -p 'test_research_home.py'`: 10 passed.
- `PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright node tests/test_home_workspace.cjs`: passed.
- `PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright HOME_STATIC_ROOT=public node tests/test_home_workspace.cjs`: passed.
- `PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright NAV_STATIC_ROOT=public node tests/test_mobile_navigation.js --browser`: 10 passed, plus missing-script negative control.
- `python3 scripts/check_site_links.py --local public --source-root . --skip-api`: passed.
- `git diff --check`: passed.

Browser coverage includes search, coverage filters, pagination, back/forward, deep links, keyboard and no-JS fallback. Geometry is checked across all five views at 320/390/768/1440px. First-paper positions are 640/617/581/581px, respectively. No horizontal overflow. Full-style screenshots are in this directory; isolated browser evidence is in `../home-352/source/` and `../home-352/packaged/`.

This branch incorporates the earlier homepage-spacing PR #326 and current main. Other experiment-design and citation-grounding PRs remain separate. GitHub Actions billing prevents remote jobs from starting; local passes are not a claim of green remote CI.
