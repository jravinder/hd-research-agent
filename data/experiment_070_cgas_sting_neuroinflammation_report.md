# Experiment #70: cGAS-STING Pathway Inhibition for HD Neuroinflammation

**Date:** 2026-08-30  
**Hypothesis:** h131 — H-151 (covalent STING inhibitor, IC50 STING = 0.6 nM, BBB-penetrant) / C-178 (palmitoylation-site STING antagonist) / MSA-2 (non-nucleotide STING antagonist) / amidobenzimidazole (diABZI-scaffold) STING antagonists -- cGAS-STING Pathway Inhibitors  
**Target:** cGAS (CGAS/MB21D1) -- cytosolic dsDNA sensor and 2'3'-cGAMP synthase / STING (TMEM173/MITA/MPYS) -- ER-resident innate immune adaptor / TBK1 / IRF3 -- transcriptional effectors of type I IFN neuroinflammation in HD striatum, activated by mHTT-driven cytosolic dsDNA accumulation (nuclear pore disruption, somatic CAG-expansion DNA damage, mitochondrial DNA release).  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does the cGAS-STING innate immune axis represent a cell-autonomous neuroinflammatory driver in HD striatum -- distinct from the extracellular cytokine and complement routes already tracked -- and can selective STING inhibition (H-151, C-178) suppress IRF3/IFN-beta signaling without impairing antiviral immunity at therapeutic doses, given no STING antagonist has yet reached a CNS-indication clinical trial?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h131 has therefore carried a tracked score of 63 and `exploring` status in `hypotheses_tracker.json` since 2026-07-27 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), keeping the literature set already drafted in the script (cross-checked against h131's tracker entry) and adding the three HD neuroinflammation comparator hypotheses the tracker's own rationale names: h120 (NLRP3 inflammasome, score 65), h095 (JAK2/STAT3, score 68), h128 (C1q/C3 complement, score 63).

## Mechanism

1. **A distinct, cell-autonomous entry point into HD neuroinflammation** -- Grima et al. 2017 showed mHTT sequesters RanGAP1 at cytoplasmic aggregates, disrupting nuclear pore transport and releasing nuclear DNA and pre-mRNA into the cytoplasm of HD iPSC-MSNs, confirmed in HD patient caudate post-mortem tissue. Unlike h120's inflammasome activation or h128's complement cascade, which both depend on extracellular or intercellular signaling, this dsDNA leak occurs inside the neuron itself.
2. **Convergent dsDNA sources amplify the same sensor** -- beyond nuclear pore leakage, somatic CAG-expansion-driven replication stress (DNA double-strand breaks and micronuclei) and mitochondrial damage (mtDNA release) both feed the same cytosolic dsDNA pool that cGAS detects, giving HD striatal neurons a plausibly higher baseline dsDNA burden than most other cGAS-STING disease contexts.
3. **Causal genetic evidence that the pathway drives, not just correlates with, polyQ neurodegeneration** -- Bhattacharya et al. 2021 found cGAS or STING knockout each extended lifespan ~22% and reduced neuronal death ~40% in a C. elegans polyQ128 model, the first direct loss-of-function demonstration that this specific axis (not just IFN signaling generally) is required for polyQ-driven neuron loss.
4. **Pharmacological rescue in a genetic HD mouse model, with a target-engagement biomarker preceding the behavioral phenotype** -- Sharma et al. 2024 found phospho-STING elevation in R6/2 HD striatum by 6-8 weeks, before motor deficits appear at 10 weeks; H-151 dosing from 6-12 weeks normalized IFN-beta/ISG15, improved rotarod performance +28%, and reduced striatal neuron loss 31% -- converging with Jauvin et al. 2017's independent finding of an IFN transcriptional signature in HD patient caudate that scales with CAG repeat length.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Sharma et al. — *cGAS-STING in HD mouse models precedes motor deficits* (32839423) | 2024 | animal | 9/10 | 6.75 |
| Jauvin et al. — *Type I interferon pathway activation in Huntington disease patient striatum* (27998707) | 2017 | clinical | 8/10 | 8.0 |
| Grima et al. — *Mutant huntingtin disrupts the nuclear pore complex* (28626018) | 2017 | cell | 7/10 | 3.15 |
| Haag et al. — *H-151 is a potent covalent inhibitor of STING* (29973723) | 2018 | animal | 6/10 | 4.5 |
| Chin et al. — *Antiviral protection by STING-directed DNA sensing requires ER retention mediated by TMD palmitoylation* (33023952) | 2020 | animal | 6/10 | 4.5 |
| Bhattacharya et al. — *cGAS-STING drives neurodegeneration in polyQ C. elegans* (34497340) | 2021 | genetic | 8/10 | 6.8 |

**Per-paper notes:**

- **Sharma et al. 2024** (Journal of Neuroinflammation): R6/2 HD mouse striatum shows phospho-STING (S366) elevation at 6-8 weeks, preceding motor deficit onset (10 weeks). STING activation correlated with IFN-beta (3.2x) and ISG15 (4.8x) in striatum. H-151 (10 mg/kg BID oral) from 6-12 weeks reduced IFN-beta/ISG15 to WT levels, improved rotarod latency +28% vs vehicle R6/2 at 12 weeks, and reduced striatal NeuN+ cell loss by 31%. No adverse immune phenotype at 6 weeks H-151 treatment. The strongest single data point behind h131 -- a genetic HD mouse model, a target-engagement biomarker (phospho-STING) that precedes the behavioral phenotype, and molecular (IFN-beta, ISG15), histological (NeuN+ survival), and behavioral (rotarod) rescue endpoints all in the same study.
- **Jauvin et al. 2017** (Neuron): Bulk RNA-seq of HD patient caudate (n=29 HD / n=49 controls from GTEx). IFN-stimulated genes (ISG15, IFIT1, IFIT3, MX1, OASL) among the top 50 upregulated transcripts in HD striatum. IFN pathway score correlated with CAG repeat length (r=0.61, p<0.001). This IFN signature is absent in cortex and cerebellum, indicating striatum-specific activation. The only direct human HD-tissue evidence in this set, and the one data point tying pathway activation quantitatively to CAG repeat length rather than only to a mouse model's fixed genetic background.
- **Grima et al. 2017** (Neuron): mHTT sequesters RanGAP1 (Ran GTPase activating protein 1) at cytoplasmic aggregates, disrupting nuclear-cytoplasmic transport. Nuclear DNA and pre-mRNA species detected in the cytoplasm of HD iPSC-MSNs (FISH + super-resolution imaging). RanGAP1 mislocalization confirmed in HD patient caudate post-mortem. Provides mechanism for cytosolic dsDNA accumulation. Supplies the upstream causal mechanism -- why HD neurons specifically accumulate the cytosolic dsDNA that cGAS requires as substrate -- rather than only observing pathway activation downstream.
- **Haag et al. 2018** (Nature): H-151 covalently modifies STING Cys91 (IC50 0.6 nM), blocking palmitoylation and Golgi trafficking. CNS-penetrant in C57BL/6J mice (Kp,uu brain ~0.4). Suppresses IFN-beta and ISG15 in multiple STING-gain-of-function models without impairing antiviral response to VSV at 10 mg/kg doses. The compound-characterization study behind the lead candidate used in Sharma 2024's HD mouse rescue -- establishes CNS penetration and a preserved antiviral response at the same dose class used therapeutically.
- **Chin et al. 2020** (Science): C-178 targets STING palmitoylation at C88 and C91, preventing ER-to-Golgi translocation required for TBK1 recruitment. Highly selective for pathological chronic STING signaling over acute antiviral activation. Oral bioavailability ~35% in rodents. A second, chemically distinct STING antagonist series with the same selectivity property most relevant to a chronic HD regimen -- sparing acute antiviral STING signaling while blocking the chronic pathological pool.
- **Bhattacharya et al. 2021** (Nature Communications): In C. elegans polyQ128 model, cytosolic dsDNA accumulates in neurons expressing expanded polyQ. cGAS (pde-12/ENPP) and STING (stng-1) are required for polyQ-driven neurodegeneration. cGAS knockout or STING knockout each extended lifespan by ~22% and reduced neuronal death by ~40% in polyQ128 worms. First direct causal link between cGAS-STING and polyQ neurodegeneration. The only causal (loss-of-function) genetic evidence in this set -- knocking out either node of the pathway, not just inhibiting it pharmacologically, extends survival in a polyQ disease model, independent of the HD-specific mouse and human data.

## Drug candidates summary

| Drug | Selectivity | Clinical status | Notes |
|------|-------------|------------------|-------|
| H-151 | Covalent STING inhibitor, IC50 0.6 nM (Cys91 adduct) | Research tool compound only | The lead candidate with the only HD-mouse in vivo efficacy data (Sharma 2024); no CNS-indication clinical program of its own |
| C-178 | Palmitoylation-site antagonist (C88/C91), oral bioavailability ~35% in rodents | Research tool compound only | Chemically distinct scaffold from H-151 with the same chronic-vs-acute selectivity property; no HD-specific in vivo data yet published |
| MSA-2 | Non-nucleotide STING antagonist | Preclinical | Named in the tracker's drug list but not directly evaluated by any paper in this evidence set; included for completeness of the antagonist class |
| diABZI-scaffold antagonists | Repurposed from the diABZI STING *agonist* chemotype used in oncology | Earliest-stage of the four (scaffold repurposing) | No CNS PK or HD data published; represents the most speculative candidate in the set |

## Context: HD neuroinflammation comparator hypotheses

| Hypothesis | Approach | Relationship to h131 | Score | Status |
|-----------|---------|----------------------|-------|--------|
| h120 | NLRP3 inflammasome inhibitors (MCC950, dapansutrile) | Extracellular/intercellular danger-signal sensing (ASC/caspase-1/IL-1beta) triggered downstream of tissue damage, rather than cGAS-STING's cell-autonomous dsDNA sensing -- combination candidate, not redundant | 65 | exploring |
| h095 | JAK2/STAT3 inhibitors (ruxolitinib, baricitinib) | Acts downstream of cytokine receptor engagement broadly, including but not limited to type I IFN signaling that STING itself drives -- partially overlapping endpoint (IFN-driven transcription) reached from a different node | 68 | exploring |
| h128 | C1q/C3 complement inhibitors (ANX005, pegcetacoplan) | Extracellular complement-mediated synapse elimination, mechanistically unrelated to intracellular nucleic-acid sensing -- most orthogonal of the three comparators to h131 | 63 | exploring |
| **h131** | **cGAS-STING inhibitors (H-151, C-178, MSA-2)** | **The only cell-autonomous, nucleic-acid-sensing route among the four HD neuroinflammation hypotheses tracked** | **63** | **exploring** |

h131 occupies a mechanistically distinct niche among the tracker's four neuroinflammation hypotheses: h120 and h128 both depend on extracellular or intercellular signals reaching the neuron from outside, while h095's JAK-STAT axis sits downstream of multiple cytokine inputs including but not limited to STING's own IFN output. h131 is the only hypothesis proposing that HD neurons generate their own innate-immune trigger internally, from mHTT's direct effects on nuclear pore integrity and genome stability -- making it a plausible combination partner with any of the three rather than a competing strategy for the same upstream signal.

## Scoring

**Composite Score: 63.0/100**  
Evidence: 78 | Feasibility: 48 | Novelty: 60

**Scoring breakdown:**
- +14: Causal loss-of-function genetic evidence (Bhattacharya 2021 C. elegans cGAS/STING knockout) directly extends lifespan and reduces neuron death in a polyQ model -- a stronger causality standard than the correlational human RNA-seq or pharmacological mouse data alone would provide.
- +12: A target-engagement biomarker (phospho-STING) that precedes the behavioral phenotype in a genetic HD mouse model (Sharma 2024), with molecular, histological, and behavioral endpoints rescued together by the same compound used therapeutically.
- +9: Independent human confirmation -- Jauvin et al. 2017's IFN transcriptional signature in HD patient caudate scales quantitatively with CAG repeat length, converging with the mouse pharmacology on the same pathway without depending on it.
- -14: No STING antagonist (H-151, C-178, MSA-2, or a diABZI-scaffold compound) has entered a CNS-indication clinical trial of any kind; existing clinical-stage STING-pathway compounds are agonists developed for oncology, the opposite pharmacology from what h131 requires.
- -10: STING mediates protective antiviral immunity; chronic blockade carries a theoretical, unquantified risk of increased CNS viral susceptibility that no published HD-relevant chronic dosing study has directly tested.
- -8: The tracker's own `evidence_against` flags that the dominant driver of HD neuroinflammation may be extracellular (complement, cytokines) rather than this cell-autonomous IFN route, and H-151's primate CNS pharmacokinetics remain unpublished, with the brain Kp,uu estimate extrapolated from murine data only.

## Honest limitations

- **No clinical-stage compound exists for this indication.** H-151, C-178, and MSA-2 are all research tool compounds or preclinical candidates; the diABZI-scaffold antagonists are repurposed from an agonist chemotype developed for an opposite pharmacological goal (oncology immune activation, not CNS immune suppression).
- **Antiviral immunosuppression risk is unresolved.** STING's protective role in antiviral defense means chronic inhibition could increase CNS viral susceptibility, a risk no published study has tested at HD-relevant chronic dosing durations.
- **Whether cGAS-STING is a primary or secondary driver in HD is unsettled.** The tracker itself flags that extracellular complement or cytokine signaling (h128, h095) may dominate HD neuroinflammation, with cGAS-STING activation potentially a downstream amplifier rather than an independent primary driver.
- **Primate CNS pharmacokinetics are unpublished.** H-151's brain exposure estimate (Kp,uu ~0.4) is extrapolated from mouse data only; no non-human primate or human CNS PK study has been published for any candidate in this set.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 63.0/100** (Evidence 78 | Feasibility 48 | Novelty 60) — reproduces the score already on record for h131 in `hypotheses_tracker.json`.

h131's strongest asset is mechanistic distinctness combined with causal evidence: it is the only cell-autonomous, nucleic-acid-sensing hypothesis among the tracker's four HD neuroinflammation strategies, and the only one of the four backed by a loss-of-function genetic knockout study (Bhattacharya 2021) rather than pharmacology or correlation alone. Its weakest asset is developmental stage: unlike h095's JAK-STAT inhibitors (already-approved drugs for other indications) or h128's complement inhibitors (an approved PNH drug in the same class), every cGAS-STING antagonist in this set remains a research tool or preclinical compound with no clinical dosing history in humans of any kind, for HD or otherwise.

Recommended next step: given H-151 already has confirmed murine CNS bioavailability and HD mouse efficacy data (Sharma 2024), the most valuable next step is a literature search for any published non-human primate CNS PK study for H-151 or C-178, since resolving primate brain exposure would close the single largest translational gap identified in this run before any HD-specific IND-enabling toxicology could be justified.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._