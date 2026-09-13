# Agent Status

Last updated: 2026-09-13

## Current State
- Branch: `codex/evidence-workspace-20260913`, based on deployed `b935738`.
- Issue: [#277](https://github.com/jravinder/hd-research-agent/issues/277), fleet:in-progress.
- Scope: evidence-first Research Workspace, publication gate, contextual chat,
  full-text fallback and later saved experiment retrieval.
- Receipt and screenshots: [workspace-277](docs/evidence/workspace-277/README.md).
- Local checks: final suite 200 tests + 188 subtests; 9 offline chat-render checks.
  Chromium mobile/desktop, source/public packaging and
  dependency audit passed. Not merged or deployed yet.
- Primary checkout and unrelated local artifacts were left untouched.

## Next Agent Should
1. Read #277 and its PR; require exact-head Tests and Vercel checks before merging.
2. Verify production `version.json` matches the merge SHA and run
   `scripts/check_site_links.py --base-url https://hdresearch.xyz --source-root . --expected-revision <merge-sha>`.
3. Confirm workspace selection/source links and a hosted chat follow-up on production.
4. Publication edits: review artifacts, update explicit source hashes, then run
   `python3 src/build_site.py --no-deploy`; never auto-approve source hashes.

## Known Risks
- Gemini credential rotation from #273 remains required; consumers need inventory.
- Partial reports are labeled, not scientifically validated. EXP-011 is unbuilt.
- #275 tracks the pre-existing mobile filename overflow on the bespoke EXP-011 page.
- #222's broader roadmap is not completed by this bounded workspace upgrade.
- Older experiment PRs (#262, #268, #270, #271) need registry entries and reviewed
  source hashes after rebase; do not bypass the publication gate to land them.
