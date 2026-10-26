# Show HN Acceptance

Audit: 2026-10-24. Whole-site scope from issue #333. Integration PR #363 is
draft, not merged or production-accepted. Local evidence is not deployment
evidence. This file supersedes historical open-item wording in old receipts.

| Requirement | Current evidence | Remaining acceptance |
| --- | --- | --- |
| Try research without an account | Research-first homepage, public saved-passage reader, native question form; homepage and reader browser tests | Exact-revision public deployment and provider-backed research answer |
| Distinguish evidence, interpretation, concepts and validation | Category-aware homepage/catalog; corrected experiment/hypothesis claims; selected dated primary-source Targets/Outlook review | Verify generated production pages at accepted revision; no claim of comprehensive scientific validation |
| Source passages, abstention, errors, waiting and clinical boundaries | Grounding/intent tests, source membership checks, full-page chat lifecycle tests, saved-passage corpus comparisons | Real hosted-provider success and refusal/error workflows on authorized preview and production; citation membership is not entailment |
| Separate analyses from design/project notes | Explicit analysis/concept/project_note categories, default analysis catalog, deep-link/browser tests | Verify deployed navigation |
| Public routes, links, artifacts and core interactions | Packaged link checks and 43-page browser inventory; focused homepage/catalog/chat/reader/Studio tests | Same checks against actual deployed revision |
| Desktop/mobile, keyboard, text and assets | 43-page access/layout baseline, mobile navigation, catalog/reader focus, real 3D rendering and drag; integrated #372 reading-level keyboard tests pass | Deployed visual/workflow acceptance; not a comprehensive accessibility certification |
| Separate refresh, cache and research execution status | Feed/indexing timestamps and failure states; isolated real Methods/Results ingestion | Verify authorized deployed refresh workflow; Actions currently cannot start because of account billing |
| External contributor can run a supported example | Portable documented localhost/model configuration, isolated outputs; two actual bounded one-paper Gemma runs including clean source/fresh environment | No fresh Kaggle/GPU or historical Llama parity claim; those are not promised by the supported local example |
| Feature branch, review, PR and production verification | Managed integration branch, draft PR #363, independent reviews and local receipts | Resolve CI billing, license, preview credentials, explicit production authorization, exact-revision deployment acceptance |
| Accurate Show HN copy; separate posting authorization | Unpublished docs/SHOW_HN_DRAFT.md with explicit limitations and posting gates | Final accepted production URL and truthful final copy; separate authorization before posting |

## Evidence Index

- `docs/evidence/integration-362/`: integration history; old next-step text is superseded.
- `docs/evidence/claims-368/`, `target-profiles-368/`, `outlook-368/`: scoped claim/source corrections.
- `docs/evidence/catalog-364/`, `public-access-369/`, `paper-reader-371/`: navigation and workflow evidence.
- `docs/evidence/targets-370/`: actual molecular rendering and failure/recovery tests.
- `docs/evidence/intent-365/`: intent matrix and protected-preview limitation.
- `docs/evidence/ingestion-366/`: isolated actual passage ingestion, not production corpus refresh.
- `docs/evidence/reproduction-360/`, `docs/evidence/notebook-repro-358.md`: reproduction scope and limits.

Issue #358 asks for structured notebook parsing and corrected verification
claims, explicitly prohibiting unevidenced GPU execution claims. Issue #360
asks for portable configuration and preserved archives with a bounded test;
the later actual-model receipts exceed its original stub-only requirement.
Do not turn optional notebook execution into a fabricated completed gate, or
silently present local tests as hosted-provider or production verification.
