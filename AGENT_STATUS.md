# AGENT_STATUS.md

## Active

- Branch: `codex/restore-site-pages-smoke`
- Draft PR: https://github.com/jravinder/hd-research-agent/pull/133
- Production deploy: `dpl_GboFAZVGDZdNVcNTeG8GdnxrhYRd`

## Last Verified

- `https://hdresearch.xyz/experiment-2.html` returns `HTTP/2 200`.
- `https://hdresearch.xyz/api/chat` answers `OPTIONS` with `HTTP/2 200`.
- `python3 scripts/check_site_links.py --base-url https://hdresearch.xyz --retries 1` passed.
- Local source and generated `public/` link checks passed.

## Notes

- Root cause: GitHub `main` had been force-updated to `c00e39e` and only contained `index.html`, `data/data.json`, and `data/preprints.json`. The production homepage loaded, but linked pages were absent.
- Live production was repaired from this branch before the PR was opened.
- PR #133 is large because it restores missing site/app files on top of the true remote `main`; the smoke-check change itself is small.

## Next Step

- Review and merge PR #133 so future Git-backed Vercel deploys keep the restored pages and smoke checks.
