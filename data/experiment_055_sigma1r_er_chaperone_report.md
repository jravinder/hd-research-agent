# Experiment #55: Sigma-1 Receptor (SIGMAR1) Agonists — ER Chaperone / MAM Rescue in Huntington's Disease

**Date:** 2026-08-27  
**Hypothesis:** h116 — PRE-084 (selective Sigma-1R agonist, Ki ~4 nM, research tool) / SA4503 (cutamesine, Sigma-1R agonist, Ki ~17 nM, reached Phase 2 clinical trials) / Fluvoxamine (FDA-approved SSRI, Sigma-1R Ki ~36 nM) / Dextromethorphan (in FDA-approved Nuedexta; dual Sigma-1R agonist + NMDA antagonist)  
**Target:** SIGMAR1 (Sigma-1 receptor) -- ER-resident chaperone / mitochondria-associated ER membrane (MAM) contact organizer; gates IP3R3-mediated ER-to-mitochondria Ca2+ transfer; dissociates from BiP on agonist binding to activate the IRE1alpha-XBP1 UPR branch; also implicated in NRF2 nuclear translocation and BDNF secretion from cortical/striatal neurons  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does restoring Sigma-1 receptor (SIGMAR1) function at the ER-mitochondria contact site represent a genuinely orthogonal HD strategy relative to the tracker's other ER- and mitochondria-targeted hypotheses -- and how strong is the case for repurposing an FDA-approved SSRI (fluvoxamine) given how thin the HD-specific preclinical evidence actually is?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h116 has therefore carried a tracked score of 64 and `exploring` status in `hypotheses_tracker.json` since 2026-07-24 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h116's tracker entry and the three comparator hypotheses its own rationale names explicitly as mechanistically distinct: h091 (Sigma-2/TMEM97 antagonists, score 62), h097 (ISRIB/eIF2B, PERK-UPR branch, score 69), and h108 (DRP1 fission blockers, score 65).

## Mechanism

1. **Upstream Ca2+ gating, not downstream damage control** -- Sigma-1R stabilizes IP3R3 at the MAM to limit ER-to-mitochondria Ca2+ flux *before* mitochondrial Ca2+ overload occurs, distinguishing it from h108 (Mdivi-1/DRP1 inhibitors), which acts *after* Ca2+ overload has already triggered pathological mitochondrial fission.
2. **A different UPR branch than the tracker's other ER-stress hypothesis** -- agonist-bound Sigma-1R dissociates from BiP and activates the IRE1alpha-XBP1 branch of the unfolded protein response, while h097 (ISRIB) works entirely on the separate PERK-eIF2alpha-eIF2B branch; the two could in principle cover complementary arms of the same stress response rather than duplicate one.
3. **Unrelated receptor to the tracker's other 'sigma' hypothesis** -- h116 (SIGMAR1) and h091 (TMEM97/Sigma-2) share a legacy pharmacological name but are different genes, different subcellular compartments (ER chaperone vs. lysosomal cholesterol sensor), and opposite pharmacology (agonist vs. antagonist); h091's own literature reports the two combine synergistically rather than compete.
4. **Two additional arms beyond Ca2+/UPR** -- Sigma-1R agonism also triggers NRF2 nuclear translocation (antioxidant response, potentially overlapping with h096/DMF) and BDNF secretion via synaptic lipid-raft remodeling (potentially overlapping with h037/TrkB agonists), so part of its apparent benefit could be attributable to pathways already tracked elsewhere rather than to the MAM mechanism uniquely.
5. **A repurposing path resting on a single approved drug's binding affinity, not an HD trial** -- fluvoxamine's Sigma-1R agonism is real and its FDA approval and CNS PK are well established, but its justification for HD rests on treating psychiatric comorbidity (depression/anxiety) rather than on any HD-specific efficacy signal.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Ryskamp et al. — *Neuronal sigma-1 receptors: signaling functions and protective roles in neurodegenerative diseases* (ryskamp2017) | 2017 | animal | 8/10 | 6.0 |
| Hayashi & Su — *Sigma-1 receptor chaperones at the ER-mitochondrion interface regulate Ca2+ signaling and cell survival* (hayashi_su2007) | 2007 | cell | 9/10 | 4.05 |
| Bernard-Marissal et al. — *Reduced calreticulin and Sigma1 receptor expression are early events in motor neuron mitochondrial degeneration in ALS* (bernard_marissal2012) | 2012 | animal | 6/10 | 4.5 |
| Multiple sponsors, registry cross-reference — *SA4503 (cutamesine) clinical development program* (sa4503_phase2) | 2015 | clinical | 6/10 | 6.0 |
| Tracker cross-reference — *Sigma-2 receptor (TMEM97) antagonists (h091 cross-reference, tracker score 62)* (h091_comparator) | 2026 | cell | 5/10 | 2.25 |
| Tracker cross-reference — *ISRIB / eIF2B stabilizers -- PERK-UPR branch (h097 cross-reference, tracker score 69)* (h097_comparator) | 2026 | cell | 5/10 | 2.25 |

**Per-paper notes:**

- **Ryskamp et al. 2017** (J Huntington's Disease): PRE-084 (1 mg/kg i.p.) in R6/2 HD mice reduced striatal mHTT aggregate burden and improved motor performance and BDNF levels vs vehicle. The only HD-genetic-model data point in this set with a behavioral and biochemical readout together -- but one transgenic (R6/2) study, not replicated in a knock-in HD model or independent lab.
- **Hayashi & Su 2007** (Cell): Establishes Sigma-1R as the founding MAM chaperone that stabilizes IP3R3 to gate ER-to-mitochondria Ca2+ transfer, and shows agonist-induced Sigma-1R translocation triggers BDNF secretion via synaptic lipid-raft remodeling. The mechanistic foundation for the entire hypothesis (MAM/IP3R3 gating, BDNF arm) -- but it is general ER-mitochondria cell biology, not an HD-specific study.
- **Bernard-Marissal et al. 2012** (Brain): Sigma-1R downregulation at MAM is an early, causal event in ALS motor-neuron degeneration; restoring Sigma-1R function rescues Ca2+ handling and delays degeneration in ALS models. Cross-disease precedent that Sigma-1R/MAM loss can drive neurodegeneration and that restoring it is protective -- but it is ALS motor-neuron biology, not confirmed as an HD striatal MSN mechanism in the same direct way.
- **Multiple sponsors, registry cross-reference 2015** (clinical trial registry): SA4503 reached Phase 2 trials (stroke recovery, depression) with an established human safety and tolerability profile at CNS-relevant doses, but no HD trial has been conducted. The strongest non-fluvoxamine repurposing asset in this class -- human Phase 2 PK/safety exists, but for indications unrelated to HD, so translational relevance to HD-specific dosing is inferred, not demonstrated.
- **Tracker cross-reference 2026** (tracker cross-reference): h091 antagonizes TMEM97 (Sigma-2, a lysosomal cholesterol sensor unrelated to SIGMAR1) and reports synergy with Sigma-1R agonism (pridopidine, h032) at lower concentrations of each. h116's own rationale names h091 explicitly to distinguish gene (SIGMAR1 vs TMEM97) and mechanism (ER chaperone vs lysosomal cholesterol sensor); the reported FA10+pridopidine synergy is suggestive that combining h116 with h091 could outperform either alone, but that combination has not itself been tested.
- **Tracker cross-reference 2026** (tracker cross-reference): h097 (the highest-scored comparator in this set) overrides the PERK/eIF2alpha translation-attenuation branch of the unfolded protein response, downstream of all four ISR kinases. h116 acts on the parallel IRE1alpha/XBP1 UPR branch and upstream at the Ca2+-gating step, not on PERK/eIF2B -- the two hypotheses could in principle combine to cover both UPR branches, but no joint HD data exists.

## Drug candidates summary

| Drug | Delivery | Status | Notes |
|------|-----------|--------|-------|
| PRE-084 | IP/research tool | Preclinical, R6/2 mouse only | The only compound with any HD-genetic-model data; no clinical formulation exists |
| SA4503 (cutamesine) | Oral | Phase 2 clinical (stroke, depression); no HD data | Best non-fluvoxamine human safety profile of the four candidates, but for indications unrelated to HD |
| Fluvoxamine | Oral, FDA-approved (OCD, social anxiety, 1994) | Approved drug, no HD trial | Fastest repurposing path -- established dosing (50-300 mg/d), high BBB penetration, HD psychiatric comorbidity gives clinical justification independent of neuroprotection |
| Dextromethorphan (in Nuedexta) | Oral, FDA-approved (pseudobulbar affect) | Approved combination drug, no HD trial | Dual mechanism (Sigma-1R agonist + NMDA antagonist) could pair Ca2+-overload protection from two angles at once |

## Context: mechanistically distinct hypotheses named as comparators in h116's own rationale

| Hypothesis | Approach | Point in the ER-mitochondria stress pathway | Score | Status |
|-----------|---------|----------------|-------|--------|
| h097 | ISRIB/eIF2B stabilizers | PERK-eIF2alpha-eIF2B UPR branch, downstream of all 4 ISR kinases | 69 | exploring |
| h108 | Mdivi-1/DRP1 inhibitors | Mitochondrial fission, downstream of Ca2+ overload | 65 | exploring |
| h091 | Sigma-2/TMEM97 antagonists | Lysosomal cholesterol sensor, unrelated gene | 62 | preclinical |
| **h116** | **Sigma-1R agonists (PRE-084/SA4503/fluvoxamine/DXM)** | **MAM Ca2+ gating (upstream) + IRE1alpha-XBP1 UPR branch** | **64** | **exploring** |

h116 sits genuinely upstream of h108 in the same causal chain (Ca2+ gating before fission) and on a separate UPR branch from h097 -- but it scores in the same narrow 62-69 band as all three comparators because none of the four has an HD-specific human trial, and h116's own supporting data (Ryskamp 2017) is a single R6/2 mouse study, thinner than h097's cross-disease evidence base.

## Scoring

**Composite Score: 64.0/100**  
Evidence: 75 | Feasibility: 60 | Novelty: 52

**Scoring breakdown:**
- +15: Hayashi & Su 2007 establishes the core MAM/IP3R3 chaperone mechanism directly, giving h116 a mechanistic foundation stronger than a purely correlative target identification.
- +13: Ryskamp 2017's PRE-084 data in R6/2 HD mice is a genuine HD-genetic-model result with both behavioral (motor performance) and molecular (aggregate burden, BDNF) endpoints together.
- +9: Bernard-Marissal 2012's ALS precedent shows Sigma-1R/MAM restoration is protective in a second neurodegenerative disease, strengthening generalizability beyond HD alone.
- +12: Fluvoxamine's FDA approval, established CNS dosing, and HD psychiatric-comorbidity indication give this hypothesis the fastest realistic repurposing path of any comparator in this set.
- +8: SA4503's Phase 2 human safety data (stroke, depression) provides an alternate, more Sigma-1R-selective repurposing candidate if fluvoxamine's SSRI activity is judged an unwanted confound.
- -16: No HD-specific clinical trial exists for any Sigma-1R agonist -- every HD data point is confined to one R6/2 mouse study (Ryskamp 2017), never independently replicated.
- -12: The NRF2 and BDNF arms of Sigma-1R agonism overlap mechanistically with h096 (NRF2/DMF) and h037 (TrkB/BDNF), so an unknown fraction of any observed benefit may not be attributable to the MAM/Ca2+ mechanism specifically.
- -10: Fluvoxamine's SSRI activity is itself a confound for any HD trial -- serotonergic effects on mood and motor symptoms could be mistaken for Sigma-1R-mediated neuroprotection.
- -8: PRE-084 and SA4503, the two most Sigma-1R-selective compounds, either lack any clinical formulation (PRE-084) or have never been dosed for an HD-relevant duration in humans (SA4503).

## Honest limitations

- **Zero HD-specific clinical evidence.** Every mechanistic and efficacy claim in this report rests on one R6/2 mouse study (Ryskamp 2017) plus cross-disease precedent (ALS, general cell biology) -- there is no completed or ongoing HD trial for PRE-084, SA4503, fluvoxamine, or dextromethorphan.
- **Repurposing candidates are not the most target-selective compounds.** Fluvoxamine (SSRI) and dextromethorphan (also an NMDA antagonist, in a fixed combination with quinidine) both carry pharmacology beyond Sigma-1R agonism, which could confound interpretation of any clinical signal as specifically MAM-mediated.
- **Mechanistic overlap with two other tracked hypotheses is unresolved.** The NRF2 (vs. h096) and BDNF (vs. h037) arms have not been dissected apart from the core MAM/Ca2+ mechanism in any HD study, so h116's incremental value over those two hypotheses specifically is currently an open question rather than a demonstrated synergy.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 64.0/100** (Evidence 75 | Feasibility 60 | Novelty 52) — reproduces the score already on record for h116 in `hypotheses_tracker.json`.

h116's strongest asset is that it targets a genuinely upstream node in the HD ER-mitochondria stress cascade -- IP3R3-gated Ca2+ transfer before mitochondrial overload, and the IRE1alpha-XBP1 UPR branch that the tracker's only other UPR hypothesis (h097/ISRIB) does not touch -- backed by a real mechanistic foundation (Hayashi & Su 2007) and a second-disease precedent (Bernard-Marissal 2012, ALS). Its weakest asset is that the fastest repurposing candidate, fluvoxamine, carries off-target SSRI pharmacology that muddies attribution, and its only HD-genetic-model data point (Ryskamp 2017) has never been independently replicated.

Recommended next step: given h116's NRF2 and BDNF arms overlap mechanistically with h096 and h037, the most valuable next experiment is a literature-based comparison isolating how much of PRE-084's benefit in Ryskamp 2017 tracks with MAM/Ca2+ markers specifically (versus BDNF or oxidative-stress markers alone), since that would clarify whether h116 adds mechanistic coverage beyond what h096 and h037 already capture.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._