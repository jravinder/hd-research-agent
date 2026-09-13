# Agent Status

Last updated: 2026-09-13

## Current State
- Workspace [PR #278](https://github.com/jravinder/hd-research-agent/pull/278) merged;
  production revision `28487c4` and complete route smoke passed.
- Active: `codex/chat-completion-20260913`, issue [#279](https://github.com/jravinder/hd-research-agent/issues/279), fleet:in-progress.
- Scope: evidence-first Research Workspace, publication gate, contextual chat,
  full-text fallback and later saved experiment retrieval.
- Receipt and screenshots: [workspace-277](docs/evidence/workspace-277/README.md).
- Workspace: 200 tests + 188 subtests and PR CI passed; production mobile/desktop
  verified. Hosted smoke caught incomplete/drafting answers; #279 fixes these.
- Follow-up: final suite 212 tests + 192 subtests passed, including 12 new regressions.
  Five browser runs passed after fixing a post-merge URL assertion race.
- Primary checkout and unrelated local artifacts were left untouched.

## Next Agent Should
1. Read #279 and its PR; require exact-head Tests and Vercel checks before merging.
2. Verify production `version.json` matches the merge SHA and run
   `scripts/check_site_links.py --base-url https://hdresearch.xyz --source-root . --expected-revision <merge-sha>`.
3. Require complete, source-backed, disclaimer-bearing hosted answers on both turns.
4. Publication edits: review artifacts, update explicit source hashes, then run
   `python3 src/build_site.py --no-deploy`; never auto-approve source hashes.

## Known Risks
- Gemini credential rotation from #273 remains required; consumers need inventory.
- Partial reports are labeled, not scientifically validated. EXP-011 is unbuilt.
- #275 tracks the pre-existing mobile filename overflow on the bespoke EXP-011 page.
- #222's broader roadmap is not completed by this bounded workspace upgrade.
- Older experiment PRs (#262, #268, #270, #271) need registry entries and reviewed
  source hashes after rebase; do not bypass the publication gate to land them.
