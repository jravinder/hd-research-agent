# Saved passage reader and research interaction fixes

Issue #371, integration PR #363, 2026-10-24. No production deployment.

Final integrated results: 446 Python tests pass; 43 packaged pages pass at
390/1440; packaged homepage, reader and catalog browser tests pass; full chat
with real shared.js passes success/error/retry and focus checks. Packaged links,
whitespace checks and unchanged archived-data checks pass. An earlier combined
run exposed a stale chat test harness; it was repaired before this final run.

## Reader

The homepage's existing passage disclosure retains its short static excerpt.
An explicit button loads the already-public knowledge base on demand. A native
selector exposes each nonempty saved passage for that PMID, with its recorded
section and complete saved text. This does not claim complete paper coverage.
No model call, new service or archived-data modification is involved.

The browser regression failed before implementation (missing reader button).
It checks loading only on request, HTTP failure and retry, empty results,
safe text rendering, keyboard focus, section selection and mobile overflow.
It also compares all 69 actual saved passages for PMID 41770933 byte-for-byte
with the committed corpus at 320, 390 and 1440 pixels. `reader-*.png` shows that
real corpus; `fixture-reader-*.png` contains explicitly synthetic test text.

Commands:

```sh
PLAYWRIGHT_MODULE=/path/to/playwright HOME_STATIC_ROOT=public EVIDENCE_DIR=docs/evidence/paper-reader-371 node tests/test_paper_reader.cjs
PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_home_workspace.cjs
```

## Related workflow checks

- Exact bare/PMID-prefixed identifiers now retrieve matching local evidence,
  normalize leading zeroes and do not use semantic similarity. Mixed queries
  keep the existing retrieval behavior. Focused evidence tests cover the change.
- Selecting a catalog record keeps focus on its detail panel at desktop and
  mobile widths. A keyboard regression reproduced the prior desktop focus loss.
- Chat requests use a central pending guard, including suggestion buttons.
  Regression tests reproduced overlapping requests before the fix. Completion
  and errors use a concise polite status, separate from the elapsed timer.

DOM keyboard and announcement contracts are tested, not actual screen-reader
speech. Local and fixture tests do not prove provider-backed preview or deployed
production acceptance. The shared reading-level listbox remains tracked in #372.
