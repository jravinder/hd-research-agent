# Molecular viewer repair (#370)

Verified October 24, 2026 on the integration branch, locally. Not a production
deployment or a scientific validation of these targets.

## Failure and repair

The original page hardcoded AlphaFold v4 files and emitted five unhandled
`Invalid data cell` errors. The legacy endpoint did not supply usable structure
data in the observed requests (the main terminal check returned HTTP 403).
The repaired page resolves the current file through AlphaFold's prediction API,
checks the accession and source URL, verifies successful responses, and uses the
viewer's mmCIF format. The live acceptance run resolved all five models to v6.

PDBe Molstar 3.1.0 starts an asynchronous load from `render()` without awaiting
that load. The page observes the per-instance loading promise. A fulfilled load
alone is not sufficient: malformed mmCIF was independently observed producing
a one-element structure with absent coordinate columns defaulted to zero.
Readiness now requires atoms and defined, finite parsed coordinate columns.

Failures have visible status, source links and retry controls. Attempts use
separate mounts and generation guards so late completion cannot overwrite a
retry. Failed/stale instances are disposed; object URLs are revoked on settlement.

## Checks

- Five actual structures at 320, 390 and 1440 pixels: populated canvases,
  more than 500 colored pixels each, no document overflow, drag changes pixels.
- Live injected API 503, HTML response, malformed mmCIF and unavailable viewer
  library: visible error states and no unhandled browser errors.
- API, HTML and malformed-data retries recover to populated canvases. When the
  viewer library is missing, Retry reloads the page; recovery after the library
  becomes reachable was also verified in the final live failure-only run.
- Offline lifecycle cases: timeout/retry/late completion, missing load,
  zero atoms and absent coordinates. Stale disposal is explicitly asserted.
- Independent source review found no blocking regression; its disposal-test
  gap was addressed and the offline test rerun successfully.

`pixels.json` records all 15 canvas counts and resolved model URLs. PNGs record
rendered models and failure states. These are predicted structures, not evidence
of drug binding, therapeutic efficacy, or clinical safety.

Run offline CI coverage with `node tests/test_target_structures.cjs`; use `--live`
for network-dependent release acceptance. Set `PLAYWRIGHT_MODULE` as required by
the local environment. Live checks are deliberately separate from offline CI.
