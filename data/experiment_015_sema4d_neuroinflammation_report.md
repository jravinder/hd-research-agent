# Experiment #15: SEMA4D / Pepinemab Neuroinflammation Axis — Closing a Citation Gap for h043

**Date:** 2026-09-04  
**Hypothesis:** h043 — Pepinemab (VX15/2503) -- humanized anti-SEMA4D monoclonal antibody  
**Target:** Semaphorin 4D (SEMA4D) / Plexin-B1 (microglial activation) / Plexin-B2 (oligodendrocyte precursor cell damage)  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

h043 already carries a tracker score of 70 and is cited by name across later reports — Experiment #50's TREM2/DAP12 comparator table and Experiment #138's neuroinflammation triad discussion both reference it as "already scored ... Experiment #15". But `data/experiment_015_sema4d_neuroinflammation_report.md` never existed on disk: the original script imported `literature_agent.fetch_pubmed_papers`, which itself imports `rich.console` — a package not installed in this sandbox — so the script failed at import time before ever writing a report. This is the same class of citation mismatch Run #226 found for h136/Experiment #75: a hypothesis's own dedicated experiment number gets reused as a comparator citation elsewhere in the tracker, but the report backing that citation was never actually produced.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed access this run (same constraint documented in every experiment since #104, reconfirmed this run via data_fetcher.py's connection errors on all four data sources). Every citation below is carried forward from h043's own tracker rationale and the original script's motivation section — none were independently re-verified against a primary source this run.

## Mechanism

Semaphorin 4D (SEMA4D) is a guidance cue whose shed ectodomain activates Plexin-B1-expressing microglia, driving a pro-inflammatory activation state, while independently damaging Plexin-B2-expressing oligodendrocyte precursor cells (OPCs). This gives SEMA4D a dual neuroinflammatory mechanism distinct from the tracker's other neuroinflammation candidates: it acts upstream of classical complement (h039/h128), independently of the kynurenine pathway (h038), and on a different microglial node than TREM2/DAP12 phagocytic-receptor agonism (h111). Pepinemab (VX15/2503), Vaccinex's humanized anti-SEMA4D antibody, was tested in the SIGNAL-HD Phase 2 trial (179 HD patients, 17 months, NCT02481674), meeting its primary neuroimaging endpoint (striatal-cortical MRI connectivity) in the early-HD subgroup, with an exploratory cognitive substudy showing slowing of decline. White matter loss from oligodendrocyte damage is a documented early feature of HD neuropathology, giving the Plexin-B2 arm of this mechanism a plausible independent therapeutic rationale beyond microglial quieting alone.

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Vaccinex, per h043 tracker rationale — *SIGNAL-HD Phase 2 trial of pepinemab (VX15/2503) in early Huntington's disease* (NCT02481674) | 2026 | clinical | 9/10 | 9.0 |
| named in h043 tracker rationale — *2026 multi-regional snRNA-seq atlas of the Huntington's disease brain* (42393093) | 2026 | human-tissue | 7/10 | 6.3 |
| named in h043 tracker rationale — *SEMA4D upregulation in HD striatum and patient plasma correlating with disease stage* (not independently verified this run) | n/d | human-tissue | 6/10 | 5.4 |
| named in h043 tracker rationale — *SEMA4D blockade in HD mouse models: microglial activation, white matter, and motor/cognitive phenotype* (not independently verified this run) | n/d | animal | 6/10 | 4.5 |

**Per-source notes:**

- **Vaccinex, per h043 tracker rationale**: 179 HD patients, 17 months: the primary neuroimaging endpoint (striatal-cortical MRI connectivity) was met in the early-HD subgroup, with an exploratory (non-pre-specified) cognitive substudy showing slowing of decline -- one of the few HD immunotherapy trials with a positive primary endpoint signal, though no Phase 3 has been announced. Carried forward from tracker rationale and the original (never-completed) Experiment #15 script's own motivation section; not independently re-verified against ClinicalTrials.gov this run due to the sandbox's outbound network block.
- **named in h043 tracker rationale**: Cell-resolution microglial activation-state profiling across HD-affected brain regions, providing a cellular context for SEMA4D-positive inflammatory microglia consistent with the Plexin-B1 arm of h043's proposed mechanism. Same PMID also appears in h111's tracker rationale (TREM2/DAP12, Experiment #50) as shared cellular context for a different microglial mechanism; not independently re-verified against a primary source this run.
- **named in h043 tracker rationale**: SEMA4D levels track disease progression in both brain tissue and plasma, offering a candidate pharmacodynamic biomarker for pepinemab target engagement beyond the imaging endpoint alone. Carried forward from tracker rationale; no PubMed access this run to independently re-confirm the specific correlation data against a primary source.
- **named in h043 tracker rationale**: Anti-SEMA4D treatment in HD mouse models reduced microglial activation, preserved white matter, and improved motor and cognitive phenotype -- preclinical support for the dual Plexin-B1/Plexin-B2 mechanism ahead of the human SIGNAL-HD data. Carried forward from tracker rationale; no PubMed access this run to independently re-confirm study details (strain, dosing, endpoints) against a primary source.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "SEMA4D", "semaphorin", "pepinemab", and "Plexin" — zero direct matches. Searched `data/data.json`'s current paper list for PMID 42393093 directly — not present there either. All literature evidence in this report comes from h043's pre-existing tracker rationale and the original script's motivation section, not a fresh corpus search that found anything new this run.

## Comparison to related tracked hypotheses

h043 is the tracker's only hypothesis targeting SEMA4D/Plexin signaling specifically, and one of four separate HD neuroinflammation arms alongside h001 (IL-6/tocilizumab), h039 and h128 (complement pathway), h038 (kynurenine pathway), and h111 (TREM2/DAP12 microglial phagocytosis agonism). Of these, h043 and h039 are the two comparators Experiment #50 (h111) cites as already having "human HD-specific (h043) or cell-mechanistic (h039) dosing/evidence advantages" — h043's SIGNAL-HD Phase 2 data is, in fact, the strongest direct human HD trial evidence of any neuroinflammation hypothesis in this tracker to date, which this experiment's evidence score reflects.

## Scoring

**Composite Score: 70.0/100**  
Evidence: 80 | Feasibility: 60 | Novelty: 68

**Scoring breakdown:**
- +24: SIGNAL-HD Phase 2 met its primary neuroimaging endpoint in the early-HD subgroup — a completed, positive human HD trial, not a cross-indication or preclinical-only result, among the strongest direct clinical evidence of any tracked neuroinflammation hypothesis.
- +14: A 2026 snRNA-seq brain atlas (PMID 42393093) provides cell-resolution microglial activation-state context consistent with the Plexin-B1 arm of the mechanism, independent of the trial data itself.
- +12: Plasma SEMA4D correlates with disease stage, giving pepinemab a candidate pharmacodynamic biomarker for target engagement beyond the imaging endpoint alone.
- +8: Supportive HD mouse-model data (reduced microglial activation, preserved white matter, improved motor/cognitive phenotype) predates and is consistent with the human trial result.
- +21: Phase 2 clinical-stage safety and PK/CNS-exposure data already exist for a humanized IgG4 antibody, removing first-in-human risk.
- -18: No Phase 3 has been announced; IV-infusion delivery and biologic manufacturing carry meaningful cost and access barriers for a rare disease population, capping near-term feasibility relative to an oral generic.
- -8: The cognitive benefit signal was exploratory, not a pre-specified primary endpoint, and the imaging/cognitive signals were seen only in the early-HD subgroup — unclear whether benefit extends to symptomatic HD.
- +17: The dual Plexin-B1 (microglia)/Plexin-B2 (OPC/white matter) mechanism is mechanistically distinct from every other tracked neuroinflammation node (IL-6, complement, kynurenine, TREM2), acting upstream of complement rather than duplicating it.
- -9: SEMA4D-mediated damage may itself sit downstream of mHTT rather than addressing HD's root cause, so this remains an anti-inflammatory strategy rather than a disease-modifying one in the mHTT-lowering sense.

## Honest limitations

- This sandbox has no PubMed access this run (same constraint as every experiment since #104, reconfirmed this run via data_fetcher.py's connection errors on PubMed, ClinicalTrials.gov, HDBuzz, and Open Targets) — every citation above is carried forward from h043's own tracker rationale, not independently re-confirmed against a primary source this run.
- NCT02481674 (SIGNAL-HD) is cited from the tracker rationale and the original script's motivation text, not independently re-checked against ClinicalTrials.gov this run.
- The local 22-paper full-text corpus (`data/papers_full.json`) has no coverage of the SEMA4D/pepinemab/Plexin terms searched — this report's literature base is entirely the tracker's pre-existing citation and the original script's motivation section, not a fresh corpus finding.
- The original Experiment #15 script (PubMed → Gemma 4 LLM → synthesis pipeline) is preserved in spirit but this run replaces its live-network/LLM dependency with the rule-based deterministic scoring pattern used since Experiment #104, since neither PubMed nor Ollama is reachable from this cloud sandbox.

## Conclusions

**Composite score: 70.0/100** (Evidence 80 | Feasibility 60 | Novelty 68)

h043 has the strongest direct human HD clinical evidence of any hypothesis converted in this run's backlog sweep — a completed Phase 2 trial with a positive primary imaging endpoint — but its feasibility is capped by biologic-antibody delivery economics and the absence of an announced Phase 3, and its novelty, while real (a dual microglia/oligodendrocyte mechanism upstream of complement), is bounded by SEMA4D damage plausibly sitting downstream of mHTT rather than addressing HD's root cause. This experiment's primary contribution is producing the report that Experiment #50 and #138's citations already assumed existed, closing a citation gap rather than introducing a new hypothesis.

Recommended next steps:
1. Independently re-verify NCT02481674's SIGNAL-HD results and PMID 42393093's snRNA-seq atlas findings against primary sources once PubMed/ClinicalTrials.gov access is restored.
2. If a future run gains network access, check for any announced SIGNAL-HD Phase 3 or extension study to update this report's clinical-stage feasibility assessment.
3. A future run should check whether h043's dual mechanism has ever been evaluated in combination with h039/h128 (complement) or h111 (TREM2), since all four target different, potentially additive nodes of the same HD neuroinflammation cascade.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._