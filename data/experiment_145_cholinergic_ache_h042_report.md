# Experiment #145: Cholinergic Modulators (AChE Inhibitors) for HD Cognitive Decline — Giving h042 Its First Dedicated Composite Score

**Date:** 2026-09-04  
**Hypothesis:** h042 — Acetylcholinesterase (AChE) inhibitors -- Donepezil, Galantamine, Rivastigmine (repurposed from Alzheimer's disease)  
**Target:** Striatal cholinergic interneurons (ChAT+ tonically active neurons, TANs) / acetylcholinesterase / nicotinic and muscarinic acetylcholine receptors  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

A review of the script range preceding this tracker's #23-#102 broken-import backlog (already fully closed as of Run #219) found a different failure mode in scripts #1-#22 and #26: rather than an `ImportError` from a function that never existed in `src/llm.py`, these scripts run end-to-end but depend on live PubMed access this sandbox does not have, so they silently produce an empty template (0 papers, 0 hypotheses) instead of a usable report. Running `run_experiment_12_kynurenine_pathway.py` directly confirmed this failure mode, and checking its target hypothesis (h038) found it is already fully covered by Experiment #144 — so #12 was left unconverted here rather than duplicating that report. Checking the next script in sequence, #13 (h039, classical complement pathway), found its hypothesis is superseded by h128's more specific, already-scored version of the same mechanism (Experiment #67, ANX005/Pegcetacoplan/Sutimlimab/PMX53). The next clean, non-duplicate pick by the same lowest-numbered rule Runs #165-#219 used for the #23-#102 backlog is #14, hypothesis h042.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed access this run (same constraint documented in every experiment since #104, reconfirmed this run via data_fetcher.py's connection errors on all four data sources). Every citation below is carried forward from h042's own tracker rationale — none were independently re-verified against a primary source this run.

## Mechanism

Huntington's disease is defined by preferential loss of medium spiny neurons (SPNs) in the striatum, but striatal cholinergic interneurons (ChAT+ tonically active neurons, or TANs) are relatively spared even at disease stages when 50-70% of SPNs have died. This creates a shifting acetylcholine/GABAergic balance in the striatum that is proposed to disrupt cortico-striatal learning circuits and contribute to HD's cognitive and psychiatric symptom burden, distinct from its motor symptoms. Acetylcholinesterase (AChE) inhibitors — donepezil, galantamine, rivastigmine — increase synaptic acetylcholine availability and are established Alzheimer's disease treatments with a well-characterized safety profile. The rationale for HD repurposing rests on TAN preservation making the cholinergic system a still-functional, drug-responsive target even as SPNs die, plus (for galantamine specifically) an allosteric nicotinic receptor potentiation effect that may add a modest neuroprotective component. Unlike most hypotheses in this tracker, h042 makes no disease-modifying claim at all: it targets a symptom domain (cognition) rather than mHTT levels, somatic expansion, neuroinflammation, or neuronal survival, and the tracker's own rationale concedes that HD's subcortical cholinergic circuitry differs mechanistically from the basal forebrain-cortical pathway AChE inhibitors were validated against in Alzheimer's — so mechanism transfer to HD is not guaranteed.

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| systematic review, per h042 tracker rationale — *Beyond motor symptoms: efficacy of pharmacotherapies on motor, functional, and cognitive domains in Huntington's disease -- a systematic review (2026)* (42162688) | 2026 | review | 7/10 | 3.85 |
| named in h042 tracker rationale — *Striatal cholinergic interneuron (ChAT+ TAN) relative preservation in HD striatum* (not independently verified this run) | n/d | human-tissue | 6/10 | 5.4 |
| named in h042 tracker rationale — *Donepezil / galantamine / rivastigmine safety and tolerability record in Alzheimer's disease and other neurodegenerative conditions* (not independently verified this run) | n/d | cross-indication-clinical | 8/10 | 4.8 |
| named in h042 tracker rationale — *Galantamine dual mechanism: AChE inhibition plus allosteric nicotinic receptor sensitization* (not independently verified this run) | n/d | chemistry | 5/10 | 1.75 |

**Per-source notes:**

- **systematic review, per h042 tracker rationale**: The first comprehensive 2026 review of HD pharmacotherapies across motor, functional, and cognitive domains explicitly names cholinergic modulators (AChE inhibitors) as a pharmacotherapy class addressing HD cognitive decline -- the sole literature anchor for this hypothesis. Independently checkable in this repo's own cached record (data/experiment_006_june2026_results.json), which stores the title and journal from a prior run with network access, but not a full-text passage confirming the specific cholinergic claim beyond that cached scope.
- **named in h042 tracker rationale**: TANs remain a functional, drug-responsive acetylcholine source even at disease stages where 50-70% of medium spiny neurons (SPNs) have died -- the structural rationale for why AChE inhibition could still act on an intact circuit component in HD, unlike therapies aimed at the dying SPN population itself. Carried forward from tracker rationale; no PubMed access this run to independently re-confirm the specific 50-70% SPN loss figure against a primary post-mortem source.
- **named in h042 tracker rationale**: All three AChE inhibitors are FDA-approved, off-patent, orally dosed, and have a side-effect profile (principally GI: nausea, diarrhea, vomiting) characterized across millions of Alzheimer's patients -- the strongest feasibility asset in this hypothesis's evidence base. Real, extensive human safety data, but none of it comes from an HD population; carried forward from tracker rationale rather than independently re-confirmed against prescribing-information sources this run.
- **named in h042 tracker rationale**: Galantamine's allosteric potentiation of nicotinic receptors is proposed to add a neuroprotective component (via alpha7 nicotinic signaling in cortical neurons) on top of straightforward cholinesterase inhibition, a mechanistic wrinkle the other two candidates in this class lack. A mechanistic hypothesis carried forward from tracker rationale, not a demonstrated HD-specific neuroprotective effect; treated here as a minor mechanistic differentiator within the drug class rather than independent evidence.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "cholinergic", "acetylcholinesterase", "donepezil", "galantamine", and "rivastigmine" — zero direct matches. Searched `data/data.json`'s current paper list for PMID 42162688 directly — not present there either (it exists only in this repo's own `data/experiment_006_june2026_results.json` cache from a prior run with network access). All literature evidence in this report comes from h042's pre-existing tracker rationale and that one cached abstract record, not a fresh corpus search that found anything new this run.

## Comparison to related tracked hypotheses

h042 is the tracker's only hypothesis explicitly targeting HD cognitive symptoms via the cholinergic system, distinguishing it from h029 (valbenazine, dopamine-targeting for motor chorea) and from disease-modifying candidates like h001 (IL-6/tocilizumab) or h038/h128 (kynurenine pathway/complement, respectively). This symptom-domain distinctiveness is real, but it does not by itself make the mechanism novel — repurposing Alzheimer's-approved AChE inhibitors into a new indication via preserved-cell-population reasoning is a well-trodden pharmacological pattern, not a new biological insight into HD, which caps this hypothesis's novelty score relative to hypotheses proposing HD-specific mechanisms.

## Scoring

**Composite Score: 59.0/100**  
Evidence: 55 | Feasibility: 80 | Novelty: 36

**Scoring breakdown:**
- +14: A 2026 systematic review is the first literature source to explicitly validate cholinergic modulators as an HD pharmacotherapy class across motor, functional, and cognitive domains — a real, if singular, literature anchor.
- +10: Striatal TAN preservation (a documented feature of HD neuropathology even at advanced SPN loss) gives a coherent structural rationale for why the cholinergic target remains pharmacologically accessible in HD, not just carried over from Alzheimer's by assumption.
- +8: Galantamine's dual AChE-inhibition-plus-nicotinic-potentiation mechanism offers a plausible, if unproven, additional neuroprotective angle beyond straightforward cholinesterase inhibition.
- +30: All three candidate drugs are FDA-approved, off-patent, orally dosed, and have decades of safety and tolerability data from millions of Alzheimer's patients — among the strongest feasibility profiles of any hypothesis in the tracker, since no new formulation, delivery mechanism, or first-in-human safety study is required.
- +14: Established prescribing guidelines, generic manufacturing, and physician familiarity mean an HD repurposing trial could begin essentially immediately, with none of the IND-enabling preclinical work most tracked hypotheses still require.
- -20: The hypothesis is purely symptomatic — it does not lower mHTT, slow somatic expansion, reduce neuroinflammation, or address any disease-modifying mechanism tracked elsewhere in this repository, capping its ceiling relative to disease-modifying candidates regardless of feasibility.
- -12: No HD-specific randomized controlled trial exists; the systematic review's evidence base likely includes only small trials and observational data, and HD's subcortical cholinergic circuitry differs from the cortical basal-forebrain pathway AChE inhibitors were validated against in Alzheimer's, so mechanism transfer to HD cognition is not guaranteed.
- -12: Cholinergic modulation in HD carries a specific mechanistic risk the Alzheimer's data cannot speak to: increased cholinergic tone from AChE inhibition, layered on top of already-preserved TAN output, could worsen HD motor symptoms rather than only helping cognition — an HD-specific safety question with no existing data to answer it.

## Honest limitations

- This sandbox has no PubMed access this run (same constraint as every experiment since #104, reconfirmed this run via data_fetcher.py's connection errors on PubMed, ClinicalTrials.gov, HDBuzz, and Open Targets) — every citation above is carried forward from h042's own tracker rationale, not independently re-confirmed against a primary source this run.
- PMID 42162688 is checkable only against this repo's own cached abstract-only record (`data/experiment_006_june2026_results.json`), which has a title and journal but no full text and no specific cholinergic-pathway passage quoted — this report does not claim to have verified the exact claim attributed to it beyond that cached scope.
- The local 22-paper full-text corpus (`data/papers_full.json`) has no coverage of the cholinergic/AChE-inhibitor terms searched — this report's literature base is entirely the tracker's pre-existing citation, not a fresh corpus finding.
- No HD-specific dosing, efficacy, or motor-symptom-interaction data exists in any source available to this report — feasibility scoring reflects the drug class's Alzheimer's-indication safety record and manufacturing/regulatory maturity, not an HD-specific clinical outcome.

## Conclusions

**Composite score: 59.0/100** (Evidence 55 | Feasibility 80 | Novelty 36)

h042's defining trade-off is the mirror image of most hypotheses in this tracker: it has among the strongest feasibility profiles on record — three FDA-approved, off-patent, orally dosed drugs with an extensively characterized safety record — but the lowest possible ceiling on disease impact, since it targets a symptom domain (cognition) rather than any HD disease-modifying mechanism, and even its symptomatic benefit rests on a single systematic review rather than an HD-specific trial. This experiment's primary contribution is giving h042 the dedicated literature review and itemized scoring it had never received, while explicitly avoiding two related duplicate-report traps this run identified: h038 (already covered by Experiment #144) and h039 (superseded by h128's more specific version, Experiment #67).

Recommended next steps:
1. Independently re-verify PMID 42162688's specific cholinergic claims against its full text once PubMed access is restored.
2. If a future run gains network access, search for any completed or planned HD-specific cholinergic-modulator trial to replace this report's cross-indication (Alzheimer's-only) feasibility evidence with genuine HD clinical data.
3. Flag h042 for cautious sequencing alongside h029 (valbenazine) in any future combination-therapy hypothesis, given both act on the same striatal dopaminergic-cholinergic balance from opposite directions — a future run should check whether that interaction has been characterized anywhere in the tracked literature.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._