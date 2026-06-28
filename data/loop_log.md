# HD Research Agent — Loop Log

---

## 2026-06-28 06:01 UTC — Run #1

### Context
Autonomous agent run #1. data/data.json last updated 2026-06-27T10:05:46 (>18 hours old). External API calls blocked by cloud proxy (PubMed, ClinicalTrials.gov, HDBuzz, Open Targets — all 403 Forbidden). No prior loop_log.md existed.

### New Signals Found
From experiment #6 (June 27, 2026) cross-referenced against hypotheses_tracker.json (last updated May 5, 2026):

1. **anle138b (emrusolmin)** — Oligomer-modifying small molecule with preclinical efficacy in two HD mouse models and cell culture (PMID 42362792, EMBO Mol Med 2026). Highest confidence new candidate at 90/100. INN name suggests active clinical development.
2. **UCHL3 inhibitor** — Novel DUB target identified in iPSC neuronal models (PMID 41578740, Brain 2026). Specifically targeting a proteostasis failure point upstream of general mHTT aggregation. Score 75/100.
3. **Lipid modulators / cholesterol regulators** — Two independent biophysical studies (PMID 42280266, 42132143) demonstrate that POPC/POPE membrane composition quantitatively controls mHTT exon-1 dimerization and membrane binding. Score 68/100.
4. **MSH3 inhibitor / somatic CAG expansion blockers** — Somatic CRISPR knockout of Msh3 in HD mice mitigates pathology (PMID 42327018, bioRxiv 2026). Addresses the root cause of earlier onset via somatic expansion. Score 72/100.

### What Was Implemented
- **data/hypotheses_tracker.json** — Added 4 new drug candidates (h006–h009). Previous tracker had 5 entries from March 2026; now 9 total with source PMIDs and structured evidence_for/evidence_against.
- **data/loop_log.md** — This file (created).
- **Branch:** auto/improve-20260628-060000
- **PR:** https://github.com/jravinder/hd-research-agent/pull/141

### Top Drug Candidates (Ranked)
| Rank | Drug | Target | Score | Stage |
|------|------|--------|-------|-------|
| 1 | anle138b (emrusolmin) | mHTT oligomers | 90 | preclinical |
| 2 | Tocilizumab | IL-6 / neuroinflammation | 80 | exploring |
| 3 | UCHL3 inhibitor (Tcid) | DUB proteostasis | 75 | concept |
| 4 | MSH3 inhibitor | somatic CAG expansion | 72 | concept |
| 5 | Metformin | mTOR / AMPK / autophagy | 72 | exploring |

### What To Try Next
- **Experiment #7:** Lipidomics + proteomics correlation study (as recommended in experiment #6 report) — map which membrane lipids deplete before mHTT aggregates form, correlate with UCHL3 activity.
- **Data refresh:** Re-run data_fetcher.py from local environment (cloud proxy blocks external APIs). Use GitHub Actions daily-update.yml for scheduled refresh.
- **anle138b clinical tracking:** Monitor ClinicalTrials.gov for emrusolmin HD trials — if one opens, that's major news.
- **MSH3 small molecule search:** Search ChEMBL for MSH3 inhibitors with CNS penetration data.

---
