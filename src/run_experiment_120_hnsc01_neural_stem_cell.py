"""
Experiment #120 -- hNSC-01 Neural Stem Cell Replacement Therapy for HD

Hypothesis h071: hNSC-01 (Neuralstem-lineage fetal-derived human neural
stem cells), delivered intracranially in the REGEN4HD Phase 1b/2a trial at
UCI Health -- the world's first in-human HD neural stem cell trial, with
its first patient dosed June 23, 2026. It is the highest-scored tracked
hypothesis (75) with no dedicated experiment, and the only tracked
mechanism proposing direct neuronal cell replacement rather than a
small-molecule, biologic, or gene-therapy intervention.

Target: striatal medium spiny neuron replacement + BDNF/GDNF trophic
support via engrafted neural stem cells.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Intracranial fetal-derived NSC engraftment (h071, hNSC-01 / REGEN4HD)",
        "drug": "hNSC-01 (Neuralstem lineage) -- fetal cortical human neural stem cells, GMP-manufactured, stereotactic intracranial delivery",
        "rationale": (
            "The world's first in-human HD neural stem cell trial "
            "(REGEN4HD, Phase 1b/2a, UCI Health) dosed its first patient "
            "June 23, 2026. hNSC-01 is proposed to engraft in the "
            "striatum, secrete BDNF/GDNF, and potentially replace lost "
            "medium spiny neurons -- a mechanism class entirely absent "
            "from the rest of the tracked pipeline."
        ),
        "mechanism": (
            "Stereotactic intracranial injection of fetal-derived NSCs -> "
            "engraftment in striatum -> local BDNF/GDNF secretion -> "
            "trophic support for surviving medium spiny neurons, PLUS "
            "potential direct replacement of degenerated medium spiny "
            "neurons via NSC differentiation -- the only tracked "
            "mechanism aiming at cell replacement rather than protecting "
            "or modulating existing neurons"
        ),
        "evidence_score": 58,
        "feasibility_score": 42,
        "novelty_score": 82,
        "scoring_notes": [
            "+20: First-in-human dosing already underway (June 23, 2026) -- ahead of every other tracked cell-replacement or cell-therapy hypothesis in trial status",
            "+15: Analogous NSC platform (HuCNS-SC) has demonstrated safety in two other neurodegenerative indications (Batten disease, Pelizaeus-Merzbacher disease), giving a cross-indication human safety precedent",
            "+15: Entirely new mechanism class for HD -- no other tracked hypothesis (h001-h182) proposes direct neuronal replacement rather than neuroprotection, symptom control, or mHTT lowering",
            "-25: Stereotactic neurosurgery is the delivery route -- far less accessible and far higher procedural risk than any oral, IV, or even intrathecal comparator in the tracker",
            "-15: Phase 1b/2a is a safety study; efficacy readout is 12-24 months out and engraftment/long-term survival of transplanted NSCs in the HD striatal environment is unproven in humans",
            "-10: mHTT is expressed ubiquitously, so transplanted NSCs share the same genetic background as the host and may accumulate the same pathology over time",
        ],
    },
    {
        "id": "B",
        "name": "iPSC-derived neural precursor comparator (h025, ER2001)",
        "drug": "ER2001 -- iPSC-derived neural precursor cell therapy",
        "rationale": (
            "The already-tracked comparator pursuing the same broad "
            "cell-replacement strategy via a different cell source: "
            "induced pluripotent stem cell (iPSC)-derived neural "
            "precursors rather than fetal-tissue-derived NSCs, avoiding "
            "the sourcing and supply constraints of fetal tissue."
        ),
        "mechanism": (
            "iPSC reprogramming -> neural precursor differentiation -> "
            "intracranial delivery -> engraftment and trophic support, "
            "conceptually parallel to hNSC-01 but starting from a "
            "patient- or donor-derived pluripotent source instead of "
            "fetal cortical tissue"
        ),
        "evidence_score": 50,
        "feasibility_score": 45,
        "novelty_score": 70,
        "scoring_notes": [
            "+15: iPSC sourcing avoids the ethical and supply constraints tied to fetal-tissue-derived products like hNSC-01",
            "-15: Also in early trial stages with the same stereotactic delivery risk and unproven long-term engraftment profile as hNSC-01",
            "-10: iPSC-derived lines carry a distinct genomic-instability and tumorigenicity risk profile from prolonged in vitro reprogramming that fetal-derived NSCs do not share",
        ],
    },
    {
        "id": "C",
        "name": "BDNF-TrkB pathway activation without cell delivery (h037, comparator)",
        "drug": "BDNF-TrkB pathway activators (7,8-DHF, LM22A-4, Smarca4/BAF complex modulators)",
        "rationale": (
            "The already-tracked comparator addressing only the trophic "
            "half of hNSC-01's proposed mechanism -- pharmacologically "
            "boosting BDNF-TrkB signaling directly, without surgery or "
            "cell engraftment, but with no potential to replace already-"
            "lost medium spiny neurons."
        ),
        "mechanism": (
            "Small-molecule TrkB agonism or BDNF pathway potentiation -> "
            "elevated trophic signaling in surviving striatal neurons -> "
            "neuroprotection, with no engraftment step and no path to "
            "replacing neurons already lost to HD"
        ),
        "evidence_score": 52,
        "feasibility_score": 75,
        "novelty_score": 30,
        "scoring_notes": [
            "+25: Oral/systemic delivery -- no neurosurgery, no engraftment risk, and a conventional regulatory and manufacturing path",
            "-20: Purely trophic support -- cannot replace medium spiny neurons already lost by the time of clinical presentation, unlike hNSC-01's proposed replacement mechanism",
            "-15: Blood-brain barrier penetration and achieving sustained TrkB activation at a therapeutic window remain open pharmacological challenges for this class",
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
        "# Experiment #120 — hNSC-01 Neural Stem Cell Replacement Therapy for HD",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h071  ",
        "**Target:** Striatal medium spiny neuron replacement + BDNF/GDNF trophic support via engrafted neural stem cells  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "hNSC-01 (Neuralstem lineage, fetal-derived human neural stem "
        "cells) is being tested in REGEN4HD, a Phase 1b/2a trial at UCI "
        "Health -- the world's first in-human HD neural stem cell trial. "
        "The first patient was dosed June 23, 2026. Cells are delivered "
        "intracranially and are proposed to engraft in the striatum, "
        "secrete BDNF and GDNF, and potentially replace medium spiny "
        "neurons lost to HD. It is the highest-scored tracked hypothesis "
        "(75/100 at initial tracking) that had no dedicated experiment "
        "before this run.",
        "",
        "**Why this differs from mechanisms already tracked:** h025 "
        "(ER2001) pursues the same broad cell-replacement strategy but "
        "from an iPSC-derived rather than fetal-tissue-derived source. "
        "h037 (BDNF-TrkB activators) targets only the trophic-support half "
        "of hNSC-01's proposed mechanism, pharmacologically, with no "
        "surgery and no path to replacing neurons already lost. hNSC-01 is "
        "the only tracked hypothesis combining direct cell replacement "
        "with endogenous trophic factor secretion in a single "
        "intervention.",
        "",
        "**Honest limitation:** REGEN4HD is a safety-focused Phase "
        "1b/2a study; efficacy data is 12-24 months away, and engraftment "
        "efficiency, long-term NSC survival, and susceptibility of "
        "transplanted cells to the same mHTT-driven pathology in the host "
        "environment are all unproven in humans. Stereotactic "
        "neurosurgery is also a materially higher-risk, lower-access "
        "delivery route than any oral or IV comparator in the tracker.",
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
        "hNSC-01 (h071) scores highest primarily on novelty -- it is the "
        "only strategy of the three proposing direct medium spiny neuron "
        "replacement rather than trophic support alone, and it is already "
        "dosing patients in a first-in-human trial. ER2001 (h025) offers a "
        "similar replacement rationale from an iPSC-derived source, "
        "avoiding fetal-tissue sourcing constraints but sharing the same "
        "surgical delivery risk and unproven engraftment profile. BDNF-"
        "TrkB activators (h037) remain the most feasible near-term option "
        "by avoiding surgery entirely, but cannot address neurons already "
        "lost by the time of clinical presentation.",
        "",
        "Recommended next steps:",
        "1. Track REGEN4HD Phase 1b/2a safety readouts as patients "
        "accrue follow-up time",
        "2. Compare engraftment and safety data against ER2001 (h025) "
        "once both iPSC- and fetal-derived platforms report human data",
        "3. Watch for biomarker evidence (imaging, CSF) of NSC "
        "engraftment and BDNF/GDNF secretion in early REGEN4HD "
        "participants",
        "4. Monitor whether transplanted cells show signs of mHTT-driven "
        "pathology over longer follow-up, given the host genetic "
        "background",
        "",
        "**Honest assessment:** this hypothesis ranks highest here on "
        "mechanistic novelty and being first to dose patients, not on "
        "demonstrated efficacy -- REGEN4HD is a safety study, and cell "
        "replacement for HD remains unproven in any human trial to date.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 120,
        "hypothesis": "h071",
        "date": datetime.utcnow().isoformat(),
        "target": "Striatal medium spiny neuron replacement + BDNF/GDNF trophic support via engrafted neural stem cells",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_120_hnsc01_neural_stem_cell_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_120_hnsc01_neural_stem_cell_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #120 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_120_hnsc01_neural_stem_cell_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
