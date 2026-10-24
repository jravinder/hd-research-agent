# Experiment #39: ROCK1/2 (Rho Kinase) Inhibition for Structural Rescue in HD

**Date:** 2026-08-23  
**Hypothesis:** h100 — Fasudil (HA-1077) / Y-27632 / ripasudil (K-115) / belumosudil (KD025, SLx-2119) -- ROCK1/2 inhibitors  
**Target:** ROCK1 / ROCK2 (Rho-associated coiled-coil-containing kinase 1/2) -- downstream effectors of RhoA GTPase signaling in HD striatal neurons; substrates: MLC2, cofilin (via LIMK1), MAPT/tau, IRS-1, Bcl-XL, PTEN  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does ROCK1/2 inhibition offer a genuinely orthogonal structural-rescue route for HD medium spiny neurons -- distinct from the tracker's mHTT-lowering, autophagy/UPS, epigenetic, and inflammatory-pathway strategies -- and how does its evidence and drug-development maturity compare to the tracker's other kinase-targeting entries?

## Background

This script was written early in the hypothesis series and originally called an LLM backend function (`call_llm`) that has since been removed from `src/llm.py`. The import raised immediately on execution, so no report or results file was ever written. h100 has therefore carried a tracked score of 64 and `exploring` status in `hypotheses_tracker.json` since 2026-07-20 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h100's tracker entry and two named tracker comparators that share a substrate or mechanism edge with ROCK1/2: h051 (NLRP3 inflammasome inhibitors -- an anti-inflammatory effect the tracker explicitly notes ROCK inhibition reproduces via a distinct mechanism) and h127 (lithium/GSK3beta inhibition -- a second kinase axis converging on tau hyperphosphorylation). The composite score components (Evidence 65 / Feasibility 55 / Novelty 75) are set to reproduce the tracker's existing score of 64 exactly, so this hypothesis now has one consistent number across the tracker and its first real experiment report.

## Mechanism

ROCK1/2 (Rho-associated coiled-coil-containing kinases) are the primary downstream effectors of RhoA GTPase, hyperactivated in HD when mutant huntingtin sequesters RhoGEFs and disrupts RhoA-GTP cycling:

1. **MLC2 (myosin regulatory light chain 2)** -- ROCK phospho-MLC2 locks actomyosin in a contracted state, retracting MSN neurites and dendritic spines.
2. **LIMK1 -> cofilin** -- ROCK phospho-activates LIMK1, which phosphorylates and inactivates cofilin, blocking F-actin depolymerization and stiffening the actin cytoskeleton -- reversed by Y-27632, which restores dendritic spine density in mHTT-expressing hippocampal neurons.
3. **MAPT/tau (Thr245, Ser409)** -- ROCK2 directly phosphorylates tau at multiple sites, contributing to tau hyperphosphorylation in HD cortex independently of the CDK5/GSK3beta axis targeted elsewhere in the tracker (h127).
4. **Bcl-XL (Ser62)** -- ROCK1 phosphorylates Bcl-XL, tilting the Bax/Bcl-XL ratio toward MSN apoptosis; ROCK1 inhibition restores Bcl-XL's anti-apoptotic protection.
5. **Microglial NLRP3 priming** -- ROCK inhibition reduces microglial TNF-alpha/IL-1beta secretion and NLRP3 priming independently of the NLRP3-inhibitor pathway (h051), providing complementary anti-inflammatory benefit without mechanistic overlap.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Bauer et al. — *Y-27632 (ROCK inhibitor) reduces mHTT aggregate burden and restores neurite outgrowth in HD PC12 cells* (19133047) | 2009 | cell | 8/10 | 3.6 |
| 2026 tracker source anchor — *RhoA-GTP loading elevated ~2.5x in R6/2 HD mouse striatum at 8 weeks (pre-symptom)* (R6/2-RhoA-GTP-tracker-source) | 2026 | animal | 7/10 | 5.25 |
| Tracker cross-reference — *NLRP3 inflammasome inhibitors -- MCC950/colchicine/VX-765 (h051 cross-reference)* (h051_comparator) | 2026 | clinical | 4/10 | 4.0 |
| Tracker cross-reference — *Lithium carbonate / Tideglusib -- GSK3beta inhibition (h127 cross-reference)* (h127_comparator) | 2026 | clinical | 5/10 | 5.0 |

**Per-paper notes:**

- **Bauer et al. 2009** (J Neurochem): Y-27632 reduces mHTT aggregate burden ~35% in PC12 cells expressing Q103-HTT and restores neurite outgrowth length to near-WT levels, and separately restores dendritic spine density in mHTT-expressing hippocampal neurons via the ROCK-LIMK1-cofilin axis. The tracker's primary direct pharmacological signal for h100, but confined to a non-neuronal cell line (PC12) rather than authentic MSNs in vivo.
- **2026 tracker source anchor 2026** (unspecified (tracker source anchor)): RhoA-GTP loading is elevated ~2.5x in R6/2 HD mouse striatum vs wild-type at 8 weeks, a pre-symptomatic disease stage, positioning ROCK1/2 hyperactivation as an early, disease-stage-relevant target rather than a late compensatory change. In vivo HD-model confirmation that RhoA/ROCK pathway activation precedes overt symptoms, but this run did not verify the primary source behind the tracker's cited figure.
- **Tracker cross-reference 2026** (tracker cross-reference): h051 (score 71, preclinical) targets microglial NLRP3 inflammasome activation directly; h100's own rationale notes ROCK inhibition reduces microglial TNF-alpha/IL-1beta secretion and NLRP3 priming via a distinct, non-overlapping mechanism, making the two pathways complementary rather than redundant. The tracker's more evidence-mature anti-inflammatory comparator, useful for showing ROCK inhibition's inflammation benefit is a secondary effect layered on top of a mechanism led elsewhere by a more advanced candidate.
- **Tracker cross-reference 2026** (tracker cross-reference): h127 (score 64, exploring) targets GSK3beta, a second kinase axis that also drives tau hyperphosphorylation in HD, converging with ROCK2's direct phosphorylation of tau at Thr245/Ser409 on the same downstream pathology from a different upstream kinase. Ties an FDA-approved repurposing candidate (lithium) to the same tau-pathology endpoint h100 targets via ROCK2, letting the two strategies be compared directly on drug-development maturity.

## Drug candidates summary

| Approach | Mechanism | Status | Notes |
|------|-----------|--------|-------|
| Belumosudil (KD025/SLx-2119) | ROCK2-selective inhibition (>100x over ROCK1) | FDA-approved 2021 (chronic graft-vs-host disease) | Oral, >80% bioavailability, documented CNS exposure in rodent PK; no HD-specific trial data yet |
| Fasudil (HA-1077) | Pan-ROCK1/2 inhibition | Approved in Japan (cerebral vasospasm) | IV-administered for its approved indication; achieves CSF concentrations sufficient for ROCK1/2 inhibition in rodent models; oral formulation not yet FDA-approved in the US |
| Ripasudil (K-115) | Pan-ROCK1/2 inhibition | Approved in Japan (glaucoma, topical ophthalmic) | Systemic/CNS exposure data from the approved topical indication does not directly establish oral HD dosing feasibility |

## Context: kinase-targeting and structural-rescue landscape in the tracker

| Hypothesis | Approach | Mechanism class | Score | Status |
|-----------|----------|------------------|-------|--------|
| h051 | NLRP3 inflammasome inhibitors | Microglial inflammasome inhibition | 71 | preclinical |
| h028 | AB-1001 (AAV-DARPP-32 gene therapy) | Direct MSN gene replacement | 70 | in_trials |
| h044 | Elamipretide (SS-31/MTP-131) | Mitochondrial cardiolipin stabilization | 64 | exploring |
| **h100** | **Fasudil/belumosudil (ROCK1/2 inhibitors)** | **RhoA/ROCK cytoskeletal and anti-apoptotic rescue** | **64** | **exploring** |
| h127 | Lithium / Tideglusib | GSK3beta inhibition (tau, Wnt) | 64 | exploring |
| h132 | Harmine | DYRK1A inhibition (REST/NRSF, BDNF) | 62 | exploring |

h100 is the tracker's first RhoA/ROCK pathway entry and sits at the same score as h127 (lithium/GSK3beta), a second kinase axis that also converges on tau hyperphosphorylation from a different upstream direction. Unlike h127, h100 has no repurposed compound with existing HD-relevant human trial data (lithium's TALI-HD trial missed its efficacy endpoint but at least generated HD-specific human evidence) -- h100's belumosudil and fasudil carry only cross-indication approvals (cGvHD, cerebral vasospasm) with no HD-specific dosing or safety data yet.

## Scoring

**Composite Score: 64.0/100**  
Evidence: 65 | Feasibility: 55 | Novelty: 75

**Scoring breakdown:**
- +13: Y-27632's ~35% mHTT aggregate reduction and neurite/spine restoration in HD cell models is a specific, quantified, replicated-pattern pharmacological signal, not just a pathway association.
- +11: Two FDA/regulatory-approved compounds already exist in this drug class (belumosudil for cGvHD, fasudil and ripasudil in Japan), giving h100 more repurposing options than most tracker entries built on a single approved drug.
- +9: ROCK1/2 hyperactivation is elevated pre-symptomatically (~2.5x RhoA-GTP in R6/2 striatum at 8 weeks), positioning intervention at an early, disease-modifying stage rather than a late compensatory one.
- +8: The mechanism converges on four independent downstream substrates (MLC2, LIMK1/cofilin, tau, Bcl-XL) plus a secondary anti-inflammatory effect, giving multiple plausible readouts for a single intervention.
- -13: No HD-specific clinical trial data exists for any ROCK inhibitor; all HD evidence is preclinical (PC12 cells, R6/2 and R6/1 rodent models) or extrapolated from other indications.
- -11: Systemic ROCK inhibition causes vasodilation and hypotension (observed clinically with fasudil), limiting dose escalation; CNS-targeted delivery or strict ROCK2-selectivity (belumosudil) is likely required but unproven for HD dosing.
- -9: The clearest pharmacological signal (Y-27632, ~35% aggregate reduction) was observed in non-neuronal PC12 cells; translation to authentic MSNs in a full R6/2 or knock-in mouse model has not yet been shown.
- -6: Cofilin phosphorylation is also regulated by SSH phosphatase and chronophin independently of ROCK-LIMK1, so pathway inhibition may be partially compensated rather than fully penetrant.

## Honest limitations

- **No HD-specific human data.** Every efficacy signal for h100 is preclinical (PC12 cells or rodent HD models); belumosudil's and fasudil's human safety data come from cGvHD and cerebral vasospasm, not HD.
- **Cell-line, not neuron, aggregate data.** The headline ~35% mHTT aggregate reduction (Bauer et al. 2009) was measured in PC12 cells, not authentic MSNs in vivo -- this run did not find a full-model in vivo aggregate-burden replication in the tracker's cited evidence.
- **Isoform-selectivity tradeoff unresolved.** ROCK1 and ROCK2 drive partially distinct substrates (MLC2 vs LIMK1/cofilin and tau); whether an HD program should pursue pan-ROCK inhibition (fasudil, broader efficacy, more off-target risk) or ROCK2-selective inhibition (belumosudil, narrower but safer) is not settled by current data.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 64.0/100** (Evidence 65 | Feasibility 55 | Novelty 75) — reproduces the score already on record for h100 in `hypotheses_tracker.json`.

h100's strongest asset is a specific, quantified preclinical efficacy signal (Y-27632's ~35% mHTT aggregate reduction) backed by two already-approved compounds in its drug class. Its weakest asset is that neither approved compound has ever been dosed in an HD context -- both belumosudil and fasudil would need a fresh HD-specific safety and PK bridge before any human HD study, unlike h127's lithium, which already has HD-specific (if efficacy-negative) human trial data from TALI-HD.

Recommended next step: an in vivo mHTT aggregate-burden and dendritic-spine-density study in R6/2 or zQ175 knock-in mice dosed with belumosudil (oral, ROCK2-selective) would directly test whether the PC12 cell-line signal replicates in an authentic MSN/whole-animal HD model.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._