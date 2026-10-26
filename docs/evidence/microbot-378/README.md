# Microbot Delivery Concept

Issue #378. Isolated main-based branch `codex/microbot-delivery-378`; do not
merge the broader integration PR #363 to release this page.
Draft PR: https://github.com/jravinder/hd-research-agent/pull/379

## Scope

`microbot-delivery.html` explains the purpose, falsifiable hypothesis, delivery
barriers, two primary studies and proposed in-vitro comparison. It is a concept,
not a completed experiment or an HD treatment. A link in `research.html` makes
it discoverable without modifying the experiment registry or generated homepage.
Mobile and desktop have separately composed, locally hosted schematics.

## Verification

### Interactive Follow-up

The delivery path now has four selectable stages and two access-route modes.
Stage and route selection change the actual SVG illustration and explanatory
text, rather than generating biological predictions. Dark charcoal, coral
vessel walls, green tissue and gold payloads replace the pale schematic as the
primary view. The static source image remains the no-JavaScript fallback.

- `python3 -m unittest discover -s tests -p 'test_*.py'`: 205 pass after changes.
- `python3 tests/test_microbot_concept.py`: 5 pass; current `test-output.txt`.
- Browser command: `PLAYWRIGHT_MODULE=/path/to/playwright MICROBOT_BASE_URL=http://127.0.0.1:8824/microbot-delivery.html node tests/test_microbot_walkthrough.cjs`.
- Tests cover every route/stage at 320/390/1440px, actual SVG pixel changes,
  native Tab/Enter, previous/next boundaries, stable stage height, reduced
  motion, no-JS fallback, clipping, overflow and uncaught page errors.
- Browser output: `walkthrough-test-output.txt`; screenshots `interactive-*.png`.
- Final browser result: 9 tests pass, zero failures (32.9 seconds).
- A reproduced 320px caption-wrap shift was corrected by reserving the caption
  height. Stage copy reserves space for the longest text at each breakpoint.
- Interactive scientific wording was self-reviewed after the independent
  review agent became unavailable. The earlier static wording had passed its
  independent review. Neither review establishes biological validity.

### Initial Publication Candidate

- `python3 -m unittest discover -s tests -p 'test_*.py'`: 204 tests pass.
- `python3 tests/test_microbot_concept.py`: 4 tests pass, included above.
- Captured focused test output: `test-output.txt`.
- `python3 scripts/build_research_workspace.py --check`: current.
- `python3 scripts/prepare_vercel_static.py`: passes, including local link checks.
- `python3 -m pip_audit -r requirements.txt`: no known vulnerabilities found
  in the dependency set resolved by this audit; not a production SBOM audit.
- Playwright at 320, 390 and 1440px: HTTP 200, visible purpose/hypothesis/limits,
  correct responsive schematic, no horizontal overflow or uncaught page errors.
- Screenshots: `320.png`, `390.png`, `1440.png`.
- Social-preview image: `media/microbot-delivery/share.png`.
- Local preview: http://127.0.0.1:8824/microbot-delivery.html

## Release Hold

GitHub Tests run 40276610373 (prior integration head) did not start because
recent account payments failed or the spending limit needs increasing. The
annotation does not identify which of those two causes applies. Local checks
are not a substitute for a passing exact-head release check. Do not bypass CI.
No production release is claimed. Candidate Tests run40277623013 subsequently
confirmed the same no-start billing restriction for dd12927; Vercel Preview
succeeded. No merge or production promotion was performed.

LinkedIn draft: `docs/MICROBOT_LINKEDIN_DRAFT.md`. The earlier post URL and
comment-versus-new-post choice remain unknown. Do not post a non-live link.

## Evidence Boundaries

- Landers, DOI 10.1126/science.adx1708: in-vitro release at a clot; animal
  navigation. Do not describe this as therapeutic delivery into living HD brain.
- Loudon, PMID 40469320: sheep brain navigation after surgical access and
  preliminary tissue-response comparison, not systemic BBB crossing.
- Birolini is not used; its 2025 correction changes regional attribution and
  should be read before any future use of its findings.
