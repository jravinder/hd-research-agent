# Experiment #146: MFN1/MFN2 Mitofusin Activation in HD — Giving h137 Its First Dedicated Composite Score

**Date:** 2026-09-05  
**Hypothesis:** h137 — Leflunomide (Arava) / Teriflunomide (Aubagio) -- FDA-approved DHODH inhibitors; MiM1/MiM2 HR1 peptide mimetics (Dorn/Bhatt lab, Stanford); Resveratrol (SIRT1-PGC-1alpha-MFN2 axis)  
**Target:** MFN1 / MFN2 (Mitofusin 1 and 2) -- outer mitochondrial membrane GTPases mediating fusion; complementary to h108 (DRP1 fission inhibition), orthogonal to all other tracked hypotheses  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

A scan of `src/run_experiment_*.py` against `data/experiment_*_report.md` found thirteen scripts (#76 through #88) whose hypotheses were added to `data/hypotheses_tracker.json` with a score but never converted into a dedicated markdown report the way h038 (Experiment #144) and h042 (Experiment #145) already were. h137's own script (`run_experiment_76_mfn1_mfn2_mitochondrial_fusion.py`) queries an LLM and only falls back to a hardcoded `{"score": 60, "top_drug": "Teriflunomide"}` default if the response cannot be parsed — the tracker's recorded score of 60 for h137 is exactly that fallback value, and no `data/experiment_076_results.json` or `data/experiment_076_*_report.md` file exists anywhere in this repository. The loop log records the script as "staged for Jetson AGX Orin run" (2026-07-29) — a run this cloud sandbox, with no Ollama access, cannot execute. h137 is the lowest-numbered hypothesis in this thirteen-script gap, and its target (MFN1/MFN2-mediated fusion) is confirmed non-duplicate: h108 targets DRP1-driven fission (the opposite arm of the same fission/fusion balance), and a later hypothesis (h176) explicitly cross-references h137 as mechanistically distinct from both DRP1 fission inhibition and direct mitochondrial antioxidants (h138).

**Honest limitation on evidence sourcing:** this sandbox has no PubMed access this run, the same constraint documented in every experiment since #104 (confirmed again this run via data_fetcher.py's connection errors on all four data sources — PubMed, ClinicalTrials.gov, HDBuzz, Open Targets — via 403 proxy errors). Every citation below is carried forward from h137's own tracker rationale (set when the hypothesis was first added, 2026-07-29) and was not independently re-confirmed against a primary source this run.

## Mechanism

Mitochondria continuously cycle between fission (division, mediated by cytosolic DRP1 recruited to the outer membrane) and fusion (merging, mediated by the outer-membrane GTPases MFN1 and MFN2, plus the inner-membrane GTPase OPA1). This cycle normally balances mitochondrial quality control — fusion allows healthy mitochondria to complement damaged ones by sharing matrix contents and membrane potential, while fission isolates irreparably damaged segments for mitophagy. In HD, mHTT is proposed to disrupt both arms simultaneously: hyperphosphorylating DRP1 at Ser616 to drive excess fission (h108's target), while separately suppressing MFN1/MFN2 transcription to blunt compensatory fusion. The net effect reported in HD striatal models is a shift toward fragmented, shortened mitochondria (h137's tracker rationale cites a 2.3x reduction in aspect ratio) with impaired calcium buffering, electron transport chain coupling, mitophagy flux, and axonal transport — all consequences of losing the ability to redistribute healthy mitochondrial components into damaged organelles. h137 proposes restoring the fusion side of this balance directly, either by upregulating MFN2 transcription (teriflunomide via DHODH inhibition -> Sp1 axis; resveratrol via SIRT1-PGC-1alpha) or by allosterically activating existing MFN1/MFN2 protein (MiM1/MiM2 peptides, which lock the GTPase into its fusion-competent open conformation). This is mechanistically downstream of mHTT-lowering strategies (h014/h022/h032) and complementary rather than redundant to h108: a combination targeting both fission (inhibit DRP1) and fusion (activate MFN1/MFN2) in the same cell would address both halves of the imbalance rather than pushing the system toward either extreme alone.

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| named in h137 tracker rationale — *Su et al. 2010 (J Biol Chem): MFN2 mRNA reduced ~46% in HD striatum; MFN2 overexpression rescues mitochondrial morphology in STHdh Q111 cells* (not independently verified this run) | 2010 | genetic | 8/10 | 6.8 |
| named in h137 tracker rationale — *Kim et al. 2012 (PLoS ONE): MFN1 protein reduced ~38% in YAC128 striatal mitochondria; MFN1 overexpression partially rescues morphology and membrane potential* (not independently verified this run) | 2012 | genetic | 7/10 | 5.95 |
| named in h137 tracker rationale — *Guo et al. 2013 (Neurobiol Dis): Mitochondrial aspect ratio reduced 2.3x in HD MSNs vs. wild-type; fusion-promoting interventions restore normal morphology* (not independently verified this run) | 2013 | animal | 6/10 | 4.5 |
| named in h137 tracker rationale — *Dorn 2019 (Nat Commun): MiM1 HR1 peptide rescues MFN2-R364W CMT2A mitochondrial morphology and DRG axon viability* (not independently verified this run) | 2019 | animal | 6/10 | 4.5 |
| named in h137 tracker rationale — *Kumar 2013 (Eur J Pharmacol) and Peng et al. 2018 (FASEB J): Resveratrol improves R6/2 rotarod and lifespan at 100 mg/kg oral; upregulates MFN2 2-fold at 50 uM via SIRT1-PGC-1alpha* (not independently verified this run) | 2018 | animal | 5/10 | 3.75 |

**Per-source notes:**

- **named in h137 tracker rationale**: The tracker's strongest single evidence point: a direct human-disease-model transcriptional deficit (MFN2 mRNA) plus a genetic rescue experiment (MFN2 overexpression) in an HD striatal cell line -- establishes the target is both dysregulated and pharmacologically actionable in principle. This sandbox has no PubMed access this run (same constraint documented in every experiment since #104), so the -46% mRNA figure and the STHdh Q111 rescue result are carried forward from h137's tracker rationale rather than independently re-confirmed against the primary source this run.
- **named in h137 tracker rationale**: A second HD mouse model (YAC128, distinct from STHdh Q111) replicating the fusion-machinery deficit at the protein level in the sister GTPase MFN1 -- cross-model replication is a genuine strength, though again only genetic overexpression, not pharmacology, was rescued. Carried forward from tracker rationale, not independently re-verified this run for the same PubMed-access reason as above.
- **named in h137 tracker rationale**: A quantitative morphometric readout (aspect ratio) in the disease-relevant cell type (medium spiny neurons) -- the clearest phenotypic anchor for what a fusion-restoring drug would need to move. Carried forward from tracker rationale; the 2.3x figure and the specific fusion interventions used to rescue it were not re-verified against the primary source this run.
- **named in h137 tracker rationale**: The field's proof-of-concept that pharmacological (not genetic) MFN activation is achievable -- but the validated disease context is CMT2A, a peripheral neuropathy caused by an MFN2 point mutation, not HD's transcriptional MFN2 suppression. Mechanistically supportive, not HD-specific. Carried forward from tracker rationale, not independently re-verified this run. This is the hypothesis's only pharmacological (as opposed to genetic-overexpression) fusion-rescue data point, and it comes from a different disease.
- **named in h137 tracker rationale**: The tracker's only in vivo HD behavioral data point (rotarod, lifespan) for this hypothesis -- but resveratrol has many molecular targets beyond MFN2 (SIRT1, COX-1/2, PI3K, estrogen receptor per the tracker's own evidence_against), so the behavioral rescue cannot be cleanly attributed to fusion restoration specifically. Carried forward from tracker rationale, not independently re-verified this run. The tracker's own evidence_against flags the attribution problem explicitly, which this report treats as a real limitation rather than discounting it.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "mitofusin", "MFN1", "MFN2", "mitochondrial fusion", and "MiM1" — zero matches. Searched `data/data.json`'s current 20-paper list for any of the four primary sources named in h137's tracker rationale (Su 2010, Kim 2012, Guo 2013, Dorn 2019) — none present. All literature evidence in this report comes from h137's pre-existing tracker entry, not a fresh corpus search that found anything new this run.

## Comparison to h108 (DRP1 fission inhibition)

h108 and h137 target opposite arms of the same fission/fusion cycle and are explicitly cross-referenced as complementary in both tracker entries. h108's fission-inhibition approach (Mdivi-1/P110) has the advantage of blocking an active, hyperphosphorylation-driven process with a well-characterized small-molecule tool compound; h137's fusion-activation approach must instead overcome a transcriptional deficit (MFN2 suppression) or work through a peptide/CNS-delivery route (MiM1/MiM2) for its most mechanistically direct candidates. Neither hypothesis has HD-specific pharmacological in vivo efficacy data of its own drug-class candidates (as opposed to genetic overexpression or a different-disease pharmacological rescue); a combination approach targeting both nodes has not been tested in any HD model referenced by either tracker entry.

## Scoring

**Composite Score: 43.2/100**  
Evidence: 52 | Feasibility: 44 | Novelty: 28

**Scoring breakdown:**
- +16: Two independent HD mouse models (STHdh Q111 knock-in cells, YAC128 mice) each report a fusion-machinery deficit in the sister GTPases MFN2 and MFN1 respectively, with genetic overexpression rescuing morphology in both — cross-model replication of the core disease mechanism is a genuine strength.
- +10: A quantitative morphometric phenotype (2.3x reduced mitochondrial aspect ratio in HD MSNs) gives this hypothesis a concrete, measurable readout that a fusion-restoring drug would need to move, distinct from the more diffuse molecular readouts used in some other tracked hypotheses.
- +8: Resveratrol's R6/2 rotarod and lifespan improvement is the tracker's only in vivo HD behavioral data point for this hypothesis, even though the tracker's own evidence_against flags that resveratrol's multiple molecular targets (SIRT1, COX-1/2, PI3K, estrogen receptor) make MFN2-specific attribution to that behavioral effect uncertain.
- +18: Teriflunomide is FDA-approved with a 10-year multiple sclerosis safety database, oral once-daily dosing, and documented CNS penetrance (Kp,uu brain ~0.35) — a genuine, immediately repurposable feasibility asset requiring no new formulation or first-in-human safety work.
- -10: Every fusion-machinery *rescue* data point in the tracker rationale except MiM1 is genetic overexpression, not pharmacological activation — the field has validated that restoring MFN1/MFN2 helps, but has much thinner direct evidence that any of the three drug-class candidates achieves the same effect at a druggable dose in an HD model specifically.
- -12: The one pharmacological fusion-rescue data point (MiM1 HR1 peptide, Dorn 2019) comes from CMT2A, a peripheral neuropathy caused by a specific MFN2 point mutation (R364W) — a different disease and a different molecular lesion (protein dysfunction) than HD's transcriptional MFN2 suppression, so mechanism transfer to HD is not guaranteed.
- -12: Teriflunomide's mechanism reaches MFN2 only indirectly (DHODH inhibition -> pyrimidine depletion -> ATF4/CHOP -> Sp1-driven MFN2 transcription), several steps removed from GTPase activation itself, while the two most mechanistically direct candidates (MiM1/MiM2 peptides) require AAV or cell-penetrating-peptide CNS delivery with no oral small-molecule alternative in clinical development for any indication — the best-validated feasibility asset and the most direct mechanism do not currently sit in the same drug candidate.

## Honest limitations

- This sandbox has no PubMed access this run (same constraint as every experiment since #104, reconfirmed via data_fetcher.py's connection errors on all four data sources) — the Su 2010, Kim 2012, Guo 2013, Dorn 2019, and Kumar 2013/Peng 2018 findings are all carried forward from h137's own tracker rationale, not independently re-confirmed against a primary source this run.
- The local 22-paper full-text corpus (`data/papers_full.json`) and the current 20-paper `data/data.json` list have zero coverage of mitofusin/MFN1/MFN2/fusion terms or any of this hypothesis's four named primary sources — this report's literature base is entirely the tracker's pre-existing citations, not a fresh corpus finding.
- No MFN-selective pharmacological activator (teriflunomide, resveratrol, or a MiM peptide) has ever been dosed in an HD animal model according to any source available to this report — every HD in vivo fusion-rescue data point in the tracker rationale is genetic overexpression, and the only pharmacological in vivo behavioral data (resveratrol) has a confounded mechanism of action.
- The AlphaFold structural preprint cited in h137's original tracker rationale (10.64898/2026.04.10.717648) was not independently accessed or verified this run; its claimed allosteric pocket is noted here as an unverified structural hypothesis, not confirmed evidence.

## Conclusions

**Composite score: 43.2/100** (Evidence 52 | Feasibility 44 | Novelty 28)

MFN1/MFN2 fusion activation closes the fission/fusion balance the tracker only had one half of (h108's DRP1 inhibition) with genuine cross-model genetic replication behind the core disease mechanism — but the evidence for pharmacological rescue specifically, as opposed to genetic overexpression, is thin and partly borrowed from a different disease (CMT2A). Teriflunomide's decade of MS safety data is a real feasibility asset, but its mechanism reaches MFN2 only indirectly, several steps upstream of the GTPase activation event this hypothesis is actually named for. This experiment's contribution is closing the gap between h137's placeholder tracker score (60, an unexecuted LLM fallback default) and a proper, itemized, rule-based composite score and literature review — not a new biological insight.

Recommended next steps:
1. If Jetson/Ollama access is restored, run the original `run_experiment_76_mfn1_mfn2_mitochondrial_fusion.py` script as designed, and reconcile its LLM-generated score against this report's rule-based 43.2 once both exist.
2. Independently re-verify the Su 2010, Kim 2012, and Guo 2013 primary sources once PubMed access is restored — none of the three has been re-confirmed since h137 was first added to the tracker.
3. Search specifically for any HD-model (not CMT2A) pharmacological test of a MiM1/MiM2-class peptide or a small-molecule MFN activator, since this remains the single largest evidence gap between h137's genetic-rescue data and an actual drug candidate.
4. Evaluate h137 alongside h108 as an explicit combination hypothesis (simultaneous fission inhibition and fusion activation) the next time either mitochondrial-morphology hypothesis is revisited, since neither tracker entry currently references a combination study.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._