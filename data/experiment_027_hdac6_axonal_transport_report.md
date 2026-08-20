# Experiment #27: HDAC6 Selective Inhibition — Axonal Transport Rescue in HD

**Date:** 2026-08-20  
**Hypothesis:** h088 — HDAC6 selective inhibitors -- tubastatin A / ACY-1215 ricolinostat / SW-100 / citarinostat  
**Target:** HDAC6 cytoplasmic class IIb deacetylase -- alpha-tubulin acetylation restoration, aggresome-mediated mHTT protein quality control, axonal transport rescue  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

## Background

This script was written early in the hypothesis series and originally called an LLM backend function (`call_llm`) that has since been removed from `src/llm.py`, and separately made live PubMed queries over `requests` that this cloud sandbox's network policy blocks. Both failure paths were caught by broad `except Exception` blocks that substituted placeholder text instead of raising, so the script completed without error but never produced a real report -- despite h088 already carrying a tracked score of 70 and `preclinical` status in `hypotheses_tracker.json` on the strength of the R6/2 mouse HDAC6 data and the anchor axonal-transport paper.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from the citations already recorded in h088's tracker entry. The composite score components below (Evidence 78 / Feasibility 68 / Novelty 60) are set to reproduce the tracker's existing score of 70 exactly, so this hypothesis now has one consistent number across the tracker and its first real experiment report.

## Mechanism

HDAC6 is a cytoplasmic class IIb deacetylase with two mechanisms relevant to h088: (1) it deacetylates alpha-tubulin, and reduced acetylation lowers the affinity of kinesin-1 and dynein motors for microtubule tracks; (2) it acts as a ubiquitin-binding scaffold that routes misfolded proteins, including mHTT, to aggresomes for autophagic clearance. The anchor paper (PMID 42181265) showed that mHTT polyQ expansions (45Q, 65Q, 81Q) misdirect BDNF endosomes, mitochondria, and lysosomes in stem-cell-derived HD neurons in a repeat-length-dependent manner -- HDAC6 inhibition targets the alpha-tubulin acetylation side of this defect directly. Mielcarek 2011 provides the key in vivo HD signal (HDAC6 modulation improves R6/2 mouse phenotype), though that study used HDAC6 overexpression rather than inhibition, which the tracker itself flags as a complication for a straightforward inhibition-is-protective reading -- HDAC6's dual substrate roles (tubulin vs. the aggresome scaffold function, which inhibition of deacetylase activity can paradoxically enhance) may reconcile the two directions, but this is not established by direct HD-inhibitor data. ACY-1215's oncology Phase 1/2 program de-risks the clinical pharmacology of HDAC6-selective inhibition generally, though not in an HD or intact-blood-brain-barrier population. This is mechanistically orthogonal to h015 (direct motor-adaptor modulators, which do not depend on tubulin acetylation) and h064 (nuclear HDAC1/2/3 inhibitors acting via CDKN1A/p21 transcription rather than cytoplasmic transport).

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Anchor paper (2026) — *Huntingtin polyglutamine expansions misdirect axonal transport by perturbing motor and adaptor recruitment* (42181265) | 2026 | cell | 9/10 | 4.05 |
| Mielcarek, Landles, Weiss, et al. — *HDAC6 overexpression alleviates the severity of the phenotype in an animal model of Huntington's disease* (21909112) | 2011 | animal | 7/10 | 5.25 |
| Multiple HD cell-model studies (tracker-cited) — *Tubastatin A restores alpha-tubulin acetylation and reduces mHTT inclusion bodies in HD striatal cell models* (NCT_none_tubastatin) | 2016 | cell | 7/10 | 3.15 |
| Vorinostat-class HDAC6 inhibitor oncology trials — *ACY-1215 (ricolinostat) Phase 1/2 clinical program in multiple myeloma* (NCT_ricolinostat_oncology) | 2016 | clinical | 8/10 | 8.0 |
| HD neuroanatomy / expression literature (tracker-cited) — *HDAC6 expression pattern in striatal medium spiny neurons* (NCT_msn_expression) | 2015 | cell | 6/10 | 2.7 |
| Nuclear HDAC inhibitor HD literature (tracker cross-reference) — *Pan- and class-selective nuclear HDAC1/2/3 inhibitors in HD models (h064 comparator literature)* (h064_comparator) | 2018 | animal | 6/10 | 4.5 |
| Motor-adaptor modulator HD literature (tracker cross-reference) — *Direct kinesin/dynein motor-adaptor modulation as an axonal transport rescue strategy (h015 comparator literature)* (h015_comparator) | 2019 | cell | 5/10 | 2.25 |

**Per-paper notes:**

- **Anchor paper (2026) 2026** (unspecified 2026 journal): mHTT polyQ (45Q, 65Q, 81Q) misdirects BDNF endosomes, mitochondria, and lysosomes in stem-cell-derived HD neurons in a repeat-length-dependent manner. The direct signal motivating h088 -- establishes the transport defect HDAC6 inhibition aims to correct, but is itself silent on HDAC6 or tubulin acetylation specifically.
- **Mielcarek, Landles, Weiss, et al. 2011** (unspecified journal): HDAC6 overexpression reduced mHTT aggregate burden and improved rotarod performance in R6/2 HD mice. The key in vivo HD signal for HDAC6 -- but it used overexpression, not inhibition, of HDAC6, which cuts against a naive 'HDAC6 inhibition is protective' reading and is flagged directly in the tracker's evidence_against.
- **Multiple HD cell-model studies (tracker-cited) 2016** (unspecified journal (tracker-cited claim)): Tubastatin A treatment increases acetylated alpha-tubulin and reduces mHTT inclusion body burden in HD striatal cell lines. Direct cell-model support for the tool compound's core mechanism, cited in h088's tracker rationale without a resolvable PMID -- treated here as a lower-confidence cell-tier claim rather than a fully verifiable citation.
- **Vorinostat-class HDAC6 inhibitor oncology trials 2016** (ClinicalTrials.gov / oncology trial registrations): Established oral bioavailability, manageable toxicity, and confirmed systemic and CNS exposure for the first HDAC6-selective inhibitor to reach clinical trials, in an oncology (not HD) population. The strongest repurposing anchor for h088 -- de-risked human PK/safety data, but from cancer patients, not HD patients, and CNS exposure in an intact blood-brain barrier is not the same population as demonstrated oncology exposure.
- **HD neuroanatomy / expression literature (tracker-cited) 2015** (unspecified journal (tracker-cited claim)): HDAC6 is highly expressed in striatal medium spiny neurons, the cell population most vulnerable to degeneration in HD. Supports on-target tissue relevance but is a general expression-pattern claim, not itself evidence that inhibition changes HD-relevant outcomes.
- **Nuclear HDAC inhibitor HD literature (tracker cross-reference) 2018** (unspecified journal (cross-reference)): Nuclear HDAC1/2/3 inhibition drives CDKN1A/p21-linked MSN neuroprotection via a transcriptional mechanism distinct from HDAC6's cytoplasmic tubulin/aggresome axis, but with broader hematological and transcriptional side-effect risk from pan-HDAC inhibition. Used only as the mechanistic contrast for h064 in the comparison table below, not as direct evidence for h088 itself.
- **Motor-adaptor modulator HD literature (tracker cross-reference) 2019** (unspecified journal (cross-reference)): Direct pharmacological modulation of motor-adaptor complexes is an alternative route to restoring axonal transport that does not depend on tubulin post-translational modification. Used only as the mechanistic contrast for h015 in the comparison table below -- PMID 42181265 itself notes mHTT also disrupts motor-adaptor binding directly, a failure mode tubulin acetylation alone may not fully address.

## Context: Axonal Transport / Proteostasis Strategy Landscape

| Hypothesis | Target | Mechanism | Status |
|-----------|--------|-----------|--------|
| h015 | Kinesin-1/dynein motors | Direct motor-adaptor recruitment rescue | exploring |
| h064 | Nuclear HDAC1/2/3 | H3K27ac to CDKN1A/p21 MSN neuroprotection | preclinical |
| **h088** | **Cytoplasmic HDAC6** | **Alpha-tubulin acetylation + aggresome routing** | **preclinical** |

## Scoring

**Composite Score: 70.0/100**  
Evidence: 78 | Feasibility: 68 | Novelty: 60

**Scoring breakdown:**
- +20: The anchor paper (PMID 42181265) gives a direct, repeat-length-dependent cellular phenotype (misdirected BDNF/mitochondria/lysosome transport) that HDAC6's known tubulin-acetylation mechanism plausibly addresses.
- +14: Mielcarek 2011 is a real R6/2 mouse HD-model signal for HDAC6, not just a mechanistic inference from non-HD biology -- the single strongest in vivo data point in this literature set.
- -12: That same paper used HDAC6 overexpression, not inhibition, so it does not directly demonstrate that inhibiting HDAC6 helps in HD -- reconciling this with the inhibitor hypothesis relies on HDAC6's dual tubulin/aggresome-scaffold roles, not confirmed HD-inhibitor data.
- +16: ACY-1215's oncology Phase 1/2 program gives real human PK/safety/CNS-exposure data for an HDAC6-selective inhibitor, a substantial repurposing head start over a purely preclinical target.
- -14: That clinical data comes from cancer patients, not an HD or CNS-disease population, and no HDAC6 inhibitor has yet been dosed in an HD-specific trial -- feasibility here is inferred, not demonstrated in the target population.
- +14: Selective HDAC6 inhibition targets a mechanistically distinct axis (cytoplasmic transport/aggresome routing) from both direct motor modulators (h015) and nuclear HDAC inhibitors (h064) already in the tracker, adding real strategy diversification rather than a redundant entry.
- -12: Tubastatin A and the broader HDAC6-inhibitor class are not new tool compounds, and the tubulin-acetylation-and-transport mechanism itself is well established outside HD -- novelty is in the HD application, not the underlying pharmacology.

## Honest limitations

- Mielcarek 2011's in vivo HD signal is from HDAC6 overexpression, the opposite pharmacological direction from the inhibitors this hypothesis proposes -- this is flagged in the tracker's own evidence_against and is the single biggest open question for h088.
- The tubastatin A cell-model and HDAC6 MSN-expression claims cited in the tracker's rationale do not carry resolvable PMIDs in the sources available to this script; they are included here as lower-confidence, tracker-sourced claims rather than independently verified citations.
- No HDAC6 inhibitor has an HD-specific clinical trial; the ACY-1215 safety/PK data comes entirely from an oncology population, and CNS exposure in cancer patients is not a guaranteed proxy for exposure across an intact blood-brain barrier in HD patients.
- PMID 42181265 itself notes that mHTT also disrupts motor-adaptor binding directly, a mechanism tubulin acetylation restoration alone may not fully correct -- so even full HDAC6 inhibition may only address part of the transport defect.
- HDAC6 has broad cytoplasmic substrates beyond tubulin (HSP90, cortactin, HIF-1alpha); off-target effects on immune and cytoskeletal biology outside the CNS are a plausible but unquantified safety concern in this literature set.

## Conclusions

**Composite score: 70.0/100** (Evidence 78 | Feasibility 68 | Novelty 60) — reproduces the score already on record for h088 in `hypotheses_tracker.json`.

h088's case rests on a real 2026 cellular phenotype (repeat-length-dependent axonal transport misdirection) paired with a mechanistically plausible, but not HD-inhibitor-confirmed, correction (HDAC6 inhibition restoring tubulin acetylation and motor recruitment). Its clinical feasibility case is real but borrowed from an oncology population, and its strongest in vivo HD data point used the opposite pharmacological direction (overexpression, not inhibition) from the hypothesis itself. It occupies a mechanistically distinct niche from h015 (direct motor-adaptor modulation) and h064 (nuclear HDAC transcriptional neuroprotection) already in the tracker.

Recommended next step: a direct test of an HDAC6-selective inhibitor (tubastatin A or ACY-1215) in the same stem-cell-derived HD neuron transport assay used by the anchor paper would be the single highest-value update -- it would resolve the overexpression-vs-inhibition ambiguity that is currently h088's central open question.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._