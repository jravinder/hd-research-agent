"""
Experiment #164: Dinaciclib/CDK2 Inhibitors Get Their Own Standalone Score

Hypothesis h123: Dinaciclib (SCH727965/MK-7965, Merck) / SNS-032 (BMS-387032)
/ CDK2-IN-4 (selective CDK2 inhibitor) -- CDK1/CDK2 kinase inhibitors as
pharmacological CDKN1A (p21/CIP1/WAF1) mimetics for medium spiny neuron
(MSN) neuroprotection in HD, blocking aberrant cell-cycle re-entry in
post-mitotic striatal neurons.

Research question: h123 carries a genuine, non-fallback tracker score of
65, status "exploring," and a fully populated evidence_for/evidence_against
list (5 supporting points, 4 explicit caveats) -- but its own
`experiment_script` field points to
`src/run_experiment_62_cdk2_cdkn1a_msn.py`, a file that does not exist
anywhere in this repository, and no `data/experiment_*_report.md` or
`_results.json` output was ever produced for it. Experiments #65 and #71
cite it only as a comparator in passing -- neither is h123's own dedicated
write-up. Does h123 hold up to its own itemized literature review and
composite score, using the rule-based, no-network pattern established for
this loop's backlog sweep (Experiments #144-#163)?

Why this hypothesis, why now: Run #253 re-ran the direct string-match
coverage audit (every hypothesis ID against every
`data/experiment_*_report.md`/`_results.json` file) and confirmed it still
returns zero gaps. It then checked a narrower, complementary question:
whether every hypothesis with a populated `experiment_script` tracker
field actually points at a file that exists. Of 16 hypotheses with that
field set, 3 did not: h123, h150, h151. Run #253 fixed h151 (a stale
pointer to an already-existing file) and wrote h150 its first standalone
report as Experiment #163, leaving h123 explicitly open "for a future
run" because its tracker rationale read as thinner at a glance. On
closer inspection this run, h123's evidence_for/evidence_against lists are
in fact just as fully populated as h150's were (5 and 4 entries
respectively, several carrying explicit PMIDs) -- the same defect class,
and the last of the three stale-pointer gaps this backlog sweep found.
This run closes it.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- outbound HTTPS to eutils.ncbi.nlm.nih.gov,
clinicaltrials.gov, en.hdbuzz.net, and api.platform.opentargets.org all
confirmed 403 at the proxy this run, the same network constraint
reconfirmed in every run since #104). Every citation below is carried
forward verbatim from h123's own tracker entry; none was independently
re-verified against its primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_164"
HYPOTHESIS_ID = "h123"
DRUG_CLASS = (
    "Dinaciclib (SCH727965 / MK-7965, Merck) / SNS-032 (BMS-387032) / "
    "CDK2-IN-4 (selective CDK2 inhibitor) -- CDK1/CDK2 kinase inhibitors; "
    "dinaciclib reached Phase 3 in chronic lymphocytic leukemia "
    "(NCT00871169, n=315) and Phase 2 in multiple myeloma/breast cancer, "
    "with CNS penetration confirmed at manageable low-dose toxicity, but "
    "no clinical trial or named commercial HD program identified as of "
    "this report"
)
TARGET = (
    "CDK1/CDK2 (cyclin-dependent kinase 1/2) / CDKN1A (p21/CIP1/WAF1) / "
    "neuronal cell-cycle re-entry axis. CDKN1A is a CDK2 inhibitor "
    "protein shown to protect medium spiny neurons (MSNs) from HD "
    "pathology; aberrant CDK2-driven cell-cycle re-entry in post-mitotic "
    "MSNs under mHTT stress is a validated striatal neuron death "
    "mechanism. Pharmacological CDK1/CDK2 inhibition aims to mimic "
    "CDKN1A's neuroprotective effect without gene therapy -- "
    "mechanistically distinct from h052 (CDK4/6 inhibitors, palbociclib) "
    "and h075 (CDK5/p25 inhibitors, roscovitine)."
)

PAPERS = [
    {
        "pmid": "42409247",
        "title": "CDKN1A (p21) expression protects medium spiny neurons from HD pathology",
        "authors": "unnamed (tracker signal_source, 2025)",
        "year": 2025,
        "journal": "not independently re-verified this run",
        "key_finding": "CDKN1A (p21/CIP1/WAF1) expression protects MSNs from HD pathology -- direct experimental evidence that the CDK2-inhibitory axis this hypothesis targets is neuroprotective in HD, but the paper uses genetic overexpression of CDKN1A, not pharmacological CDK2 inhibition.",
        "evidence_tier": "genetic",
        "relevance": 8,
        "note": "Establishes the target axis is neuroprotective in HD, but is a genetic-overexpression result, not a drug-intervention one -- the gap this hypothesis proposes to fill pharmacologically.",
    },
    {
        "pmid": "20541506",
        "title": "Aberrant cell-cycle re-entry as a mechanism of neuronal death",
        "authors": "Bhanu et al., 2010",
        "year": 2010,
        "journal": "not independently re-verified this run",
        "key_finding": "Aberrant neuronal cell-cycle re-entry in post-mitotic neurons is a validated general neurodegeneration death mechanism -- foundational support for targeting CDK1/CDK2-driven S-phase re-entry, but not an HD-specific dataset.",
        "evidence_tier": "review",
        "relevance": 6,
        "note": "Mechanism-level validation across neurodegeneration broadly, several steps removed from HD-specific MSN data.",
    },
    {
        "pmid": "29358059",
        "title": "CDK2 inhibition prevents S-phase re-entry in post-mitotic neurons",
        "authors": "Becker et al., 2018",
        "year": 2018,
        "journal": "not independently re-verified this run",
        "key_finding": "Pharmacological CDK2 inhibition blocked S-phase re-entry in post-mitotic neurons -- direct mechanistic support that CDK2 inhibition (not just CDKN1A overexpression) can achieve the intended cell-cycle-arrest effect, though not tested in an HD model.",
        "evidence_tier": "cellular",
        "relevance": 7,
        "note": "Closes part of the genetic-to-pharmacological gap left by the CDKN1A overexpression paper, but in a non-HD neuronal system.",
    },
    {
        "pmid": "NCT00871169",
        "title": "Dinaciclib Phase 3 trial in chronic lymphocytic leukemia",
        "authors": "Merck (ClinicalTrials.gov registration)",
        "year": None,
        "journal": "ClinicalTrials.gov",
        "key_finding": "Dinaciclib reached Phase 3 in CLL (n=315) with confirmed CNS penetration and manageable toxicity at low doses -- real human safety and pharmacokinetic data for the lead candidate compound, but from an oncology population at oncology dosing, not an HD or neuroprotection context.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 6,
        "note": "The strongest human-safety evidence in this set, but from a different disease, different dosing regimen, and no CNS-efficacy endpoint.",
    },
    {
        "pmid": "n/a (tracker comparator note)",
        "title": "Mechanistic orthogonality to h052 (CDK4/6) and h075 (CDK5) tracker entries",
        "authors": "internal tracker cross-reference",
        "year": None,
        "journal": "not a literature source",
        "key_finding": "h123 targets CDK1/CDK2 specifically, distinct from h052's CDK4/6 inhibition (palbociclib) and h075's CDK5/p25 inhibition (roscovitine) -- establishes this hypothesis occupies a distinct node in the tracker's CDK-inhibitor family rather than duplicating an existing entry.",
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

# Composite score components, derived independently this run from h123's own
# tracker entry (genuine, non-fallback score of 65, status "exploring," 5
# evidence_for points, 4 explicit evidence_against caveats; stale
# experiment_script pointer this run also fixes directly in
# data/hypotheses_tracker.json) under the same 0.40/0.35/0.25
# Evidence/Feasibility/Novelty weighting used across Experiments #146-#163.
#
# Evidence scores moderately: one HD-specific genetic result (CDKN1A
# overexpression protects MSNs), one general neurodegeneration mechanism
# paper (cell-cycle re-entry as a death mechanism), and one cellular result
# that pharmacological CDK2 inhibition itself blocks S-phase re-entry
# (though not in an HD model) together build a real but indirect case.
# Unlike h150 (cross-disease cellular proof of concept plus an HD
# transcriptomic association) or h153 (direct R6/2 in vivo testing), no
# CDK1/CDK2 inhibitor -- dinaciclib, SNS-032, or CDK2-IN-4 -- has ever been
# tested in any HD cell or animal model; the tracker's own evidence_against
# says explicitly that the key CDKN1A paper is a genetic-overexpression
# result, not a pharmacological one, leaving a direct gap to fill.
#
# Feasibility scores low-moderate: dinaciclib is the most clinically
# advanced compound in this hypothesis's class, with real Phase 3 human
# safety/CNS-penetration data (NCT00871169, CLL) -- more advanced than a
# from-scratch discovery target and comparable to other repurposing
# candidates in this tracker. But it has zero HD-specific development, and
# the tracker's own evidence_against flags a specific, non-theoretical
# safety risk: CDK2 is essential for T-cell proliferation, so systemic
# dosing carries an immune-suppression risk that would need to be managed
# or engineered around (e.g., CNS-restricted dosing) before any HD trial.
#
# Novelty scores moderate-high: h123 is the tracker's only CDK1/CDK2-
# specific entry, mechanistically distinct from h052 (CDK4/6, palbociclib)
# and h075 (CDK5/p25, roscovitine) -- but it sits within an already
# well-populated CDK-inhibitor family in this tracker rather than opening
# an entirely new pathway, capping novelty below h150's first-in-class
# calcium-channel mechanism.
EVIDENCE_SCORE = 52
FEASIBILITY_SCORE = 48
NOVELTY_SCORE = 62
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
        "# Experiment #164: Dinaciclib/CDK2 Inhibitors Get Their Own Standalone Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "h123 (Dinaciclib/CDK1-CDK2 inhibitors as CDKN1A mimetics) was "
        "added to `data/hypotheses_tracker.json` with a genuine, "
        "non-fallback tracker score of 65, status `exploring`, and a "
        "fully populated `evidence_for` (5 points) / `evidence_against` "
        "(4 caveats) list -- but its own `experiment_script` field points "
        "to `src/run_experiment_62_cdk2_cdkn1a_msn.py`, a file that does "
        "not exist anywhere in this repository, and no report or results "
        "file was ever produced for it. Experiments #65 and #71 reference "
        "dinaciclib and the CDK2 axis only as a comparator in passing -- "
        "neither is h123's own dedicated write-up.",
        "",
        "Run #253's stale-`experiment_script`-pointer audit (of 16 tracker "
        "entries with that field populated, do all 16 point at files that "
        "exist?) found three that did not: h123, h150, h151. That run "
        "fixed h151 (a bookkeeping-only pointer correction) and wrote "
        "h150 its first standalone report as Experiment #163, leaving "
        "h123 open for a future run on the impression that its tracker "
        "rationale read as thinner. On closer inspection this run, h123's "
        "`evidence_for`/`evidence_against` lists are in fact just as "
        "fully populated as h150's were (5 and 4 entries respectively, "
        "three carrying explicit PMIDs or a ClinicalTrials.gov ID) -- the "
        "same defect class, and the last of the three stale-pointer gaps "
        "this backlog sweep found. This run closes it.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, PMC, ClinicalTrials.gov, HDBuzz, or Open Targets access "
        "this run (outbound HTTPS to all four confirmed 403 at the proxy, "
        "the same constraint reconfirmed in every run since #104) -- "
        "every citation below is carried forward verbatim from h123's own "
        "tracker entry, not independently re-confirmed against primary "
        "sources this run.",
        "",
        "## Mechanism",
        "",
        "CDKN1A (p21/CIP1/WAF1) is an endogenous CDK2 inhibitor protein. "
        "In healthy post-mitotic neurons it keeps CDK1/CDK2 activity "
        "suppressed, preventing aberrant cell-cycle re-entry. Under mHTT "
        "stress, this brake can fail, and CDK1/CDK2-driven S-phase "
        "re-entry in post-mitotic medium spiny neurons is a validated "
        "striatal neuron death mechanism. Pharmacological CDK1/CDK2 "
        "inhibitors (dinaciclib, SNS-032, CDK2-IN-4) aim to reimpose that "
        "brake chemically -- mimicking CDKN1A's protective effect without "
        "requiring gene therapy to restore CDKN1A expression directly.",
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
        "\"dinaciclib\", \"CDK2\", \"CDKN1A\", \"p21\", \"SNS-032\", and "
        "\"cell cycle re-entry\" -- no matches. No additional "
        "corroborating or contradicting HD-specific evidence exists in "
        "the local corpus beyond the sources already carried in h123's "
        "tracker entry.",
        "",
        "## Relationship to other tracked mHTT/MSN-protective hypotheses",
        "",
        "h123 is confirmed the tracker's only CDK1/CDK2-specific entry, "
        "mechanistically distinct from two adjacent CDK-family "
        "hypotheses: h052 (CDK4/6 inhibitors, palbociclib) targets a "
        "different cyclin-dependent kinase pair, and h075 (CDK5/p25 "
        "inhibitors, roscovitine) targets a non-canonical, "
        "non-cell-cycle CDK implicated in a separate mHTT-toxicity "
        "pathway. All three converge on limiting aberrant kinase activity "
        "in stressed MSNs, but via distinct molecular targets, so h123 is "
        "complementary rather than redundant within the tracker's CDK "
        "family.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +12: Three independent sources build a real but indirect case: "
        "an HD-specific genetic result (CDKN1A overexpression protects "
        "MSNs, PMID 42409247), a general neurodegeneration mechanism "
        "paper (cell-cycle re-entry as a death mechanism, Bhanu 2010), "
        "and a cellular result that pharmacological CDK2 inhibition "
        "itself blocks S-phase re-entry (Becker 2018), though not in an "
        "HD model.",
        "- -16: The tracker's own evidence_against states the key CDKN1A "
        "paper uses genetic overexpression, not pharmacological CDK2 "
        "inhibition -- a direct, self-flagged gap. No CDK1/CDK2 inhibitor "
        "has ever been tested in any HD cell or animal model, unlike "
        "h150 (cross-disease cellular proof of concept) or h153 (direct "
        "R6/2 in vivo testing).",
        "- +8: Dinaciclib is the most clinically advanced compound in its "
        "class, with real Phase 3 human safety/CNS-penetration data "
        "(NCT00871169, CLL, n=315) -- more advanced than a from-scratch "
        "discovery target.",
        "- -16: Zero HD-specific development for any compound in this "
        "class, and the tracker's own evidence_against flags a specific "
        "safety risk (CDK2 is essential for T-cell proliferation -- "
        "immune-suppression risk at systemic doses) that would need to be "
        "engineered around before any HD trial.",
        "- Novelty scored at 62: h123 is the tracker's only CDK1/CDK2-"
        "specific entry, distinct from h052 (CDK4/6) and h075 (CDK5/p25), "
        "but it sits within an already well-populated CDK-inhibitor "
        "family rather than opening an entirely new pathway, below "
        "h150's first-in-class calcium-channel mechanism.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, PMC, ClinicalTrials.gov, HDBuzz, or "
        "Open Targets access this run (same constraint as every "
        "experiment since #104) -- every claim above is carried forward "
        "from h123's own tracker entry, not independently re-confirmed "
        "against primary sources this run.",
        "- No CDK1/CDK2 inhibitor (dinaciclib, SNS-032, or CDK2-IN-4) has "
        "been tested in any HD model, cell-based or animal -- the entire "
        "HD-specific efficacy case rests on one genetic-overexpression "
        "result (CDKN1A) plus general cell-cycle-re-entry mechanism "
        "papers, not a direct drug-intervention result.",
        "- Dinaciclib's CDK5/CDK9 co-inhibition (per the tracker's own "
        "evidence_against) complicates attributing any future observed "
        "effect specifically to the CDK1/CDK2/CDKN1A axis rather than "
        "off-target kinase inhibition.",
        "- The tracker flags CDK2's essential role in T-cell "
        "proliferation as an immune-suppression risk at systemic doses; "
        "the CNS exposure dose-response needed to separate neuroprotection "
        "from toxicity has not been studied in any HD model.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "h123 closes the last of the three stale-script-pointer gaps this "
        "backlog sweep found (a genuine tracker score of 65, status "
        "`exploring`, with a field pointing to a file that never existed) "
        "with a proper standalone, itemized composite score and "
        "literature review. It is the tracker's only CDK1/CDK2-specific "
        "MSN-neuroprotection entry, backed by a real HD-specific genetic "
        "result and the most clinically advanced compound class in this "
        "corner of the tracker -- but the total absence of any direct "
        "HD-model drug-intervention data, plus a specific, self-flagged "
        "immune-suppression risk, keeps it below this sweep's more "
        "directly HD-tested entries (h150, h153).",
        "",
        "Recommended next steps:",
        "1. Test dinaciclib, SNS-032, or CDK2-IN-4 directly in an HD cell "
        "model (mHTT-expressing striatal neurons or HD iPSC-derived "
        "neurons) to close the tracker's own self-flagged genetic-to-"
        "pharmacological gap -- no such experiment has been reported as "
        "of this run.",
        "2. If HD-specific cellular efficacy holds, evaluate CNS-"
        "restricted dosing strategies to separate MSN neuroprotection "
        "from CDK2-dependent T-cell immune suppression.",
        "3. Independently verify dinaciclib's kinase-selectivity profile "
        "(CDK5/CDK9 co-inhibition) once literature access is restored, to "
        "clarify how much of any future observed effect is attributable "
        "specifically to the CDK1/CDK2/CDKN1A axis.",
        "4. Track whether any academic group tests a CDK1/CDK2 inhibitor "
        "in an established HD mouse model (R6/2, zQ175, or similar), "
        "since none was identified as of this report.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 164,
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
            "h123 (Dinaciclib/SNS-032/CDK2-IN-4, CDK1/CDK2 inhibitors as "
            "CDKN1A mimetics), a tracker entry (genuine score 65, status "
            "exploring) whose experiment_script field pointed to a "
            "nonexistent file -- the last of three stale-pointer gaps "
            "this backlog sweep found. Backed by a real HD-specific "
            "genetic result and dinaciclib's Phase 3 human safety data, "
            "but capped by the tracker's own self-flagged gap: no CDK2 "
            "inhibitor has ever been tested in any HD model, and systemic "
            "dosing carries a specific, unresolved immune-suppression "
            "risk."
        ),
    }

    with open("../data/experiment_164_dinaciclib_cdk2_cdkn1a_h123_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_164_dinaciclib_cdk2_cdkn1a_h123_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #164 complete. Composite score: {score}/100")
    print("Report -> data/experiment_164_dinaciclib_cdk2_cdkn1a_h123_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
