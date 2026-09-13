# Research Workspace Upgrade

Issue: [#277](https://github.com/jravinder/hd-research-agent/issues/277)
Branch: `codex/evidence-workspace-20260913`, based on production `b935738`.
Status: PR #278 merged as `28487c49f5a9a3dd12a94a06a4c585c3cfa87ea8`.
The initial hosted quality check caught incomplete output; #279/#280 fixed it.
Final release `e2859c2` passed exact-revision routes, CI and the strict hosted
two-turn check. See the [completion receipt](../chat-completion-279.md).

## Scope
- Searchable experiment browser with deep links, run-type filters, study details,
  source artifacts, contextual chat handoff, empty and retry states.
- Canonical publication registry drives catalog, activity, workspace and retrieval.
  Explicit source hashes, dates and publication state gate packaging. The homepage
  catalog and generated workspace must match the registry before publication.
- Bounded user/assistant history reaches both inference providers through tool
  selection, synthesis, fallback and current-image analysis. Prior answers are
  untrusted context; uploaded images are not retained.
- Full-text local fallback, normalized PMID deduplication, recovered titles,
  explicit passage provenance and saved later-experiment retrieval.
- Chat source disclosures link to registry-backed reports and inspectable paper
  passages. Complete experiment tool JSON stays within 5,800 serialized characters;
  critical limitations and omitted counts survive the model's context budget.
- Existing models, medical guardrails and normal PR-first deployment retained.

## Verification
Baseline: `python3 -m pytest -q` passed 124 tests and 101 subtests.
Final integrated run passed 200 tests and 188 subtests in 67.71 seconds.
All 9 offline chat-render checks passed, along with the chat and workspace
Chromium suites. Dependency audit reported no known vulnerabilities; actionlint
and Python compilation checks passed. Independent review found no remaining
reproducible release blocker after the source-link and tool-budget fixes.

Commands:
```sh
python3 -m pytest -q
python3 tests/test_publications.py
python3 tests/test_chat_history.py
python3 tests/test_chat_sources.py
python3 tests/test_evidence_retrieval.py
python3 src/build_site.py --no-deploy
python3 scripts/build_research_workspace.py --check
python3 scripts/check_site_links.py --local .
python3 scripts/prepare_vercel_static.py
python3 scripts/check_site_links.py --local public --source-root . --skip-api
node tests/test_chat_rendering.js
node tests/test_chat_rendering.js --browser
node tests/test_research_workspace.js --browser
python3 -m pip_audit -r requirements.txt --progress-spinner off
git diff --check
```

Browser tests use Playwright 1.60.0. Set `PLAYWRIGHT_MODULE` to the installed
package directory when it is outside this repo. CI installs it in runner temp,
not in the deployed site. All local release tests need permission to bind a
loopback test server; the legacy citation test also accesses PubMed.

Chromium checks: search, run-type filters, ordering, deep links, browser back,
empty/reset/retry states, source-link safety, model-content escaping and
320/390/1440px overflow checks. Chat checks include safe study-artifact links,
paper-section excerpts and disclosure controls. Real-data browser checks found no console errors;
the footwear diagram loaded and 320px document width was exactly 320px.

Screenshots: [desktop](desktop.png), [390px](mobile-390.png), [320px](mobile-320.png).
Production: [desktop](production-desktop.png), [390px](production-mobile-390.png),
[320px](production-mobile-320.png). Live selection, artifact links, loaded concept
image and zero horizontal overflow/console errors were verified.
The figure is an existing saved concept diagram, not a photograph of a device.

## Artifact Findings
- 11 numbered experiments, 12 published records including the Gemma variant.
- 45 readable KB papers: 15 with full text, 30 abstract-only; 1,001 distinct
  passages. The broader corpus contains 86 normalized paper identifiers.
- EXP-003 and EXP-004 have incomplete synthesis; EXP-011 is design-only/unbuilt.
- No experiment scripts without checked-in outputs were promoted to publications.
- These are artifact-consistency checks, not independent scientific validation.

## Remaining Risks
- Hosted output remains variable. #279 rejects incomplete/drafting responses and
  preserves reviewed study context as an explicit fallback; the strict live retest passed.
- Post-merge Tests exposed a timing-sensitive immediate `page.url()` assertion.
  Waiting for the expected URL passed five consecutive Chromium runs in #279.
- The previous release's Gemini credential-rotation action remains unresolved;
  no credentials were printed, rotated or revoked in this work.
- Existing tests write convergence/evidence caches. Those unrelated generated
  outputs are excluded from this change.
- Existing mobile report-link overflow issue #275 remains separately scoped.
