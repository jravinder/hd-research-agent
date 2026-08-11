"""
Experiment #118 -- LY03015 Dual VMAT2 + Sigma-1 Receptor Agonism for HD Chorea and Neuroprotection

Hypothesis h175: LY03015 (Luye Pharma Group), described as the world's first
dual-target compound combining VMAT2 inhibition with Sigma-1 receptor (S1R)
agonism in a single oral small molecule. Completed Phase 2 in China for
tardive dyskinesia with positive topline results; a US PK bridging trial is
enrolling first subjects in 2026 ahead of a planned US Phase 2/3 that
explicitly includes HD chorea as a target indication. This is the first
tracked hypothesis combining a validated symptomatic mechanism (VMAT2
inhibition, h029) with a validated neuroprotective mechanism (Sigma-1
agonism, h035) in one molecule rather than as two separate drugs.

Target: VMAT2 (SLC18A2) + SIGMAR1 (Sigma-1 receptor), combined.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Dual VMAT2 inhibition + Sigma-1 agonism (h175, LY03015)",
        "drug": "LY03015 (Luye Pharma Group) -- oral small molecule, dual VMAT2 inhibitor + SIGMAR1 agonist",
        "rationale": (
            "A single molecule engaging both the symptomatic chorea "
            "mechanism (VMAT2, the same validated target as tetrabenazine "
            "and valbenazine) and a neuroprotective mechanism (Sigma-1, the "
            "same target as pridopidine) removes the need for combination "
            "dosing of two separate drugs, and Phase 2 data already exists "
            "from a related indication (tardive dyskinesia)."
        ),
        "mechanism": (
            "VMAT2 inhibition -> reduced presynaptic vesicular dopamine "
            "loading -> lowered striatal dopaminergic tone -> reduced "
            "chorea, PLUS Sigma-1 receptor agonism -> BDNF secretion, "
            "ER-mitochondria calcium homeostasis at MAM contact sites, "
            "and neuroprotection -> combined symptomatic and "
            "disease-modifying activity from one oral agent"
        ),
        "evidence_score": 58,
        "feasibility_score": 62,
        "novelty_score": 55,
        "scoring_notes": [
            "+20: Phase 2 clinical data already exists (tardive dyskinesia, China, positive topline) -- more advanced than a purely preclinical dual-mechanism proposal",
            "+15: First tracked hypothesis combining a validated symptomatic mechanism (VMAT2) with a validated neuroprotective mechanism (Sigma-1) in a single molecule rather than as separate drugs",
            "+10: US PK bridging trial enrolling in 2026 with HD chorea explicitly named as a target indication -- an active, disclosed development path into HD specifically",
            "-15: Clinical evidence to date is from tardive dyskinesia (a different indication with a related but distinct dopaminergic mechanism), not HD -- no HD-specific efficacy data yet",
            "-15: Dual-mechanism molecules carry compounded off-target and dose-titration risk relative to single-target agents -- VMAT2 inhibition alone (tetrabenazine class) already carries depression/suicidality warnings",
            "-10: US HD-specific trial is still at the PK-bridging stage, several years behind h029 (already FDA-approved) and h035 (already through Phase 3)",
        ],
    },
    {
        "id": "B",
        "name": "VMAT2 inhibition alone (h029, comparator -- Valbenazine)",
        "drug": "Valbenazine (INGREZZA, NBI-98854) -- highly selective VMAT2 inhibitor",
        "rationale": (
            "The already-tracked single-target comparator addressing only "
            "the symptomatic chorea side of h175's dual mechanism: a "
            "highly selective VMAT2 inhibitor, same validated target class "
            "as tetrabenazine/deutetrabenazine, already FDA-approved for a "
            "related movement disorder (tardive dyskinesia)."
        ),
        "mechanism": (
            "VMAT2 inhibition -> reduced vesicular packaging of dopamine "
            "into presynaptic terminals -> lowered striatal dopaminergic "
            "tone -> reduced chorea severity, with no direct action on "
            "neuroprotective or disease-modifying pathways"
        ),
        "evidence_score": 62,
        "feasibility_score": 72,
        "novelty_score": 20,
        "scoring_notes": [
            "+20: Already FDA-approved (tardive dyskinesia) with an established human safety and dosing profile -- more mature regulatory path than h175's HD-specific program",
            "+10: High target selectivity (VMAT2) simplifies the mechanistic story and side-effect profile relative to a dual-target molecule",
            "-25: Purely symptomatic -- addresses chorea only, with no evidence of slowing underlying neurodegeneration, unlike h175's added Sigma-1 neuroprotective arm",
            "-10: Overlaps directly with h175's VMAT2 component, offering no differentiation on that half of the mechanism",
        ],
    },
    {
        "id": "C",
        "name": "Sigma-1 receptor agonism alone (h035, comparator -- Pridopidine)",
        "drug": "Pridopidine (ACR16, Huntexil) -- oral Sigma-1 receptor agonist",
        "rationale": (
            "The already-tracked single-target comparator addressing only "
            "the neuroprotective side of h175's dual mechanism: a "
            "Sigma-1 receptor agonist that completed a full Phase 3 trial "
            "in HD (PRIDE-HD), missing its primary motor endpoint but "
            "showing a sustained benefit on total functional capacity at "
            "the 45mg dose."
        ),
        "mechanism": (
            "Sigma-1 receptor agonism -> enhanced BDNF secretion, "
            "stabilized ER-mitochondria calcium signaling at "
            "mitochondria-associated membrane (MAM) contact sites, and "
            "broad neuroprotective support for medium spiny neurons, with "
            "no direct action on presynaptic dopamine release or chorea"
        ),
        "evidence_score": 55,
        "feasibility_score": 55,
        "novelty_score": 25,
        "scoring_notes": [
            "+20: Only one of the three strategies with completed Phase 3 HD-specific outcome data (PRIDE-HD, ~437 patients, 52 weeks) rather than data from an adjacent indication",
            "+10: Total functional capacity signal at the 45mg dose gives a concrete, sustained clinical readout to benchmark future dual-target trials against",
            "-20: Missed its pre-specified primary motor endpoint in Phase 3 -- the strongest evidence base of the three strategies is also a mechanism that already failed its main clinical goal",
            "-15: No direct effect on chorea -- would still require a separate VMAT2 agent for symptomatic motor control, the exact combination burden h175 is designed to remove",
        ],
    },
]


def score_strategy(s):
    weights = {"evidence_score": 0.45, "feasibility_score": 0.30, "novelty_score": 0.25}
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
        "# Experiment #118 — LY03015 Dual VMAT2 + Sigma-1 Receptor Agonism for HD Chorea and Neuroprotection",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h175  ",
        "**Target:** VMAT2 (SLC18A2) + SIGMAR1 (Sigma-1 receptor), combined  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "LY03015 (Luye Pharma Group) is described as the world's first "
        "single oral small molecule combining VMAT2 inhibition -- the same "
        "validated symptomatic mechanism as tetrabenazine, deutetrabenazine, "
        "and valbenazine -- with Sigma-1 receptor (SIGMAR1) agonism, the "
        "same neuroprotective mechanism pursued by pridopidine. A Phase 2 "
        "trial in China for tardive dyskinesia (a related but distinct "
        "dopaminergic movement disorder) reported positive topline results, "
        "and a US PK bridging trial began enrolling first subjects in 2026 "
        "ahead of a planned US Phase 2/3 study that explicitly names "
        "Huntington's disease chorea as a target indication.",
        "",
        "**Why this differs from mechanisms already tracked:** h029 "
        "(Valbenazine) and h035 (Pridopidine) are each already tracked as "
        "single-target agents on one half of LY03015's combined mechanism. "
        "h175 is the first tracked hypothesis to combine both a validated "
        "symptomatic mechanism and a validated neuroprotective mechanism in "
        "a single molecule, rather than requiring two separate drugs.",
        "",
        "**Honest limitation:** all disclosed clinical data for LY03015 "
        "comes from a tardive dyskinesia trial in China, not from HD "
        "patients. The planned US program is still at the PK-bridging "
        "stage. No public data yet demonstrates that the dual mechanism "
        "produces additive (rather than merely combined) benefit over "
        "using a VMAT2 inhibitor and a Sigma-1 agonist separately.",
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
        "LY03015 (h175) edges out both single-target comparators by combining "
        "their strengths -- it carries more advanced clinical data than a "
        "purely preclinical dual-mechanism proposal would, while offering a "
        "genuinely novel combined symptomatic-plus-neuroprotective profile "
        "neither Valbenazine (h029, chorea only) nor Pridopidine (h035, "
        "neuroprotection only, and one that already missed its Phase 3 "
        "primary endpoint) can match alone. Valbenazine remains the more "
        "feasible near-term option given its existing FDA approval, and "
        "Pridopidine remains the only strategy with completed HD-specific "
        "Phase 3 outcome data -- even though that trial missed its primary "
        "endpoint.",
        "",
        "Recommended next steps:",
        "1. Track the US PK bridging trial results and subsequent HD-specific "
        "Phase 2/3 design once Luye Pharma discloses it",
        "2. Look for any published data distinguishing whether LY03015's "
        "combined mechanism produces additive benefit over co-administering "
        "a VMAT2 inhibitor and a Sigma-1 agonist separately",
        "3. Compare LY03015's tardive dyskinesia Phase 2 safety profile "
        "against the known depression/suicidality signal for the VMAT2 "
        "inhibitor class, since HD patients already carry elevated "
        "psychiatric risk",
        "4. Revisit pridopidine's PRIDE-HD functional capacity signal "
        "(45mg dose) as a candidate secondary endpoint template for any "
        "future LY03015 HD trial",
        "",
        "**Honest assessment:** this hypothesis is included because it is "
        "the first tracked molecule to combine two independently-validated "
        "mechanisms, not because LY03015 itself has demonstrated HD-specific "
        "efficacy -- its strongest evidence still comes from a different "
        "indication.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 118,
        "hypothesis": "h175",
        "date": datetime.utcnow().isoformat(),
        "target": "VMAT2 (SLC18A2) + SIGMAR1 (Sigma-1 receptor), combined",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_118_ly03015_dual_vmat2_sigma1_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_118_ly03015_dual_vmat2_sigma1_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #118 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_118_ly03015_dual_vmat2_sigma1_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
