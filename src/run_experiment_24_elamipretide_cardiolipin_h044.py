"""
Experiment #24: Elamipretide/Cardiolipin Gets Its Own Standalone Score

Hypothesis h044: Elamipretide (SS-31/MTP-131, Stealth BioTherapeutics) --
a synthetic tetrapeptide that concentrates in the inner mitochondrial
membrane, binds and stabilizes cardiolipin, and preserves electron
transport chain (ETC) architecture -- as a structural counterpart to
HD's hallmark, striatum-selective Complex II (succinate dehydrogenase)
deficiency.

Research question: h044 carries a genuine, non-fallback tracker score of
64, status "exploring," and a fully populated evidence_for (5 points) /
evidence_against (4 caveats) list -- but it has never had its own
standalone experiment writeup. `src/run_experiment_16_mitochondrial_membrane.py`
already exists in this repo and targets the same hypothesis, but it is an
Ollama+PubMed pipeline script (live LLM analysis of freshly fetched
papers) that has never been run to completion here; no
`data/experiment_016*_report.md` or `_results.json` was ever produced by
it. Rather than editing that unrun pipeline script, does h044 hold up to
its own itemized literature review and composite score using the
rule-based, no-network pattern this project has used elsewhere for
sandboxes with no live PubMed/Ollama access?

Why this hypothesis, why now: a direct sweep of every hypothesis ID in
`data/hypotheses_tracker.json` (h001-h083) against every
`data/experiment_*_report.md` file on this branch found eight
hypotheses (h044, h045, h046, h047, h048, h049, h050, h054) that each
already have a dedicated, unrun pipeline script in `src/`
(run_experiment_16 through run_experiment_23) but zero corresponding
report. h044 is the lowest-numbered gap in that set, so this run closes
it first.

Status: rule-based deterministic scoring (no Ollama, no PubMed access
from this cloud sandbox -- outbound HTTPS to eutils.ncbi.nlm.nih.gov and
clinicaltrials.gov both returned a 403 CONNECT-tunnel failure at the
egress proxy when tested this run). Every citation below is carried
forward verbatim from h044's own tracker entry; none was independently
re-verified against its primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "EXP-024"
HYPOTHESIS_ID = "h044"
DRUG_CLASS = (
    "Elamipretide (SS-31 / MTP-131, Stealth BioTherapeutics) -- a "
    "synthetic, cell-permeable tetrapeptide that concentrates roughly "
    "5000x in the inner mitochondrial membrane and binds cardiolipin; "
    "in Phase 3 for Barth syndrome (NCT03098797, TAZPOWER) and Phase 2 "
    "for primary mitochondrial myopathy (NCT02805790), but no clinical "
    "trial or named commercial HD program identified as of this report"
)
TARGET = (
    "Cardiolipin / inner mitochondrial membrane structure / electron "
    "transport chain Complex II (succinate dehydrogenase). HD striatum "
    "shows a selective, hallmark reduction in Complex II activity -- the "
    "basis of the 3-nitropropionic acid (3-NP) HD model -- distinct from "
    "Complex I loss in Parkinson's disease. Cardiolipin is the lipid "
    "anchor for Complex II and III in the inner mitochondrial membrane; "
    "elamipretide aims to restore membrane architecture rather than "
    "supply metabolic substrate, mechanistically distinct from h021 "
    "(Nicotinamide Riboside/NAD+ precursor supply)."
)

PAPERS = [
    {
        "pmid": "42268521",
        "title": "Mitochondrial dysfunction as a driver of Huntington's disease neurodegeneration (2026 review)",
        "authors": "unnamed (tracker signal_source, 2026)",
        "year": 2026,
        "journal": "not independently re-verified this run",
        "key_finding": "Confirms mitochondrial Complex II (succinate dehydrogenase) dysfunction as a hallmark, HD-specific driver of striatal neurodegeneration, distinct from the Complex I defect characteristic of Parkinson's disease.",
        "evidence_tier": "review",
        "relevance": 8,
        "note": "The seed citation for h044; establishes the target lesion (Complex II) as HD-specific and disease-relevant, but is a review, not a new primary dataset.",
    },
    {
        "pmid": "n/a (established preclinical model)",
        "title": "3-nitropropionic acid (3-NP) as a Complex II inhibitor HD model",
        "authors": "established literature, decades of use",
        "year": None,
        "journal": "not independently re-verified this run",
        "key_finding": "3-NP, a direct Complex II (succinate dehydrogenase) inhibitor, faithfully reproduces HD-like striatal pathology in animal models -- long-standing, widely-replicated evidence that Complex II loss alone is sufficient to drive HD-like striatal degeneration, not merely a downstream marker.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "One of the most replicated causal links between Complex II loss and striatal degeneration in the HD field, though it is a toxin model rather than a genetic (mHTT-driven) one.",
    },
    {
        "pmid": "NCT03098797",
        "title": "Elamipretide (SS-31) Phase 3 TAZPOWER trial in Barth syndrome",
        "authors": "Stealth BioTherapeutics (ClinicalTrials.gov registration)",
        "year": None,
        "journal": "ClinicalTrials.gov",
        "key_finding": "Elamipretide reached Phase 3 in Barth syndrome, a primary cardiolipin disease, providing direct human proof that cardiolipin stabilization by this exact compound is mechanistically active and tolerated -- the strongest available human evidence that the drug engages its intended target, though in a genetic cardiolipin-synthesis disorder rather than in HD.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 7,
        "note": "Real human target-engagement and safety data, but from a different, non-CAG-repeat, cardiolipin-synthesis disease, at a formulation (IV/subcutaneous) not yet demonstrated for CNS conditions.",
    },
    {
        "pmid": "NCT02805790",
        "title": "Elamipretide Phase 2 trial in primary mitochondrial myopathy",
        "authors": "Stealth BioTherapeutics (ClinicalTrials.gov registration)",
        "year": None,
        "journal": "ClinicalTrials.gov",
        "key_finding": "A second, independent Phase 2 human trial in a distinct mitochondrial-dysfunction indication (primary mitochondrial myopathy) -- broadens the human safety base for elamipretide beyond a single rare disease, but again in skeletal muscle, not brain/CNS tissue.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 5,
        "note": "Adds breadth to the human safety case but not CNS-relevant efficacy or exposure data.",
    },
    {
        "pmid": "n/a (tracker comparator note)",
        "title": "Mechanistic orthogonality to h021 (Nicotinamide Riboside / NAD+ precursors)",
        "authors": "internal tracker cross-reference",
        "year": None,
        "journal": "not a literature source",
        "key_finding": "h044 targets inner-mitochondrial-membrane structure (cardiolipin) directly, while h021 targets NAD+ substrate supply for the same broadly mitochondrial-dysfunction cascade -- the tracker's own rationale field frames these as complementary, not overlapping, mechanisms.",
        "evidence_tier": "review",
        "relevance": 3,
        "note": "An internal tracker cross-reference, not independent literature evidence -- included for completeness, weighted low.",
    },
]

TIER_WEIGHT = {
    "clinical": 1.0,
    "human-tissue": 0.9,
    "cross-indication-clinical": 0.6,
    "genetic": 0.85,
    "animal": 0.75,
    "cellular": 0.65,
    "review": 0.55,
    "device-precedent": 0.45,
    "chemistry": 0.35,
}

# Composite score components, derived independently this run from h044's own
# tracker entry (genuine, non-fallback score of 64, status "exploring," 5
# evidence_for points, 4 explicit evidence_against caveats) under the same
# 0.40/0.35/0.25 Evidence/Feasibility/Novelty weighting used elsewhere in
# this tracker's rule-based scoring runs.
#
# Evidence scores moderate-strong: HD-specific Complex II loss is a
# decades-replicated, hallmark finding (3-NP model), and cardiolipin's role
# as the structural anchor for Complex II/III is well established. But no
# elamipretide trial, cell model, or animal study has ever tested the drug
# in an HD context specifically -- the tracker's own evidence_against notes
# the mechanism is extrapolated entirely from Barth syndrome and
# ischemia-reperfusion models, not HD tissue.
EVIDENCE_SCORE = 58
# Feasibility scores moderate: elamipretide is a clinically advanced,
# Phase 3-tested compound with two independent human safety datasets, more
# advanced than a from-scratch discovery target. But it is capped by a
# concrete, unresolved delivery problem the tracker itself flags: current
# clinical formulations are IV/subcutaneous, and CNS penetration of this
# peptide has not been demonstrated.
FEASIBILITY_SCORE = 50
# Novelty scores moderate: h044 is this tracker's only membrane-structure
# (cardiolipin)-specific mitochondrial hypothesis, mechanistically distinct
# from h021 (NAD+ substrate supply), but it sits inside an already
# well-populated mitochondrial-dysfunction hypothesis family in this
# tracker (h021, h044, h047, h053, h069, h076), rather than opening an
# entirely new pathway.
NOVELTY_SCORE = 55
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
        "# Experiment #24: Elamipretide/Cardiolipin Gets Its Own Standalone Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "h044 (Elamipretide/cardiolipin stabilization as a structural "
        "counterpart to HD's Complex II deficiency) was added to "
        "`data/hypotheses_tracker.json` with a genuine, non-fallback "
        "tracker score of 64, status `exploring`, and a fully populated "
        "`evidence_for` (5 points) / `evidence_against` (4 caveats) list. "
        "`src/run_experiment_16_mitochondrial_membrane.py` already exists "
        "in this repository and targets the same hypothesis, but it is an "
        "Ollama+PubMed pipeline script that has never been run to "
        "completion in this environment -- no "
        "`data/experiment_016*_report.md` or `_results.json` file exists "
        "for it. Rather than editing that unrun pipeline script, this run "
        "gives h044 its own standalone, itemized score using this "
        "project's rule-based, no-network scoring pattern.",
        "",
        "A direct sweep of every hypothesis ID (h001-h083) against every "
        "`data/experiment_*_report.md` file on this branch found eight "
        "hypotheses -- h044, h045, h046, h047, h048, h049, h050, h054 -- "
        "that each already have a dedicated pipeline script in `src/` "
        "(`run_experiment_16` through `run_experiment_23`) but zero "
        "corresponding report. h044 is the lowest-numbered of that set, "
        "so this run closes it first; the remaining seven are unaddressed "
        "by this run.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, PMC, or ClinicalTrials.gov access this run (outbound "
        "HTTPS to `eutils.ncbi.nlm.nih.gov` and `clinicaltrials.gov` both "
        "returned a 403 CONNECT-tunnel failure at the egress proxy when "
        "tested) -- every citation below is carried forward verbatim from "
        "h044's own tracker entry, not independently re-confirmed against "
        "primary sources this run.",
        "",
        "## Mechanism",
        "",
        "HD striatum shows a selective, hallmark loss of electron "
        "transport chain Complex II (succinate dehydrogenase) activity, "
        "distinct from the Complex I defect typical of Parkinson's "
        "disease; the Complex II inhibitor 3-nitropropionic acid (3-NP) "
        "reproduces HD-like striatal degeneration in animal models, "
        "supporting Complex II loss as a primary lesion rather than a "
        "downstream marker. Cardiolipin is the phospholipid anchor that "
        "holds Complex II and III in the inner mitochondrial membrane. "
        "Elamipretide (SS-31/MTP-131) is a cell-permeable tetrapeptide "
        "that concentrates in the inner mitochondrial membrane, binds "
        "cardiolipin, and preserves cristae architecture -- an approach "
        "aimed at the structural scaffold underlying Complex II/III "
        "function, rather than at metabolic substrate supply (contrast "
        "h021, Nicotinamide Riboside, which restores NAD+ levels).",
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
        "Searched `data/papers_full.json` (22 full-text papers) and the "
        "20 papers in `data/data.json` for \"elamipretide\", "
        "\"cardiolipin\", \"SS-31\", \"MTP-131\", \"Complex II\", "
        "\"succinate dehydrogenase\", and \"3-nitropropionic\" -- no "
        "matches in either corpus. No additional corroborating or "
        "contradicting HD-specific evidence exists in the local corpus "
        "beyond the sources already carried in h044's tracker entry.",
        "",
        "## Relationship to other tracked mitochondrial hypotheses",
        "",
        "h044 is confirmed this tracker's only cardiolipin/inner-membrane-"
        "structure-specific entry. It sits alongside a well-populated "
        "mitochondrial-dysfunction family: h021 (Nicotinamide Riboside, "
        "NAD+ substrate supply), h047 (Mitochondrial Pyruvate Carrier "
        "inhibitors, Integrated Stress Response), h053 (Urolithin A, "
        "PINK1-Parkin mitophagy), h069 (Methylene Blue, ETC electron "
        "bypass), and h076 (CP2, mild Complex I hormesis). All six target "
        "distinct nodes of mitochondrial biology -- substrate supply, "
        "membrane structure, quality control, electron flow, and "
        "hormetic signaling -- so h044 is complementary rather than "
        "redundant within the tracker's mitochondrial-hypothesis family, "
        "though this also means it competes with five other candidates "
        "for the same broad mechanistic territory.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +18: Two independent, decades-replicated sources establish "
        "Complex II loss as an HD-specific, causally sufficient lesion "
        "(the 2026 mitochondrial-dysfunction review, and the long-standing "
        "3-NP toxin model), plus a clear structural rationale for why "
        "cardiolipin stabilization should address it.",
        "- -14: No elamipretide study -- cellular, animal, or clinical -- "
        "has ever been conducted in an HD context; the tracker's own "
        "evidence_against states the mechanism is extrapolated entirely "
        "from Barth syndrome and ischemia-reperfusion models, and that "
        "cardiolipin stabilization improves all ETC complexes rather than "
        "selectively rescuing Complex II.",
        "- +10: Elamipretide has two independent human trials (Phase 3 "
        "Barth syndrome, Phase 2 mitochondrial myopathy) with real "
        "human safety and target-engagement data -- more advanced than a "
        "from-scratch discovery target.",
        "- -15: The tracker's own evidence_against flags a specific, "
        "unresolved feasibility gap: current clinical formulations are "
        "IV/subcutaneous, and CNS/brain penetration of this peptide has "
        "not been demonstrated in any trial to date.",
        "- Novelty scored at 55: h044 is the tracker's only "
        "cardiolipin/membrane-structure-specific mitochondrial entry, "
        "but it competes for the same broad mechanistic territory as five "
        "other tracked mitochondrial hypotheses (h021, h047, h053, h069, "
        "h076) rather than opening an unclaimed pathway.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, PMC, or ClinicalTrials.gov access "
        "this run -- every claim above is carried forward from h044's own "
        "tracker entry, not independently re-confirmed against primary "
        "sources this run.",
        "- Elamipretide has never been tested in any HD cell model, "
        "animal model, or clinical trial; the entire HD-specific case "
        "rests on analogy from a different cardiolipin disease (Barth "
        "syndrome) and general ischemia-reperfusion mitochondrial "
        "protection data, not a direct HD result.",
        "- The tracker's own evidence_against notes that cardiolipin "
        "stabilization is not Complex-II-selective -- it should improve "
        "function across Complex I, II, and III alike, which complicates "
        "attributing any future observed HD benefit specifically to the "
        "Complex II mechanism this hypothesis targets.",
        "- No CNS/brain-penetration data exists for elamipretide at any "
        "clinical stage; both completed trials used IV or subcutaneous "
        "dosing for non-CNS indications (cardiac/skeletal muscle), leaving "
        "the delivery route to striatal neurons entirely unresolved.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "h044 is the first of eight tracked hypotheses with an unrun "
        "pipeline script (h044-h050, h054) to get a standalone, itemized "
        "composite score. It is backed by a decades-replicated, "
        "HD-specific causal lesion (Complex II loss) and a clinically "
        "advanced compound with real human safety data in an analogous "
        "cardiolipin disease -- but the complete absence of any "
        "HD-specific efficacy data, combined with an unresolved CNS-"
        "delivery gap for an IV/subcutaneous peptide, keeps its composite "
        "score in the middle of this tracker's mitochondrial-hypothesis "
        "family rather than at the top.",
        "",
        "Recommended next steps:",
        "1. Test elamipretide directly in an HD cell model (mHTT-"
        "expressing striatal neurons or HD iPSC-derived neurons) or the "
        "3-NP rodent model, since neither has been reported as of this "
        "run.",
        "2. If HD-relevant efficacy holds in a peripheral or systemic "
        "model, evaluate CNS-penetrant elamipretide analogs or "
        "alternative delivery routes (intrathecal, nanoparticle "
        "encapsulation) given the peptide's current IV/subcutaneous-only "
        "clinical formulations.",
        "3. Independently verify, once literature access is restored, "
        "whether cardiolipin stabilization can be made Complex-II-"
        "selective or whether its pan-ETC effect should be treated as a "
        "feature (broad rescue) rather than a limitation for HD.",
        "4. Run the remaining seven unrun pipeline scripts in this same "
        "backlog (`run_experiment_17` through `run_experiment_23`, "
        "targeting h045, h046, h047, h048, h049, h050, h054) once live "
        "Ollama/PubMed access is available, or give them the same "
        "rule-based standalone treatment this run gave h044.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 24,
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
        "note": (
            "Standalone rule-based Evidence/Feasibility/Novelty score for "
            "h044 (Elamipretide/SS-31, cardiolipin stabilization as a "
            "structural counterpart to HD's Complex II deficiency), a "
            "tracker entry (genuine score 64, status exploring) with an "
            "existing but never-run pipeline script "
            "(run_experiment_16_mitochondrial_membrane.py). Backed by a "
            "decades-replicated HD-specific Complex II lesion and real "
            "human safety data from an analogous cardiolipin disease, but "
            "capped by zero direct HD-model testing and an unresolved "
            "CNS-delivery gap for this IV/subcutaneous peptide."
        ),
    }

    with open("../data/experiment_024_elamipretide_cardiolipin_h044_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_024_elamipretide_cardiolipin_h044_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #24 complete. Composite score: {score}/100")
    print("Report -> data/experiment_024_elamipretide_cardiolipin_h044_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
