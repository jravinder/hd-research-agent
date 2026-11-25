# Cached full-text preservation regression

On `origin/main`, the saved `data/knowledge_base.json` contains 1,526 chunks with numeric PubMed IDs and 45 with string IDs. Thirty chunk PMIDs have no matching `papers` metadata. The refresh compares those numeric IDs with string IDs from `data/corpus.json`.

The new fixture models a numeric full-text chunk without metadata and an unavailable PMC download. Before the fix, it failed with `['Cached results.', 'Abstract one.']` rather than the single cached full-text passage. After the fix, it passes and retains the `PMC1` metadata.

Verification commands and results:

```text
python3 -m unittest tests.test_data_resilience
Ran 38 tests in 57.895s — OK

python3 -m pytest -q --ignore=tests/test_site_checks.py --ignore=tests/test_cloud_run_public_files.py -k 'not live_validation_smoke'
384 passed, 1 deselected, 268 subtests passed

python3 scripts/check_site_links.py --local .
Site link check passed.

python3 scripts/build_research_workspace.py --check
Research workspace is current.

git diff --check
Passed.
```

The unfiltered Python run had 395 passes; the other failures were socket-binding tests blocked by this sandbox (`PermissionError`) and one live PubMed smoke check. The repository commit hook also fails on existing disclaimer pages and experiment reports outside this change; open PR #444 covers the report limitations.
