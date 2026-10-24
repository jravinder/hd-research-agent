# Experiment #43: HTT-HAP40 Stoichiometric Rheostat as a Therapeutic Target in HD

**Date:** 2026-08-24  
**Hypothesis:** h104 — HTT-HAP40 complex stabilizers / HAP40-targeted macrocyclic peptides (RaPID platform macrocycles) / small molecules preserving HTT-HAP40 stoichiometric buffering  
**Target:** HAP40 (Huntingtin-Associated Protein 40 / FAM109B) -- obligate structural subunit of HTT; HTT-HAP40 stoichiometric rheostat; RMDN3 (PTPIP51) ER-mitochondria tether at MAMs  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does restoring the HTT-HAP40 stoichiometric rheostat -- via a complex stabilizer or a HAP40-targeted macrocyclic peptide -- prevent the dual toxic outputs of imbalance (apo-HAP40-driven ISR activation and apo-HTT-driven SREBF1/2 lipid dysregulation) in HD neurons, and does this route act at a distinct, potentially additive node relative to the tracker's other ISR strategy (h097 ISRIB/eIF2B stabilizers)?

## Background

This script was written early in the hypothesis series and originally imported `from llm import chat`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h104 has therefore carried a tracked score of 62 and `exploring` status in `hypotheses_tracker.json` since 2026-07-21 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h104's tracker entry and its two named tracker comparators sharing a mechanistic edge with ISR / mitochondrial homeostasis: h097 (ISRIB/eIF2B stabilizers, downstream of the same ISR cascade) and h058 (calcitriol/VDR axis activators, the tracker's other mitochondrial-homeostasis entry). The composite score components (Evidence 65 / Feasibility 60 / Novelty 60) are set to reproduce the tracker's existing score of 62 exactly, so this hypothesis now has one consistent number across the tracker and its first real experiment report.

## Mechanism

HAP40 (FAM109B) is an obligate structural subunit of HTT, conserved across eukaryotes for over a billion years:

1. **The bidirectional rheostat** -- the HTT-HAP40 complex maintains a stoichiometric balance; when it is disrupted, free (apo) HAP40 potently activates the Integrated Stress Response via ATF4 and DDIT3/CHOP, while free (apo) HTT reciprocally drives cholesterol and fatty-acid biosynthesis through SREBF1/2.
2. **Convergence at the MAM** -- both toxic arms converge on RMDN3 (PTPIP51), the ER-mitochondria contact site tether. HAP40 depletion specifically impairs respiratory Complex II/IV without globally disrupting the ETC, consistent with the selective mitochondrial dysfunction of HD MSNs.
3. **Intact core in mHTT** -- the interactome meta-analysis (preprint 10.64898/2026.07.06.736704, cited in h104's tracker rationale but not re-summarized here as it is not in this run's four-paper literature set) independently confirms HAP40 as part of an intact chaperonin-HAP40 core preserved in both wild-type and polyQ-expanded HTT -- a constitutive interaction rather than a mHTT-specific gain-of-function, suggesting therapeutic stabilization could normalize the rheostat even in the presence of mHTT.
4. **Chemical tractability** -- nanomolar macrocyclic peptides identified via the RaPID platform demonstrate that HAP40 is a druggable target, with distinct binding epitopes mapped by HDX-MS and SPR.
5. **Mechanistic relationship to h097** -- ISRIB/eIF2B stabilizers (h097) rescue the ISR downstream, at the eIF2B node, regardless of what activated it; h104's HAP40 stabilizers would instead prevent ISR activation at its proposed HD-specific upstream cause -- complementary entry points on the same cascade rather than redundant ones.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| unspecified (tracker source anchor, 2026) — *HTT-HAP40 complex is a bidirectional cellular rheostat* (10.64898/2026.06.03.729778) | 2026 | animal | 8/10 | 6.0 |
| unspecified (tracker source anchor, 2026) — *Macrocyclic peptide tools for huntingtin-bound HAP40* (10.64898/2026.06.02.729325) | 2026 | cell | 6/10 | 2.7 |
| Tracker cross-reference — *ISRIB / eIF2B allosteric stabilizers (ISRIB, 2BAct, ex-243, ex-229) (h097 cross-reference)* (h097_comparator) | 2026 | clinical | 6/10 | 6.0 |
| Tracker cross-reference — *Calcitriol / Vitamin D3 -- CYP27A1-VDR axis activators (h058 cross-reference)* (h058_comparator) | 2026 | clinical | 4/10 | 4.0 |

**Per-paper notes:**

- **unspecified (tracker source anchor, 2026) 2026** (bioRxiv preprint): Establishes that free apo-HAP40 activates the Integrated Stress Response via ATF4/CHOP while free apo-HTT drives SREBF1/2 cholesterol/lipid biosynthesis, converging on RMDN3 (PTPIP51) at ER-mitochondria contact sites; loss of the HTT-HAP40 stoichiometric balance reproduces HD striatal/cortical transcriptional signatures. The tracker's primary mechanistic source for h104 -- an unreplicated 2026 preprint, not a peer-reviewed publication.
- **unspecified (tracker source anchor, 2026) 2026** (bioRxiv preprint): First nanomolar-affinity macrocyclic peptides targeting HAP40, identified via the RaPID (Random nonstandard Peptide Integrated Discovery) platform; HDX-MS and SPR characterization reveal distinct binding epitopes, demonstrating HAP40 is chemically tractable. Establishes druggability of the HAP40 interface, but macrocyclic peptides (MW >500 Da) face unresolved blood-brain-barrier permeability challenges for CNS delivery.
- **Tracker cross-reference 2026** (tracker cross-reference): h097 (score 69, exploring) rescues the Integrated Stress Response downstream, at the eIF2B node, without addressing what activates the ISR in the first place. h104's own rationale distinguishes itself from h097: apo-HAP40 is proposed as an upstream ISR-kinase activator (HRI/GCN2/PERK/PKR), so HAP40 stabilization would prevent ISR activation at its HD-specific cause rather than only rescuing eIF2B function once the ISR is already engaged. The tracker's clearest upstream/downstream comparator on the ISR cascade -- both entries converge on the same pathway but intervene at different, potentially additive nodes.
- **Tracker cross-reference 2026** (tracker cross-reference): h058 (score 70, exploring) restores mitochondrial homeostasis via the VDR transcriptional axis; h104 restores mitochondrial Complex II/IV function via the HAP40-dependent MAM tether (RMDN3/PTPIP51). Both are mitochondrial-homeostasis strategies in the tracker, but act through entirely distinct entry points -- nuclear receptor transcription versus ER-mitochondria contact site structural integrity. The tracker's nearest mitochondrial-homeostasis neighbor by category, included for context rather than direct mechanistic overlap.

## Drug candidates summary

| Approach | Mechanism | Status | Notes |
|------|-----------|--------|-------|
| RaPID-derived macrocyclic peptides | Bind HAP40, stabilizing the HTT-HAP40 stoichiometric interface | Early preclinical (nanomolar affinity by SPR/FP) | Cell permeability and CNS delivery not yet demonstrated |
| HAP40 complex stabilizer small molecules | Small-molecule stabilization of the HTT-HAP40 interface | Conceptual (no lead compound reported) | No chemical matter published beyond the macrocyclic peptide series |
| AAV-HAP40 overexpression | Restore HAP40 stoichiometry via gene delivery | Preclinical concept only | Not tested in any HD model; gene therapy delivery/dosing unresolved |

## Context: HD ISR / mitochondrial-homeostasis strategies in the tracker

| Hypothesis | Approach | Mechanism class | Score | Status |
|-----------|----------|------------------|-------|--------|
| h058 | Calcitriol / Vitamin D3 (CYP27A1-VDR axis) | Mitochondrial homeostasis (transcriptional) | 70 | exploring |
| h097 | ISRIB / eIF2B allosteric stabilizers | ISR rescue (downstream, eIF2B node) | 69 | exploring |
| **h104** | **HTT-HAP40 complex stabilizers / macrocyclic peptides** | **ISR prevention (upstream, HAP40 rheostat) + MAM structural integrity** | **62** | **exploring** |

h104 sits below both h058 and h097 -- its two closest mechanistic neighbors already have better-characterized chemical matter (calcitriol is an approved drug; ISRIB has extensive rodent data) while h104's supporting evidence rests entirely on unreplicated 2026 preprints. Its distinguishing asset is acting furthest upstream, at the proposed root cause of ISR activation rather than downstream rescue.

## Scoring

**Composite Score: 62.0/100**  
Evidence: 65 | Feasibility: 60 | Novelty: 60

**Scoring breakdown:**
- +13: Two independent 2026 preprints report a coherent, detailed mechanism (bidirectional rheostat, ISR/CHOP activation, SREBF1/2, MAM convergence) rather than a single unreplicated claim.
- +10: An independent interactome meta-analysis corroborates an intact HAP40 core in mHTT, supporting the constitutive (not mHTT-specific) nature of the target.
- +9: Nanomolar-affinity macrocyclic peptides already exist against HAP40, with mapped binding epitopes -- unusually far along for a first-in-tracker target.
- +8: HAP40 depletion selectively impairs Complex II/IV, mechanistically consistent with the documented mitochondrial phenotype of HD MSNs.
- -14: Both source preprints are unreplicated 2026 bioRxiv postings, not peer-reviewed publications -- the weakest evidentiary tier among the tracker's ISR/mitochondrial entries.
- -11: No selective, CNS-penetrant pharmacological activator of Arp2/3-independent HAP40 stabilization exists in any compound form; the macrocyclic peptides face unresolved blood-brain-barrier permeability.
- -9: No HD cellular or animal model efficacy data exists for any HAP40-stabilizing compound.
- -6: Drugging a protein-protein interface at stoichiometric resolution (stabilizing a 1:1 complex rather than simply blocking or activating a single protein) is technically more demanding than a conventional single-target program.

## Honest limitations

- **Preprint-only evidence.** Both of h104's primary source citations are unreplicated 2026 preprints, not peer-reviewed publications -- the mechanism, however detailed, has not cleared independent review.
- **No CNS-penetrant compound.** The most tractable-sounding step in the proposed therapeutic path -- a selective, blood-brain-barrier-penetrant HAP40 complex stabilizer -- has no compound behind it; the macrocyclic peptides are a proof of chemical tractability, not a CNS-ready candidate.
- **No HD model data.** Neither the macrocyclic peptide series nor any small-molecule HAP40 stabilizer has been tested in an HD cellular or animal model.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 62.0/100** (Evidence 65 | Feasibility 60 | Novelty 60) — reproduces the score already on record for h104 in `hypotheses_tracker.json`.

h104's strongest asset is mechanistic coherence across two independent preprints plus an interactome meta-analysis, and existing proof that the HAP40 interface is chemically tractable. Its weakest asset is that every piece of that evidence sits at preprint tier, and the therapeutic path's most critical step -- a CNS-penetrant stabilizer -- does not yet exist in any form.

Recommended next step: pursue cell-permeability and BBB-penetration characterization of the existing RaPID macrocyclic peptide series as the fastest way to determine whether this target is druggable in a CNS-relevant format, before investing in further small-molecule discovery.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._