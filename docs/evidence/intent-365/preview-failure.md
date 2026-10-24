# Integration preview failure

Read-only Vercel inspection on 2026-10-24 identified a separate integration regression, tracked as issue #367.

```text
Deployment: hd-research-agent-mj9aumtsh-red-personal-projects.vercel.app
Branch: codex/show-hn-integration-362
Commit: 38d10bb
Found .vercelignore
Removed 251 ignored files defined in .vercelignore
File "/vercel/path0/scripts/prepare_vercel_static.py", line 86, in main
copy_file(ROOT / "docs/METHODOLOGY_LIMITATIONS.md", PUBLIC / "docs/METHODOLOGY_LIMITATIONS.md")
FileNotFoundError: '/vercel/path0/docs/METHODOLOGY_LIMITATIONS.md'
Command "python3 scripts/prepare_vercel_static.py" exited with 1
```

The local package test had the full checkout; Vercel's upload removed `docs/`. Required public-document inclusion must be verified in an upload-filtered context. This is separate from the GitHub Actions billing failure, which prevented test job 120800193055 from starting.

Fix: allow the parent directory, exclude its children by default, and allow only `docs/METHODOLOGY_LIMITATIONS.md`. The filtered-context regression reproduced the original FileNotFoundError before the fix, then packaged the required file and passed link validation while keeping private/nested docs and stale public output excluded. Installed Vercel `ignore@4.0.6` confirmed these patterns' inclusion/exclusion behavior.

`python3 tests/test_site_checks.py`: 40 tests passed. `git diff --check`: passed. Exact-head preview verification is still required after push.
