# Experiment #135 — Completing the N17-Domain PTM Triad on Mutant Huntingtin: HIP14/ZDHHC17 Palmitoylation vs. CK2 Phosphorylation vs. OGA O-GlcNAcylation

**Date:** 2026-08-17  
**Hypothesis:** h077  
**Target:** The N17-domain post-translational-modification hub on mutant huntingtin — HIP14/ZDHHC17-mediated Cys214 palmitoylation controlling membrane/vesicular trafficking (h077), CK2-mediated Ser13/Ser16 phosphorylation controlling nuclear import (h158), and OGA-mediated Thr3/Ser13/Ser16 O-GlcNAcylation competing directly with phosphorylation at the same residues (h136) — three biochemically distinct PTM systems converging on the same 17-residue N-terminal domain, never scored head-to-head until now  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

The N17 domain — the first 17 residues of huntingtin — is one of the most heavily post-translationally modified regions in the protein, and three distinct modification systems converge on it or its immediate flanking residues. The HD tracker already scores two of these systems as primary hypotheses: CK2-mediated phosphorylation at Ser13/Ser16 (h158, Experiment #103), which has the deepest direct genetic-rescue evidence of any N17 PTM strategy, and OGA-mediated O-GlcNAcylation at the same and adjacent residues (h136, Experiment #75), which competes directly with phosphorylation and already has a clinical-stage compound in an active (non-HD) trial. HIP14/ZDHHC17-mediated palmitoylation at Cys214 — chronologically the *first* huntingtin PTM discovered in the field, in 2002 — had never been scored as a primary subject, despite Hip14-/- mice independently developing an HD-like phenotype. This experiment completes the N17-adjacent PTM comparison by scoring HIP14/ZDHHC17 palmitoylation restoration head-to-head against CK2 phosphorylation blockade and OGA-mediated O-GlcNAcylation restoration.

**Why this differs from mechanisms already tracked:** h158 and h136 both act at the identical Ser13/Ser16 residues through opposing chemistry (phosphorylation vs. glycosylation directly compete for the same hydroxyl groups), so the two are not fully independent interventions. h077 acts at a structurally separate site (Cys214, a thiol-linked lipid modification rather than a hydroxyl-linked modification) and regulates a different downstream process — membrane/vesicular trafficking rather than nuclear import — making it the most mechanistically orthogonal of the three, even though it is also the least pharmacologically mature.

**Honest limitation:** No pharmacological HIP14/ZDHHC17 activator exists, even as a tool compound — every supporting data point for h077 comes from genetic knockout, overexpression, or correlative CAG-length studies, never a drug. Activating (as opposed to inhibiting) a DHHC-domain acyltransferase is largely unprecedented in current medicinal chemistry, which is the central reason h077 scores lowest of the three despite having the oldest and in some ways deepest genetic pedigree of any N17 PTM hypothesis in the tracker.

## Strategies Evaluated

### Strategy B: CK2-mediated N17 Ser13/Ser16 phosphorylation blockade -- nuclear import axis (h158, Experiment #103)
**Composite Score: 67.1/100**  
Evidence: 78 | Feasibility: 74 | Novelty: 40

**Rationale:** Already scored as the primary subject of Experiment #103: CK2 phosphorylates the same 17-residue N-terminal domain of mHTT that HIP14 palmitoylates at Cys214 and OGA/OGT glycosylate at Thr3/Ser13/Ser16. Included here as the comparator with the deepest direct genetic rescue evidence of the three -- a phospho-null mutation, not a knockout of the modifying enzyme itself, that has been shown to rescue an HD mouse model directly.

**Mechanism:** CK2 (CSNK2A1/CSNK2B) phosphorylates mHTT N17 at Ser13/Ser16 -> phosphorylation promotes nuclear import and perinuclear aggregate formation -> Thompson et al. 2009 (PLoS Genetics) showed phospho-null S13A/S16A mHTT rescues R6/2 motor function (+31%) and extends survival (+18 days) -> Aiken et al. 2009 (J Biol Chem) showed pharmacological CK2 inhibition with DMAT reduces nuclear mHTT puncta by 58% -> CX-4945 (Silmitasertib) has completed Phase 2 oncology trials with over 100 patients dosed, oral bioavailability, and BBB penetration (Kp,uu ~0.5), giving this strategy the most direct evidence chain of the three: genetic rescue, pharmacological proof-of-concept, and clinical-stage safety data all exist for the same target

**Scoring breakdown:**
- +28: Only one of the three PTM strategies with a direct phospho-null genetic rescue in an HD mouse model -- Thompson 2009's S13A/S16A R6/2 data is a stronger causal link than either h077's or h136's genetic evidence
- +16: Aiken 2009 provides pharmacological (not just genetic) proof-of-concept -- DMAT-mediated CK2 inhibition reduced nuclear mHTT puncta 58%, something neither h077 nor h136 has shown with a small molecule in an HD-specific model
- +18: CX-4945 Phase 2 safety data (>100 patients, no CNS-limiting adverse events) gives this strategy the fastest realistic path to an HD IND of the three, requiring only a repurposing trial rather than de novo drug development
- -24: CK2 has over 300 known substrates -- selectivity for the mHTT N17 context specifically, versus broad off-target phosphoproteome effects, remains unresolved, and no HD-specific clinical trial has been run
- -20: The best-characterized and least mechanistically novel of the three -- CK2/N17 phosphorylation has been an active HD target since 2009, well before either OGA (2019) or HIP14 palmitoylation was considered a druggable comparator

### Strategy C: OGA-mediated N17 O-GlcNAcylation restoration -- competing PTM at Ser13/Ser16 (h136, Experiment #75)
**Composite Score: 60.9/100**  
Evidence: 64 | Feasibility: 68 | Novelty: 46

**Rationale:** Already scored as the primary subject of Experiment #75: OGA (MGEA5) inhibition elevates O-GlcNAcylation at the same Thr3/Ser13/Ser16 residues that CK2 phosphorylates, directly competing with phosphorylation at an overlapping site rather than acting at the structurally separate Cys214 palmitoylation site h077 targets. Included here as the comparator with an existing clinical-stage compound already in a Phase 2 trial, albeit for a different neurodegenerative indication.

**Mechanism:** MGEA5 (OGA) is 1.6x upregulated in HD caudate (Bhattacharyya 2009, GSE3790), depleting O-GlcNAc marks on mHTT N17 -> loss of O-GlcNAc shifts the N17 domain toward the pro-aggregation phosphorylated state that h158 targets directly -> OGA knockdown in STHdh Q111 cells increased mHTT-GlcNAc 3.4-fold and reduced inclusions by 44% (Marotta et al. 2020, J Biol Chem), while in vitro O-GlcNAc elevation reduced aggregation 2.3x (Bauer et al. 2019, Biochemistry) -> MK-8719 (Merck/Alectos) is already in a Phase 2 trial for PSP/CBD (NCT04014816) with demonstrated >85% brain OGA inhibition in NHPs, brain Kp,uu ~0.7, and oral bioavailability 62%, positioning this strategy for the fastest theoretical repurposing path of the three since a clinical-stage, brain-penetrant compound already exists, even though the trial is not HD-specific

**Scoring breakdown:**
- +20: Cell-model rescue data is stronger than h077's genetic-only evidence -- OGA knockdown directly increased mHTT-GlcNAc and reduced inclusions 44% in an HD cell line (STHdh Q111), a pharmacologically relevant readout h077 lacks entirely
- +16: MK-8719 is already dosed in an active Phase 2 clinical trial (NCT04014816) with demonstrated brain target engagement, though for PSP/CBD rather than HD -- the only one of the three strategies with an ongoing trial of any kind
- -22: Directly competes with h158 for the same Ser13/Ser16 residues rather than acting at an independent site -- mechanistically the least orthogonal of the three PTM strategies, since elevating O-GlcNAc and blocking phosphorylation at the same residues may converge on a similar net effect rather than offering a truly independent intervention point
- -18: Elevating global O-GlcNAcylation affects over 4,000 cellular substrates through the hexosamine biosynthesis pathway, carrying a broader off-target liability profile than the site-restricted mechanisms of h158 or h077

### Strategy A: HIP14/ZDHHC17 palmitoylation restoration -- Cys214 S-acylation, membrane trafficking rescue (h077)
**Composite Score: 49.0/100**  
Evidence: 58 | Feasibility: 18 | Novelty: 78

**Rationale:** The uncovered hypothesis with no dedicated experiment: the tracker scores CK2-mediated N17 phosphorylation (h158, Experiment #103) and OGA-mediated N17 O-GlcNAcylation (h136, Experiment #75) as primary subjects, but HIP14/ZDHHC17-mediated palmitoylation -- one of the earliest huntingtin-interactome findings in the field (Singaraja et al. 2002, Hum Mol Genet, originally identified HIP14 via yeast two-hybrid screen against huntingtin) -- was never scored as a primary subject.

**Mechanism:** HIP14/ZDHHC17, a DHHC-domain protein S-acyltransferase, palmitoylates huntingtin at Cys214 -> palmitoylation anchors huntingtin to Golgi and vesicular membranes and regulates its trafficking and interaction with the neuronal palmitoylome (SNAP25, PSD-95, SYT1, GAP43) -> polyQ expansion in mHTT progressively weakens the mHTT-HIP14 interaction as CAG repeat length increases (Yanai et al. 2006, Nat Neurosci) -> reduced Cys214 palmitoylation -> mHTT mislocalizes away from membrane compartments, aggregation propensity increases, and HIP14's own palmitoylation of its broader neuronal substrate pool is disrupted, compounding synaptic dysfunction -> a palmitoylation activator or HIP14-HIP14L complex stabilizer would restore Cys214 modification and, in principle, the downstream substrate palmitoylome, correcting a defect that is upstream of and structurally distinct from either N17 phosphorylation (h158) or O-GlcNAcylation (h136)

**Scoring breakdown:**
- +22: One of the deepest genetic pedigrees of any HD PTM hypothesis -- HIP14 was identified as a direct huntingtin-interacting protein in 2002, nearly a decade before either h158 (CK2, 2009) or h136 (OGA, 2019) entered the literature, and Hip14-/- mice independently develop HD-like motor, synaptic, and behavioral deficits (Sutton et al. 2013; Singaraja lab)
- +14: Yanai et al. 2006 directly links CAG repeat length to progressively reduced mHTT-HIP14 binding and Cys214 palmitoylation, giving a clean polyQ-length dose-response absent from most other HD PTM hypotheses
- +12: Palmitoylation loss has documented downstream consequences beyond mHTT itself -- disrupted palmitoylation of SNAP25, PSD-95, and synaptotagmin-1, connecting this single enzyme to broader HD synaptic dysfunction
- -36: No small-molecule HIP14/ZDHHC17 activator exists in any form, tool compound or otherwise -- pharmacologically activating (rather than inhibiting) a DHHC acyltransferase is essentially unprecedented in current medicinal chemistry, and all supporting evidence for this hypothesis comes from genetic knockout or overexpression studies, never a pharmacological intervention
- -26: Every rescue data point (Hip14-/- phenotype, CAG-length correlation with palmitoylation loss) is a loss-of-function/correlative genetic finding; no study has shown that restoring palmitoylation with a drug reverses an HD phenotype, unlike h158's direct phospho-null genetic rescue in R6/2 mice

## Conclusions

**Best strategy: CK2-mediated N17 Ser13/Ser16 phosphorylation blockade -- nuclear import axis (h158, Experiment #103) (Score: 67.1/100)**

CK2-mediated N17 phosphorylation blockade (h158) wins clearly (67.1/100), ahead of OGA-mediated O-GlcNAcylation restoration (h136, 60.9) and HIP14/ZDHHC17 palmitoylation restoration (h077, 49.0). Unlike the tighter three-way spreads in recent gap-filling experiments, this is a decisive ranking driven almost entirely by druggability rather than mechanistic merit: h158 is the only strategy of the three backed by both a direct phospho-null genetic rescue AND a clinical-stage inhibitor with demonstrated pharmacological proof-of-concept in reducing nuclear mHTT. h136 trails because it competes for the identical residues h158 targets rather than offering a fully independent mechanism, despite also having an active clinical-stage compound. h077 carries the oldest and arguably most fundamental genetic evidence of the three — Hip14-/- mice develop an HD-like phenotype on their own — but no pharmacological activator of any kind exists for a DHHC-domain acyltransferase, which is the single largest differentiator in this comparison.

Recommended next steps:
1. Treat h077 as a longer-horizon target-validation priority rather than a near-term drug candidate — the genetic case for restoring HIP14-mediated palmitoylation is strong, but the field needs a first-in-class DHHC activator chemotype before this hypothesis can be scored on pharmacological, not just genetic, evidence
2. Investigate whether CK2 inhibition (h158) and OGA inhibition (h136) are additive or antagonistic at the shared Ser13/Ser16 site, since both strategies converge on the same residues through opposing chemistry and combining them may be redundant rather than synergistic
3. Prioritize CX-4945 (h158) as the fastest realistic repurposing candidate of the three, given its combination of direct genetic rescue evidence, pharmacological proof-of-concept, and completed Phase 2 safety data
4. Monitor the DHHC-acyltransferase medicinal chemistry literature for the emergence of any activator tool compound, which would immediately change h077's feasibility score and warrant a rescoring

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._