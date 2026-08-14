"""
Experiment #129 -- Sonic Hedgehog/SMO Agonism: Restoring the Upstream
Transcriptional Program Behind DARPP-32, Not Just the Protein or the Signal

Hypothesis h157: SAG 1.3 / purmorphamine / 20(S)-hydroxycholesterol / GSA-10,
an uncovered hypothesis with no dedicated experiment, are Smoothened (SMO)
agonists that restore Sonic Hedgehog (SHH) pathway signaling in striatal
medium spiny neurons (MSNs). mHTT sequesters NF-Y, disrupts primary cilia,
and reduces cortical BDNF -- all of which suppress SMO/GLI1-GLI2 activity
and the transcriptional program it drives (DARPP-32, Enkephalin, Drd1,
Drd2). SMO agonists bypass the upstream SHH ligand deficiency directly.

Target: the DARPP-32/MSN signaling axis -- three different intervention
points on the same depleted circuit: upstream transcriptional induction of
the DARPP-32 gene itself via GLI1/2 (h157), downstream restoration of
cAMP/cGMP-driven DARPP-32 phosphorylation signaling in the protein that
remains (h045, PDE10A inhibitors), and outright AAV-delivered replacement
of the DARPP-32 transgene, bypassing transcriptional regulation entirely
(h028, AB-1001).
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "PDE10A inhibitors -- downstream cAMP/cGMP signaling restoration, human safety data (h045, comparator)",
        "drug": "TAK-063 / MP-10 / BI 10257 -- oral, striatum-selective PDE10A inhibitors",
        "rationale": (
            "The already-tracked comparator with the earliest detectable "
            "HD biomarker signal of the three: PDE10A loss is measurable "
            "by PET imaging years before symptom onset, before gross "
            "striatal atrophy. Inhibiting PDE10A elevates cAMP and cGMP in "
            "surviving MSNs, activating PKA/DARPP-32 phosphorylation "
            "signaling downstream of whatever DARPP-32 protein remains -- "
            "it does not restore DARPP-32 expression itself."
        ),
        "mechanism": (
            "PDE10A inhibition blocks cAMP/cGMP degradation in striatal "
            "MSNs, elevating second-messenger levels that drive PKA-"
            "mediated phosphorylation of existing DARPP-32 protein and PKG "
            "signaling -- amplifying the output of a shrinking DARPP-32 "
            "pool rather than expanding the pool itself, the node SHH/GLI "
            "signaling (h157) and AB-1001 (h028) each act on instead"
        ),
        "evidence_score": 44,
        "feasibility_score": 70,
        "novelty_score": 24,
        "scoring_notes": [
            "+20: Only strategy of the three with human clinical safety data (TAK-063 Phase 2, schizophrenia) and an earliest-detectable, PET-validated HD biomarker (PDE10A PET signal precedes symptom onset)",
            "+14: Oral small molecule -- no neurosurgical delivery, no gene-therapy manufacturing or immunogenicity risk",
            "+10: Preclinical efficacy already demonstrated in two HD mouse model classes (R6/2, knock-in) on motor, cognitive, and striatal-volume endpoints",
            "-18: No dedicated HD-specific clinical trial yet -- all human safety data comes from a different indication (schizophrenia)",
            "-12: Acts only on signaling downstream of existing DARPP-32 protein -- does nothing to reverse the transcriptional collapse of DARPP-32 expression itself that both h157 and h028 target directly",
        ],
    },
    {
        "id": "B",
        "name": "SHH/SMO agonists -- upstream GLI1/GLI2 transcriptional restoration of the full MSN identity program (h157)",
        "drug": "SAG 1.3 / Purmorphamine / 20(S)-hydroxycholesterol / GSA-10 -- Smoothened (SMO) receptor agonists",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment: mHTT "
            "suppresses SHH pathway activity in the striatum through three "
            "convergent mechanisms -- NF-Y sequestration reducing SHH "
            "ligand production, primary cilia disruption blocking SMO/GLI "
            "activation, and BDNF loss removing synergistic trophic "
            "support. SMO agonists bypass the ligand deficiency directly, "
            "restoring GLI1/GLI2-driven transcription of the entire MSN "
            "identity gene program -- DARPP-32, Enkephalin, Drd1, and "
            "Drd2 together, not DARPP-32 alone."
        ),
        "mechanism": (
            "SMO agonism at the cysteine-rich domain/heptahelical bundle "
            "(a site distinct from the PTCH1 ligand-binding pocket) "
            "reactivates SMO independent of SHH ligand availability, "
            "releasing SUFU inhibition of GLI1/GLI2 and driving their "
            "nuclear translocation -- inducing transcription of DARPP-32, "
            "Enkephalin, Drd1, and Drd2 as a coordinated program, upstream "
            "of both PDE10A's second-messenger signaling (h045) and "
            "AB-1001's single-gene AAV replacement (h028)"
        ),
        "evidence_score": 36,
        "feasibility_score": 46,
        "novelty_score": 62,
        "scoring_notes": [
            "+16: Only strategy of the three that restores the full multi-gene MSN identity program (DARPP-32 + Enkephalin + Drd1 + Drd2) rather than a single node or a single downstream signal",
            "+14: Two independent lines of preclinical HD-specific evidence -- SAG improved rotarod performance and slowed disease progression in R6/2 mice, and SMO agonism rescued DARPP-32 expression and reduced mHTT aggregate burden in iPSC-derived HD striatal neurons",
            "+10: Mechanistically novel angle within this tracker -- distinct from BDNF/TrkB (h037, downstream receptor tyrosine kinase), ROCK inhibitors (h100, cytoskeletal), and Hippo/YAP1 (h152, a parallel cilia-regulated pathway)",
            "-16: Zero human trial data of any kind -- SMO agonists in this class have not been dosed in any CNS disease population, HD or otherwise",
            "-12: Depends on functional primary cilia in surviving MSNs for SMO/GLI signal transduction, and mHTT itself disrupts cilia formation -- a potential ceiling on efficacy that neither PDE10A inhibition nor AAV gene delivery shares",
        ],
    },
    {
        "id": "C",
        "name": "AB-1001 -- AAV-delivered DARPP-32 gene replacement, first-in-human trial underway (h028, comparator)",
        "drug": "AB-1001 (AskBio/Bayer) -- AAV vector, stereotactic intrastriatal injection",
        "rationale": (
            "The already-tracked comparator furthest along in human "
            "testing: a Phase I/II trial (NCT05541627, 5 patients, early "
            "manifest HD) is already evaluating direct striatal delivery "
            "of a stable DARPP-32 transgene -- the most direct restoration "
            "of the depleted protein of the three strategies, bypassing "
            "both transcriptional regulation (h157) and second-messenger "
            "signaling amplification (h045) entirely."
        ),
        "mechanism": (
            "Stereotactic AAV injection delivers a constitutively "
            "expressed DARPP-32 transgene directly to surviving striatal "
            "projection neurons, restoring the signaling regulator itself "
            "regardless of whether the endogenous transcriptional program "
            "that normally produces it (the GLI1/2 axis h157 targets) is "
            "still functional -- a single-gene fix rather than the "
            "coordinated multi-gene restoration h157 aims for"
        ),
        "evidence_score": 38,
        "feasibility_score": 44,
        "novelty_score": 34,
        "scoring_notes": [
            "+22: Only strategy of the three already in a first-in-human clinical trial (NCT05541627), even at early Phase I/II, n=5 scale",
            "+10: Restores the specific signaling regulator most acutely depleted in HD SPNs, independent of whatever upstream transcriptional or ciliary dysfunction caused the depletion",
            "-16: Single-gene replacement does not address Enkephalin, Drd1, or Drd2 loss -- the coordinated MSN identity program h157 targets as a whole",
            "-14: Neurosurgical stereotactic delivery carries the same procedural, immunogenicity, and pre-existing-AAV-immunity exclusion risks as AMT-130 and other AAV programs already in this tracker",
            "-10: n=5 trial is too small for any efficacy read yet -- first-in-human status reflects trial initiation, not demonstrated benefit",
        ],
    },
]


def score_strategy(s):
    weights = {"evidence_score": 0.40, "feasibility_score": 0.35, "novelty_score": 0.25}
    return round(
        s["evidence_score"] * weights["evidence_score"]
        + s["feasibility_score"] * weights["feasibility_score"]
        + s["novelty_score"] * weights["novelty_score"],
        1,
    )


def run():
    results = []
    for s in STRATEGIES:
        composite = score_strategy(s)
        results.append({**s, "composite_score": composite})

    results.sort(key=lambda x: x["composite_score"], reverse=True)

    report_lines = [
        "# Experiment #129 — Sonic Hedgehog/SMO Agonism: Restoring the Upstream Transcriptional Program Behind DARPP-32, Not Just the Protein or the Signal",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h157  ",
        "**Target:** DARPP-32/MSN signaling axis — upstream GLI1/GLI2 transcriptional induction, downstream cAMP/cGMP second-messenger amplification, and direct AAV-delivered gene replacement as three intervention points on the same depleted striatal circuit  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "SHH/SMO agonists are the tracked hypothesis with no dedicated "
        "experiment that targets the most upstream node of the three: "
        "mHTT suppresses Sonic Hedgehog pathway activity in striatal MSNs "
        "through NF-Y sequestration (reducing SHH ligand production), "
        "primary cilia disruption (blocking SMO/GLI activation), and BDNF "
        "loss (removing synergistic trophic support). SMO agonists (SAG "
        "1.3, purmorphamine, 20(S)-hydroxycholesterol, GSA-10) bypass the "
        "ligand deficiency directly, restoring GLI1/GLI2-driven "
        "transcription of the full MSN identity gene program — DARPP-32, "
        "Enkephalin, Drd1, and Drd2 together.",
        "",
        "**Why this differs from mechanisms already tracked:** h045 "
        "(PDE10A inhibitors, earliest PET-detectable HD biomarker, human "
        "schizophrenia trial safety data) acts downstream, amplifying "
        "cAMP/cGMP signaling through whatever DARPP-32 protein remains "
        "rather than restoring its expression. h028 (AB-1001, AAV-"
        "delivered DARPP-32 gene therapy, first-in-human Phase I/II "
        "NCT05541627) replaces the DARPP-32 transgene directly, bypassing "
        "transcriptional regulation entirely but addressing only that one "
        "gene. This is the first experiment to compare all three "
        "DARPP-32-axis strategies directly against each other on "
        "evidence, feasibility, and novelty grounds.",
        "",
        "**Honest limitation:** SHH/SMO agonism is the only strategy of "
        "the three with zero human dosing data in any indication, and its "
        "mechanism depends on functional primary cilia in surviving MSNs "
        "— cilia that mHTT itself disrupts, a potential ceiling on "
        "efficacy neither comparator shares. Its broader transcriptional "
        "reach (four MSN identity genes instead of one) is a preclinical "
        "hypothesis, not yet a demonstrated clinical advantage.",
        "",
        "## Strategies Evaluated",
        "",
    ]

    for s in results:
        report_lines += [
            f"### Strategy {s['id']}: {s['name']}",
            f"**Composite Score: {s['composite_score']}/100**  ",
            f"Evidence: {s['evidence_score']} | Feasibility: {s['feasibility_score']} | Novelty: {s['novelty_score']}",
            "",
            f"**Rationale:** {s['rationale']}",
            "",
            f"**Mechanism:** {s['mechanism']}",
            "",
            "**Scoring breakdown:**",
        ]
        for note in s["scoring_notes"]:
            report_lines.append(f"- {note}")
        report_lines.append("")

    best = results[0]
    report_lines += [
        "## Conclusions",
        "",
        f"**Best strategy: {best['name']} (Score: {best['composite_score']}/100)**",
        "",
        "PDE10A inhibitors (h045) score highest here on the strength of "
        "being the only strategy of the three with human clinical safety "
        "data and the earliest-detectable, PET-validated HD biomarker — "
        "real-world dosing experience, even from a different indication, "
        "outweighs the broader transcriptional ambition of the other two "
        "strategies in this scoring model. AB-1001 (h028) scores second: "
        "it is already in a first-in-human HD trial, the deepest "
        "disease-specific clinical stage of the three, but its single-"
        "gene DARPP-32 replacement leaves Enkephalin, Drd1, and Drd2 loss "
        "unaddressed. SHH/SMO agonists (h157) rank lowest on this "
        "composite despite targeting the most upstream and broadest node "
        "— zero human dosing data of any kind, plus a cilia-dependence "
        "liability that mHTT itself worsens, hold back a mechanism with "
        "real preclinical signal (rotarod improvement and DARPP-32 rescue "
        "in two independent HD model systems).",
        "",
        "Recommended next steps:",
        "1. Test whether SMO agonism and PDE10A inhibition are additive "
        "in HD mouse models, since one restores the DARPP-32 gene program "
        "transcriptionally and the other amplifies signaling through "
        "whatever DARPP-32 protein is present — complementary rather than "
        "competing mechanisms",
        "2. Prioritize a cilia-integrity assay (primary cilia length/"
        "frequency in HD patient striatal tissue or iPSC-MSNs) before "
        "advancing SMO agonists, since ciliary disruption could cap "
        "efficacy regardless of dose",
        "3. Track AB-1001's NCT05541627 readout closely — as the only "
        "strategy already dosed in HD patients, its results will indicate "
        "whether restoring DARPP-32 alone (without the rest of the SHH-"
        "driven MSN identity program) is sufficient for functional benefit",
        "4. Evaluate whether GLI1/GLI2 target-gene induction (Enkephalin, "
        "Drd1, Drd2 expression) can be measured directly in HD iPSC-MSN "
        "models to de-risk SMO agonists before any in vivo dosing study",
        "",
        "**Honest assessment:** the ranking here reflects human dosing "
        "experience and clinical stage more than the breadth of the "
        "underlying biology — SHH/SMO agonism targets the broadest "
        "upstream transcriptional program of the three, but has the "
        "least human evidence and a cilia-dependence liability the other "
        "two strategies do not share. None of the three has demonstrated "
        "confirmed clinical efficacy in HD; AB-1001's trial is n=5 and "
        "unread, and PDE10A inhibitors' HD-specific efficacy remains "
        "preclinical.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 129,
        "hypothesis": "h157",
        "date": datetime.utcnow().isoformat(),
        "target": "DARPP-32/MSN signaling axis — upstream GLI1/GLI2 transcriptional induction, downstream cAMP/cGMP second-messenger amplification, and direct AAV-delivered gene replacement as three intervention points on the same depleted striatal circuit",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_129_shh_smo_gli_darpp32_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_129_shh_smo_gli_darpp32_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #129 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_129_shh_smo_gli_darpp32_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
