# Agent Status

Last updated: 2026-10-24

## Active Integration
- Goal: whole-site Show HN readiness; not complete.
- Issue #362; draft PR #363; branch `codex/show-hn-integration-362`; managed worktree `show-hn-integration`. Integration code/evidence pushed as `936ac54`.
- Locally combined PRs #347, #349, #351, #353 (includes #326), #355, #357, #359 and #361. Original PRs and main remain unchanged.
- Selective reconciliation of earlier drafts #339/#340 complete: filter reopening, packaged/mobile checks, trial-date/drug-name safeguards, evidence provenance and corpus reservation without reverting newer design/rank fusion. Independent review found no actionable issues.
- Combined checks pass: 327 discovered Python tests, exact CI Python script loop, 44 shoe checks, 25-page mobile/desktop layout, research workspace, homepage, chat rendering, mobile navigation, freshness and packaged links.
- Evidence: `docs/evidence/integration-362/`. Original source PR evidence remains intact. Layout assertion scoped to experiment navigation after combined EXP-009 legitimately introduced a second publication-record link.
- Licensing clarification requested from user: README Apache 2.0 vs page MIT claims; no root grant added without a decision.
- GitHub Actions billing blocker remains. No production merge/deployment or HN submission performed.

## Next
- Issue #368 on integration PR #363: README claims, EXP1/2/3/4/7/8 model-score/causal language and exact variants, hypotheses registry status, and truthful chat waiting state corrected. Trial lookup separates failures/partial results from absence, checks cache identity, retains capped evidence and preserves unknown legacy dates. Final 424 Python tests, registry/chat browser checks, 25-page mobile/desktop layout and packaged links pass. Evidence: `docs/evidence/claims-368/`. Outlook primary-source review and evidence-synthesizer independence semantics remain open; archived scientific data unchanged. Not production deployed.
- Issue #367 preview fix verified at exact revision `a8f432f`: Vercel READY and authenticated methodology HEAD 200. Narrow upload allowlist plus filtered-context regression; 40 site checks pass. Preview is protected, production untouched.
- Issue #365 implemented as `a09b7b1`: 350 Python tests pass; matrix 75/77 with two documented conservative false positives. Exact-head protected preview READY; two synthetic personal requests redirect. Research request reaches generic unavailable error: `vercel env ls preview` reports no variables, so no hosted-provider credentials. Provider-backed preview acceptance remains open; do not copy production secrets without approval. Evidence: `docs/evidence/intent-365/`.
- Pipeline task #366 implemented: daily discovery -> bounded 20-paper passage indexing -> generation, explicit KB staging, preserved cached evidence, partial/error status and separate content timestamp. Clean-runner retry rotation and provenance recovery review fixes included. Final 395 tests pass, packaged homepage/browser/link checks pass. Live isolated PMID 41639620 / PMC12964631 proof retrieved actual Methods and Results without model calls; production corpus unchanged. Evidence: `docs/evidence/ingestion-366/`. Draft PR only; not production deployed.
- Issue #364 implemented on PR #363: explicit analysis/concept/project_note categories, analysis-first catalog, category-aware homepage and chat sources, preserved record deep links. 343 Python tests and packaged catalog/home/chat/25-page layout checks pass. Independent review findings fixed (conflicting-search deep links and publishing guidance). Evidence: `docs/evidence/catalog-364/`.
- Draft PR #363 is open with local verification evidence; main untouched. Preview: http://127.0.0.1:8817/ . Clarify whether user's "Approved" means license, deployment or both before either action.
- Then address remaining #333 gates: intent boundaries, ingestion-to-passage coverage, actual model/GPU reproduction, licensing and deployed exact-revision workflows.
- Preserve archived scientific artifacts and unrelated primary-checkout files. Do not treat a test fixture or screenshot as live research validation.
