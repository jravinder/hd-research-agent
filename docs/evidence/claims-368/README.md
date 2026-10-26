# Public claim reconciliation

Issue #368, integration draft PR #363. This pass compares presentation with
repository evidence; it is not a clinical or systematic literature review.

## Confirmed mismatches

| Surface | Evidence mismatch | Correction scope |
| --- | --- | --- |
| README | Kaggle execution and full-pipeline reproduction promised despite unverified GPU execution; unsupported per-agent cadence and timing claims | Current feature and verification limits; historical narrative linked separately |
| Methodology | "100% on current data" citation assurance and independent clinical corroboration exceed identifier/search checks | Identifier validity separated from claim support; registry matches separated from efficacy and independence |
| EXP-007/008 | 85 is a model synthesis field, not a calibrated probability; proposed causality presented as established | Headline, score, metadata and conclusion corrections |
| EXP-004 | Another AI summary described as confirmation despite its own unvalidated label | Additional synthesis, not validation |
| EXP-001/002/003/004 | Model judgments displayed as confidence scores with probability-like bars | Explicit uncalibrated model-score presentation |
| EXP-003/004 variants | Page numbers alone can identify the wrong run; model-size/superiority and aggregate counts exceed the linked artifacts | Match exact registry `page` binding, preserve Gemma 95/92/88 scores and V2 rankings, remove unsupported comparison claims and disclose truncation/parse failures |
| Hypotheses | Trial search matches called clinical validation/repurposing readiness; empty results imply no trials exist | Bounded registry-match wording and explicit error/cache states |
| Trial search code | HTTP/parse errors collapse to an empty list | Preserve the distinction between failed and successful empty searches |
| Trial cache and timestamps | Reused IDs can inherit another drug's trials; truncation can erase evidence; legacy/null timestamps can imply success | Match drug/search identity, retain compatible evidence on incomplete responses, preserve unknown dates |
| Chat waiting state | Elapsed-time guesses claim actual backend tool/search/composition progress | Truthful pending-request states |

Archived reports, model outputs and scientific result hashes remain unchanged.
Corrections to presentation do not validate the underlying hypotheses.

## Still open

- `outlook.html` contains treatment claims and dated predictions needing a
  primary-source review. Its opinion label does not verify those claims.
- `src/evidence_synthesizer.py` and saved evidence briefs use "independent axes"
  for heuristic signal counts. Those generated/archive semantics need their
  own provenance review; they are not current HTML display fields.
- Actual model/GPU reproduction, licensing, provider-backed preview checks,
  exact-revision production acceptance and final Show HN copy remain open.

## Verification

- Trial-registry checks use synthetic HTTP responses, not live clinical claims.
  Regression cases cover HTTP/parse failure, successful empty searches, partial
  aliases, server truncation, drug/search identity changes, both retained-row
  caps, legacy dates, and atomic-write failure. Raw saved data is unchanged.
- `tests/test_hypotheses_claims.cjs` passed desktop/mobile browser fixtures for
  legacy/null dates, coverage, partial/error/cached states, bounded absence,
  malformed rows, escaping, and filters. Screenshots use the saved legacy data,
  not synthetic trial findings presented as live results.
- `tests/test_chat_waiting.js` and its `--browser` mode passed neutral pending
  text through 120 simulated seconds and timer removal. This is not a measured
  model latency test.
- Packaged `tests/test_experiment_layout.cjs` passed all 25 pages at 390 and
  1440 pixels after final variant corrections. EXP-008's score table was also
  inspected at 320 pixels and no longer needs horizontal scrolling.
- Packaged local link validation and diff whitespace checks passed. New
  waiting-state and hypotheses browser checks are included in `tests.yml`.

Screenshots in this directory include EXP-003's exact variant, EXP-007/008
outcomes and scores, and the saved registry display. Final Python suite result
is 424 passed in 96.553 seconds (`python3 -m unittest discover -s tests -p
'test_*.py'`). Independent re-review found no unresolved bugs in the targeted
cache-retention and legacy-date findings. No production deployment is claimed.
