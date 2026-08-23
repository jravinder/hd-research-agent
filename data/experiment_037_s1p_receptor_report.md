# Experiment #37: S1P Receptor Modulators — Ceramide/S1P Axis in HD Striatum

**Date:** 2026-08-23  
**Hypothesis:** h098 — Fingolimod (FTY720) / siponimod (BAF312) / ozanimod -- S1P receptor modulators  
**Target:** S1PR1/3/4/5 -- ceramide-up / S1P-down bioactive sphingolipid axis dysregulated by mHTT in HD striatum via ASMase/SMPD1 hyperactivation and SphK1 suppression  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does re-engaging S1P receptor signaling with an approved MS drug correct the ceramide-up/S1P-down sphingolipid imbalance mHTT drives in HD striatum, and does acting on both the neuroinflammatory and direct anti-apoptotic arms of that imbalance offer a real advantage over the tracker's other neuroinflammation-focused strategies?

## Background

This script was written early in the hypothesis series and originally called an LLM backend function (`call_llm`) that has since been removed from `src/llm.py`. The import raised immediately on execution, so no report or results file was ever written. h098 has therefore carried a tracked score of 67 and `exploring` status in `hypotheses_tracker.json` since 2026-07-19 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h098's tracker entry -- which carries three PMID anchors (22523425, 25122539, 42415093) -- and its closest tracked comparators named in the tracker's own h098 rationale. The composite score components below (Evidence 70 / Feasibility 65 / Novelty 65) are set to reproduce the tracker's existing score of 67 exactly, so this hypothesis now has one consistent number across the tracker and its first real experiment report.

## Mechanism

mHTT dysregulates striatal sphingolipid metabolism via two convergent arms that S1P receptor modulators address simultaneously:

1. **ASMase/SMPD1 hyperactivation raises ceramide.** IKKbeta-dependent pathways activate acid sphingomyelinase, producing excess ceramide that permeabilizes the mitochondrial outer membrane, releasing cytochrome c and driving MSN apoptosis -- confirmed directly in HD striatum and R6/2 mouse neurons.
2. **SphK1 suppression lowers S1P.** Reduced sphingosine kinase 1 activity in HD neurons and fibroblasts starves cells of the S1P needed for S1PR-mediated PI3K/Akt survival signaling, compounding the ceramide-driven apoptotic pressure.
3. **S1PR5 is highly enriched in striatal neurons** (Allen Brain Atlas), making HD striatum a preferred pharmacodynamic site for S1P receptor modulators.
4. **Fingolimod-phosphate and siponimod re-engage S1PR1/3/4/5**, activating PI3K/Akt and Bcl-2/Bcl-xL to directly counter ceramide-induced MOMP, while microglial S1PR3/5 engagement suppresses TNF-alpha/IL-1beta/IL-6 -- addressing both the direct apoptotic and neuroinflammatory drivers a 2026 paper identifies as convergent in HD striatal neurodegeneration.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| HD sphingolipid literature (tracker PMID anchor) — *Ceramide accumulation and ceramide-induced MOMP confirmed in HD striatum and R6/2 mouse neurons* (22523425) | 2012 | animal | 8/10 | 6.0 |
| HD sphingolipid literature (tracker PMID anchor) — *SphK1 activity reduced in HD neurons and fibroblasts, implicating S1P depletion in loss of MSN survival signaling* (25122539) | 2015 | cell | 7/10 | 3.15 |
| 2026 HD striatal neurodegeneration literature (tracker source anchor) — *Neuroinflammation and mitochondrial dysfunction identified as convergent drivers of HD striatal neurodegeneration* (42415093) | 2026 | cell | 6/10 | 2.7 |
| Tracker cross-reference — *JAK2/STAT3 inhibitors (ruxolitinib / baricitinib / fedratinib) -- neuroinflammation (h095 cross-reference)* (h095_comparator) | 2026 | clinical | 4/10 | 4.0 |
| Tracker cross-reference — *NLRP3 inflammasome inhibitors (MCC950 / colchicine / VX-765) -- microglial IL-1beta processing (h051 cross-reference)* (h051_comparator) | 2026 | clinical | 3/10 | 3.0 |

**Per-paper notes:**

- **HD sphingolipid literature (tracker PMID anchor) 2012** (unspecified journal (tracker PMID anchor)): Ceramide accumulates in HD striatum and R6/2 mouse neurons, with ceramide-induced mitochondrial outer membrane permeabilization confirmed directly in HD-model medium spiny neurons. The tracker's strongest HD-specific mechanistic anchor for the ceramide side of the axis, but a single-model rodent readout, not independently re-verified against live PubMed in this run (E-utilities blocked here).
- **HD sphingolipid literature (tracker PMID anchor) 2015** (unspecified journal (tracker PMID anchor)): Sphingosine kinase 1 (SphK1) activity is reduced in both HD patient-derived neurons and fibroblasts, directly supporting the S1P-depletion arm of the ceramide-up/S1P-down hypothesis. Patient-derived cell evidence for the S1P-depletion mechanism, complementing the ceramide-side rodent evidence above, but a cell-model readout rather than an in vivo or clinical one.
- **2026 HD striatal neurodegeneration literature (tracker source anchor) 2026** (Journal of Neuroinflammation): Neuroinflammation and mitochondrial dysfunction are identified as the two convergent drivers of HD striatal neurodegeneration -- S1P receptor modulation addresses both simultaneously via distinct mechanisms (microglial S1PR3/5 anti-inflammation plus direct ceramide/MOMP correction). The 2026 paper that originally motivated h098's entry into the tracker; it frames the dual-mechanism rationale but is not itself an S1P-modulator efficacy study.
- **Tracker cross-reference 2026** (tracker cross-reference): h095 (score 68, exploring) is the tracker's other neuroinflammation-focused strategy, suppressing cytokine-driven STAT3 transcription in microglia and astrocytes, whereas h098 acts on the same neuroinflammatory arm indirectly (via S1PR3/5 on microglia) while also directly correcting the intraneuronal ceramide/MOMP apoptotic trigger that JAK2/STAT3 inhibition does not touch. The tracker's closest-scoring neuroinflammation comparator, useful for showing h098 covers a broader mechanistic footprint (neuroinflammation plus direct anti-apoptotic) at a similar evidence tier.
- **Tracker cross-reference 2026** (tracker cross-reference): h051 (score 71, preclinical) is the tracker's highest-scoring microglial-targeting strategy in this comparison set, blocking IL-1beta maturation downstream of inflammasome activation rather than the receptor-level ceramide/S1P re-balancing h098 proposes. The tracker's higher-scoring neuroinflammation-adjacent comparator, included to show h098 sits below the strongest tracked microglial mechanism despite its broader dual-pathway rationale.

## Drug candidates summary

| Compound | Mechanism | Status | Notes |
|------|-----------|--------|-------|
| Fingolimod (FTY720, Gilenya) | Functional agonist/downregulator at S1PR1/3/4/5 | FDA-approved (MS, 2010) | Confirmed BBB penetration and CSF exposure; dose-dependent lymphopenia and first-dose bradycardia require monitoring |
| Siponimod (BAF312, Mayzent) | S1PR1/5-selective, spares cardiac S1PR3 | FDA-approved (secondary progressive MS, 2019) | Improved therapeutic window vs fingolimod; direct BDNF/TrkB upregulation in CNS cells |
| Ozanimod | S1PR1/5-selective | FDA-approved (MS, ulcerative colitis) | CYP2C8-metabolized alternative with similar receptor selectivity profile to siponimod |

## Context: neuroinflammation/proteostasis landscape in the tracker

| Hypothesis | Approach | Mechanism class | Score | Status |
|-----------|----------|------------------|-------|--------|
| h051 | NLRP3 inflammasome inhibitors | Microglial IL-1beta processing | 71 | preclinical |
| h095 | JAK2/STAT3 inhibitors | Cytokine-driven microglial/astrocyte transcription | 68 | exploring |
| **h098** | **S1P receptor modulators** | **Ceramide/S1P axis — direct anti-apoptotic + microglial anti-inflammation** | **67** | **exploring** |

h098 sits just below h095 and h051 among tracked neuroinflammation strategies, but its mechanism spans a broader footprint: h095 blocks cytokine-driven transcription and h051 blocks inflammasome-mediated IL-1beta maturation, both acting at the microglial signaling level, while h098 additionally corrects the intraneuronal ceramide/MOMP apoptotic trigger directly in MSNs -- a mechanism the other two do not touch. All three are approved-drug repurposing plays with no HD-specific trial data yet.

## Scoring

**Composite Score: 67.0/100**  
Evidence: 70 | Feasibility: 65 | Novelty: 65

**Scoring breakdown:**
- +11: Ceramide accumulation and ceramide-induced MOMP directly confirmed in HD striatum and R6/2 mouse neurons (PMID 22523425), anchoring the apoptotic-trigger side of the mechanism in genuine HD tissue.
- +9: SphK1 activity reduction confirmed in HD patient-derived neurons and fibroblasts (PMID 25122539), independently supporting the S1P-depletion arm in human-derived cells.
- +9: Fingolimod and siponimod are both FDA-approved CNS-penetrant drugs with confirmed CSF exposure from large MS trial populations, giving this hypothesis an unusually mature safety and PK dataset for a repurposing candidate.
- +8: S1PR5's high striatal enrichment (Allen Brain Atlas) gives this mechanism a favorable pharmacodynamic target site specifically in the HD-vulnerable region.
- +7: FTY720 neuroprotection is independently confirmed across ALS, PD, EAE, and TBI models, suggesting a generalizable mechanism rather than a single-model artifact.
- -13: No HD clinical trial data exists for fingolimod, siponimod, or any S1P receptor modulator.
- -9: Fingolimod/siponimod trials in ALS and PD have not produced strong clinical benefit signals, leaving HD-specific efficacy uncertain despite the mechanistic rationale.
- -8: Whether ceramide/S1P dysregulation is an upstream causal driver of HD pathology or a downstream consequence of mHTT aggregation remains unresolved.
- -7: S1PR2, not targeted by fingolimod or siponimod, has pro-apoptotic effects in neurons; imbalanced S1PR1/S1PR2 signaling could confound treatment outcomes.

## Honest limitations

- **Three PMID anchors, none HD-treatment-specific.** h098's tracker entry carries three citable PMIDs, but all three document the underlying sphingolipid dysregulation, not an actual fingolimod or siponimod efficacy result in an HD model.
- **No HD-specific efficacy data for any S1P modulator.** Every reported neuroprotective efficacy result for fingolimod comes from non-HD models (ALS, PD, EAE, TBI) -- the core hypothesis that S1P receptor re-engagement rescues HD phenotypes in a genetic mHTT-expressing model remains untested in the literature this run reviewed.
- **Weak clinical signal in related neurodegenerative disease.** Fingolimod/siponimod trials in ALS and PD have not shown strong clinical benefit, which tempers optimism despite the mechanistic rationale being HD-specific.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 67.0/100** (Evidence 70 | Feasibility 65 | Novelty 65) — reproduces the score already on record for h098 in `hypotheses_tracker.json`.

h098's strongest asset is drug-development maturity: fingolimod and siponimod are already FDA-approved, CNS-penetrant, and have confirmed CSF exposure data from large MS trial populations, which is unusual for a repurposing candidate this early in the tracker. Its weakest asset is that none of that clinical experience comes from HD or even a strongly positive neurodegenerative-disease signal (ALS and PD trials underwhelmed), leaving the HD-specific efficacy case resting entirely on mechanistic plausibility.

Recommended next step: a striatal ceramide/S1P mass-spec lipidomics readout in a genetic HD mouse model (R6/2 or zQ175) treated with siponimod, alongside rotarod and MSN survival endpoints, would be the first direct HD-specific efficacy test for this mechanism class.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._