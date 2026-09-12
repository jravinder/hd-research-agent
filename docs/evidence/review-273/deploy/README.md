# PR #274 Production Deployment

Verified: 2026-09-12 23:31-23:34 UTC.

- PR: https://github.com/jravinder/hd-research-agent/pull/274
- Issue: https://github.com/jravinder/hd-research-agent/issues/273
- Merge: `b9357382aa73366fe611f701c9904573847e4c83`, 23:30:08 UTC.
- Method: normal merge using expected head `8dca3fa`; no admin bypass, force push,
  branch deletion, or protection changes.
- Live site: https://hdresearch.xyz
- This docs-only receipt is on the handoff branch; it is not another production release.

## Verification

```bash
curl -fsS -D - https://hdresearch.xyz/version.json
curl -sSI https://hdresearch.xyz/experiment-2.html
python3 scripts/check_site_links.py --base-url https://hdresearch.xyz --source-root . --expected-revision b9357382aa73366fe611f701c9904573847e4c83 --retries 30 --retry-delay 10 --timeout 10
curl -sS -i https://hdresearch.xyz/api/chat -H 'Content-Type: application/json' --data '{"image_b64":"not-base64"}'
pip-audit -r requirements.txt --progress-spinner off
```

- `version.json`: HTTP 200, exact merge revision; [response](version.json).
- Experiment #2 HEAD: HTTP 200.
- Smoke: passed [43 published routes](routes.txt), including pages, images, PDF,
  JavaScript, CSS, and four runtime JSON dependencies. Both APIs passed OPTIONS
  and empty-JSON POST validation. Revision checked before and after all probes.
  [Output](hd-pr274-production-smoke.txt).
- Invalid image POST: HTTP 400 with generic JSON error, no inference requested.
  [Response](invalid-image-response.json).
- Main [Tests](https://github.com/jravinder/hd-research-agent/actions/runs/34725574367):
  passed in 1m15s, including all test scripts and source/packaged link validation.
- Main [Site Smoke Check](https://github.com/jravinder/hd-research-agent/actions/runs/34725574336):
  passed in 1m7s, pinned to the merge revision.
- Dependency audit: no known vulnerabilities.
- Live chat renderer escaped a synthetic HTML string while preserving its PMID link.

## Visual Evidence

- [Experiment 2 desktop](deploy-274-experiment-2-desktop.png): 1440x1000, HTTP 200,
  514ms load, correct heading/content, no page-width overflow.
- [Experiment 2 mobile](deploy-274-experiment-2-mobile.png): 390x844, page width 390.
- [Experiment 11 mobile](deploy-274-experiment-11-mobile.png): HTTP 200, 310ms load.
- Chat mobile: HTTP 200 and page width 390 at a 390px viewport.

## Remaining Items

- Experiment 11 has an existing report-filename link that expands mobile page width
  from 390 to 401px. Tracked separately in [#275](https://github.com/jravinder/hd-research-agent/issues/275).
  Its HTML and shared CSS/JS were unchanged by this release.
- Browser console showed the existing Tailwind CDN warning and a Google Analytics
  SSL request error. No application-script exception was observed.
- CI warns about older action versions running under Node 24; all jobs passed.
- Gemini credential rotation/revocation remains necessary after confirming consumers;
  this release did not rotate secrets. No compromise is asserted.
- The next scheduled daily refresh still needs confirmation of its new dispatch/merge
  flow. Superseded PR #266 was already closed when checked.

Verdict: deployment and route/API validation passed; the unrelated cosmetic follow-up
and credential-rotation task remain explicit above.
