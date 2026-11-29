# Preprint scan gap regression

- Base: `origin/main` at `4cf6bc8`.
- Before fix: `python3 -m unittest tests.test_preprint_gap_recovery -v` failed: `AssertionError: 0 != 1`; the query window started only 30 days ago after a 45-day gap.
- After fix: `python3 -m pytest -q tests/test_preprint_gap_recovery.py tests/test_r6_fixes.py tests/test_r8_fixes.py tests/test_round10_regressions.py tests/test_hd_relevance.py` returned `23 passed, 3 subtests passed`.
- `python3 -m py_compile src/agents/preprint_scout.py tests/test_preprint_gap_recovery.py` and `git diff --check` passed.
- A broader `tests.test_data_resilience` run was interrupted in an unrelated knowledge-base test that attempted a slow live PMC request. No result is claimed for that suite.
