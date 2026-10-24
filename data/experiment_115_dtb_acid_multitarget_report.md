# Experiment #115 — DTB-acid: Multi-Target KMO/Caspase-6/GSK-3β Inhibitor in HD

**Date:** 2026-08-10  
**Hypothesis:** h181  
**Target:** KMO, Caspase-6, GSK-3β (engaged simultaneously by one compound)  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

A February 2026 Scientific Reports paper ("In silico discovery of natural compound-derived multi-target inhibitor for Huntington's disease therapy", doi:10.1038/s41598-026-38430-w) screened over 695,000 natural product derivatives via molecular docking and virtual screening, then refined top candidates with induced-fit docking (IFD) and ADMET profiling. The lead compound, DTB-acid, showed stable binding to three HD-relevant targets: KMO, Caspase-6, and GSK-3β, with GSK-3β offering the most thermodynamically stable interaction.

**Why this differs from mechanisms already tracked:** h038 (KMO/IDO1 inhibitors) and h127 (GSK-3β inhibitors) each address one of DTB-acid's three targets in isolation. Neither, nor any other tracked hypothesis, targets Caspase-6 directly -- the protease that cleaves full-length mHTT at D586 to generate the toxic N-terminal fragment implicated in striatal neurodegeneration. DTB-acid is the first tracked entry to combine all three mechanisms in a single molecule.

**Honest limitation:** this is a purely computational (in silico) finding -- molecular docking and ADMET prediction only, with no reported in vitro binding assay, cell-based HD model data, or in vivo efficacy/toxicology. Multi-target compounds are also inherently harder to validate mechanistically than single-target agents, since observed effects cannot be cleanly attributed to one binding event.

## Strategies Evaluated

### Strategy B: KMO inhibition (h038, comparator -- kynurenine pathway single-target)
**Composite Score: 46.0/100**  
Evidence: 55 | Feasibility: 50 | Novelty: 25

**Rationale:** The already-tracked single-target comparator: inhibiting KMO alone to shift kynurenine pathway flux away from neurotoxic metabolites, without engaging Caspase-6 or GSK-3β.

**Mechanism:** KMO inhibition -> reduced 3-hydroxykynurenine and quinolinic acid production -> reduced oxidative stress and NMDA receptor-mediated excitotoxicity in striatal MSNs

**Scoring breakdown:**
- +15: Single-target mechanism with clearer attribution and dose-response interpretation than a three-target compound
- +10: More prior HD-specific pharmacology literature than DTB-acid's brand-new computational discovery
- -15: Addresses only the kynurenine pathway arm, missing the proteolytic-fragment and phosphorylation mechanisms DTB-acid engages simultaneously

### Strategy C: GSK-3β inhibition (h127, comparator -- phosphorylation/autophagy single-target)
**Composite Score: 45.4/100**  
Evidence: 52 | Feasibility: 55 | Novelty: 22

**Rationale:** The already-tracked single-target comparator: inhibiting GSK-3β alone, the target DTB-acid binds most stably, but without the additional KMO and Caspase-6 engagement.

**Mechanism:** GSK-3β inhibition -> reduced pathological HTT/tau phosphorylation -> improved autophagic flux and reduced aggregate burden

**Scoring breakdown:**
- +15: Clinically precedented modality -- tideglusib has Phase 2 data in other neurodegenerative indications, lithium is a decades-old approved drug
- +10: Single-target selectivity simplifies safety/tolerability characterization relative to a tri-target compound
- -15: Misses the Caspase-6 proteolytic-fragment mechanism entirely -- the one target with no other tracked hypothesis addressing it directly

### Strategy A: DTB-acid multi-target inhibitor (h181, KMO + Caspase-6 + GSK-3β)
**Composite Score: 44.0/100**  
Evidence: 35 | Feasibility: 40 | Novelty: 65

**Rationale:** A single small molecule simultaneously engaging three independently HD-relevant targets -- KMO (kynurenine pathway), Caspase-6 (mHTT fragment generation), and GSK-3β (phosphorylation/autophagy) -- identified via induced-fit docking across a 695,000+ natural product derivative library plus ADMET profiling.

**Mechanism:** DTB-acid binding -> KMO inhibition reduces neurotoxic kynurenine pathway metabolites -> Caspase-6 inhibition blocks D586 cleavage of full-length mHTT, reducing toxic N-terminal fragment generation -> GSK-3β inhibition (most thermodynamically stable of the three interactions) reduces pathological HTT phosphorylation and restores autophagic flux -- three convergent mechanisms from one compound

**Scoring breakdown:**
- +15: First tracked hypothesis to directly target Caspase-6, the protease generating the toxic D586 mHTT fragment implicated in striatal neurodegeneration
- +15: Rigorous computational funnel (695,000+ compound virtual screen -> induced-fit docking -> ADMET) rather than a single untested construct
- +10: Polypharmacology addresses three independent HD pathology arms (kynurenine neurotoxicity, proteolytic fragmentation, phosphorylation/autophagy) simultaneously
- -25: Purely in silico -- no in vitro binding assay, no cell-based or in vivo HD model data yet reported
- -15: Multi-target engagement compounds off-target/interaction risk and complicates mechanism attribution relative to single-target comparators
- -10: No disclosed synthesis route or compound sourcing confirmed for wet-lab follow-up

## Conclusions

**Best strategy: KMO inhibition (h038, comparator -- kynurenine pathway single-target) (Score: 46.0/100)**

The single-target comparators (KMO inhibition, GSK-3β inhibition) outscore DTB-acid on evidence and feasibility -- both have more prior HD-specific pharmacology literature and clearer mechanistic attribution than a freshly-discovered, purely computational tri-target compound. DTB-acid leads on novelty because it is the only strategy addressing Caspase-6-mediated mHTT fragmentation, a distinct HD pathology arm with no other tracked drug candidate, layered on top of the two already-precedented targets.

Recommended next steps:
1. Watch for in vitro binding confirmation (SPR/ITC) or cell-based HD model validation of DTB-acid
2. Determine whether DTB-acid or a close natural-product analogue is commercially sourceable for wet-lab follow-up
3. Evaluate Caspase-6 inhibition alone (without the KMO/GSK-3β engagement) to isolate its individual contribution to any observed phenotypic rescue
4. Compare against h038/h127 single-target agents head-to-head if in vitro or in vivo data becomes available for any of the three

**Honest assessment:** this hypothesis rests on a single computational discovery paper with no wet-lab validation yet. It is included because no other tracked hypothesis directly targets Caspase-6, and because the multi-target design is a genuinely different strategic approach from the single-target KMO and GSK-3β comparators already in the tracker -- not because it is closer to the clinic than either of them.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._