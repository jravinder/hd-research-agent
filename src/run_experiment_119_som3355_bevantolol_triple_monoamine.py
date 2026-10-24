"""
Experiment #119 -- SOM3355/Bevantolol Triple-Mechanism Monoamine Modulation for HD

Hypothesis h168: SOM3355/Bevantolol (SOM Innovation Biotech / SOM Biotech,
Barcelona), an AI-repositioned compound combining VMAT2 inhibition, VMAT1
inhibition, and beta1-adrenergic receptor antagonism in a single oral small
molecule. This is the most clinically advanced hypothesis in the tracker
with no dedicated experiment yet -- it is already in a registrational
Phase 3 trial (SOMCT03) with EMA Orphan Drug Designation and a cleared FDA
End-of-Phase 2 meeting, ahead of h175 (LY03015, US PK bridging stage) and
h029 (Valbenazine, FDA-approved but VMAT2-only).

Target: VMAT2 (SLC18A2) + VMAT1 (SLC18A1) + ADRB1 (beta1-adrenergic
receptor), combined.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Triple VMAT2 + VMAT1 + beta1-adrenergic modulation (h168, SOM3355/Bevantolol)",
        "drug": "SOM3355 / Bevantolol (SOM Innovation Biotech / SOM Biotech) -- oral small molecule, AI-repositioned triple-mechanism monoamine modulator",
        "rationale": (
            "A single molecule engaging VMAT2 (the validated chorea "
            "mechanism shared with tetrabenazine, deutetrabenazine, and "
            "valbenazine), VMAT1 (serotonergic vesicular loading, minimally "
            "engaged by other VMAT2-selective agents), and beta1-adrenergic "
            "antagonism (adrenergic circuit modulation implicated in HD "
            "motor and neuropsychiatric symptoms) is already in a "
            "registrational Phase 3 trial, the most advanced regulatory "
            "stage of any tracked triple-mechanism candidate."
        ),
        "mechanism": (
            "VMAT2 inhibition -> reduced presynaptic vesicular dopamine "
            "loading -> lowered striatal dopaminergic tone -> reduced "
            "chorea, PLUS VMAT1 inhibition -> reduced serotonergic "
            "vesicular loading -> possible mood/neuropsychiatric symptom "
            "modulation (a VMAT2-selective agents like valbenazine "
            "minimally engage), PLUS selective beta1-adrenergic antagonism "
            "-> dampened adrenergic circuit contribution to HD motor and "
            "neuropsychiatric symptoms -- three mechanisms from one "
            "repositioned, previously human-tested small molecule"
        ),
        "evidence_score": 64,
        "feasibility_score": 75,
        "novelty_score": 52,
        "scoring_notes": [
            "+25: Registrational Phase 3 (SOMCT03) already starting -- the most advanced clinical stage of any tracked monoamine-modulating hypothesis without an existing experiment, ahead of h175 (PK-bridging) and on par with h029's regulatory maturity",
            "+15: EMA Orphan Drug Designation and a cleared FDA End-of-Phase 2 meeting signal regulatory buy-in specific to HD, not an adjacent indication",
            "+10: Bevantolol itself has decades of prior human exposure as a beta1-blocker antihypertensive in Japan, giving a known long-term human safety baseline that a de novo molecule would lack",
            "-15: 'AI-discovered repositioning' claims require independent verification of the underlying computational method and its supporting preclinical data before the mechanism can be taken at face value",
            "-15: Three simultaneous mechanisms compound the difficulty of attributing any observed clinical benefit (or adverse event) to a single pathway, complicating interpretation of trial results",
            "-10: Beta1-adrenergic antagonism introduces cardiovascular monitoring requirements (bradycardia, hypotension) not shared by VMAT-selective-only agents like valbenazine",
        ],
    },
    {
        "id": "B",
        "name": "VMAT2 inhibition alone (h029, comparator -- Valbenazine)",
        "drug": "Valbenazine (INGREZZA, NBI-98854) -- highly selective VMAT2 inhibitor",
        "rationale": (
            "The already-tracked single-target comparator addressing only "
            "the VMAT2 component of h168's triple mechanism: a highly "
            "selective, FDA-approved VMAT2 inhibitor with an established "
            "human safety and dosing profile."
        ),
        "mechanism": (
            "VMAT2 inhibition -> reduced vesicular packaging of dopamine "
            "into presynaptic terminals -> lowered striatal dopaminergic "
            "tone -> reduced chorea severity, with no action on "
            "serotonergic (VMAT1) or adrenergic (ADRB1) circuits"
        ),
        "evidence_score": 62,
        "feasibility_score": 78,
        "novelty_score": 18,
        "scoring_notes": [
            "+25: Already FDA-approved (tardive dyskinesia) with an established human safety and dosing profile -- the most feasible near-term option of the three strategies",
            "+10: High target selectivity simplifies the mechanistic story and side-effect profile relative to a triple-target molecule",
            "-25: Purely dopaminergic -- no engagement of the serotonergic or adrenergic circuits implicated in HD's mood and neuropsychiatric symptom burden, which SOM3355 is specifically designed to address",
            "-10: Overlaps directly with h168's VMAT2 component, offering no differentiation on that third of the mechanism",
        ],
    },
    {
        "id": "C",
        "name": "Dual VMAT2 + Sigma-1 comparator (h175, LY03015)",
        "drug": "LY03015 (Luye Pharma Group) -- oral dual VMAT2 inhibitor + SIGMAR1 agonist",
        "rationale": (
            "The already-tracked dual-mechanism comparator: pairs the same "
            "VMAT2 mechanism with Sigma-1 receptor agonism (a "
            "neuroprotective, non-adrenergic arm) rather than VMAT1 and "
            "beta1-adrenergic antagonism, giving a direct contrast between "
            "two different rationales for combining VMAT2 inhibition with "
            "a second mechanism."
        ),
        "mechanism": (
            "VMAT2 inhibition -> reduced chorea, PLUS Sigma-1 receptor "
            "agonism -> BDNF secretion and ER-mitochondria calcium "
            "homeostasis at MAM contact sites -> neuroprotection, with no "
            "action on VMAT1 or adrenergic circuits"
        ),
        "evidence_score": 58,
        "feasibility_score": 62,
        "novelty_score": 55,
        "scoring_notes": [
            "+15: Second arm targets a neuroprotective mechanism (Sigma-1) rather than a purely symptomatic one (VMAT1, beta1-adrenergic), a mechanistically distinct rationale from h168's triple-monoamine approach",
            "-15: Still only in a US PK-bridging stage, behind h168's registrational Phase 3 -- the least clinically mature of the three strategies in HD specifically",
            "-10: All disclosed clinical data comes from a tardive dyskinesia trial in China, not HD, same limitation noted in Experiment #118",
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
        "# Experiment #119 — SOM3355/Bevantolol Triple-Mechanism Monoamine Modulation for HD",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h168  ",
        "**Target:** VMAT2 (SLC18A2) + VMAT1 (SLC18A1) + ADRB1 (beta1-adrenergic receptor), combined  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "SOM3355/Bevantolol (SOM Innovation Biotech / SOM Biotech, Barcelona) "
        "is an AI-repositioned compound combining VMAT2 inhibition -- the "
        "same validated symptomatic mechanism as tetrabenazine, "
        "deutetrabenazine, and valbenazine -- with VMAT1 inhibition and "
        "selective beta1-adrenergic receptor antagonism in a single oral "
        "small molecule. It is already in the registrational Phase 3 trial "
        "SOMCT03, has received EMA Orphan Drug Designation, and has cleared "
        "an FDA End-of-Phase 2 meeting -- the most advanced clinical stage "
        "of any tracked hypothesis (h001-h182) that lacked a dedicated "
        "experiment before this run.",
        "",
        "**Why this differs from mechanisms already tracked:** h029 "
        "(Valbenazine) is tracked as a VMAT2-only symptomatic agent. h175 "
        "(LY03015) pairs VMAT2 with Sigma-1 receptor agonism, a "
        "neuroprotective arm. h168 is the first tracked hypothesis to add "
        "both a second vesicular transporter (VMAT1, serotonergic) and a "
        "non-monoaminergic-transporter mechanism (beta1-adrenergic "
        "antagonism) on top of VMAT2, giving it a distinct rationale from "
        "either existing comparator.",
        "",
        "**Honest limitation:** the underlying 'AI-discovered repositioning' "
        "claim for bevantolol has not been independently verified in this "
        "review, and three simultaneous mechanisms make it harder to "
        "attribute any future clinical signal (or adverse event) to a "
        "single pathway. Beta1-adrenergic antagonism also introduces "
        "cardiovascular monitoring needs not shared by VMAT-selective-only "
        "comparators.",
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
        "SOM3355/Bevantolol (h168) scores highest primarily on regulatory "
        "maturity -- it is the only strategy of the three already in a "
        "registrational Phase 3 trial with orphan drug designation secured "
        "specifically for its HD program, ahead of h175's PK-bridging stage "
        "and matching h029's approved-drug feasibility while covering a "
        "broader set of symptom domains (dopaminergic, serotonergic, and "
        "adrenergic). Valbenazine (h029) remains the simplest, most "
        "selective, and most established option for chorea control alone. "
        "LY03015 (h175) remains the only strategy pairing VMAT2 with a "
        "distinctly neuroprotective (rather than adrenergic) second "
        "mechanism.",
        "",
        "Recommended next steps:",
        "1. Track SOMCT03 Phase 3 enrollment and endpoint disclosures as "
        "they become public",
        "2. Look for independent replication or methodological detail on "
        "the AI-repositioning process that identified bevantolol for HD",
        "3. Compare cardiovascular monitoring requirements (beta1 "
        "antagonism) against the depression/suicidality warnings already "
        "carried by the VMAT2 inhibitor class, since HD patients carry "
        "elevated risk on both fronts",
        "4. Watch for any published data isolating the incremental "
        "contribution of the VMAT1 and beta1-adrenergic arms versus VMAT2 "
        "inhibition alone",
        "",
        "**Honest assessment:** this hypothesis ranks highest here mainly "
        "on clinical-stage maturity, not on independently verified "
        "mechanistic superiority -- the AI-repositioning rationale behind "
        "combining these three specific targets has not been "
        "independently validated in this review.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 119,
        "hypothesis": "h168",
        "date": datetime.utcnow().isoformat(),
        "target": "VMAT2 (SLC18A2) + VMAT1 (SLC18A1) + ADRB1 (beta1-adrenergic receptor), combined",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_119_som3355_bevantolol_triple_monoamine_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_119_som3355_bevantolol_triple_monoamine_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #119 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_119_som3355_bevantolol_triple_monoamine_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
