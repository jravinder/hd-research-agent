"""
Experiment #144: Kynurenine Pathway Modulation (KMO/IDO1) in HD --
Giving h038 Its First Dedicated Composite Score
Hypothesis h038: Kynurenine pathway modulators (KMO/IDO1 inhibitors, KYNA enhancers)

Research question: does correcting the QUIN/KYNA imbalance in HD striatum --
either by inhibiting KMO downstream (CHDI-00340246, Ro61-8048) or IDO1
upstream (epacadostat, BMS-986205) -- represent a neuroprotection strategy
worth scoring on its own footing, independent of mHTT-lowering approaches?

Why this hypothesis, why now: h038 already carries one of the tracker's
richer rationale entries (tracker score 71, evidence_for/evidence_against
both populated), and it is genuinely well-sourced -- a validated CHDI tool
compound with quantified preclinical efficacy, decades-old post-mortem
human tissue biochemistry, and two oncology-stage IDO1 inhibitors with real
human PK/safety data. But a text search across all 143 prior experiment
scripts and reports (following the same h-number audit method used in
Runs #222-#223) found h038 has never been scored as its own standalone
experiment: its only appearance is as a three-bullet "comparator strategy"
inside Experiment #115 (DTB-acid multi-target inhibitor), scored there at
46.0/100 under that experiment's 3-strategy comparison weights (0.45
evidence / 0.30 feasibility / 0.25 novelty) -- a quick reference point, not
a dedicated deep-dive with its own literature table and honest-limitations
review the way h030 (Experiment #143) and h073 (Experiment #142) received.
This experiment gives h038 that same dedicated treatment for the first
time, using the tracker's standard 0.40/0.35/0.25 single-hypothesis
weighting.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint confirmed again this run via
data_fetcher.py's connection errors on all four sources: PubMed,
ClinicalTrials.gov, HDBuzz, Open Targets). One citation below (PMID
42162688) is independently checkable against this repo's own cached data
(data/experiment_006_june2026_results.json, an abstract-only record with
title and journal already fetched from PubMed in a prior run with network
access) rather than PubMed itself. The remaining citations are carried
forward from h038's own tracker rationale and were not re-verified against
a primary source this run -- flagged explicitly below.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_144"
HYPOTHESIS_ID = "h038"
DRUG_CLASS = "Kynurenine pathway modulators -- KMO inhibitors (CHDI-00340246, Ro61-8048) and IDO1 inhibitors (epacadostat, BMS-986205)"
TARGET = "Kynurenine monooxygenase (KMO) / indoleamine 2,3-dioxygenase (IDO1) -- quinolinic acid (QUIN) reduction / kynurenic acid (KYNA) elevation in HD striatum"

PAPERS = [
    {
        "pmid": "42162688",
        "title": "Beyond motor symptoms: efficacy of pharmacotherapies on motor, functional, and cognitive domains in Huntington's disease - a systematic review",
        "authors": "systematic review",
        "year": 2026,
        "journal": "European Journal of Pharmacology",
        "key_finding": "A 2026 systematic review of HD pharmacotherapies across motor, functional, and cognitive domains, cited in h038's tracker rationale as the source connecting kynurenine-serotonin axis disruption to HD's neuropsychiatric and cognitive symptom burden.",
        "evidence_tier": "review",
        "relevance": 6,
        "note": "Independently checkable against this repo's own cached record (data/experiment_006_june2026_results.json), which stored the real PubMed title and journal from a prior run with network access -- an abstract-only record (500 characters, no full text), so this report cannot independently confirm the specific kynurenine-pathway claims attributed to it beyond the title and general scope already on file.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "CHDI-00340246 (CHDI Foundation KMO inhibitor, EC50 < 10 nM) reduces striatal QUIN by >80% and improves rotarod performance in R6/2 mice (named in h038's tracker rationale)",
        "authors": "CHDI Foundation preclinical program, per tracker rationale",
        "year": None,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The field's most rigorous HD-specific KMO target validation: a purpose-built tool compound with quantified striatal QUIN reduction and a behavioral (rotarod) readout in a standard HD mouse model.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "This sandbox has no PubMed access this run (same constraint documented in every experiment since #104), so the specific >80% QUIN reduction and rotarod figures are carried forward from h038's tracker entry rather than independently re-confirmed against the primary CHDI dataset this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Ro61-8048 (KMO inhibitor) shows similar QUIN suppression in kynurenine-loaded animal models (named in h038's tracker rationale)",
        "authors": "named in tracker rationale, no PMID re-verified this run",
        "year": None,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A second, independently developed KMO inhibitor with reported QUIN suppression, providing a cross-compound replication signal for KMO as a druggable node rather than resting on CHDI-00340246 alone.",
        "evidence_tier": "animal",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-verified this run for the same PubMed-access reason as above.",
    },
    {
        "pmid": "Beal 1986 / Schwarcz 1992, per tracker rationale",
        "title": "Post-mortem HD striatum shows quinolinic acid (QUIN) elevated 5-10x versus controls",
        "authors": "named in tracker rationale as foundational human-tissue biochemistry",
        "year": None,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "One of the longest-standing, most-replicated neurochemical abnormalities in HD: direct human post-mortem striatal tissue measurement, not a model-system inference -- the strongest single piece of evidence that QUIN/KYNA imbalance is a real feature of human HD pathology, not just a mouse phenotype.",
        "evidence_tier": "human-tissue",
        "relevance": 9,
        "note": "This is human tissue biochemistry, not a therapeutic trial -- it establishes that the target pathway is genuinely dysregulated in human HD brain, but says nothing about whether pharmacologically correcting it changes clinical outcomes. Carried forward from tracker rationale; the original 1986/1992 primary sources were not re-verified this run (no PubMed access).",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Epacadostat (INCB024360) and BMS-986205 -- IDO1 inhibitors with oncology Phase 2/3 human PK and safety data",
        "authors": "named in tracker rationale as oncology-stage repurposing candidates",
        "year": None,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "Real clinical-stage drugs with real human pharmacokinetic and safety data -- but that data comes entirely from oncology trials (largely PD-1 combination studies that mostly failed to show synergy), not from any HD or CNS-disease population.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 5,
        "note": "Human clinical data exists for these molecules, which is a genuine feasibility asset (known human safety profile), but zero of it is HD-specific or even CNS-disease-specific -- treated as a distinct, lower-weighted evidence tier from an HD-specific clinical trial for that reason.",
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
# h038 already has real breadth: a purpose-built, quantitatively validated
# KMO tool compound (CHDI-00340246) with a behavioral readout, a
# replicating second KMO inhibitor (Ro61-8048), decades-old human
# post-mortem tissue biochemistry establishing the target pathway is real
# in human HD brain (not just a mouse phenotype), and two IDO1 inhibitors
# with actual human PK/safety data from oncology. That combination --
# especially the human-tissue and cross-indication-clinical tiers, which
# most tracked hypotheses in this evidence range lack entirely -- puts
# Evidence above the family average set by Experiment #142's h073 (46) and
# Experiment #143's h030 (42), even though none of it is HD-specific
# clinical-trial evidence.
#
# Feasibility sits in the mid range: CHDI-00340246 and Ro61-8048 are tool
# compounds, not optimized clinical candidates (no human PK/safety data of
# their own), so a genuine HD program would need fresh IND-enabling work --
# but epacadostat and BMS-986205 offer a faster path in principle (known
# human safety profile, available for repurposing trials) if IDO1
# inhibition alone proves sufficient without KMO's more validated QUIN
# suppression. This tension -- the best-validated mechanism (KMO) has no
# clinical-stage compound, and the clinical-stage compounds (IDO1) are one
# step removed from the pathway's most-validated node -- is why feasibility
# does not score higher.
#
# Novelty is deliberately scored low: h038 is not a new mechanism being
# introduced to the tracker. It already carries a substantive tracker
# rationale (score 71) and has already been used as a scored comparator
# strategy in Experiment #115 (46.0/100 there, under different weights).
# This experiment's contribution is giving a well-documented, previously
# thin-scored hypothesis its first dedicated composite score and honest
# literature review -- not identifying a new target.
EVIDENCE_SCORE = 62
FEASIBILITY_SCORE = 46
NOVELTY_SCORE = 30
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
        "# Experiment #144: Kynurenine Pathway Modulation (KMO/IDO1) in HD — Giving h038 Its First Dedicated Composite Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "An audit of all 177 tracker hypotheses against every prior "
        "experiment script and report (following the h-number matching "
        "method used in Runs #222-#223) found h038 in an unusual spot: "
        "it is not an uncovered gap the way h030 was, but it has also "
        "never received a dedicated single-hypothesis experiment the way "
        "h073 (Experiment #142) or h030 (Experiment #143) did. Its only "
        "appearance across 143 prior reports is as a three-bullet "
        "\"comparator strategy\" inside Experiment #115 (DTB-acid "
        "multi-target inhibitor), scored 46.0/100 there under that "
        "experiment's 3-strategy comparison weighting — a quick reference "
        "point for scoring DTB-acid against, not a full literature review "
        "on its own terms. h038 already carries one of the tracker's "
        "richer rationale entries (tracker score 71, both evidence_for and "
        "evidence_against populated with real named compounds), which "
        "makes it a strong candidate for the same dedicated deep-dive "
        "treatment already given to h030 and h073.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed access this run, the same constraint documented in every "
        "experiment since #104 (confirmed again this run via "
        "data_fetcher.py's connection errors on all four data sources). "
        "One citation below (PMID 42162688) is independently checkable "
        "against this repo's own cached data — an abstract-only record "
        "already on file from a prior run with network access — but its "
        "specific kynurenine-pathway claims were not re-verified beyond "
        "that cached title and journal. The remaining citations (the "
        "CHDI-00340246 and Ro61-8048 preclinical figures, the Beal/"
        "Schwarcz post-mortem tissue data, and the epacadostat/BMS-986205 "
        "oncology trial history) are carried forward from h038's own "
        "tracker rationale and were not independently re-confirmed against "
        "a primary source this run.",
        "",
        "## Mechanism",
        "",
        "Tryptophan is metabolized down the kynurenine pathway via IDO1 "
        "(and IDO2/TDO2) to kynurenine, which branches at KMO "
        "(kynurenine 3-monooxygenase) toward either 3-hydroxykynurenine → "
        "quinolinic acid (QUIN, a potent NMDA receptor agonist and "
        "excitotoxin) or toward kynurenic acid (KYNA, a neuroprotective "
        "NMDA/alpha7-nicotinic antagonist). Post-mortem HD striatum shows "
        "this balance shifted sharply toward the toxic branch: QUIN "
        "elevated roughly 5-10x versus controls, with KYNA depleted. "
        "Because QUIN directly over-activates the same striatal NMDA "
        "receptors implicated in HD medium spiny neuron (MSN/SPN) "
        "excitotoxic death, KMO inhibition is proposed to act upstream, "
        "at the source of excitotoxin production, rather than at the "
        "receptor itself (the approach taken by h020's SPN excitability "
        "modulators). IDO1 inhibition acts one step further upstream, "
        "reducing total kynurenine pathway flux rather than redirecting "
        "it. This mechanism is orthogonal to mHTT-lowering strategies "
        "(h014/h022/h032): it addresses a downstream neurochemical "
        "consequence of HD pathology, not the causal genetic lesion, and "
        "so is positioned as a candidate neuroprotective co-treatment "
        "rather than a disease-modifying monotherapy.",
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
        "Searched `data/papers_full.json` (22 full-text papers) for "
        "\"kynurenine\", \"KMO\", \"IDO1\", \"quinolinic\", \"kynurenic\", "
        "and \"tryptophan\" — zero matches. The local full-text corpus has "
        "no coverage of this pathway; searched `data/data.json`'s current "
        "paper list for PMID 42162688 directly — not present there either "
        "(it exists only in this repo's own `data/experiment_006_"
        "june2026_results.json` cache from a prior run). All literature "
        "evidence in this report comes from h038's pre-existing tracker "
        "entry and that one cached abstract record, not a fresh corpus "
        "search that found anything new this run.",
        "",
        "## Comparison to Experiment #115's KMO comparator strategy",
        "",
        "Experiment #115 scored a \"KMO inhibition (h038, comparator)\" "
        "strategy at 46.0/100 (evidence 55, feasibility 50, novelty 25) "
        "using that experiment's 0.45/0.30/0.25 weighting, as a reference "
        "point against DTB-acid's multi-target approach. This experiment "
        "scores h038 somewhat higher on evidence (62 vs. 55) after adding "
        "the post-mortem human-tissue biochemistry and the epacadostat/"
        "BMS-986205 cross-indication clinical data as their own explicit "
        "evidence tiers — sources Experiment #115's three-bullet summary "
        "did not itemize — while scoring feasibility somewhat lower (46 "
        "vs. 50) and novelty higher relative to the family average (30, "
        "reflecting that this is h038's first dedicated review, even "
        "though the mechanism itself is not new). The two scores are not "
        "directly comparable given the different weighting schemes (0.40/"
        "0.35/0.25 here vs. 0.45/0.30/0.25 there), but land in a similar "
        "overall band, which is a reasonable consistency check on both.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +18: CHDI-00340246 is a purpose-built, quantitatively validated KMO tool compound (>80% striatal QUIN reduction, improved rotarod performance in R6/2 mice per tracker rationale) — among the field's more rigorous HD-specific target validations, with a second independently developed KMO inhibitor (Ro61-8048) reporting a replicating QUIN-suppression signal.",
        "- +14: The QUIN/KYNA imbalance is documented directly in human post-mortem HD striatal tissue (5-10x QUIN elevation), not inferred solely from a mouse model — one of the longest-replicated neurochemical abnormalities in the HD literature, giving this hypothesis a human-tissue evidentiary anchor that most tracked hypotheses in this evidence range lack.",
        "- +10: Epacadostat and BMS-986205 carry real human PK and safety data from oncology Phase 2/3 trials — a genuine feasibility asset (known human dosing and tolerability), even though none of that data is HD- or CNS-specific.",
        "- -14: No KMO or IDO1 inhibitor has entered an HD clinical trial as of this tracker entry — the pathway is validated at the preclinical/mechanistic level only; CHDI-00340246 and Ro61-8048 remain tool compounds without human PK/safety data of their own, meaning fresh IND-enabling work would be required for the best-validated mechanism specifically.",
        "- -10: KYNA elevation from KMO inhibition also blocks alpha7 nicotinic acetylcholine receptors, a documented off-target risk with potential cognitive side effects — and IDO1 inhibitors mostly failed to show synergy with PD-1 blockade across oncology trials, raising an open question about on-target efficacy even where human safety data exists.",
        "- -8: QUIN overproduction in HD may be secondary to microglial activation (neuroinflammation, h001's target) rather than a fully independent driver — addressing KMO/IDO1 without also controlling upstream inflammation may be mechanistically insufficient on its own.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed access this run (same constraint as "
        "every experiment since #104, reconfirmed this run via "
        "data_fetcher.py's connection errors on PubMed, ClinicalTrials.gov, "
        "HDBuzz, and Open Targets) — the CHDI-00340246/Ro61-8048 "
        "preclinical figures, the Beal/Schwarcz post-mortem tissue data, "
        "and the epacadostat/BMS-986205 trial history are all carried "
        "forward from h038's own tracker rationale, not independently "
        "re-confirmed against a primary source this run.",
        "- PMID 42162688 is checkable only against this repo's own cached "
        "abstract-only record (`data/experiment_006_june2026_results.json`), "
        "which has a title and journal but no full text and no specific "
        "kynurenine-pathway passage quoted — this report does not claim to "
        "have verified the exact kynurenine-serotonin claim attributed to "
        "it beyond that cached scope.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) "
        "has zero coverage of kynurenine/KMO/IDO1 terms — this report's "
        "literature base is entirely the tracker's pre-existing citations "
        "plus one cached abstract, not a fresh corpus finding.",
        "- No specific KMO or IDO1 inhibitor dosing regimen, HD-specific "
        "safety profile, or trial timeline exists in any source available "
        "to this report — evidence and feasibility scores reflect general "
        "pathway validation and cross-indication drug availability, not "
        "an HD-specific development plan.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "The kynurenine pathway is one of the tracker's better-evidenced "
        "neuroprotection targets by breadth of source type — a validated "
        "preclinical tool compound with quantified behavioral rescue, "
        "replicating cross-compound KMO data, decades-old human "
        "post-mortem tissue biochemistry, and clinical-stage IDO1 "
        "inhibitors with real human safety data. What it lacks is any "
        "HD-specific clinical evidence at all: every KMO-inhibitor data "
        "point is preclinical, and every human clinical data point comes "
        "from a different disease (oncology). This experiment's low "
        "novelty score is deliberate — h038 was already a well-documented "
        "tracker entry before this run, and this report's contribution is "
        "closing the gap between that documentation and a proper, "
        "dedicated composite score with an itemized literature review and "
        "honest limitations section, matching the treatment already given "
        "to h030 and h073.",
        "",
        "Recommended next steps:",
        "1. Independently re-verify the CHDI-00340246 and Ro61-8048 "
        "preclinical figures, and the Beal/Schwarcz post-mortem QUIN "
        "measurements, against primary sources once PubMed access is "
        "restored.",
        "2. If PubMed access is restored, search specifically for any "
        "post-2024 HD-specific IDO1 or KMO inhibitor trial registrations "
        "— none was found in this tracker entry, but the field moves "
        "quickly and this is the single evidence gap most likely to have "
        "shifted since the tracker entry was written.",
        "3. Evaluate h038 alongside h001 (IL-6 neuroinflammation) as a "
        "combination hypothesis, given this report's own honest-"
        "limitations note that QUIN overproduction may be "
        "inflammation-secondary rather than fully independent.",
        "4. Re-score Experiment #115's DTB-acid multi-target strategy "
        "against this report's more itemized h038 evidence base the next "
        "time that experiment or a successor multi-target hypothesis is "
        "revisited, since this run's literature review is more granular "
        "than that experiment's original three-bullet KMO comparator.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 144,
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

    with open("../data/experiment_144_kynurenine_pathway_h038_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_144_kynurenine_pathway_h038_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #144 complete. Composite score: {score}/100")
    print("Report -> data/experiment_144_kynurenine_pathway_h038_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
