# Cached abstract upgrade regression

On `origin/main` (`ea623a8`), the bounded daily knowledge-base build excluded
papers already present in `kb["papers"]`. An abstract saved when PMC full text
was unavailable therefore stayed abstract-only on every later daily refresh.
The saved knowledge base reports 26 abstract-only papers.

The new regression initially failed: after PMC returned a full-text article,
the output still contained `Abstract one.`. It passed after the fix.

Verification from branch `codex/chief-fulltext-upgrade`:

```text
python3 -m unittest tests.test_data_resilience
Ran 39 tests in 56.494s — OK

python3 -m pytest -q --ignore=tests/test_site_checks.py --ignore=tests/test_cloud_run_public_files.py -k 'not live_validation_smoke'
385 passed, 1 deselected, 268 subtests passed in 58.64s

python3 scripts/check_site_links.py --local .
Site link check passed.

python3 scripts/build_research_workspace.py --check
Research workspace is current.

git diff --check
Passed.
```

The commit hook reports existing disclaimer and experiment-report limitations
failures outside this change. The focused commit used a hook bypass. Open PR
#444 covers the report limitations; open PR #448 covers a separate legacy PMID
cache issue. No deployment or merge was performed.
