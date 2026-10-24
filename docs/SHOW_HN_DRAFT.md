# Show HN Draft (#333)

**NOT READY TO POST.** Internal draft only; neither this file nor its review
authorizes publication, deployment, or submission.

## Proposed Title

Show HN: HD Research Hub - browse Huntington's disease papers and saved sections

## Proposed Builder Comment

I'm a data scientist building HD Research Hub, a research and education project
for exploring Huntington's disease literature. I'm not a doctor, and this is not
a tool for personal treatment decisions.

The workflow starts with a paper: check whether the local collection contains
full-text passages, an abstract, or only a discovery record, then inspect the
saved sections and follow the source links. The research chat is designed to
retrieve that material and answer with citations. A discovered paper is not
necessarily indexed, and an indexed paper is not necessarily available in full.

The model can misread a passage or draw an unsupported conclusion. A citation
points to a source; it does not establish that the answer faithfully represents
it. Hypothesis scores are uncalibrated model judgments, not probabilities of
clinical benefit. Saved trial-registry matches are not clinical validation, and
no match in a bounded search does not establish that no trials exist. Personal
medical-question safeguards are limited, not a guarantee.

So far, verification on the integration branch includes local automated and
browser checks, an isolated ingestion of actual Methods and Results passages,
and two bounded one-paper Gemma runs, one from a clean source archive and fresh
environment. These checks do not establish scientific accuracy, historical-model
parity, or fresh Kaggle GPU execution. Hosted-provider preview acceptance and
exact-revision production acceptance are still pending; this draft does not
describe the integration changes as deployed.

I'd welcome feedback on whether the source passages and coverage labels make it
clear what evidence an answer does and does not have.

## Posting Gates (Internal, Not Submission Copy)

Status basis: the integration branch ledger `AGENT_STATUS.md`. Recheck it before
using this draft; local test receipts are not deployment receipts.

- Resolve the license decision and inconsistent Apache/MIT statements. Do not
  describe the project as open source under a settled license before that work.
- Complete an authorized hosted-provider preview check. The recorded protected
  preview redirected synthetic personal requests, but its research request
  returned an unavailable error with no preview provider credentials configured.
- Obtain deployment authorization and verify the exact production revision,
  including the paper/section workflow and provider-backed research chat. The
  ledger records no production deployment of these integration changes.
- Resolve or explicitly disposition the GitHub Actions billing blocker and the
  remaining #333 acceptance gates. A configured daily schedule is not evidence
  of a successful refresh.
- Verify the locally repaired shared reading-level keyboard interaction (#372) on the accepted deployment.
- Confirm the public submission URL against that accepted production revision.
  No submission URL is approved by this draft. Update the comment's pending-state
  paragraph only when supported by the resulting receipts, then review the final
  title, URL, and comment together before any posting decision.

## Verification References

- `AGENT_STATUS.md`: current integration state and remaining launch gates.
- `docs/evidence/ingestion-366/`: isolated passage-ingestion evidence; not a
  production-corpus refresh.
- `docs/evidence/reproduction-360/`: bounded actual-model runs and their limits.
- `docs/evidence/intent-365/`: intent checks and provider-preview limitation.
- `docs/evidence/claims-368/`: claim corrections and UI checks; later ledger
  entries supersede its older open outlook/synthesizer items.
- `docs/evidence/paper-reader-371/`: saved-passage reader and research interaction
  regressions, including exact comparisons to a committed paper's 69 passages.

No novelty, speed, scientific efficacy, licensing, or future-delivery claim is
part of this draft.
