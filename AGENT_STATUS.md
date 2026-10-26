# Agent Status

Last updated: 2026-10-26

## Active
- Issue #378: microbot drug-delivery concept requested for publication and LinkedIn.
- Branch `codex/microbot-delivery-378`, based on production main `95f6ee6`.
- Draft PR #379: https://github.com/jravinder/hd-research-agent/pull/379
- This branch excludes the unfinished redesign in draft PR #363.
- Preview: http://127.0.0.1:8824/microbot-delivery.html

## Verified
- 204 Python tests, packaged links, workspace freshness and dependency audit pass.
- Playwright 320/390/1440px: responsive assets, content, no overflow/page errors.
- Scientific wording distinguishes in-vitro release, animal navigation and direct
  surgical access. No completed experiment or clinical benefit is claimed.
- Screenshots and receipt: `docs/evidence/microbot-378/`.

## Next
- Restore GitHub Actions execution, then require passing exact-head Tests/Vercel
  before merging and verifying production. Candidate run40277623013 never
  started: confirmed account payment/spending-limit restriction. Vercel preview
  built successfully for dd12927. Do not bypass CI.
- Get earlier LinkedIn post URL and comment-versus-new-post intent. Draft in
  `docs/MICROBOT_LINKEDIN_DRAFT.md`; do not send until the destination and live
  concept URL are verified. Nothing posted or released to production yet.
