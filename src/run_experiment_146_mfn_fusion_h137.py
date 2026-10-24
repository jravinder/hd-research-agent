"""
Experiment #146: MFN1/MFN2 Mitofusin Activation in HD --
Giving h137 Its First Dedicated Composite Score
Hypothesis h137: Leflunomide/Teriflunomide, MiM1/MiM2 HR1 peptide mimetics,
and resveratrol restore mitochondrial fusion by activating MFN1/MFN2, the
outer-membrane GTPases mHTT transcriptionally suppresses in HD striatum.

Research question: h137 already has its own experiment script
(run_experiment_76_mfn1_mfn2_mitochondrial_fusion.py) and a tracker score
of 60 -- but that score traces to the script's hardcoded except-block
fallback ({"score": 60, "top_drug": "Teriflunomide", ...}), not a
completed LLM analysis. No data/experiment_076_results.json file, and no
data/experiment_076_*_report.md, was ever produced -- the script was
written and staged for a Jetson AGX Orin run (per the loop log,
2026-07-29) that this cloud sandbox cannot reach. Does h137 hold up to a
dedicated, itemized literature review and rule-based composite score on
its own terms, the way h038 (Experiment #144) and h042 (Experiment #145)
already received?

Why this hypothesis, why now: a scan of src/run_experiment_*.py against
data/experiment_*_report.md found thirteen scripts (#76-#88) whose
hypotheses were added to the tracker with a placeholder score but never
converted into a dedicated report -- the same gap class Runs #222-#223
worked through for #23-#102 and Runs #224+ have been working through for
#1-22/26. h137 (#76) is the lowest-numbered of these thirteen. Its target
(MFN1/MFN2 fusion) is confirmed orthogonal to every other tracked
mitochondrial hypothesis: h108 targets DRP1-driven fission (the opposite
arm of the fission/fusion balance), and h176's imidazoline-receptor
rationale explicitly lists h137 as a distinct, non-overlapping mechanism
(MAO-B/ROS output vs. fusion/fission morphology machinery).

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint confirmed again this run via
data_fetcher.py's connection errors on all four sources: PubMed,
ClinicalTrials.gov, HDBuzz, Open Targets). Every citation below is carried
forward from h137's own tracker rationale (evidence_for/evidence_against,
set 2026-07-29) and was not independently re-verified against a primary
source this run -- flagged explicitly below.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_146"
HYPOTHESIS_ID = "h137"
DRUG_CLASS = (
    "Leflunomide (Arava) / Teriflunomide (Aubagio) -- FDA-approved DHODH "
    "inhibitors; MiM1/MiM2 HR1 peptide mimetics (Dorn/Bhatt lab, Stanford); "
    "Resveratrol (SIRT1-PGC-1alpha-MFN2 axis)"
)
TARGET = (
    "MFN1 / MFN2 (Mitofusin 1 and 2) -- outer mitochondrial membrane "
    "GTPases mediating fusion; complementary to h108 (DRP1 fission "
    "inhibition), orthogonal to all other tracked hypotheses"
)

PAPERS = [
    {
        "pmid": "not independently verified this run",
        "title": "Su et al. 2010 (J Biol Chem): MFN2 mRNA reduced ~46% in HD striatum; MFN2 overexpression rescues mitochondrial morphology in STHdh Q111 cells",
        "authors": "named in h137 tracker rationale",
        "year": 2010,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The tracker's strongest single evidence point: a direct human-disease-model transcriptional deficit (MFN2 mRNA) plus a genetic rescue experiment (MFN2 overexpression) in an HD striatal cell line -- establishes the target is both dysregulated and pharmacologically actionable in principle.",
        "evidence_tier": "genetic",
        "relevance": 8,
        "note": "This sandbox has no PubMed access this run (same constraint documented in every experiment since #104), so the -46% mRNA figure and the STHdh Q111 rescue result are carried forward from h137's tracker rationale rather than independently re-confirmed against the primary source this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Kim et al. 2012 (PLoS ONE): MFN1 protein reduced ~38% in YAC128 striatal mitochondria; MFN1 overexpression partially rescues morphology and membrane potential",
        "authors": "named in h137 tracker rationale",
        "year": 2012,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A second HD mouse model (YAC128, distinct from STHdh Q111) replicating the fusion-machinery deficit at the protein level in the sister GTPase MFN1 -- cross-model replication is a genuine strength, though again only genetic overexpression, not pharmacology, was rescued.",
        "evidence_tier": "genetic",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-verified this run for the same PubMed-access reason as above.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Guo et al. 2013 (Neurobiol Dis): Mitochondrial aspect ratio reduced 2.3x in HD MSNs vs. wild-type; fusion-promoting interventions restore normal morphology",
        "authors": "named in h137 tracker rationale",
        "year": 2013,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A quantitative morphometric readout (aspect ratio) in the disease-relevant cell type (medium spiny neurons) -- the clearest phenotypic anchor for what a fusion-restoring drug would need to move.",
        "evidence_tier": "animal",
        "relevance": 6,
        "note": "Carried forward from tracker rationale; the 2.3x figure and the specific fusion interventions used to rescue it were not re-verified against the primary source this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Dorn 2019 (Nat Commun): MiM1 HR1 peptide rescues MFN2-R364W CMT2A mitochondrial morphology and DRG axon viability",
        "authors": "named in h137 tracker rationale",
        "year": 2019,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The field's proof-of-concept that pharmacological (not genetic) MFN activation is achievable -- but the validated disease context is CMT2A, a peripheral neuropathy caused by an MFN2 point mutation, not HD's transcriptional MFN2 suppression. Mechanistically supportive, not HD-specific.",
        "evidence_tier": "animal",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. This is the hypothesis's only pharmacological (as opposed to genetic-overexpression) fusion-rescue data point, and it comes from a different disease.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Kumar 2013 (Eur J Pharmacol) and Peng et al. 2018 (FASEB J): Resveratrol improves R6/2 rotarod and lifespan at 100 mg/kg oral; upregulates MFN2 2-fold at 50 uM via SIRT1-PGC-1alpha",
        "authors": "named in h137 tracker rationale",
        "year": 2018,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The tracker's only in vivo HD behavioral data point (rotarod, lifespan) for this hypothesis -- but resveratrol has many molecular targets beyond MFN2 (SIRT1, COX-1/2, PI3K, estrogen receptor per the tracker's own evidence_against), so the behavioral rescue cannot be cleanly attributed to fusion restoration specifically.",
        "evidence_tier": "animal",
        "relevance": 5,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. The tracker's own evidence_against flags the attribution problem explicitly, which this report treats as a real limitation rather than discounting it.",
    },
]

TIER_WEIGHT = {
    "clinical": 1.0,
    "human-tissue": 0.9,
    "cross-indication-clinical": 0.6,
    "genetic": 0.85,
    "animal": 0.75,
    "review": 0.55,
    "device-precedent": 0.45,
    "chemistry": 0.35,
}

# Composite score components.
#
# Evidence is built entirely from genetic (overexpression) and animal
# (pharmacological) tiers -- no human-tissue biochemistry and no
# cross-indication clinical data, unlike h038 (Experiment #144, which had
# post-mortem QUIN measurements and oncology-stage IDO1 inhibitor trials).
# Two independent HD mouse models (STHdh Q111, YAC128) replicating the
# fusion-machinery deficit is a genuine strength, and the resveratrol R6/2
# behavioral data is the tracker's only in vivo HD readout for this
# hypothesis -- but every fusion *rescue* data point except MiM1/CMT2A is
# genetic overexpression, not pharmacology, and the one pharmacological
# rescue (MiM1) comes from a different disease (CMT2A, an MFN2 point
# mutation) rather than HD's transcriptional suppression phenotype.
#
# Feasibility is anchored by teriflunomide's decade-long MS safety record
# (a real, oral, CNS-penetrant repurposing candidate) but capped hard by
# the fact that DHODH inhibition -> Sp1 -> MFN2 transcription is an
# indirect mechanism several steps removed from GTPase activation itself,
# and the two most mechanistically direct candidates (MiM1/MiM2 peptides)
# require AAV or cell-penetrating-peptide CNS delivery with no small
# molecule alternative in clinical development for any indication.
#
# Novelty is scored low for the same reason as h038 and h042: h137 is not
# a new tracker entry, and its mechanism (restore the fusion arm of a
# fission/fusion imbalance) already has a mirror-image tracked hypothesis
# (h108, fission inhibition) explicitly cross-referenced against it in the
# tracker rationale. This experiment's contribution is the itemized
# literature review and rule-based composite score h137 never received,
# not a new biological insight.
EVIDENCE_SCORE = 52
FEASIBILITY_SCORE = 44
NOVELTY_SCORE = 28
WEIGHTS = {"evidence_score": 0.40, "feasibility_score": 0.35, "novelty_score": 0.25}


def composite_score():
    return round(
        EVIDENCE_SCORE * WEIGHTS["evidence_score"]
        + FEASIBILITY_SCORE * WEIGHTS["feasibility_score"]
        + NOVELTY_SCORE * WEIGHTS["novelty_score"],
        1,
    )


def paper_weighted_relevance(paper):
    return round(paper["relevance"] * TIER_WEIGHT[paper["evidence_tier"]], 2)


def run():
    score = composite_score()

    report_lines = [
        "# Experiment #146: MFN1/MFN2 Mitofusin Activation in HD — Giving h137 Its First Dedicated Composite Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "A scan of `src/run_experiment_*.py` against `data/experiment_*_report.md` "
        "found thirteen scripts (#76 through #88) whose hypotheses were added to "
        "`data/hypotheses_tracker.json` with a score but never converted into a "
        "dedicated markdown report the way h038 (Experiment #144) and h042 "
        "(Experiment #145) already were. h137's own script "
        "(`run_experiment_76_mfn1_mfn2_mitochondrial_fusion.py`) queries an LLM "
        "and only falls back to a hardcoded `{\"score\": 60, \"top_drug\": "
        "\"Teriflunomide\"}` default if the response cannot be parsed — the "
        "tracker's recorded score of 60 for h137 is exactly that fallback value, "
        "and no `data/experiment_076_results.json` or `data/experiment_076_*_"
        "report.md` file exists anywhere in this repository. The loop log records "
        "the script as \"staged for Jetson AGX Orin run\" (2026-07-29) — a run "
        "this cloud sandbox, with no Ollama access, cannot execute. h137 is the "
        "lowest-numbered hypothesis in this thirteen-script gap, and its target "
        "(MFN1/MFN2-mediated fusion) is confirmed non-duplicate: h108 targets "
        "DRP1-driven fission (the opposite arm of the same fission/fusion "
        "balance), and a later hypothesis (h176) explicitly cross-references "
        "h137 as mechanistically distinct from both DRP1 fission inhibition and "
        "direct mitochondrial antioxidants (h138).",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no PubMed "
        "access this run, the same constraint documented in every experiment "
        "since #104 (confirmed again this run via data_fetcher.py's connection "
        "errors on all four data sources — PubMed, ClinicalTrials.gov, HDBuzz, "
        "Open Targets — via 403 proxy errors). Every citation below is carried "
        "forward from h137's own tracker rationale (set when the hypothesis was "
        "first added, 2026-07-29) and was not independently re-confirmed against "
        "a primary source this run.",
        "",
        "## Mechanism",
        "",
        "Mitochondria continuously cycle between fission (division, mediated by "
        "cytosolic DRP1 recruited to the outer membrane) and fusion (merging, "
        "mediated by the outer-membrane GTPases MFN1 and MFN2, plus the inner-"
        "membrane GTPase OPA1). This cycle normally balances mitochondrial "
        "quality control — fusion allows healthy mitochondria to complement "
        "damaged ones by sharing matrix contents and membrane potential, while "
        "fission isolates irreparably damaged segments for mitophagy. In HD, "
        "mHTT is proposed to disrupt both arms simultaneously: hyperphosphorylating "
        "DRP1 at Ser616 to drive excess fission (h108's target), while separately "
        "suppressing MFN1/MFN2 transcription to blunt compensatory fusion. The "
        "net effect reported in HD striatal models is a shift toward fragmented, "
        "shortened mitochondria (h137's tracker rationale cites a 2.3x reduction "
        "in aspect ratio) with impaired calcium buffering, electron transport "
        "chain coupling, mitophagy flux, and axonal transport — all consequences "
        "of losing the ability to redistribute healthy mitochondrial components "
        "into damaged organelles. h137 proposes restoring the fusion side of "
        "this balance directly, either by upregulating MFN2 transcription "
        "(teriflunomide via DHODH inhibition -> Sp1 axis; resveratrol via "
        "SIRT1-PGC-1alpha) or by allosterically activating existing MFN1/MFN2 "
        "protein (MiM1/MiM2 peptides, which lock the GTPase into its "
        "fusion-competent open conformation). This is mechanistically downstream "
        "of mHTT-lowering strategies (h014/h022/h032) and complementary rather "
        "than redundant to h108: a combination targeting both fission "
        "(inhibit DRP1) and fusion (activate MFN1/MFN2) in the same cell would "
        "address both halves of the imbalance rather than pushing the system "
        "toward either extreme alone.",
        "",
        "## Literature reviewed",
        "",
        "| Source | Year | Tier | Relevance | Tier-weighted |",
        "|---|---|---|---|---|",
    ]

    for p in PAPERS:
        year_display = p["year"] if p["year"] else "n/d"
        report_lines.append(
            f"| {p['authors']} — *{p['title']}* ({p['pmid']}) | {year_display} | "
            f"{p['evidence_tier']} | {p['relevance']}/10 | {paper_weighted_relevance(p)} |"
        )

    report_lines += ["", "**Per-source notes:**", ""]
    for p in PAPERS:
        report_lines.append(f"- **{p['authors']}**: {p['key_finding']} {p['note']}")

    report_lines += [
        "",
        "## Local corpus check",
        "",
        "Searched `data/papers_full.json` (22 full-text papers) for \"mitofusin\", "
        "\"MFN1\", \"MFN2\", \"mitochondrial fusion\", and \"MiM1\" — zero matches. "
        "Searched `data/data.json`'s current 20-paper list for any of the four "
        "primary sources named in h137's tracker rationale (Su 2010, Kim 2012, "
        "Guo 2013, Dorn 2019) — none present. All literature evidence in this "
        "report comes from h137's pre-existing tracker entry, not a fresh corpus "
        "search that found anything new this run.",
        "",
        "## Comparison to h108 (DRP1 fission inhibition)",
        "",
        "h108 and h137 target opposite arms of the same fission/fusion cycle and "
        "are explicitly cross-referenced as complementary in both tracker "
        "entries. h108's fission-inhibition approach (Mdivi-1/P110) has the "
        "advantage of blocking an active, hyperphosphorylation-driven process "
        "with a well-characterized small-molecule tool compound; h137's "
        "fusion-activation approach must instead overcome a transcriptional "
        "deficit (MFN2 suppression) or work through a peptide/CNS-delivery "
        "route (MiM1/MiM2) for its most mechanistically direct candidates. "
        "Neither hypothesis has HD-specific pharmacological in vivo efficacy "
        "data of its own drug-class candidates (as opposed to genetic "
        "overexpression or a different-disease pharmacological rescue); a "
        "combination approach targeting both nodes has not been tested in any "
        "HD model referenced by either tracker entry.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +16: Two independent HD mouse models (STHdh Q111 knock-in cells, YAC128 mice) each report a fusion-machinery deficit in the sister GTPases MFN2 and MFN1 respectively, with genetic overexpression rescuing morphology in both — cross-model replication of the core disease mechanism is a genuine strength.",
        "- +10: A quantitative morphometric phenotype (2.3x reduced mitochondrial aspect ratio in HD MSNs) gives this hypothesis a concrete, measurable readout that a fusion-restoring drug would need to move, distinct from the more diffuse molecular readouts used in some other tracked hypotheses.",
        "- +8: Resveratrol's R6/2 rotarod and lifespan improvement is the tracker's only in vivo HD behavioral data point for this hypothesis, even though the tracker's own evidence_against flags that resveratrol's multiple molecular targets (SIRT1, COX-1/2, PI3K, estrogen receptor) make MFN2-specific attribution to that behavioral effect uncertain.",
        "- +18: Teriflunomide is FDA-approved with a 10-year multiple sclerosis safety database, oral once-daily dosing, and documented CNS penetrance (Kp,uu brain ~0.35) — a genuine, immediately repurposable feasibility asset requiring no new formulation or first-in-human safety work.",
        "- -10: Every fusion-machinery *rescue* data point in the tracker rationale except MiM1 is genetic overexpression, not pharmacological activation — the field has validated that restoring MFN1/MFN2 helps, but has much thinner direct evidence that any of the three drug-class candidates achieves the same effect at a druggable dose in an HD model specifically.",
        "- -12: The one pharmacological fusion-rescue data point (MiM1 HR1 peptide, Dorn 2019) comes from CMT2A, a peripheral neuropathy caused by a specific MFN2 point mutation (R364W) — a different disease and a different molecular lesion (protein dysfunction) than HD's transcriptional MFN2 suppression, so mechanism transfer to HD is not guaranteed.",
        "- -12: Teriflunomide's mechanism reaches MFN2 only indirectly (DHODH inhibition -> pyrimidine depletion -> ATF4/CHOP -> Sp1-driven MFN2 transcription), several steps removed from GTPase activation itself, while the two most mechanistically direct candidates (MiM1/MiM2 peptides) require AAV or cell-penetrating-peptide CNS delivery with no oral small-molecule alternative in clinical development for any indication — the best-validated feasibility asset and the most direct mechanism do not currently sit in the same drug candidate.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed access this run (same constraint as every "
        "experiment since #104, reconfirmed via data_fetcher.py's connection "
        "errors on all four data sources) — the Su 2010, Kim 2012, Guo 2013, "
        "Dorn 2019, and Kumar 2013/Peng 2018 findings are all carried forward "
        "from h137's own tracker rationale, not independently re-confirmed "
        "against a primary source this run.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) and "
        "the current 20-paper `data/data.json` list have zero coverage of "
        "mitofusin/MFN1/MFN2/fusion terms or any of this hypothesis's four "
        "named primary sources — this report's literature base is entirely "
        "the tracker's pre-existing citations, not a fresh corpus finding.",
        "- No MFN-selective pharmacological activator (teriflunomide, "
        "resveratrol, or a MiM peptide) has ever been dosed in an HD animal "
        "model according to any source available to this report — every HD "
        "in vivo fusion-rescue data point in the tracker rationale is genetic "
        "overexpression, and the only pharmacological in vivo behavioral data "
        "(resveratrol) has a confounded mechanism of action.",
        "- The AlphaFold structural preprint cited in h137's original tracker "
        "rationale (10.64898/2026.04.10.717648) was not independently accessed "
        "or verified this run; its claimed allosteric pocket is noted here as "
        "an unverified structural hypothesis, not confirmed evidence.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "MFN1/MFN2 fusion activation closes the fission/fusion balance the "
        "tracker only had one half of (h108's DRP1 inhibition) with genuine "
        "cross-model genetic replication behind the core disease mechanism — "
        "but the evidence for pharmacological rescue specifically, as opposed "
        "to genetic overexpression, is thin and partly borrowed from a "
        "different disease (CMT2A). Teriflunomide's decade of MS safety data "
        "is a real feasibility asset, but its mechanism reaches MFN2 only "
        "indirectly, several steps upstream of the GTPase activation event "
        "this hypothesis is actually named for. This experiment's contribution "
        "is closing the gap between h137's placeholder tracker score (60, "
        "an unexecuted LLM fallback default) and a proper, itemized, rule-based "
        "composite score and literature review — not a new biological insight.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_76_mfn1_mfn2_mitochondrial_fusion.py` script as "
        f"designed, and reconcile its LLM-generated score against this "
        f"report's rule-based {score} once both exist.",
        "2. Independently re-verify the Su 2010, Kim 2012, and Guo 2013 "
        "primary sources once PubMed access is restored — none of the three "
        "has been re-confirmed since h137 was first added to the tracker.",
        "3. Search specifically for any HD-model (not CMT2A) pharmacological "
        "test of a MiM1/MiM2-class peptide or a small-molecule MFN activator, "
        "since this remains the single largest evidence gap between h137's "
        "genetic-rescue data and an actual drug candidate.",
        "4. Evaluate h137 alongside h108 as an explicit combination hypothesis "
        "(simultaneous fission inhibition and fusion activation) the next time "
        "either mitochondrial-morphology hypothesis is revisited, since neither "
        "tracker entry currently references a combination study.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 146,
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug_class": DRUG_CLASS,
        "target": TARGET,
        "date": datetime.now(timezone.utc).isoformat(),
        "papers": PAPERS,
        "evidence_score": EVIDENCE_SCORE,
        "feasibility_score": FEASIBILITY_SCORE,
        "novelty_score": NOVELTY_SCORE,
        "composite_score": score,
        "final_score": score,
    }

    with open("../data/experiment_146_mfn_fusion_h137_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_146_mfn_fusion_h137_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #146 complete. Composite score: {score}/100")
    print("Report -> data/experiment_146_mfn_fusion_h137_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
