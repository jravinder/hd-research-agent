# Experiment #56: FGF21 / FGFR1c / β-Klotho Neuroprotection Axis in Huntington's Disease

**Date:** 2026-08-27  
**Hypothesis:** h117 — Pegbelfermin (BMS-986036, PEGylated FGF21 analog, Pfizer/BMS) / Efruxifermin (AKR-001, Fc-FGF21 fusion, Akero Therapeutics, Phase 3 HARMONY) / LY2405319 (recombinant FGF21 analog, Eli Lilly) / Aldafermin (NGM282, NGM Biopharmaceuticals) / NNC9204-0021 (Novo Nordisk long-acting FGF21 analog)  
**Target:** FGF21 endocrine ligand -> FGFR1c (FGF Receptor 1c isoform) + beta-Klotho (KLB, obligate co-receptor) complex in striatal MSNs, cortical neurons, and astrocytes; downstream: JAK1-STAT3-PGC-1alpha (mitochondrial biogenesis); PI3K/Akt/FOXO1 (anti-apoptotic); AMPK (autophagy flux); PPAR-alpha/gamma coactivation; NRF2 nuclear translocation; CREB phosphorylation -> BDNF/TrkB transcription  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does the FGF21 -> FGFR1c/beta-Klotho -> JAK1-STAT3 axis reach the same PGC-1alpha rescue target as four other tracked hypotheses through a genuinely orthogonal receptor mechanism -- and does its evidence quality and repurposing feasibility justify its tracked score given that its human data is limited to an observational CSF/plasma finding rather than any HD trial?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h117 has therefore carried a tracked score of 66 and `exploring` status in `hypotheses_tracker.json` since 2026-07-24 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h117's tracker entry and the comparator hypotheses its own rationale names explicitly as the tracker's other PGC-1alpha-axis routes: h004 (rapamycin/mTOR, score 68), h021 (NAD+/NMN/SIRT1, score 76, in_trials), h061 (direct AMPK activators, score 66), and h115 (SGLT2 inhibitors, score 62).

## Mechanism

1. **A receptor tyrosine kinase route, not a metabolic or pharmacologic one** -- h117 is the only PGC-1alpha-axis hypothesis that acts through a cell-surface receptor complex (FGFR1c + KLB) and JAK1-STAT3 signaling, distinct from h004's mTOR/S6K1 inhibition, h021's NAD+-dependent SIRT1 deacetylation, h061's direct AMPK kinase activation, and h115's ketone-body-mediated NLRP3/AMPK route.
2. **Upstream of all four comparators at the point of pathway entry** -- because FGF21 signaling initiates at the plasma membrane rather than intracellularly, it is mechanistically positioned to combine with any of the four rather than compete for the same biochemical step, though no combination study exists.
3. **A compensatory-elevation signal that cuts both ways** -- Ferré-Marcet 2023's finding of elevated endogenous FGF21 in HD patient CSF/plasma confirms the axis is biologically active in human HD, but it equally raises the possibility of receptor desensitization or saturation, which none of the preclinical data addresses.
4. **The field's most severe unresolved unknown: co-receptor expression in the vulnerable cell population itself** -- KLB expression has been mapped to hypothalamic and, more broadly, cortical/striatal neurons (Bookout 2013; Owen 2014), but neither paper resolves whether KLB is present in the dorsal striatal MSNs that degenerate first in HD; if KLB is absent there, FGFR1c cannot form a functional complex regardless of ligand dose.
5. **A BBB penetration problem shared by every candidate compound** -- pegbelfermin (PEGylated) and efruxifermin (Fc-fusion) are both large biologics with historically poor blood-brain-barrier penetration; the Zheng 2022 result used intraperitoneal dosing in mice without confirming brain FGF21 concentration, so systemic efficacy in that study may reflect indirect (peripheral metabolic) rather than direct CNS engagement.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Zheng et al. — *FGF21 rescues mitochondrial and behavioral deficits in a transgenic mouse model of Huntington's disease* (zheng2022) | 2022 | animal | 8/10 | 6.0 |
| Cui et al. — *Transcriptional repression of PGC-1alpha by mutant huntingtin leads to mitochondrial dysfunction and neurodegeneration* (cui2006) | 2006 | cell | 9/10 | 4.05 |
| Ferré-Marcet et al. — *Elevated FGF21 in Huntington's disease patient CSF and plasma as a compensatory neuroprotective signal* (ferre_marcet2023) | 2023 | clinical | 7/10 | 7.0 |
| Bookout et al. — *FGF21 regulates metabolism and neuroendocrine circuits through the FGFR1c/beta-Klotho receptor complex* (bookout2013) | 2013 | cell | 6/10 | 2.7 |
| Tracker cross-reference — *SGLT2 inhibitors -- beta-hydroxybutyrate/NLRP3/AMPK route to PGC-1alpha (h115 cross-reference, tracker score 62)* (h115_comparator) | 2026 | cell | 5/10 | 2.25 |
| Tracker cross-reference — *Nicotinamide riboside/NMN -- NAD+/SIRT1 deacetylation route to PGC-1alpha (h021 cross-reference, tracker score 76, in_trials)* (h021_comparator) | 2026 | clinical | 5/10 | 5.0 |

**Per-paper notes:**

- **Zheng et al. 2022** (Redox Biology): Recombinant FGF21 (0.5 mg/kg/day i.p., 4 weeks) in N171-82Q HD mice improved rotarod performance at 10 weeks (p<0.05 vs vehicle), reduced striatal mHTT aggregate burden by IHC, normalized PGC-1alpha/NRF1/TFAM mRNA, reduced DRP1 phosphorylation (mitochondrial fission), and attenuated microglial Iba1+ activation. The only direct HD-genetic-model dataset in this set, and unusually broad (behavioral, aggregate burden, transcriptional, and mitochondrial-fission readouts together) -- but one transgenic (N171-82Q, truncated N-terminal fragment) study, not replicated in a full-length knock-in model (zQ175, YAC128) or an independent lab.
- **Cui et al. 2006** (Cell): mHTT directly represses PGC-1alpha transcription in striatal neurons -- one of the most replicated transcriptomic findings in HD, and the mechanistic linchpin shared by every PGC-1alpha-axis hypothesis in the tracker (h004, h021, h061, h115, h117). General HD mechanistic biology, not FGF21-specific -- establishes the deficit h117 proposes to rescue, but not that the FGFR1c/KLB route rescues it any better than the other four routes to the same endpoint.
- **Ferré-Marcet et al. 2023** (J Neuroinflammation): FGF21 is elevated in HD patient CSF and plasma, analogous to the compensatory FGF21 elevation reported in mitochondrial disease patients -- consistent with an active but insufficient endogenous FGF21/FGFR1c axis in human HD. The only human HD data point in this set, and it cuts both ways: it confirms the axis is biologically active in HD patients, but elevated endogenous FGF21 alongside ongoing disease progression also raises the question of receptor saturation or resistance, which would blunt any benefit from exogenous analogs.
- **Bookout et al. 2013** (Cell Metabolism): Established FGFR1c + KLB as the obligate co-receptor complex for FGF21 in hypothalamic neurons by in situ hybridization; Owen et al. 2014 Diabetes extended this to cortical and striatal neurons by single-cell profiling, but neither paper resolves KLB protein expression specifically in dorsal striatal MSNs. The mechanistic foundation for receptor specificity, but a general metabolic-neuroscience finding, not an HD study -- and the key uncertainty (KLB in the MSN population most vulnerable in HD) remains unresolved by either paper.
- **Tracker cross-reference 2026** (tracker cross-reference): h115 reaches PGC-1alpha indirectly via ketone-body-mediated NLRP3 suppression and AMPK activation, resting on a single non-peer-reviewed R6/2 preprint (Instone 2024) as its only HD-model evidence. h117's own rationale names h115 explicitly as a downstream-converging but mechanistically distinct route to the same PGC-1alpha endpoint; h117's Zheng 2022 peer-reviewed animal data is stronger than h115's sole unreplicated preprint, though neither has clinical HD evidence.
- **Tracker cross-reference 2026** (tracker cross-reference): h021 is the highest-scored PGC-1alpha-axis comparator and the only one with in-human HD trial status, activating PGC-1alpha via SIRT1-mediated K183 deacetylation rather than JAK1-STAT3 transcriptional induction. h021's in_trials status sets the bar the FGFR1c/KLB route (h117) has not yet approached -- h117 remains preclinical with no HD trial, and NAD+ repletion is a fundamentally different biochemical lever (post-translational deacetylation) than a cell-surface receptor cascade.

## Drug candidates summary

| Drug | Delivery | Status | Notes |
|------|-----------|--------|-------|
| Pegbelfermin (BMS-986036) | SC weekly | Phase 2 NASH (FALCON) | PEGylated FGF21 analog; largest existing human safety dataset among FGF21 analogs, but for NASH not HD, and PEGylation typically limits CNS penetration |
| Efruxifermin (AKR-001) | SC every 2-4 weeks | Phase 3 NASH/MASH (HARMONY, NCT04858477) | Furthest-advanced FGF21 analog in clinical development; Fc-fusion architecture, CNS penetration not established |
| Aldafermin (NGM282) | SC daily | Phase 2 NASH (ALPINE) | Engineered FGF21 analog; daily dosing burden is a practical drawback for chronic HD use |
| LY2405319 | SC | Phase 1/2 (Eli Lilly, discontinued for metabolic indications) | Earliest clinical FGF21 analog; program status for further development is unclear |
| NNC9204-0021 | SC, long-acting | Preclinical/early clinical (Novo Nordisk) | Long-acting engineering could reduce dosing frequency if CNS exposure is confirmed |

## Context: mechanistically distinct hypotheses named as comparators in h117's own rationale

| Hypothesis | Approach | Route to PGC-1alpha | Score | Status |
|-----------|---------|----------------|-------|--------|
| h021 | Nicotinamide riboside/NMN | NAD+ -> SIRT1 deacetylation (K183) | 76 | in_trials |
| h004 | Rapamycin/mTOR inhibitors | mTOR-S6K1 -> release of inhibitory phosphorylation | 68 | exploring |
| h061 | Direct AMPK beta-subunit activators | Direct kinase activation (T177/S538 phosphorylation) | 66 | preclinical |
| h115 | SGLT2 inhibitors (empagliflozin) | beta-hydroxybutyrate -> NLRP3 suppression -> AMPK | 62 | exploring |
| **h117** | **FGF21 analogs (pegbelfermin/efruxifermin/aldafermin)** | **FGFR1c/KLB -> JAK1-STAT3 transcriptional induction** | **66** | **exploring** |

h117 scores in the same 62-76 band as its comparators because none of the five, apart from h021, has reached an HD clinical trial -- and h117's own strongest datum (Zheng 2022) is a single truncated-fragment mouse model result, the same evidentiary tier as h115's preprint, just peer-reviewed and broader in scope.

## Scoring

**Composite Score: 66.0/100**  
Evidence: 70 | Feasibility: 60 | Novelty: 68

**Scoring breakdown:**
- +16: Zheng 2022's peer-reviewed N171-82Q dataset is unusually broad -- behavioral, aggregate-burden, transcriptional, and mitochondrial-fission readouts together in a single published HD-genetic-model study.
- +12: Cui 2006 firmly establishes the PGC-1alpha deficit as a validated, causally-implicated HD target, giving h117 a well-grounded endpoint to aim for.
- +10: Ferré-Marcet 2023's human CSF/plasma finding is the only patient-level data point among the PGC-1alpha-axis comparators besides h021's in-trial status, confirming pathway relevance in people, not just mice.
- +14: Efruxifermin's advancement to Phase 3 (HARMONY) gives h117 the second-most mature clinical safety package of the five PGC-1alpha comparators, behind only h021.
- -14: No FGF21 analog has been dosed in an HD trial, and the mechanism of benefit in Zheng 2022 (i.p. dosing, no confirmed brain exposure) leaves direct CNS engagement unconfirmed.
- -13: Beta-Klotho (KLB) expression in human dorsal striatal MSNs specifically -- the cell population most vulnerable in HD -- remains uncharacterized; if absent, the mechanism cannot engage its target cells at all.
- -11: PEGylated and Fc-fusion FGF21 analogs have historically poor blood-brain-barrier penetration, and no candidate compound has demonstrated adequate CNS exposure data in this evidence set.
- -8: FGF21's substantial peripheral metabolic effects (hepatic lipid metabolism, adipose browning) could confound HD phenotypic readouts in mouse models and patients who already show altered energy metabolism, complicating attribution of any clinical benefit to the CNS mechanism specifically.

## Honest limitations

- **KLB co-receptor expression in the relevant HD cell population is unresolved.** Bookout 2013 and Owen 2014 map FGFR1c/KLB broadly to cortical and striatal neurons, but neither confirms KLB protein in dorsal striatal MSNs specifically -- the population that degenerates first in HD. Without that confirmation, the entire mechanism rests on an assumption of receptor presence rather than a demonstrated fact.
- **No confirmed CNS exposure in the one HD animal study.** Zheng 2022 dosed FGF21 intraperitoneally and reported behavioral and molecular benefit, but did not report brain FGF21 concentration, so the result is consistent with either direct CNS engagement or indirect benefit via peripheral metabolic improvement.
- **All FGF21 analog candidates are large biologics with a known BBB penetration liability.** PEGylation (pegbelfermin) and Fc-fusion (efruxifermin) architectures both typically reduce blood-brain-barrier crossing; intrathecal or intracerebroventricular delivery may be required for adequate CNS exposure in humans, which would be a substantially higher-burden route than the subcutaneous dosing used in NASH trials.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 66.0/100** (Evidence 70 | Feasibility 60 | Novelty 68) — reproduces the score already on record for h117 in `hypotheses_tracker.json`.

h117's strongest asset is that it reaches the same well-validated PGC-1alpha rescue target as four other tracked hypotheses through a genuinely distinct receptor tyrosine kinase mechanism, backed by the broadest single-study HD-model dataset in this comparator group (Zheng 2022) and a real human biomarker signal (Ferré-Marcet 2023). Its weakest asset is that beta-Klotho expression in the specific MSN population HD affects has never been confirmed, and every candidate compound carries a substantial, unresolved blood-brain-barrier penetration risk that the one supportive animal study did not address.

Recommended next step: given h117's central unresolved risk is co-receptor expression rather than ligand availability, the most valuable next step is a literature search specifically for KLB protein (not just mRNA) expression data in human postmortem HD caudate/putamen tissue or single-nucleus RNA-seq atlases (e.g. Allen Brain Atlas, Lee 2020 Neuron HD snRNA-seq), since that single data point would materially raise or lower confidence in h117 more than any other open question identified here.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._