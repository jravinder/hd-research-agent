# AGENT_STATUS.md

## Active

- Main commit: `2375d8938730fad73aa2e35c24202b40bc18e9b4`
- Merged PR: https://github.com/jravinder/hd-research-agent/pull/133
- Production deploy: `dpl_23VNojPa1LdXJFn2AMeGofSdDauq`

## Last Verified

- `https://hdresearch.xyz/experiment-2.html` returns `HTTP/2 200`.
- `https://hdresearch.xyz/api/chat` answers `OPTIONS` with `HTTP/2 200`.
- `python3 scripts/check_site_links.py --base-url https://hdresearch.xyz --retries 1` passed.
- Local source and generated `public/` link checks passed before merge.

## Notes

- Root cause: GitHub `main` had been force-updated to `c00e39e` and only contained `index.html`, `data/data.json`, and `data/preprints.json`. The production homepage loaded, but linked pages were absent.
- Live production was repaired manually first, then PR #133 merged and produced the Git-backed production deploy.
- PR #133 was large because it restored missing site/app files on top of the true remote `main`; the smoke-check change itself was small.

## Next Step

- Watch the scheduled `Site Smoke Check` workflow. If it fails, start with `scripts/check_site_links.py`.
