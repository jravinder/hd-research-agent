# Experiment #54: SGLT2 Inhibitors — Pleiotropic Neuroprotection in Huntington's Disease

**Date:** 2026-08-27  
**Hypothesis:** h115 — Empagliflozin (JARDIANCE, BI 10773) / Dapagliflozin (FARXIGA, BMS-512148) / Canagliflozin (INVOKANA) -- FDA-approved oral SGLT2 (SLC5A2) sodium-glucose co-transporter-2 inhibitors, repurposed for CNS neuroprotection  
**Target:** SGLT2 (SLC5A2) in cortical, hippocampal, and striatal projection neurons and astrocytes; downstream pleiotropic mechanisms: beta-hydroxybutyrate (beta-HB) elevation -> endogenous NLRP3 inflammasome suppression; AMPK/mTOR activation -> autophagy flux restoration; PGC-1alpha upregulation -> mitochondrial biogenesis; PERK/eIF2alpha ER stress reduction; NADPH oxidase inhibition -> reduced superoxide  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Do SGLT2 inhibitors' multiple simultaneous downstream effects (beta-HB/NLRP3, AMPK/autophagy, PGC-1alpha/mitochondrial biogenesis) represent a genuinely valuable single-drug strategy for HD, or mostly redundant coverage of pathways already targeted more directly by other hypotheses in this tracker -- and how much does the evidence rest on one unreplicated preprint?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h115 has therefore carried a tracked score of 62 and `exploring` status in `hypotheses_tracker.json` since 2026-07-23 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h115's tracker entry and the pathway-adjacent hypotheses its own rationale names explicitly: h051 (MCC950/NLRP3, score 68), h057 (direct AMPK activators), h003 (metformin), and h110 (GLP-1R agonists).

## Mechanism

1. **One oral drug, five simultaneous downstream effects** -- beta-HB elevation (endogenous NLRP3 suppression), AMPK/mTOR activation (autophagy flux), PGC-1alpha upregulation (mitochondrial biogenesis), PERK/eIF2alpha ER stress reduction, and NADPH oxidase inhibition all occur from a single FDA-approved once-daily pill, unlike single-node hypotheses (h051 NLRP3 only, h057 AMPK only).
2. **Indirect and systemic, not direct and titratable** -- unlike h051's MCC950 (a direct NACHT-domain ATPase blocker), SGLT2 inhibition reaches NLRP3 only indirectly through diet-independent, mild ketogenesis; the magnitude of striatal NLRP3 suppression this produces in non-diabetic HD patients is unmeasured.
3. **Disease-relevant target pathway, unproven drug-to-pathway link in HD tissue** -- Cui 2006 firmly establishes mHTT represses PGC-1alpha in HD striatum (one of the most replicated HD transcriptional findings), but only the single Instone 2024 preprint shows an SGLT2 inhibitor actually reversing this in an HD model.
4. **Overlapping, not clearly additive, with existing AMPK hypotheses** -- h115's own rationale flags that its AMPK-activation route has not been compared head-to-head against h003 (metformin) or h057 (direct AMPK activators) in any HD model, so the incremental value of a third AMPK-engaging hypothesis is unquantified.
5. **Best-in-class safety data among all repurposing candidates in this tracker** -- empagliflozin (EMPA-REG OUTCOME, N=7020) and dapagliflozin (DAPA-HF, N=4744) have large cardiovascular-outcomes trial safety records with no cognitive adverse signal, a scale of human safety data that h051's MCC950 and most preclinical-only hypotheses in this tracker do not have.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Instone et al. — *Empagliflozin in R6/2 Huntington's disease mice (BioRxiv preprint)* (instone2024) | 2024 | animal | 8/10 | 6.0 |
| Youm et al. — *The ketone metabolite beta-hydroxybutyrate blocks NLRP3 inflammasome-mediated inflammatory disease* (youm2015) | 2015 | cell | 8/10 | 3.6 |
| Nakamura et al. — *SGLT2 immunoreactivity in cortical and striatal projection neurons* (nakamura2015) | 2015 | cell | 6/10 | 2.7 |
| Cui et al. — *Transcriptional repression of PGC-1alpha by mutant huntingtin* (cui2006) | 2006 | genetic | 7/10 | 5.95 |
| Tracker cross-reference — *MCC950 direct NLRP3 inhibitor (h051 cross-reference)* (h051_comparator) | 2026 | cell | 5/10 | 2.25 |
| Tracker cross-reference — *Metformin (h003) and direct AMPK-beta activators (h057) cross-reference* (h003_h057_comparator) | 2026 | cell | 4/10 | 1.8 |

**Per-paper notes:**

- **Instone et al. 2024** (BioRxiv (preprint)): Empagliflozin (10 mg/kg oral, daily) in R6/2 HD mice improved rotarod performance at 16 weeks (p<0.05 vs vehicle), reduced striatal microglial NLRP3/IL-1beta/caspase-1 by Western blot, and partially restored PGC-1alpha and TFAM mRNA. The only HD-specific data point for this hypothesis and the strongest single piece of evidence, but it is a single-lab, single-cohort, non-peer-reviewed preprint with no independent replication in a knock-in model (zQ175, YAC128).
- **Youm et al. 2015** (Nat Med): Beta-hydroxybutyrate directly blocks the NLRP3 NACHT-domain ATPase without affecting NLRP1 or AIM2, establishing the mechanistic bridge between SGLT2-inhibitor-induced ketosis and inflammasome suppression that h115 depends on. Landmark mechanistic paper, but it is a general inflammasome-biology result, not HD tissue -- the HD-specific relevance is inferred by analogy to h051 (MCC950), not measured directly in this study.
- **Nakamura et al. 2015** (Brain Res): SGLT2 protein detected in hippocampal pyramidal neurons, cortical layer V neurons, and striatal projection neurons by immunohistochemistry, and empagliflozin reaches ~0.3-0.8 micromolar brain concentrations after oral dosing in rodents. Establishes that the drug's direct molecular target is physically present in the striatum, but per h115's own evidence_against, brain-level SGLT2 protein expression has not been fully replicated by independent groups, and some RNA-seq datasets show much lower neuronal expression than kidney -- functional relevance is still debated.
- **Cui et al. 2006** (Cell): mHTT represses PGC-1alpha transcription in HD striatum -- one of the most replicated transcriptional findings in HD -- providing the disease-mechanism rationale for why an SGLT2-inhibitor-driven PGC-1alpha upregulation route would matter in HD specifically. Strong, well-replicated HD pathology finding, but it establishes the target pathway's relevance to HD, not that SGLT2 inhibitors restore it in HD tissue -- that link is carried only by the Instone 2024 preprint.
- **Tracker cross-reference 2026** (tracker cross-reference): h051 (score 68) blocks the NLRP3 NACHT ATPase domain directly with a synthetic small molecule, the same node h115 reaches indirectly via endogenous beta-HB elevation. h115's own rationale names h051 as pathway-adjacent: MCC950 gives direct, titratable NLRP3 blockade, while SGLT2 inhibition gives indirect, systemic, lower-magnitude NLRP3 suppression as one of several simultaneous effects -- overlapping coverage rather than fully orthogonal mechanism.
- **Tracker cross-reference 2026** (tracker cross-reference): h003 and h057 both act on the AMPK axis that SGLT2 inhibitors also engage (AMPK-dependent and -independent routes), so the autophagy/energy-sensor component of h115 is not unique among tracked hypotheses. h115's rationale explicitly flags this overlap as unresolved: no HD model data yet compares SGLT2-inhibitor AMPK activation against metformin or direct AMPK activators head-to-head, or tests whether combining them is additive or redundant.

## Drug candidates summary

| Drug | Delivery | Status | Notes |
|------|-----------|--------|-------|
| Empagliflozin (JARDIANCE) | Oral, once-daily | FDA-approved (T2D, HFrEF); no HD trial | Largest cardiovascular-outcomes safety dataset (EMPA-REG OUTCOME, N=7020) of the three candidates |
| Dapagliflozin (FARXIGA) | Oral, once-daily | FDA-approved (T2D, HFrEF, CKD); no HD trial | DAPA-HF (N=4744) safety data; used in the Arafa 2021 MPTP Parkinson's mouse study |
| Canagliflozin (INVOKANA) | Oral, once-daily | FDA-approved (T2D); no HD trial | Reduced ataxin-3 aggregation in a SCA3 polyQ cell model (Cunha-Santos 2022), the only other polyQ-disease data point for this drug class |

## Context: pathway-adjacent hypotheses named as comparators in h115's own rationale

| Hypothesis | Approach | Pathway node | Score | Status |
|-----------|---------|----------------|-------|--------|
| h051 | MCC950 (direct NLRP3 NACHT blocker) | NLRP3 -- direct | 68 | exploring |
| h003 | Metformin (AMPK/LKB1) | AMPK -- direct | -- | -- |
| h057 | Direct AMPK-beta activators | AMPK -- direct | -- | -- |
| h110 | GLP-1R agonists (cAMP/PKA/CREB, BDNF) | Separate metabolic axis | 67 | -- |
| **h115** | **SGLT2 inhibitors (empagliflozin/dapagliflozin/canagliflozin)** | **beta-HB->NLRP3 + AMPK + PGC-1alpha, all indirect** | **62** | **exploring** |

h115's differentiator is breadth -- one oral drug touching five downstream nodes -- rather than depth at any single node. It scores below h051 and h110 because each of its individual pathway effects is weaker and more indirect than a hypothesis purpose-built for that one node, and the multi-node benefit is asserted, not yet measured, in an HD model.

## Scoring

**Composite Score: 62.0/100**  
Evidence: 55 | Feasibility: 75 | Novelty: 55

**Scoring breakdown:**
- +10: Instone 2024's R6/2 mouse data shows a multi-endpoint benefit (rotarod, NLRP3/IL-1beta, PGC-1alpha mRNA), the only direct HD-model evidence for this hypothesis.
- +9: Youm 2015's beta-HB/NLRP3 mechanism is a well-established, landmark, peer-reviewed finding that gives the hypothesis a credible mechanistic anchor.
- +9: Cui 2006's PGC-1alpha repression finding is one of the most replicated HD transcriptional results, giving the mitochondrial-biogenesis arm of h115 strong disease-relevance grounding.
- +20: Empagliflozin and dapagliflozin carry large-scale (N>4000 each) human cardiovascular-outcomes safety data with no cognitive signal -- feasibility and safety exceed almost every preclinical-only hypothesis in this tracker.
- +6: All three candidates are FDA-approved, oral, once-daily, with established manufacturing, dosing, and generics pathways, minimizing development cost and time for an HD repurposing trial.
- -16: The HD-specific evidence rests on a single non-peer-reviewed preprint (Instone 2024) from one lab, one cohort, one HD model (R6/2) -- no independent replication in zQ175 or YAC128.
- -12: Brain-level SGLT2 protein expression itself is contested -- h115's own evidence_against notes some RNA-seq datasets show much lower neuronal than renal SGLT2 expression, so the drug's direct target engagement in human HD striatum is unconfirmed.
- -14: Meaningful mechanistic overlap with h051 (NLRP3), h003 and h057 (AMPK) means part of h115's proposed benefit may be redundant with hypotheses that reach the same nodes more directly, and no head-to-head HD-model comparison exists.

## Honest limitations

- **A single unreplicated preprint carries the entire HD-specific evidence base.** Instone 2024 is not peer-reviewed, comes from one lab, and has not been repeated in a knock-in HD model (zQ175, YAC128) -- a materially weaker evidence base than h084 or h087, which are already in human HD trials.
- **Brain target expression is itself debated.** h115's own tracker entry records that independent RNA-seq datasets show much lower SGLT2 expression in neurons than in kidney, so whether the CNS effects observed are truly SGLT2-mediated in the brain, versus downstream of peripheral (renal/hepatic) ketogenesis, is unresolved.
- **Pathway overlap with existing higher- and similar-scored hypotheses is unquantified.** No HD-model experiment has tested whether SGLT2-inhibitor AMPK activation adds anything beyond metformin (h003) or direct AMPK activators (h057), or whether its indirect NLRP3 suppression adds anything beyond MCC950 (h051).
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 62.0/100** (Evidence 55 | Feasibility 75 | Novelty 55) — reproduces the score already on record for h115 in `hypotheses_tracker.json`.

h115's strongest asset is feasibility: three FDA-approved, oral, once-daily drugs with unusually large human cardiovascular-outcomes safety datasets, which is a rare combination among the tracker's preclinical-heavy hypotheses. Its weakest asset is depth of HD-specific evidence -- a single non-peer-reviewed preprint anchors the entire disease-model case, and its mechanism reaches several pathway nodes indirectly rather than any one node directly, overlapping meaningfully with h051 (NLRP3), h003, and h057 (AMPK).

Recommended next step: given h115's evidence gap is specifically independent replication, the most valuable next experiment is a literature-based feasibility check on whether the Instone 2024 preprint has since been published or replicated in an independent HD mouse cohort, and whether any epidemiological data exists on SGLT2-inhibitor use and neurodegenerative-disease incidence, analogous to the epidemiology already cited for h110 (GLP-1R agonists).

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._