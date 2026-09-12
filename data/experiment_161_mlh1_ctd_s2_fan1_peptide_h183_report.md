# Experiment #161: MLH1 CTD S2 PPI-Competition Peptidomimetics Get Their Own Standalone Report

**Date:** 2026-09-12  
**Hypothesis:** h183 — FAN1 MIP/MIM-motif-derived peptidomimetics (synthetic FAN1 C-terminal peptides engineered to competitively occupy the MLH1 CTD S2 docking surface) -- a to-be-discovered peptide/peptidomimetic modality, not an existing clinical or preclinical drug candidate  
**Target:** MLH1 C-terminal domain (CTD) S2 protein-protein-interaction site -- the shared MIP-box docking surface used by EXO1, MSH3, and FAN1 to engage MutLalpha (MLH1-PMS2) and MutLgamma (MLH1-MLH3). A peptide occupying S2 competitively displaces MSH3/EXO1, blocking the nick-primed gap-fill step of aberrant mismatch repair (MMR) that drives somatic CAG repeat expansion in HD striatal neurons. Mechanistically distinct from every other tracked MMR-axis hypothesis: h013 (CRISPR ablation of Msh3) and h112 (MSH3 ASO/AAV knockdown) remove the MSH3 protein itself; h067 and h072 target POLD1/PMS1's gap-fill step downstream of nicking; h073 targets MLH3's own nick-endonuclease active site; h062 stabilizes FAN1's own catalytic nuclease activity as an agonist. None of these six prior MMR-axis entries target the MLH1 CTD docking surface as a PPI-competition site, and none use a FAN1-derived peptide as the drug scaffold rather than the drug's own effector.  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

Run #249 (2026-09-12) added h183 to `data/hypotheses_tracker.json` as a hypothesis-only entry after finding PMID 41480639 (NAR Cancer, Dec 2025) in a fresh scan of `data/papers_full.json` -- a paper mapping a druggable MLH1 CTD PPI site (S2) that FAN1 (already h062, an HD GWAS-validated protective MMR factor) shares with MSH3 and EXO1. That run's honest note named this script (`run_experiment_161_mlh1_ctd_s2_fan1_peptide_h183.py`) as the natural next step once h183 needed a scored standalone report, following the same rule-based deterministic scoring pattern used for Experiments #144-#160.

This run re-confirmed (per Run #249's own from-scratch re-scan) that the pre-#76 and `#76`-`#88` backlog sweeps remain fully closed, and found no new drug-repurposing signal in `data/papers_full.json` beyond h183 itself. Rather than duplicate that literature search, this run gives h183 -- the newest tracker entry, added without its own itemized score -- the standalone report treatment.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this run (same constraint as every experiment since #104) — every citation below is carried forward verbatim from h183's own tracker rationale (added 2026-09-12, Run #249), not independently re-confirmed against a primary source this run.

## Mechanism

The MLH1 CTD's S2 site is a MIP-box docking surface shared by three known partners: EXO1, MSH3, and FAN1. MutSbeta (MSH2-MSH3) recognizes CAG-repeat mismatch loops and hands off to MutLgamma (MLH1-MLH3), which nicks the DNA to initiate a gap-fill/re-synthesis step (via POLD1) that, in post-mitotic HD striatal neurons, expands rather than repairs the CAG repeat over time. A synthetic peptide carrying FAN1's own MIP and MIM motifs binds MLH1's S2 site with higher affinity than MSH3/EXO1's native motifs, sterically denying MSH3 (and EXO1) access to MutLalpha/MutLgamma and blocking the nick-primed step that drives somatic expansion -- a pharmacological PPI-competition ('molecular-glue displacement') modality that silences no gene and edits no DNA.

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| named in h183 tracker rationale — *Disruption of protein-protein interaction hotspots in the C-terminal domain of MLH1 confers mismatch repair deficiency* (PMID 41480639) | 2025 | cellular | 8/10 | 5.2 |
| GeM-HD Consortium, named in h183 tracker rationale as the pathway-validation precedent shared with h013/h062/h067/h072/h073/h112 — *GeM-HD GWAS: MMR pathway genes (MSH3, MLH3, PMS1, FAN1) are the strongest human genetic modifier class of HD age of onset* (PMID not independently verified this run) | n/d | genetic | 7/10 | 5.95 |
| named in h183 tracker evidence_against — *FAN1 loss-of-function accelerates HD onset (GeM-HD GWAS protective-allele finding)* (PMID not independently verified this run) | n/d | genetic | 7/10 | 5.95 |

**Per-source notes:**

- **named in h183 tracker rationale**: Mapped two distinct PPI sites on the MLH1 CTD -- S1 (heterodimerization with PMS2/MLH3) and S2 (a MIP-box docking surface shared by EXO1, MSH3, and FAN1). Synthetic FAN1-derived peptides carrying a MIP motif plus an adjacent MIM motif bind S2 with higher affinity than MSH3/EXO1's own motifs and competitively displace them, measurably impairing MMR activity in MLH1-S2 mutant and reconstituted cellular assays -- direct biochemical proof the PPI-competition mechanism works, though the paper's own framing is oncology (inducing MMR deficiency to sensitize tumors to checkpoint inhibition), not HD. Carried forward from h183's own tracker rationale, not independently re-confirmed against the primary source this run.
- **GeM-HD Consortium, named in h183 tracker rationale as the pathway-validation precedent shared with h013/h062/h067/h072/h073/h112**: The single strongest piece of indirect support for h183: the broader MMR pathway this hypothesis intervenes in is already human-genetically validated as an HD modifier, not a novel or speculative target class. But GWAS validates the pathway, not this specific PPI-competition mechanism or the MLH1 CTD S2 site itself. Pathway-level validation shared with six other tracked MMR-axis hypotheses (h013, h062, h067, h072, h073, h112), not evidence specific to the S2 docking site.
- **named in h183 tracker evidence_against**: The tracker's own sharpest safety caution against h183: because FAN1 is one of the three native ligands competed off the same MLH1 S2 site (alongside MSH3 and EXO1), a peptide engineered to displace pathological MSH3/EXO1 risks simultaneously displacing protective endogenous FAN1 -- the source paper does not address MSH3/EXO1-vs-FAN1 selectivity at S2 at all. This is the mechanism's central unresolved liability, not a data point in its favor.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "MLH1", "CTD", "S2 site", "peptidomimetic", and "MIP motif" — no matches beyond the source paper's own PMID (41480639), which Run #249 already identified and cited. No additional corroborating or contradicting HD-specific evidence exists in the local corpus.

## Relationship to other tracked MMR-axis hypotheses

h183 is confirmed the tracker's only MLH1 CTD S2 PPI-competition mechanism. It targets the same GWAS-validated MMR pathway as six other tracked entries but through a distinct node and modality: h013 (CRISPR ablation of Msh3) and h112 (MSH3 ASO/AAV knockdown) remove the MSH3 protein itself; h067 and h072 target POLD1/PMS1's downstream gap-fill step; h073 targets MLH3's nick-endonuclease active site; h062 stabilizes FAN1's own catalytic nuclease activity as an agonist. h183 is complementary rather than redundant with h062 specifically: h062 enhances FAN1's own catalysis in situ, whereas h183 repurposes FAN1's binding motif as an exogenous decoy ligand at a different molecular step (competitive occupancy of MLH1's docking hub, not FAN1's own nuclease activity).

## Scoring

**Composite Score: 51.6/100**  
Evidence: 58 | Feasibility: 34 | Novelty: 66

**Scoring breakdown:**
- +14: Direct biochemical proof the PPI-competition mechanism works -- FAN1-derived peptides measurably displace MSH3/EXO1 and impair MMR in reconstituted and cellular assays.
- +10: Targets a pathway (MMR: MSH3/MLH3/PMS1/FAN1) already validated by GeM-HD GWAS as the strongest human genetic modifier class of HD age of onset -- not a novel, unvalidated pathway.
- -12: Zero HD-specific data of any kind in the source paper (no HD mouse, no HD patient cells, no CAG-repeat expansion readout); the weakest evidence tier (cellular only) of any standalone report in this backlog sweep to date.
- -18: No drug candidate, chemotype, or company/program has ever named this target -- earliest possible discovery stage, with peptide CNS delivery (proteolytic degradation, poor BBB penetrance, short half-life) an unsolved translational bottleneck, the lowest feasibility score of this sweep's recent standalone reports.
- -10: A drug occupying the shared S2 site risks displacing protective endogenous FAN1 alongside pathological MSH3/EXO1 -- the source paper does not address MSH3/EXO1-vs-FAN1 selectivity at all, a fundamental rather than incidental gap.
- Novelty scored at 66: confirmed the tracker's only MLH1 CTD S2 PPI-competition mechanism, distinct in both target site and modality from all six other tracked MMR-axis hypotheses, capped because MMR-pathway targeting itself is already well represented in the tracker.

## Honest limitations

- This sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this run (same constraint as every experiment since #104) — every citation above is carried forward from h183's tracker rationale, not independently re-confirmed against a primary source this run.
- The source paper (PMID 41480639) is an oncology study; every HD-relevance inference connecting it to somatic CAG expansion is this tracker's own reasoning, not a claim the source paper makes.
- No in vivo, pharmacokinetic, or BBB-penetrance data exists for this mechanism in any species or disease context.
- The FAN1-selectivity problem (displacing protective FAN1 alongside pathological MSH3/EXO1) is unaddressed by any cited source and is treated here as an open, unresolved risk rather than a solved engineering problem.

## Conclusions

**Composite score: 51.6/100** (Evidence 58 | Feasibility 34 | Novelty 66)

h183 closes the gap between its genuine, non-fallback tracker score (56, added 2026-09-12) and a proper standalone, itemized composite score and literature review. It is the tracker's only MLH1 CTD S2 PPI-competition mechanism -- a genuinely novel node on an already-validated pathway -- but its earliest-discovery-stage status (cellular assay only, no named drug candidate, unsolved FAN1-selectivity risk) keeps it below this sweep's more clinically advanced entries (h087, h148, h149).

Recommended next steps:
1. Determine whether the FAN1-derived peptide can be engineered for MSH3/EXO1 selectivity over FAN1 at the S2 site -- the mechanism's central unresolved risk.
2. Test the peptide (or a stabilized peptidomimetic derivative) in an HD cellular model with a direct somatic CAG-repeat expansion readout, the first HD-specific data point this hypothesis would need.
3. If cellular HD data is favorable, pursue a CNS-penetrant delivery format (cell-penetrating peptide conjugate, stabilized peptidomimetic, or AAV-encoded expression) before any in vivo testing.
4. Track whether any company or academic group names this target publicly, since none has as of this report.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._