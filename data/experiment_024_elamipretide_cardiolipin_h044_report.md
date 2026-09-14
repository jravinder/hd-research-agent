# Experiment #24: Elamipretide/Cardiolipin Gets Its Own Standalone Score

**Date:** 2026-09-14  
**Hypothesis:** h044 — Elamipretide (SS-31 / MTP-131, Stealth BioTherapeutics) -- a synthetic, cell-permeable tetrapeptide that concentrates roughly 5000x in the inner mitochondrial membrane and binds cardiolipin; in Phase 3 for Barth syndrome (NCT03098797, TAZPOWER) and Phase 2 for primary mitochondrial myopathy (NCT02805790), but no clinical trial or named commercial HD program identified as of this report  
**Target:** Cardiolipin / inner mitochondrial membrane structure / electron transport chain Complex II (succinate dehydrogenase). HD striatum shows a selective, hallmark reduction in Complex II activity -- the basis of the 3-nitropropionic acid (3-NP) HD model -- distinct from Complex I loss in Parkinson's disease. Cardiolipin is the lipid anchor for Complex II and III in the inner mitochondrial membrane; elamipretide aims to restore membrane architecture rather than supply metabolic substrate, mechanistically distinct from h021 (Nicotinamide Riboside/NAD+ precursor supply).  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

h044 (Elamipretide/cardiolipin stabilization as a structural counterpart to HD's Complex II deficiency) was added to `data/hypotheses_tracker.json` with a genuine, non-fallback tracker score of 64, status `exploring`, and a fully populated `evidence_for` (5 points) / `evidence_against` (4 caveats) list. `src/run_experiment_16_mitochondrial_membrane.py` already exists in this repository and targets the same hypothesis, but it is an Ollama+PubMed pipeline script that has never been run to completion in this environment -- no `data/experiment_016*_report.md` or `_results.json` file exists for it. Rather than editing that unrun pipeline script, this run gives h044 its own standalone, itemized score using this project's rule-based, no-network scoring pattern.

A direct sweep of every hypothesis ID (h001-h083) against every `data/experiment_*_report.md` file on this branch found eight hypotheses -- h044, h045, h046, h047, h048, h049, h050, h054 -- that each already have a dedicated pipeline script in `src/` (`run_experiment_16` through `run_experiment_23`) but zero corresponding report. h044 is the lowest-numbered of that set, so this run closes it first; the remaining seven are unaddressed by this run.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed, PMC, or ClinicalTrials.gov access this run (outbound HTTPS to `eutils.ncbi.nlm.nih.gov` and `clinicaltrials.gov` both returned a 403 CONNECT-tunnel failure at the egress proxy when tested) -- every citation below is carried forward verbatim from h044's own tracker entry, not independently re-confirmed against primary sources this run.

## Mechanism

HD striatum shows a selective, hallmark loss of electron transport chain Complex II (succinate dehydrogenase) activity, distinct from the Complex I defect typical of Parkinson's disease; the Complex II inhibitor 3-nitropropionic acid (3-NP) reproduces HD-like striatal degeneration in animal models, supporting Complex II loss as a primary lesion rather than a downstream marker. Cardiolipin is the phospholipid anchor that holds Complex II and III in the inner mitochondrial membrane. Elamipretide (SS-31/MTP-131) is a cell-permeable tetrapeptide that concentrates in the inner mitochondrial membrane, binds cardiolipin, and preserves cristae architecture -- an approach aimed at the structural scaffold underlying Complex II/III function, rather than at metabolic substrate supply (contrast h021, Nicotinamide Riboside, which restores NAD+ levels).

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| unnamed (tracker signal_source, 2026) — *Mitochondrial dysfunction as a driver of Huntington's disease neurodegeneration (2026 review)* (42268521) | 2026 | review | 8/10 | 4.4 |
| established literature, decades of use — *3-nitropropionic acid (3-NP) as a Complex II inhibitor HD model* (n/a (established preclinical model)) | n/d | animal | 8/10 | 6.0 |
| Stealth BioTherapeutics (ClinicalTrials.gov registration) — *Elamipretide (SS-31) Phase 3 TAZPOWER trial in Barth syndrome* (NCT03098797) | n/d | cross-indication-clinical | 7/10 | 4.2 |
| Stealth BioTherapeutics (ClinicalTrials.gov registration) — *Elamipretide Phase 2 trial in primary mitochondrial myopathy* (NCT02805790) | n/d | cross-indication-clinical | 5/10 | 3.0 |
| internal tracker cross-reference — *Mechanistic orthogonality to h021 (Nicotinamide Riboside / NAD+ precursors)* (n/a (tracker comparator note)) | n/d | review | 3/10 | 1.65 |

**Per-source notes:**

- **unnamed (tracker signal_source, 2026)**: Confirms mitochondrial Complex II (succinate dehydrogenase) dysfunction as a hallmark, HD-specific driver of striatal neurodegeneration, distinct from the Complex I defect characteristic of Parkinson's disease. The seed citation for h044; establishes the target lesion (Complex II) as HD-specific and disease-relevant, but is a review, not a new primary dataset.
- **established literature, decades of use**: 3-NP, a direct Complex II (succinate dehydrogenase) inhibitor, faithfully reproduces HD-like striatal pathology in animal models -- long-standing, widely-replicated evidence that Complex II loss alone is sufficient to drive HD-like striatal degeneration, not merely a downstream marker. One of the most replicated causal links between Complex II loss and striatal degeneration in the HD field, though it is a toxin model rather than a genetic (mHTT-driven) one.
- **Stealth BioTherapeutics (ClinicalTrials.gov registration)**: Elamipretide reached Phase 3 in Barth syndrome, a primary cardiolipin disease, providing direct human proof that cardiolipin stabilization by this exact compound is mechanistically active and tolerated -- the strongest available human evidence that the drug engages its intended target, though in a genetic cardiolipin-synthesis disorder rather than in HD. Real human target-engagement and safety data, but from a different, non-CAG-repeat, cardiolipin-synthesis disease, at a formulation (IV/subcutaneous) not yet demonstrated for CNS conditions.
- **Stealth BioTherapeutics (ClinicalTrials.gov registration)**: A second, independent Phase 2 human trial in a distinct mitochondrial-dysfunction indication (primary mitochondrial myopathy) -- broadens the human safety base for elamipretide beyond a single rare disease, but again in skeletal muscle, not brain/CNS tissue. Adds breadth to the human safety case but not CNS-relevant efficacy or exposure data.
- **internal tracker cross-reference**: h044 targets inner-mitochondrial-membrane structure (cardiolipin) directly, while h021 targets NAD+ substrate supply for the same broadly mitochondrial-dysfunction cascade -- the tracker's own rationale field frames these as complementary, not overlapping, mechanisms. An internal tracker cross-reference, not independent literature evidence -- included for completeness, weighted low.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) and the 20 papers in `data/data.json` for "elamipretide", "cardiolipin", "SS-31", "MTP-131", "Complex II", "succinate dehydrogenase", and "3-nitropropionic" -- no matches in either corpus. No additional corroborating or contradicting HD-specific evidence exists in the local corpus beyond the sources already carried in h044's tracker entry.

## Relationship to other tracked mitochondrial hypotheses

h044 is confirmed this tracker's only cardiolipin/inner-membrane-structure-specific entry. It sits alongside a well-populated mitochondrial-dysfunction family: h021 (Nicotinamide Riboside, NAD+ substrate supply), h047 (Mitochondrial Pyruvate Carrier inhibitors, Integrated Stress Response), h053 (Urolithin A, PINK1-Parkin mitophagy), h069 (Methylene Blue, ETC electron bypass), and h076 (CP2, mild Complex I hormesis). All six target distinct nodes of mitochondrial biology -- substrate supply, membrane structure, quality control, electron flow, and hormetic signaling -- so h044 is complementary rather than redundant within the tracker's mitochondrial-hypothesis family, though this also means it competes with five other candidates for the same broad mechanistic territory.

## Scoring

**Composite Score: 54.5/100**  
Evidence: 58 | Feasibility: 50 | Novelty: 55

**Scoring breakdown:**
- +18: Two independent, decades-replicated sources establish Complex II loss as an HD-specific, causally sufficient lesion (the 2026 mitochondrial-dysfunction review, and the long-standing 3-NP toxin model), plus a clear structural rationale for why cardiolipin stabilization should address it.
- -14: No elamipretide study -- cellular, animal, or clinical -- has ever been conducted in an HD context; the tracker's own evidence_against states the mechanism is extrapolated entirely from Barth syndrome and ischemia-reperfusion models, and that cardiolipin stabilization improves all ETC complexes rather than selectively rescuing Complex II.
- +10: Elamipretide has two independent human trials (Phase 3 Barth syndrome, Phase 2 mitochondrial myopathy) with real human safety and target-engagement data -- more advanced than a from-scratch discovery target.
- -15: The tracker's own evidence_against flags a specific, unresolved feasibility gap: current clinical formulations are IV/subcutaneous, and CNS/brain penetration of this peptide has not been demonstrated in any trial to date.
- Novelty scored at 55: h044 is the tracker's only cardiolipin/membrane-structure-specific mitochondrial entry, but it competes for the same broad mechanistic territory as five other tracked mitochondrial hypotheses (h021, h047, h053, h069, h076) rather than opening an unclaimed pathway.

## Honest limitations

- This sandbox has no PubMed, PMC, or ClinicalTrials.gov access this run -- every claim above is carried forward from h044's own tracker entry, not independently re-confirmed against primary sources this run.
- Elamipretide has never been tested in any HD cell model, animal model, or clinical trial; the entire HD-specific case rests on analogy from a different cardiolipin disease (Barth syndrome) and general ischemia-reperfusion mitochondrial protection data, not a direct HD result.
- The tracker's own evidence_against notes that cardiolipin stabilization is not Complex-II-selective -- it should improve function across Complex I, II, and III alike, which complicates attributing any future observed HD benefit specifically to the Complex II mechanism this hypothesis targets.
- No CNS/brain-penetration data exists for elamipretide at any clinical stage; both completed trials used IV or subcutaneous dosing for non-CNS indications (cardiac/skeletal muscle), leaving the delivery route to striatal neurons entirely unresolved.

## Conclusions

**Composite score: 54.5/100** (Evidence 58 | Feasibility 50 | Novelty 55)

h044 is the first of eight tracked hypotheses with an unrun pipeline script (h044-h050, h054) to get a standalone, itemized composite score. It is backed by a decades-replicated, HD-specific causal lesion (Complex II loss) and a clinically advanced compound with real human safety data in an analogous cardiolipin disease -- but the complete absence of any HD-specific efficacy data, combined with an unresolved CNS-delivery gap for an IV/subcutaneous peptide, keeps its composite score in the middle of this tracker's mitochondrial-hypothesis family rather than at the top.

Recommended next steps:
1. Test elamipretide directly in an HD cell model (mHTT-expressing striatal neurons or HD iPSC-derived neurons) or the 3-NP rodent model, since neither has been reported as of this run.
2. If HD-relevant efficacy holds in a peripheral or systemic model, evaluate CNS-penetrant elamipretide analogs or alternative delivery routes (intrathecal, nanoparticle encapsulation) given the peptide's current IV/subcutaneous-only clinical formulations.
3. Independently verify, once literature access is restored, whether cardiolipin stabilization can be made Complex-II-selective or whether its pan-ETC effect should be treated as a feature (broad rescue) rather than a limitation for HD.
4. Run the remaining seven unrun pipeline scripts in this same backlog (`run_experiment_17` through `run_experiment_23`, targeting h045, h046, h047, h048, h049, h050, h054) once live Ollama/PubMed access is available, or give them the same rule-based standalone treatment this run gave h044.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._