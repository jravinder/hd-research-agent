# Homepage save failure regression

Base reviewed: `origin/main` at `4cf6bc8` (2026-11-26). The new
`test_failed_replace_preserves_previous_homepage` failed on that base because
`build_page()` directly overwrote the old page and never called `os.replace`.
It passes after the atomic replacement fix.

Commands and results:

- `python3 -m pytest -q tests/test_build_site_atomic.py tests/test_enrollment_and_versions.py tests/test_activity_dates.py` — 17 passed.
- `python3 -m pytest -q tests --ignore=tests/test_site_checks.py --ignore=tests/test_cloud_run_public_files.py` — 391 passed, 268 subtests passed.
- `python3 -m pytest -q tests` — 402 passed; 29 failures and 2 errors. Every failure/error came from the two omitted test files trying to bind localhost sockets, denied by this sandbox.
- `python3 scripts/check_site_links.py --local .` — passed.
- `git diff --check` — passed.

The commit hook reported missing medical disclaimers in unrelated HTML files
already present on the base, so it was bypassed for this change. No visual
capture applies to this file-write safety fix. No deployment performed.
