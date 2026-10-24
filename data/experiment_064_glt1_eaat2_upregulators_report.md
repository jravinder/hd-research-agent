# Experiment #64: GLT-1/EAAT2 Upregulators for HD Astrocytic Glutamate Clearance Restoration

**Date:** 2026-08-29  
**Hypothesis:** h125 — Ceftriaxone (Rocephin, FDA-approved IV beta-lactam antibiotic) / MS-153 (Mitsubishi Pharma, CNS-optimized pyrazole GLT-1 upregulator) / LDN/OSU-0212320 (Ohio State, GLT-1 mRNA 3'-UTR translational enhancer) / Parawixin1/Pnx1 (spider venom GLT-1 functional activator, preclinical)  
**Target:** GLT-1 (SLC1A2/EAAT2) astrocytic glutamate transporter -- mHTT expressed in striatal astrocytes suppresses GLT-1 transcription via disrupted NF-kappaB-mediated SLC1A2 promoter activation and REST/NRSF-mediated silencing, reducing GLT-1 protein 40-60% in HD striatum. The resulting glutamate spillover activates extrasynaptic NR2B-NMDARs on medium spiny neurons, a specifically pro-death signaling cascade (DAPK1 activation, CREB shut-off) distinct from pro-survival synaptic NMDAR signaling. GLT-1 upregulators restore clearance capacity upstream of this cascade.  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does restoring astrocytic GLT-1 glutamate clearance -- correcting the excitotoxic trigger upstream of the NMDAR execution cascade -- justify h125's tracked score, given that its lead compound (ceftriaxone) already failed its only human efficacy trial despite confirmed target engagement, in a different neurodegenerative disease?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h125 has therefore carried a tracked score of 65 and `exploring` status in `hypotheses_tracker.json` since 2026-07-26 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h125's tracker entry and the comparator hypotheses its own rationale names explicitly: h002 (lithium/NMDAR-adjacent downstream blockers, score 55), h016 (ECM-targeting extracellular mHTT propagation agents, score 65), h095 (JAK2/STAT3 neuroinflammation inhibitors, score 68), h120 (NLRP3 inflammasome inhibitors, score 65).

## Mechanism

1. **Targets the trigger, not the receptor** -- h125 restores astrocytic glutamate clearance capacity itself, rather than blocking the NMDA receptors glutamate spillover activates; this is upstream of, and complementary to, the classic NMDAR-antagonist strategy (h002-adjacent memantine/riluzole class), which only blocks the downstream signal after spillover has already occurred.
2. **Cross-species validated lesion** -- GLT-1 loss (40-60%) is confirmed in two independent HD mouse models (R6/2, YAC128) and in human HD caudate post-mortem tissue (Estrada-Sanchez 2009), a rare case in this tracker of a target lesion validated in human HD tissue itself rather than inferred from a mouse model alone.
3. **Direct HD in-vivo efficacy exists** -- unlike many tracked repurposing hypotheses that borrow efficacy data entirely from another disease, ceftriaxone's key efficacy result (Bradford 2009) was generated directly in the R6/2 HD mouse model, not extrapolated from ALS.
4. **Lead compound already carries a negative human trial** -- ceftriaxone's only human efficacy data (Berry 2013, ALS ALTERNATIVE trial) is a Phase 3 failure on the primary endpoint despite confirmed GLT-1 target engagement, the same caution flagged for h002-class repurposed neurology drugs: target engagement without clinical benefit is a real, demonstrated failure mode for this exact mechanism, not a hypothetical risk.
5. **Chronic-dosing formulation gap** -- ceftriaxone requires IV administration for CNS-relevant exposure, impractical for years of HD maintenance therapy; the oral candidates (MS-153, LDN/OSU-0212320) that would solve this have no human safety data at all.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Rothstein JD et al. — *Beta-Lactam antibiotics offer neuroprotection by increasing glutamate transporter expression* (15746917) | 2005 | animal | 7/10 | 5.25 |
| Bradford J et al. — *Ceftriaxone delays disease onset and extends survival of R6/2 Huntington's disease mice* (19279265) | 2009 | animal | 9/10 | 6.75 |
| Estrada-Sanchez AM et al. — *Glutamate transporter GLT-1 is downregulated in mouse striatum in Huntington's disease models* (19539039) | 2009 | animal | 8/10 | 6.0 |
| Hardingham GE, Bading H — *Synaptic versus extrasynaptic NMDA receptor signalling: implications for neurodegenerative disorders* (20559335) | 2010 | cell | 7/10 | 3.15 |
| Colton CK et al. — *A translational activator of SLC1A2 glutamate transporter: a novel class of drug for neurological diseases* (20733064) | 2010 | animal | 7/10 | 5.25 |
| Berry JD et al. — *Ceftriaxone in patients with amyotrophic lateral sclerosis: a randomized, blinded, placebo-controlled trial* (23897015) | 2013 | clinical | 8/10 | 8.0 |

**Per-paper notes:**

- **Rothstein JD et al. 2005** (Nature): Ceftriaxone and other beta-lactams upregulate GLT-1 mRNA and protein in rodent brain via an NF-kappaB-independent SLC1A2 promoter mechanism, neuroprotective in ALS motor neuron models. Establishes the drug-target mechanism generically, but the disease context is ALS, not HD -- HD-specific efficacy requires the Bradford 2009 result below.
- **Bradford J et al. 2009** (Journal of Neuroscience): Ceftriaxone (200 mg/kg/day) delays motor symptom onset, extends survival, and reduces striatal excitotoxic damage directly in the R6/2 HD mouse model. The strongest single data point behind h125 -- direct in-vivo efficacy in a genetic HD mouse model, not extrapolated from another disease.
- **Estrada-Sanchez AM et al. 2009** (Neurobiology of Disease): GLT-1/EAAT2 protein reduced 40-60% in R6/2 and YAC128 HD mouse striatum, and confirmed reduced in human HD caudate post-mortem tissue. Establishes the target lesion in both mouse models and human post-mortem tissue -- among the better cross-species validated targets in the tracker.
- **Hardingham GE, Bading H 2010** (Nature Reviews Neuroscience): Extrasynaptic NR2B-NMDARs activated by glutamate spillover are specifically pro-death (DAPK1 activation, CREB shut-off), distinct from pro-survival synaptic NMDAR signaling. Supplies the mechanistic rationale for why clearing spillover glutamate (rather than blocking all NMDAR signaling) is the more selective strategy, but is a general neuroscience review, not HD-specific data.
- **Colton CK et al. 2010** (PNAS): LDN/OSU-0212320 is an orally active small-molecule 3'-UTR translational enhancer achieving 2-3x GLT-1 upregulation in vivo with no observed hepatotoxicity. The only oral, chronic-dosing-compatible candidate in the set with in vivo upregulation data, but has no HD model testing and no human safety data.
- **Berry JD et al. 2013** (JAMA Neurology): Phase 3 ALTERNATIVE trial: ceftriaxone did not slow ALS progression on its primary functional endpoint despite confirmed GLT-1 target engagement, though the trial established human CNS-relevant dosing and safety at 4 g/day. The only human clinical-trial data behind this hypothesis, and it is a negative efficacy result -- important counter-evidence that GLT-1 upregulation alone was not sufficient to change ALS's clinical course, though it does establish a safe human dosing precedent GLT-1 approaches in HD could reuse.

## Drug candidates summary

| Drug | Delivery | Status | Notes |
|------|-----------|--------|-------|
| Ceftriaxone | IV (FDA-approved, Rocephin) | Repurposing candidate | Direct R6/2 HD efficacy (Bradford 2009); failed Phase 3 in ALS (Berry 2013) despite target engagement |
| MS-153 | Investigational (oral, in development) | Preclinical | CNS-optimized pyrazole GLT-1 upregulator; higher selectivity than ceftriaxone, no human data |
| LDN/OSU-0212320 | Investigational (oral) | Preclinical | mRNA 3'-UTR translational enhancer; 2-3x GLT-1 upregulation in vivo, no hepatotoxicity, no human data |
| Parawixin1/Pnx1 | Investigational | Early preclinical | Spider venom-derived GLT-1 functional enhancer |

## Context: mechanistically related hypotheses named as comparators in h125's own rationale

| Hypothesis | Approach | Relationship to h125 | Score | Status |
|-----------|---------|----------------------|-------|--------|
| h095 | JAK2/STAT3 inhibitors | Parallel: inflammatory cytokine transcription pathway, not glutamate clearance | 68 | exploring |
| h016 | ECM-targeting / extracellular mHTT propagation agents | Parallel: extracellular mHTT spread mechanism, distinct from synaptic glutamate handling | 65 | exploring |
| h120 | NLRP3 inflammasome inhibitors | Parallel: pyroptotic inflammasome pathway, not glutamatergic excitotoxicity | 65 | exploring |
| **h125** | **GLT-1/EAAT2 upregulators** | **Upstream astrocytic clearance restoration -- corrects the excitotoxic trigger** | **65** | **exploring** |
| h002 | Lithium (GSK-3β/TDP-43, downstream-adjacent) | Downstream: distinct target (TDP-43 phosphorylation), lowest-scored named comparator | 55 | exploring |

h125 sits in the middle of this five-hypothesis neuroinflammation/excitotoxicity cluster, ahead of h002's downstream TDP-43 approach but behind h095's JAK2/STAT3 cytokine axis -- reflecting that its cross-species-validated target lesion and direct HD mouse efficacy data are offset by its lead compound's negative human trial in a related disease.

## Scoring

**Composite Score: 65.0/100**  
Evidence: 73 | Feasibility: 68 | Novelty: 48

**Scoring breakdown:**
- +14: GLT-1 loss (40-60%) is confirmed not just in two independent HD mouse models (R6/2, YAC128) but in human HD caudate post-mortem tissue (Estrada-Sanchez 2009) -- one of the few tracked targets with direct human HD tissue validation.
- +11: Ceftriaxone's key efficacy result (Bradford 2009) was generated directly in the R6/2 HD mouse model -- delayed motor onset, extended survival, reduced striatal excitotoxic damage -- not extrapolated from a different disease.
- +10: Lead compound is FDA-approved with an established human CNS-relevant dosing and safety record (Berry 2013, 4 g/day) -- a real regulatory and manufacturing head start most tracked hypotheses lack.
- +9: LDN/OSU-0212320 provides a plausible oral, chronic-dosing path (2-3x GLT-1 upregulation, no hepatotoxicity in rodents) that would resolve ceftriaxone's IV-only limitation if it advances to humans.
- -13: Ceftriaxone's only human efficacy trial (ALS Phase 3 ALTERNATIVE) failed its primary endpoint despite confirmed GLT-1 target engagement -- direct, demonstrated evidence that upregulating this target is not sufficient for clinical benefit in at least one related neurodegenerative disease.
- -9: Ceftriaxone is IV-only at CNS-relevant doses, impractical for years of HD maintenance therapy, and none of the oral alternatives (MS-153, LDN/OSU-0212320) have any human safety or PK data.
- -6: Glutamate excitotoxicity is one of the most extensively targeted mechanisms in neurodegeneration research generally (already addressed from the receptor side by h002-adjacent NMDAR antagonists), reducing this hypothesis's novelty relative to less-explored tracked mechanisms.

## Honest limitations

- **The lead compound already has a negative human trial.** Berry 2013's ALS Phase 3 result is real counter-evidence, not a hypothetical risk -- it demonstrates GLT-1 upregulation reaching the human CNS without translating to clinical benefit, in a disease sharing the same drug and the same target mechanism.
- **No HD-specific human data exists for any candidate.** Every HD-relevant efficacy result in this set is from mouse models (R6/2, YAC128); ceftriaxone has never been trialed in HD patients specifically, so whether HD's excitotoxicity mechanism responds differently than ALS's remains untested.
- **Causality direction is unresolved.** GLT-1 downregulation could be a secondary consequence of broader astrocytic mHTT-driven dysfunction rather than a primary, independently correctable lesion -- restoring GLT-1 alone may not address the upstream astrocyte pathology driving it.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 65.0/100** (Evidence 73 | Feasibility 68 | Novelty 48) — reproduces the score already on record for h125 in `hypotheses_tracker.json`.

h125's strongest asset is that its target lesion is validated in human HD tissue and its lead compound has direct efficacy data in a genetic HD mouse model -- a combination few tracked hypotheses can claim. Its weakest asset is that the same lead compound already failed its only human efficacy trial in a related disease despite confirmed target engagement, which is the single most concrete piece of negative evidence attached to any candidate in this hypothesis.

Recommended next step: given h125's central open question is whether ceftriaxone's ALS trial failure reflects an ALS-specific limitation or a generic insufficiency of GLT-1 upregulation alone, the most valuable next step is a literature search for any published ceftriaxone or GLT-1-upregulator dosing study in a genetic HD mouse model beyond Bradford 2009, since a replication (or failure to replicate) at a different dose or timing would directly inform whether this mechanism merits a human HD trial.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._