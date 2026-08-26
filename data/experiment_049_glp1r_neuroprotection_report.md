# Experiment #49: GLP-1 Receptor Agonists for HD Neuroprotection (BDNF/CREB axis)

**Date:** 2026-08-26  
**Hypothesis:** h110 — Semaglutide (Ozempic/Wegovy) / Liraglutide (Victoza/Saxenda) / Exenatide (Byetta/Bydureon) -- GLP-1 receptor agonists  
**Target:** GLP-1R (Glucagon-Like Peptide-1 Receptor) -- Gs-coupled GPCR on striatal MSNs, microglia, and astrocytes; cAMP/PKA/CREB -> BDNF transcription axis; NF-kB suppression in microglia; mTORC1/autophagy modulation; brain insulin signaling restoration  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does GLP-1R agonism (semaglutide / liraglutide / exenatide) address the ~70% striatal BDNF deficit that is one of the earliest and most consistent molecular features of HD, via the cAMP/PKA/CREB axis, and how does h110 relate to the tracker's other GLP-1R and anti-neuroinflammatory hypotheses it names or overlaps with?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h110 has therefore carried a tracked score of 67 and `exploring` status in `hypotheses_tracker.json` since 2026-07-22 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h110's tracker entry and the two comparator hypotheses its own rationale names explicitly: h051 (NLRP3 inflammasome inhibitors) and h107 (P2X7R antagonists), both downstream nodes on the same anti-neuroinflammatory axis GLP-1R agonism is proposed to act upstream of via NF-kB suppression.

**Honest finding surfaced by this run, not smoothed over:** `hypotheses_tracker.json` separately tracks **h046** -- the identical drug class (semaglutide/liraglutide/lixisenatide, score 74, preclinical) -- with a different mechanistic write-up (AMPK-mitophagy/neuroinflammation, anchored on the SPARK lixisenatide Parkinson's trial) that h110's own rationale never cites. h110 and h046 read as near-duplicate hypotheses on the same three drugs, tracked independently with two different scores. This run flags the overlap explicitly rather than treating h110 as fully independent evidence for the tracker's GLP-1R coverage.

## Mechanism

1. **BDNF transcriptional rescue** -- GLP-1R activation on striatal MSNs (Gs-coupled GPCR) triggers cAMP -> PKA -> CREB phosphorylation -> BDNF exon IV promoter transcription, potentially supplementing the cortically-supplied BDNF that mHTT disrupts via impaired anterograde transport and REST/NRSF-mediated transcriptional silencing.
2. **Anti-neuroinflammatory suppression** -- GLP-1R activation on microglia suppresses NF-kB signaling, reducing IL-1b/TNF-a release upstream of the NLRP3-inflammasome/pyroptosis cascade that h051 and h107 target more directly downstream.
3. **Autophagy and brain insulin signaling** -- GLP-1R activation modulates mTORC1/ULK1-mediated autophagy flux and restores IRS-1/Akt/FOXO3 brain insulin signaling, both reported as impaired in HD striatal tissue.
4. **BBB penetration is the rate-limiting step** -- semaglutide reaches only ~0.1% of plasma concentration in brain tissue (Gabery et al. 2020), meaning therapeutic CNS exposure requires systemic doses that carry GI tolerability tradeoffs.
5. **Cross-disease clinical precedent** -- exenatide's Parkinson's Phase 2 trial (Aviles-Olmos 2014) showed an 18-month durable motor benefit vs. placebo, the strongest existing evidence that this drug class can modify a neurodegenerative disease course in humans, though not yet tested in HD.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| unspecified (tracker source anchor, 2019) — *Liraglutide improves motor function and reduces striatal atrophy in R6/1 HD mice* (31495793) | 2019 | animal | 8/10 | 6.0 |
| Gabery et al. — *Semaglutide brain penetration in rodents and NHPs (Gabery et al. 2020, JCI Insight)* (h110_gabery_2020) | 2020 | animal | 6/10 | 4.5 |
| Aviles-Olmos et al. — *Exenatide Phase 2 Parkinson's trial cross-disease precedent (Aviles-Olmos 2014)* (h110_exenatide_pd) | 2014 | clinical | 7/10 | 7.0 |
| Tracker cross-reference — *NLRP3 inflammasome inhibitors (h051 cross-reference)* (h051_comparator) | 2026 | cell | 6/10 | 2.7 |
| Tracker cross-reference — *P2X7R antagonists / purinergic neuroinflammation (h107 cross-reference)* (h107_comparator) | 2026 | clinical | 5/10 | 5.0 |
| Tracker cross-reference — *GLP-1R agonists, separately tracked (h046 cross-reference -- not cited by h110's own rationale)* (h046_duplicate_flag) | 2026 | cell | 9/10 | 4.05 |

**Per-paper notes:**

- **unspecified (tracker source anchor, 2019) 2019** (unspecified): Liraglutide 50 nmol/kg i.p. in R6/1 HD mice improved rotarod performance, reduced striatal atrophy, and reduced mHTT aggregate burden vs. controls -- the tracker's sole HD genetic-model proof-of-concept for this hypothesis. Single HD genetic mouse model study using peripheral IP dosing; unclear whether benefit is CNS-direct or mediated by peripheral metabolic/weight effects, since HD mice are hypophagic by late stage.
- **Gabery et al. 2020** (JCI Insight): Semaglutide brain concentration measured at approximately 0.1% of plasma concentration -- low but sufficient for GLP-1R occupancy at ng/g brain concentrations. Low BBB penetrance means therapeutic CNS concentrations require high systemic doses, which carries GI tolerability tradeoffs relevant to trial design in an HD population that may already have dysphagia.
- **Aviles-Olmos et al. 2014** (J Clin Invest): 18-month durable motor benefit vs. placebo in Parkinson's disease, establishing class-level CNS efficacy for GLP-1R agonists in a synucleinopathy neurodegenerative disease. Cross-disease clinical precedent, not HD-specific -- no completed HD clinical trial exists for any GLP-1R agonist as of 2026.
- **Tracker cross-reference 2026** (tracker cross-reference): h051 (MCC950 / colchicine / VX-765, score 71, exploring) inhibits the NLRP3 inflammasome / caspase-1 / IL-1b+IL-18 pyroptotic axis directly in HD microglia. h110's own tracker rationale names h051 explicitly as a downstream node on the same anti-neuroinflammatory axis GLP-1R agonism acts upstream of via NF-kB suppression.
- **Tracker cross-reference 2026** (tracker cross-reference): h107 (P2X7R antagonists, score 63, Experiment #46) reduces cytokine release and improves rotarod in R6/2 mice by blocking the purinergic trigger for NLRP3 priming, and has completed human Phase 2 dosing (JNJ-54175446, PET-confirmed CNS occupancy, missed efficacy endpoint). h110's own tracker rationale names h107 alongside h051 as a downstream node on the same NLRP3-suppression cascade; h107 already has human dosing/PET data that h110 lacks entirely.
- **Tracker cross-reference 2026** (tracker cross-reference): h046 (semaglutide/liraglutide/lixisenatide, score 74, preclinical) targets the identical drug class -- GLP-1R agonists -- via a mechanistic write-up emphasizing NF-kB suppression, AMPK-mitophagy, and the SPARK Parkinson's trial (lixisenatide), while h110 emphasizes the same drug class via a BDNF/CREB write-up plus the Aviles-Olmos exenatide precedent. Honest finding of this run: h110 and h046 appear to be near-duplicate hypotheses on the same three drugs, tracked independently with different scores (74 vs. 67) and non-overlapping supporting narratives -- flagged here rather than silently reproducing a redundant entry as if it were fully independent.

## Drug candidates summary

| Drug | Delivery | Status | Notes |
|------|-----------|--------|-------|
| Semaglutide (Ozempic/Wegovy) | Weekly SC injection or oral | FDA-approved (T2D/obesity), no HD trial | Lowest measured brain penetration (~0.1% plasma) of the three |
| Liraglutide (Victoza/Saxenda) | Daily SC injection | FDA-approved (T2D/obesity); sole HD genetic-model data point (PMID 31495793) | Smaller, more lipophilic than semaglutide -- plausibly better CNS exposure, not directly compared |
| Exenatide (Byetta/Bydureon) | BID injection or weekly ER | FDA-approved (T2D); Parkinson's Phase 2 precedent (Aviles-Olmos 2014) | Shortest peptide of the three; PD trial is the strongest cross-disease clinical signal for this class |

## Context: HD hypotheses on the same drug class or adjacent anti-inflammatory axis

| Hypothesis | Approach | Mechanism emphasis | Score | Status |
|-----------|---------|----------------|-------|--------|
| h046 | GLP-1R agonists (same 3 drugs) | AMPK-mitophagy, NF-kB suppression, SPARK trial anchor | 74 | preclinical |
| **h110** | **GLP-1R agonists (same 3 drugs)** | **cAMP/PKA/CREB -> BDNF, Aviles-Olmos PD trial anchor** | **67** | **exploring** |
| h051 | NLRP3 inflammasome inhibitors | Direct microglial NLRP3/caspase-1/IL-1b+IL-18 blockade | 71 | exploring |
| h107 | P2X7R antagonists | Purinergic trigger upstream of NLRP3 priming; human Phase 2 PET data | 63 | exploring |

h110 and h046 are very likely a tracked duplicate pair on the same three drugs, each independently sourced and scored -- h046 sits higher, anchored on a completed Phase 2 readout in a different indication (SPARK/lixisenatide) plus an AMPK-mitophagy mechanism, while h110 is anchored on the earlier exenatide Parkinson's trial and a BDNF/CREB mechanism. Neither entry's rationale cites the other. h110 is also mechanistically upstream of h051 and h107 on the anti-neuroinflammatory axis by its own account, though both of those have more direct (h051) or more clinically advanced (h107) evidence at the node they act on.

## Scoring

**Composite Score: 67.0/100**  
Evidence: 70 | Feasibility: 80 | Novelty: 44

**Scoring breakdown:**
- +15: Genetic HD mouse model efficacy (R6/1, PMID 31495793) — improved rotarod, reduced striatal atrophy, reduced mHTT aggregate burden.
- +10: Cross-disease Phase 2 clinical precedent in a different neurodegenerative disease (exenatide, Parkinson's, 18-month durable motor benefit vs. placebo).
- +8: Measured (not merely assumed) BBB penetration data exists (Gabery et al. 2020), even though the ratio is low.
- +18: Multiple FDA-approved drugs already in broad clinical use with extensive human safety data — the fastest repurposing path of any HD candidate in the tracker.
- +6: Mechanistically upstream (via NF-kB suppression) of two tracked downstream anti-inflammatory hypotheses (h051, h107), giving it a plausible combination-therapy role.
- -10: No completed or ongoing HD-specific clinical trial exists; all HD evidence is a single genetic mouse study plus cross-disease extrapolation.
- -9: Low BBB penetration (~0.1% plasma for semaglutide) means therapeutic CNS exposure likely requires doses with GI tolerability tradeoffs, and the peripheral-dosing design of the sole HD mouse study leaves CNS-direct vs. metabolic mechanism unresolved.
- -14: Near-duplicate of h046, an independently tracked hypothesis on the identical three drugs — reduces this entry's novelty as a distinct addition to the tracker's drug-class coverage.
- -6: Disease-modifying claim is limited to downstream metabolic/inflammatory stress, not HTT CAG repeat instability or mHTT expression itself.

## Honest limitations

- **Single HD genetic-model study.** The core HD evidence rests on one 2019 R6/1 liraglutide study with peripheral IP dosing; no independent replication or CNS-direct dosing study exists.
- **Weight/metabolic confounding.** HD mice are hypophagic by late stage, so a peripherally-dosed GLP-1R agonist's benefit could be partly mediated by improved metabolic status rather than a direct CNS neuroprotective effect.
- **Low BBB penetration.** ~0.1% plasma brain concentration for semaglutide is a real translational constraint on CNS target engagement at tolerable systemic doses.
- **Tracker duplication.** h046 covers the identical drug class independently; this run's literature pass surfaced the overlap, which neither hypothesis's own rationale text acknowledges.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 67.0/100** (Evidence 70 | Feasibility 80 | Novelty 44) — reproduces the score already on record for h110 in `hypotheses_tracker.json`.

h110's strongest asset is feasibility: three FDA-approved drugs with deep human safety data and a cross-disease Phase 2 neurodegeneration precedent (exenatide/Parkinson's) make this among the fastest-to-trial hypotheses in the tracker. Its weakest asset is novelty as a distinct tracker entry -- it appears to duplicate h046's coverage of the same three drugs, and its HD-specific evidence is limited to one peripherally-dosed genetic mouse study.

Recommended next step: reconcile h110 and h046 into a single tracker entry (or explicitly document why they are kept separate) before either advances further, and prioritize a CNS-direct dosing study (intrathecal or intranasal) in an HD genetic mouse model to resolve whether the R6/1 liraglutide benefit is CNS-mediated or a peripheral metabolic effect.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._