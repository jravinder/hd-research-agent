# September Review Fixes: Issue #273

Date: 2026-09-12. Branch: `codex/fix-review-findings-20260912`, base `2c1aa26`.
This receipt records pre-merge local verification. The subsequent production
deployment is documented in the [deploy receipt](deploy/README.md).

## Changes

1. Provider keys travel in headers, not URLs; clients and logs receive generic errors.
2. Chat escapes model HTML before adding controlled formatting and PMID links.
3. Public image input is bounded, validated base64 image data, never a local path.
4. Daily build/tests/link checks block release. Exact-head dispatched Tests and Vercel
   must succeed before normal PR merge. No admin bypass, force push, or branch deletion.
5. Failed source refreshes retain cached data and original freshness; valid empty
   responses remain valid. Writes are atomic. Adapted from PR #266 / `175842a` by Claude.
6. Failed PMC retrieval retains cached chunks or falls back to the abstract.
7. Failed analyses remain retryable; unseen papers precede oldest failed attempts.
8. Source, packaged output, and production checks share the published route manifest,
   including runtime JSON data. API probes require a real JSON validation error.
   A build-generated `version.json` binds smoke checks to the expected deployed SHA.
9. Experiment activity uses recorded report dates, never checkout mtimes.

The combined test run also exposed a legacy test that left a mock installed;
`test_chat_leak_backstop.py` now scopes that mock correctly.

## Verification

Final result: **124 tests and 101 subtests passed**. All 13 standalone Python
test scripts passed; after the runtime-JSON addition, the affected route/release
script passed all 36 tests again.

Full-suite output is retained in [pytest.txt](pytest.txt) and
[script-tests.txt](script-tests.txt). The final 36-test route/release rerun is in
[site-checks-final.txt](site-checks-final.txt). Tests ran in a temporary repository copy because
existing tests write convergence/evidence datasets. Those generated changes are not
part of this PR. Python 3.14.7 was used locally; CI uses Python 3.12.

```bash
python3 -m pytest -q
for t in tests/test_*.py; do python3 "$t" || exit 1; done
python3 -m compileall -q api src scripts tests
python3 src/build_site.py --no-deploy
python3 scripts/check_site_links.py --local .
python3 scripts/prepare_vercel_static.py
python3 scripts/check_site_links.py --local public --source-root . --skip-api
/tmp/hd-actionlint.CjH0x4/actionlint .github/workflows/daily-update.yml .github/workflows/site-smoke.yml .github/workflows/tests.yml
PLAYWRIGHT_MODULE=/Users/red/.agents/skills/gstack/node_modules/playwright node tests/test_chat_rendering.js --browser
pip-audit -r requirements.txt --progress-spinner off
git diff --check
```

- New regression suites were observed failing before their respective fixes.
- Chromium: no model HTML execution or injected image nodes; citations and bold
  formatting preserved. See [chromium.txt](chromium.txt).
- Dependency audit: no known vulnerabilities. See [dependency-audit.txt](dependency-audit.txt).
- Workflow lint, syntax, source links, packaged output, and whitespace checks passed.
- Final independent review found a runtime-JSON coverage gap; it was added to the
  manifest with missing-file regressions before opening the PR.

## Browser Evidence

Local server: `python3 scripts/local_server.py 8791`. Desktop viewport 1440x1000;
mobile viewport 390x844. Document width matched the viewport at both sizes.

- [Desktop activity feed](review-fixes-activity-desktop.png)
- [Mobile activity feed](review-fixes-activity-mobile.png)
- [Mobile chat with escaped synthetic HTML](review-fixes-chat-mobile.png)

Experiment #011 shows July 15, #010 July 2, and #009 June 29. No "published today"
claim is fabricated from a fresh checkout. Existing console noise was limited to
the Tailwind CDN warning and a Google Analytics SSL request failure.
Long escaped text initially expanded mobile width from 390 to 399 pixels. Adding
`overflow-wrap: anywhere` to chat bubbles restored 390 pixels, verified after
rendering and again at 1440 pixels on desktop.

## Remaining Release Work

- Merge only after exact-head PR checks succeed, then verify production against the
  merge SHA using `--expected-revision`; an older healthy deployment is insufficient.
- Rotate/revoke the old Gemini credential because the prior exception path could
  expose it. No compromise is asserted and no credential was rotated by this work.
- Live model generation and upstream success were not exercised by the new offline
  regressions. Empty API POST smoke requests do not trigger model inference.
- Confirm the next scheduled data refresh passes the new dispatch/merge gates.
- Close superseded PR #266 only after this replacement is merged.

GitHub's bot-event approval behavior is documented in the
[official GITHUB_TOKEN reference](https://docs.github.com/en/actions/concepts/security/github_token).
Explicit workflow dispatch avoids relying on approval-gated bot-created PR runs.
