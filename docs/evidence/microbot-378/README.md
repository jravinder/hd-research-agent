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
