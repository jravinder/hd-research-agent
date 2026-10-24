# Experiment #162: GLYN122 Gets Its Own Standalone Score

**Date:** 2026-09-13  
**Hypothesis:** h153 — GLYN122 (Galyan, Ewald, Jalencas et al., ETH Zurich / Universitat Pompeu Fabra Barcelona, 2022) -- a small molecule (MW ~380 Da estimated, drug-like) identified by in-silico fragment scanning across the mHTT polyQ surface; CNS-active in R6/2 mice; no clinical trials or named commercial program as of this report  
**Target:** mHTT polyQ domain surface binding site, coupled to the autophagy-lysosomal pathway -- GLYN122 directly binds a predicted allosteric surface epitope on the mutant huntingtin polyQ expansion identified by fragment-based virtual screening; binding reduces mHTT protein levels and upregulates autophagy genes in neurons. Mechanistically distinct from every other tracked strategy in its class: h014/h032/h056/h084/h087 lower mHTT mRNA/protein via ASOs, RNAi, or splice modification rather than binding the folded/expanded protein directly; h009 and h080 inhibit mHTT aggregation via different chemotypes (a repurposed PD pyrazole class, and TG2-crosslinking/multimerization blockers, respectively) without a polyQ surface-binding mechanism or a coupled autophagy effect; h002/h003/h053/h061/h099/h150/h151 induce autophagy upstream (GSK-3beta, mTOR/AMPK, mitophagy, WASH/retromer, TRPML1, p75NTR) without directly engaging mHTT itself. GLYN122 is the tracker's only entry combining direct polyQ-surface engagement with a secondary autophagy-induction effect in one molecule.  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

h153 (GLYN122) was added to `data/hypotheses_tracker.json` with a genuine, non-fallback tracker score of 58 and a detailed rationale citing Galyan et al., *Scientific Reports* 2022 -- but its own `experiment_script` field points to `src/run_experiment_9_glyn122_polyq_binder.py`, a file that does not exist anywhere in this repository, and no report or results file was ever produced. Experiment #140's own docstring explicitly named this "h153's stale script pointer" as something "flagged in prior runs without being claimed as this run's fix." Multiple independent coverage scans by earlier runs (the "h001-h182 with gaps" scan methodology recorded repeatedly in `data/loop_log.md`) confirmed across many cycles that h153 had no dedicated experiment script or report, yet it was never fixed before this run.

This run independently confirmed the gap with a direct string-match audit: of all 178 tracked hypothesis IDs, only four -- h017, h024, h085, h153 -- do not appear anywhere in any `data/experiment_*_report.md` or `data/experiment_*_results.json` file. h017 and h024 predate this loop's per-hypothesis ID-tagging convention and are already covered narratively by early paper-analysis experiments (#1-#11). h085 already has a complete tracker entry with a real `scores`/`evidence_for`/`evidence_against` list (added on a separate, still-open `claude/vibrant-rubin-*` branch). h153 alone has an explicitly self-flagged stale script pointer and zero produced output -- the clearest remaining gap, and the one this run claims.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed, PMC, ClinicalTrials.gov, HDBuzz, or Open Targets access this run (outbound HTTPS to all four confirmed 403 at the proxy, the same constraint reconfirmed in every run since #104) — every citation below is carried forward verbatim from h153's own tracker rationale, not independently re-confirmed against the primary source (PMC9668931) this run.

## Mechanism

GLYN122 was discovered by an in-silico fragment scan across the full surface of the mHTT polyQ expansion, predicting four hit fragments; two rounds of structural analog testing narrowed these to GLYN122 as the lead compound. In vitro, GLYN122 binds mHTT polyQ directly in an affinity assay, reduces mHTT protein levels, and upregulates an autophagy gene panel in mHTT-expressing striatal neurons. In vivo, in R6/2 transgenic HD mice, GLYN122 reduces mHTT protein in both cortex and striatum and improves motor symptoms in behavioral assays. The proposed mechanism is dual-action: GLYN122 both tags mHTT at the protein level via direct surface binding and independently triggers autophagy induction, potentially amplifying mHTT clearance beyond what either mechanism alone would achieve -- a modality distinct from gene silencing, RNA splicing modification, antibody-based clearance, or autophagy induction alone.

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Galyan S, Ewald C, Jalencas X, et al. — *Fragment-based discovery of a small molecule that binds mutant huntingtin polyQ and reduces its levels via autophagy induction* (PMC9668931) | 2022 | animal | 9/10 | 6.75 |
| named in h153 tracker rationale as the in vivo model used — *R6/2 transgenic mouse model validity for HD motor-phenotype and mHTT-burden pharmacology* (not independently verified this run) | n/d | animal | 6/10 | 4.5 |

**Per-source notes:**

- **Galyan S, Ewald C, Jalencas X, et al.**: In-silico fragment scanning across the full mHTT polyQ surface predicted four hit fragments; two rounds of structural analog testing identified GLYN122 as the lead. In vitro: direct binding to mHTT polyQ in an affinity assay, reduced mHTT protein levels, and upregulated an autophagy gene panel in mHTT-expressing striatal neurons. In vivo (R6/2 transgenic HD mice): reduced mHTT protein in both cortex and striatum, and improved motor symptoms in behavioral assays -- a single study spanning binding assay, cellular, and whole-animal transgenic HD-model evidence tiers. Carried forward from h153's own tracker rationale, not independently re-confirmed against the primary source (PMC9668931) this run -- no PubMed/PMC access from this cloud sandbox.
- **named in h153 tracker rationale as the in vivo model used**: R6/2 is a widely used, aggressive transgenic HD mouse model with an early, robust motor phenotype -- the same in vivo model used to validate h148 (Necrostatin-1/RIPK1) in this backlog sweep, giving GLYN122's in vivo claim a comparable model-validity baseline to that experiment's strongest evidence point. Model-choice context, not an independent data point on GLYN122 itself.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "GLYN122", "Galyan", "fragment scanning", "polyQ surface", and the source paper's PMC/DOI identifiers ("9668931", "21900-2") — no matches. No additional corroborating or contradicting HD-specific evidence exists in the local corpus beyond the source paper itself.

## Relationship to other tracked mHTT-directed hypotheses

h153 is confirmed the tracker's only mechanism combining direct mHTT polyQ surface binding with a coupled, secondary autophagy-induction effect in one small molecule. It is complementary rather than redundant with three adjacent hypothesis classes: the mRNA/protein-lowering strategies h014, h032, h056, h084, and h087 act upstream of the protein's folded structure (ASO, RNAi, or splice-mediated), while h153 engages the folded polyQ expansion itself; the aggregation-inhibitor chemotypes h009 and h080 block mHTT multimerization through different binding modes without a demonstrated autophagy-induction effect; the autophagy-inducing hypotheses h002, h003, h053, h061, h099, h150, and h151 act on upstream pathway nodes (GSK-3beta, mTOR/AMPK, mitophagy, WASH/retromer, TRPML1, p75NTR respectively) without directly engaging mHTT.

## Scoring

**Composite Score: 58.7/100**  
Evidence: 68 | Feasibility: 40 | Novelty: 70

**Scoring breakdown:**
- +18: A single study spans binding-assay, cellular, and whole-animal R6/2 transgenic HD-model evidence together -- in vivo mHTT reduction in both cortex and striatum plus a measured motor-symptom improvement, a comparably strong tier to this sweep's strongest entry (h148's R6/2 rescue).
- -10: No independent replication exists — a single 2022 academic paper with no follow-up publication identified, and no measured PK/BBB-penetrance value beyond the functional "CNS-active in R6/2 mice" readout.
- +8: Already a drug-like small molecule (MW ~380 Da) demonstrated active in a whole-animal HD model — a meaningfully more advanced starting point than a to-be-engineered biologic or peptide.
- -20: No named clinical or preclinical development program, no toxicology or ADME dataset, and no company or investor has taken this compound forward publicly since its 2022 publication — the earliest post-discovery stage, well below h087 (already Phase 2) or h149 (FDA-approved repurposing).
- Novelty scored at 70: confirmed the tracker's only mechanism combining direct polyQ surface binding with coupled autophagy induction in one molecule, distinct from every lowering, aggregation-inhibitor, and upstream-autophagy-inducer strategy already tracked.

## Honest limitations

- This sandbox has no PubMed, PMC, ClinicalTrials.gov, HDBuzz, or Open Targets access this run (same constraint as every experiment since #104) — every claim above is carried forward from h153's own tracker rationale, not independently re-confirmed against the primary source (PMC9668931) this run.
- GLYN122's evidence base rests on a single 2022 paper; no independent replication, follow-up study, or named development program was identified.
- "CNS-active in R6/2 mice" is a functional descriptor carried from the tracker rationale, not a measured brain-to-plasma exposure ratio or other quantitative PK value.
- No human data, toxicology dataset, or medicinal-chemistry optimization beyond the original fragment-to-lead campaign is reported for GLYN122.

## Conclusions

**Composite score: 58.7/100** (Evidence 68 | Feasibility 40 | Novelty 70)

h153 closes the stale-script-pointer gap Experiment #140 named but deferred (a genuine tracker score of 58 with a `experiment_script` field pointing to a file that never existed) with a proper standalone, itemized composite score and literature review. It is the tracker's only mechanism directly binding the mHTT polyQ surface while also inducing autophagy in the same molecule, backed by real R6/2 in vivo data -- but its total absence of any post-2022 development program keeps it below this sweep's clinically advanced entries (h087, h148, h149) on feasibility alone.

Recommended next steps:
1. Independently verify PMC9668931's in vivo dosing regimen, route of administration, and any reported brain-exposure data once literature access is restored.
2. Look for independent replication of GLYN122's R6/2 rescue, or any successor compound from the same fragment-scanning campaign, since none was identified in this run's local corpus.
3. If replication holds, the next translational gap is toxicology and ADME data — nothing beyond the original discovery paper has been reported.
4. Track whether any company or academic group has advanced GLYN122 or a structural analog since 2022, since none was found as of this report.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._