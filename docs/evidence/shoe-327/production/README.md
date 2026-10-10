# Production release: 2026-10-10

PR #328 merged as `1b6a35cbdcc2f1c4c787c6e498414d9240c650db`.
URL: https://hdresearch.xyz/experiment-11.html

Verified in this release session:

```sh
python3 scripts/check_site_links.py --base-url https://hdresearch.xyz --source-root . --expected-revision 1b6a35cbdcc2f1c4c787c6e498414d9240c650db --retries 12 --retry-delay 10
PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright node docs/evidence/shoe-327/release-smoke.cjs
curl -sI --max-time 15 https://hdresearch.xyz/experiment-11.html
```

All passed. HTTP 200; exact revision checked before/after route/API probes. Live browser checks at 390px and 1440px verified the scene, changed pixels for exploded view, closed/open model disclosure, width output and no uncaught page errors. Screenshots were visually inspected. Raw browser results are in `verification.json`.

Pre-merge CI passed at `f06f6d7`; previous source and packaged browser suites each passed 44 checks, with 194 Python tests, 3 lifecycle checks and 1 copy check.

These files are a post-merge documentation receipt, not a new production code change.
