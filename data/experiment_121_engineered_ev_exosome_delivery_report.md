# Experiment #121 — Engineered Extracellular Vesicles (EVs) / Exosomes as an HD Delivery Platform

**Date:** 2026-08-12  
**Hypothesis:** h060  
**Target:** BBB-crossing nanoparticle delivery platform carrying siRNA/mHTT, BDNF, or other neuroprotective cargo to striatal neurons  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

An active recruiting clinical trial, 'Extracellular Vesicles for HD', confirms the field is already testing engineered EVs as an HD therapeutic delivery modality. EVs are naturally occurring 50-150 nm lipid-bilayer particles that cross the blood-brain barrier via endocytosis -- a route that could solve the CNS delivery bottleneck limiting every ASO and siRNA therapy in the tracker to invasive intrathecal dosing. It is the tracked hypothesis with the most clinically advanced status ('in_trials') that had no dedicated experiment before this run.

**Why this differs from mechanisms already tracked:** h056 (ALN-HTT02) targets the same mHTT-lowering payload class (siRNA) but through conventional intrathecal dosing, not an EV carrier -- it says nothing about how to reach the striatum without repeat lumbar punctures. h037 (BDNF-TrkB activators) addresses one candidate EV cargo (trophic support) but as an oral small molecule requiring no delivery platform at all. h060 is the only tracked hypothesis proposing a general-purpose BBB-crossing carrier that could, in principle, deliver either payload class -- or act as a passive decoy for secreted extracellular mHTT with no genetic cargo at all.

**Honest limitation:** cargo loading efficiency for engineered EVs is low and poorly standardized, brain-region targeting specificity is an open problem (most EVs distribute broadly rather than concentrating in striatum), and clinical-scale manufacturing is expensive and non-standardized. The recruiting trial's actual cargo and primary endpoint are not fully disclosed in public trial data, so it may prove to be a diagnostic/biomarker study rather than a therapeutic one.

## Strategies Evaluated

### Strategy A: Engineered EV/exosome delivery platform (h060)
**Composite Score: 60.0/100**  
Evidence: 55 | Feasibility: 60 | Novelty: 68

**Rationale:** An active recruiting clinical trial ('Extracellular Vesicles for HD') confirms the field is testing EVs as an HD therapeutic modality. EVs are 50-150 nm lipid-bilayer particles that cross the BBB via endocytosis, and can be loaded with siRNA targeting mHTT, BDNF mRNA, or neuroprotective miRNAs -- or used unloaded as biological decoys to sequester secreted extracellular mHTT.

**Mechanism:** Cell-derived EV isolation/engineering -> cargo loading (siHTT, BDNF mRNA, or neuroprotective miRNA) -> systemic or intranasal administration -> BBB crossing via endocytosis -> striatal cargo release, OR unloaded EVs acting as passive decoys binding secreted extracellular mHTT before it seeds new cells

**Scoring breakdown:**
- +20: Active recruiting clinical trial confirms the platform is already in human testing, not purely preclinical
- +15: Natural BBB crossing solves the primary CNS delivery bottleneck that limits ASOs (h014, h026, h032) and siRNA (h056) to invasive intrathecal dosing
- +15: No viral vector required -- avoids AAV seroprevalence exclusion and packaging-capacity limits that constrain h033/h034
- +10: Mesenchymal stem cell-derived EVs are immunologically well-tolerated with no anti-DNA/anti-capsid immune response risk
- -25: Cargo loading efficiency is low and difficult to standardize -- therapeutic dose per EV is poorly controlled compared to defined-stoichiometry ASO/siRNA dosing
- -15: Brain-region targeting specificity is unresolved -- most engineered EVs distribute broadly rather than concentrating in striatum
- -10: Clinical-scale EV manufacturing is expensive and not yet standardized across GMP facilities
- -10: The recruiting trial's cargo and primary endpoint are not fully disclosed -- it may be a diagnostic/biomarker study rather than a therapeutic one

### Strategy B: ALN-HTT02 siRNA/RNAi via intrathecal dosing (h056, comparator)
**Composite Score: 54.0/100**  
Evidence: 62 | Feasibility: 55 | Novelty: 40

**Rationale:** The already-tracked comparator addressing the same mHTT-lowering payload class (siRNA against HTT mRNA) but delivered by conventional intrathecal dosing rather than an EV carrier -- Phase 1, recruiting since Oct 2024, 66 patients (NCT06585449).

**Mechanism:** Intrathecal siRNA injection -> CNS distribution via CSF -> RISC loading -> catalytic, sequence-specific HTT mRNA cleavage, independent of any EV-based BBB-crossing mechanism

**Scoring breakdown:**
- +20: Defined, standardized siRNA dosing with a conventional, well-characterized delivery route (intrathecal) already used by tominersen and other ASOs
- +10: RISC-mediated catalytic cleavage gives durable knockdown per dose compared to single-turnover ASO mechanisms
- -20: Intrathecal dosing is invasive and requires repeat lumbar punctures, unlike the systemic/intranasal administration EVs could enable
- -15: Delivery is confined to CSF-accessible regions -- does not solve the deep-parenchymal, striatum-specific distribution problem EVs aim to address

### Strategy C: BDNF-TrkB pathway activation without a delivery platform (h037, comparator)
**Composite Score: 53.5/100**  
Evidence: 48 | Feasibility: 78 | Novelty: 28

**Rationale:** The already-tracked comparator addressing one of the same candidate EV cargo payloads (BDNF pathway support) but as a small-molecule/oral intervention requiring no delivery platform, carrier engineering, or manufacturing at all.

**Mechanism:** Oral small-molecule TrkB agonism or BAF-complex-mediated BDNF transcriptional activation -> elevated trophic signaling in surviving striatal neurons, with no carrier engineering, no cargo-loading step, and no BBB-crossing platform dependency

**Scoring breakdown:**
- +25: Conventional oral small-molecule route -- no platform manufacturing, no cargo loading, no novel carrier regulatory pathway to establish
- -20: Cannot deliver siRNA/mHTT-lowering cargo at all -- addresses only the trophic-support use case, not the mHTT-lowering or decoy-sequestration mechanisms EVs could enable
- -15: BBB penetration and sustained TrkB activation at a therapeutic window remain open pharmacological challenges for this class independent of any delivery innovation

## Conclusions

**Best strategy: Engineered EV/exosome delivery platform (h060) (Score: 60.0/100)**

Engineered EVs/exosomes (h060) score highest primarily on solving the CNS delivery bottleneck non-invasively -- a platform-level advantage no single-payload comparator can match -- while losing significant points on unstandardized cargo loading and unresolved brain-targeting specificity. ALN-HTT02 (h056) offers a more defined, dosable siRNA payload but remains bound to invasive intrathecal delivery. BDNF-TrkB activators (h037) are the most feasible near-term option by avoiding any delivery-platform dependency, but cannot carry a genetic mHTT-lowering payload at all.

Recommended next steps:
1. Track the 'Extracellular Vesicles for HD' recruiting trial for disclosed cargo composition and primary endpoints as it progresses
2. Compare EV-delivered siHTT efficacy against ALN-HTT02's intrathecal dosing once both report human pharmacodynamic data
3. Evaluate whether unloaded EVs functioning as passive mHTT decoys (per the extracellular mHTT finding, h016) could serve as a lower-risk first-in-class readout ahead of loaded-cargo trials
4. Watch for standardization progress in clinical-scale EV manufacturing, the single biggest practical barrier to broader adoption of this platform

**Honest assessment:** this hypothesis ranks highest here on platform-level potential and being the only route so far shown to be BBB-crossing and non-invasive, not on demonstrated clinical efficacy -- the recruiting trial's design and cargo are not yet public, and EV-based CNS delivery for HD remains unproven in humans.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._