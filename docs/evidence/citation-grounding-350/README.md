# Chat Citation Provenance

Issue #350, part of whole-site readiness #333.

Text answers require retrieved paper, experiment, trial or target evidence.
Explicit paper references must belong to retrieved paper sources, not prior
conversation or model-generated experiment findings. Sources are selected after
checking citations; one slot is reserved per cited paper before the eight-source
limit. Answers with more than eight distinct cited papers fall back.

Text and vision share citation checks. Vision may describe an uploaded figure
without a paper citation; it cannot cite a paper absent from its retrieved context.
Translation must retain the same citation IDs. Invalid or errored source rows
cannot authorize a citation. The browser only links returned paper IDs.

This is evidence-membership validation, NOT entailment checking, statistical
validation, clinical validation, or proof of a paper's scientific correctness.
Title-only retrieval can establish a bibliographic reference, not support for
a substantive finding. That limitation remains part of the broader audit.

## Verification

```sh
python3 -B -m unittest discover -s tests -p 'test_chat_*.py'
python3 -B tests/test_chat_leak_backstop.py
python3 -B -m unittest discover -s tests -p test_site_checks.py
node tests/test_chat_rendering.js
node tests/test_chat_rendering.js --browser
python3 scripts/prepare_vercel_static.py
python3 scripts/check_site_links.py --local public --source-root . --skip-api
git diff --check
```

Use PLAYWRIGHT_MODULE for a Playwright installation outside this repository.
All provider calls in these tests are mocked. Browser fixtures block provider
traffic; no live model evaluation is claimed. Screenshots are explicitly labeled
synthetic and show supported versus unsupported citation rendering at 390/1440px.
They are from the local packaged chat, not production.

Independent review prompted grouped-citation handling, malformed-record checks,
non-paper source-kind rejection and translation citation preservation. Final
review found no concrete residual issue in this scoped implementation.

GitHub Actions currently cannot start due to account billing/spending limits.
Local passing checks are not a remote-CI success. No merge/deploy performed.
