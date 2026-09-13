# Agent Status

Last updated: 2026-09-13

## Current State
- Landed: workspace [PR #278](https://github.com/jravinder/hd-research-agent/pull/278)
  and completion fix [PR #280](https://github.com/jravinder/hd-research-agent/pull/280).
- Final verified production: `e2859c2c0947911ed03ef017d1383602cbad0199`.
  Issues #277/#279 closed; no in-progress labels remain.
- Receipt branch: `codex/chat-completion-20260913` (post-deploy docs only).
- Scope: evidence-first Research Workspace, publication gate, contextual chat,
  full-text fallback and later saved experiment retrieval.
- Receipt and screenshots: [workspace-277](docs/evidence/workspace-277/README.md).
- Workspace: 200 tests + 188 subtests and PR CI passed; production mobile/desktop
  verified. Hosted smoke caught incomplete/drafting answers; #279 fixes these.
- Follow-up: final suite 212 tests + 192 subtests passed, including 12 new regressions.
  Five browser runs passed after fixing a post-merge URL assertion race.
- Final PR/post-merge Tests and Site Smoke Check passed. All 48 discovered routes
  and assets, API contracts and original experiment-2 page verified.
- Hosted two-turn check passed with complete sourced/disclaimer-bearing answers
  (36.4s/37.1s). Browser handoff safely fell back to reviewed study context.
- Primary checkout and unrelated local artifacts were left untouched.

## Next Agent Should
1. Read [completion receipt](docs/evidence/chat-completion-279.md). No release work
   remains for #277/#279; local server and review workers are stopped.
2. Address the separately tracked credential rotation with consumer inventory.
3. Publication edits: review artifacts, update explicit source hashes, then run
   `python3 src/build_site.py --no-deploy`; never auto-approve source hashes.

## Known Risks
- Gemini credential rotation from #273 remains required; consumers need inventory.
- Partial reports are labeled, not scientifically validated. EXP-011 is unbuilt.
- Hosted generations are variable and may use an explicit safe fallback.
- #275 tracks the pre-existing mobile filename overflow on the bespoke EXP-011 page.
- #222's broader roadmap is not completed by this bounded workspace upgrade.
- Older experiment PRs (#262, #268, #270, #271) need registry entries and reviewed
  source hashes after rebase; do not bypass the publication gate to land them.
