# Experiment #110 — Wild-Type C9orf72 → Stat1 → Isg15 Proteasomal Axis in HD

**Date:** 2026-08-07  
**Hypothesis:** h174  
**Target:** C9orf72 → Stat1 → Isg15 → proteasome ISGylation axis  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

A Neurotherapeutics paper published August 2026 (Chan, Tung, Chang; PMID 42562736) reports that wild-type C9orf72 (wt-C9orf72) drives proteasomal dysfunction and mutant Huntingtin (mHTT) aggregate accumulation via a Stat1-Isg15 axis in HD. C9orf72 is best known as an ALS/FTD gene through its repeat expansion / loss-of-function mechanism — this paper reports the opposite direction for HD: normal wt-C9orf72 signaling itself appears to drive the pathogenic axis, transcriptionally activating Stat1, which induces Isg15. ISG15 is a ubiquitin-like modifier that can be covalently conjugated onto target proteins (ISGylation); the proposed mechanism is that ISGylation of ubiquitin-proteasome system components impairs 26S proteasome-mediated clearance of misfolded mHTT.

**Why this differs from mechanisms already tracked:** STAT1 already appears in this tracker as a secondary neuroinflammatory target in h095 (JAK2/STAT3 inhibitors that also block the IFN-γ/JAK1/STAT1 arm in astrocytes/microglia) and ISG15 appears in h131 (cGAS-STING pathway) only as a downstream type-I interferon transcriptional readout. h174 is mechanistically distinct from both: it describes a cell-autonomous neuronal proteostasis mechanism (ISGylation degrading proteasome function directly) rather than glia-to-neuron neuroinflammatory signaling.

**Honest limitation:** this pipeline run had no network access to retrieve the full paper text — the cached abstract available was truncated mid-sentence. Effect sizes, the experimental model (cell line vs. animal), and whether modulating Stat1/Isg15 actually rescues (rather than merely correlates with) proteasomal dysfunction could not be independently verified before this entry was added. It is included as an exploratory, early-stage hypothesis on that basis.

## Strategies Evaluated

### Strategy B: Nifuroxazide — repurposed dual STAT1/STAT3 inhibitor
**Composite Score: 44.6/100**  
Evidence: 32 | Feasibility: 55 | Novelty: 55

**Rationale:** Nifuroxazide blocks JAK-independent STAT1 and STAT3 tyrosine phosphorylation and has a substantially better long-term tolerability profile than fludarabine (decades of use as an over-the-counter antidiarrheal in some markets). It has also been explored preclinically in neuroinflammation contexts, giving it more CNS-relevant precedent than fludarabine despite weaker STAT1 selectivity.

**Mechanism:** Nifuroxazide → inhibits STAT1/STAT3 tyrosine phosphorylation → reduced Stat1-dependent Isg15 transcription → hypothesized reduction in proteasome ISGylation and improved mHTT clearance

**Scoring breakdown:**
- +15: Favorable chronic tolerability profile vs fludarabine (approved for long-term OTC use in some markets)
- +12: Prior preclinical use in neuroinflammation/neurodegeneration models gives some CNS-context precedent
- -18: Dual STAT1/STAT3 action is less selective for this specific axis than a STAT1-only tool would be
- -15: No HD, C9orf72, or ISGylation data exists for nifuroxazide — fully extrapolated
- -12: Brain penetrance and CNS pharmacokinetics are not well characterized in public literature

### Strategy A: Fludarabine — repurposed direct STAT1 inhibitor
**Composite Score: 42.8/100**  
Evidence: 35 | Feasibility: 40 | Novelty: 60

**Rationale:** Fludarabine blocks STAT1 expression and phosphorylation at sub-cytotoxic concentrations, independent of its antimetabolite chemotherapy mechanism. If wt-C9orf72-driven Stat1 activation is upstream of the pathogenic Isg15 induction reported in PMID 42562736, STAT1 blockade is the most direct existing pharmacological entry point into this axis, even without an ISGylation-specific tool compound.

**Mechanism:** Fludarabine → reduced STAT1 protein level and Tyr701 phosphorylation → reduced Stat1-dependent Isg15 transcription → less ISGylation of proteasome subunits (hypothesized) → restored 26S proteasome mHTT clearance capacity

**Scoring breakdown:**
- +15: FDA-approved compound with an established direct (non-JAK) STAT1 inhibition mechanism (Frank 1999)
- +10: STAT1 sits directly upstream of Isg15 in the exact axis reported in PMID 42562736
- -20: No HD or proteasome-ISGylation data for fludarabine exists — extrapolated from oncology/immunology pharmacology only
- -18: Known myelosuppression and neurotoxicity at oncology dosing; a chronic CNS-safe HD dosing regimen is unestablished
- -10: STAT1 has broad transcriptional roles beyond Isg15 — off-target immune suppression is a real concern for chronic dosing

### Strategy C: USP18 / ISGylation pathway — target validation only, no compound
**Composite Score: 34.8/100**  
Evidence: 20 | Feasibility: 15 | Novelty: 85

**Rationale:** The most mechanistically precise intervention point is the ISGylation step itself: USP18 (UBP43) is the principal deconjugating protease that removes ISG15 from substrate proteins, and HERC5/UBE1L are the conjugating machinery upstream. Enhancing USP18 deISGylase activity, or blocking HERC5/UBE1L conjugation, would act directly on proteasome ISGylation rather than through broad STAT1 transcriptional inhibition. No small-molecule modulator of USP18, HERC5, or UBE1L has advanced beyond research-tool status for any indication, so this strategy is included as an honest flag of the most target-precise option, not a tractable near-term candidate.

**Mechanism:** Hypothetical USP18 activator or HERC5/UBE1L inhibitor → reduced/reversed ISGylation of proteasome subunits → direct restoration of 26S proteasome activity, independent of upstream STAT1 transcriptional effects

**Scoring breakdown:**
- +20: Most mechanistically direct point of intervention in the reported axis (acts on the modification itself, not an upstream transcription factor)
- +15: Avoids the broad off-target transcriptional effects of STAT1 inhibition
- -30: No USP18, HERC5, or UBE1L-directed compound exists beyond a research tool for any disease, let alone HD
- -25: Feasibility is essentially zero on a near-term horizon — would require a full drug-discovery campaign from scratch
- -10: Whether enhancing (vs. inhibiting) USP18/deISGylase activity is the correct therapeutic direction cannot be confirmed from the truncated source abstract available to this pipeline run

## Conclusions

**Best strategy: Nifuroxazide — repurposed dual STAT1/STAT3 inhibitor (Score: 44.6/100)**

Nifuroxazide narrowly scores highest on feasibility — its decades-long, better-tolerated dosing history outweighs its weaker (dual, less selective) STAT1 action — not because either strategy has HD-specific evidence. Fludarabine sits more directly upstream in the reported axis and scores slightly higher on evidence and novelty, but its myelosuppression and neurotoxicity liability at oncology dosing caps its feasibility for chronic HD use. All three scores are modest (32-35/100 on evidence) relative to hypotheses elsewhere in this tracker, reflecting that this entire axis rests on a single, partially-read 2026 publication.

Recommended next steps:
1. Retrieve the full text of PMID 42562736 (this pipeline run could not reach PubMed) to confirm the direction of effect and experimental model
2. Check whether the paper itself tests any pharmacological intervention (STAT1 inhibitor, ISG15 knockdown) rather than only observational C9orf72 manipulation
3. If confirmed, prioritize nifuroxazide over fludarabine for any future preclinical follow-up given its more favorable chronic tolerability profile
4. Track whether any USP18/HERC5/ISGylation-directed tool compound emerges from other disease areas (e.g., autoimmune or antiviral research) that could be repurposed for HD proteostasis testing

**Honest assessment:** this is the earliest-stage hypothesis in this tracker batch. It is included because the wt-C9orf72-as-driver framing is a genuinely novel angle distinct from the ALS/FTD C9orf72 literature, not because any candidate here is close to actionable. No claim is made that fludarabine or nifuroxazide will work in HD — they are flagged only as the nearest existing pharmacological probes of the upstream node.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._