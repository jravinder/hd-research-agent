"""
Experiment #117 -- HX127 Calcineurin Inhibition for BDNF Axonal Transport in HD

Hypothesis h182: HX127 (HuntX Pharma), an oral small-molecule calcineurin
(PP2B) inhibitor, sustains huntingtin Ser421 phosphorylation and restores
molecular-motor-mediated BDNF vesicular axonal transport along
corticostriatal projections (Pineda et al. 2009, Molecular Brain --
FK506-mediated calcineurin inhibition rescued BDNF transport in mutant-HTT
neurons and Hdh(Q111/Q111) HD knock-in cortical neurons). This is the first
tracked hypothesis to act on the phosphatase side of the HTT-S421
phospho-switch directly, versus h172 and h127's kinase-side approaches, and
the opposite pharmacological direction on calcineurin from h150 (TRPML1
agonists activate calcineurin for a different downstream purpose --
TFE3/TFEB autophagy induction, not axonal transport).

Target: Calcineurin (PP2B) -- the HTT-Ser421 phosphatase.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Calcineurin inhibition for BDNF transport rescue (h182, HX127)",
        "drug": "HX127 (HuntX Pharma) -- oral small-molecule calcineurin (PP2B) inhibitor, purpose-built for CNS dosing",
        "rationale": (
            "Direct pharmacological validation exists in HD disease models "
            "(FK506 rescued BDNF vesicular transport in mutant-HTT neurons "
            "and Hdh(Q111/Q111) knock-in cortical neurons), and a named, "
            "funded preclinical program (HuntX Pharma, University of "
            "Grenoble Alpes patent) is advancing a purpose-built molecule "
            "toward Phase 1 in France in 2026."
        ),
        "mechanism": (
            "Calcineurin inhibition -> blocked dephosphorylation of "
            "huntingtin at Ser421 -> sustained pS421-HTT -> preserved "
            "positive scaffolding function for kinesin/dynein-mediated "
            "vesicular transport -> restored anterograde BDNF delivery "
            "from cortex to striatum -> improved neurotrophic support for "
            "medium spiny neurons"
        ),
        "evidence_score": 52,
        "feasibility_score": 48,
        "novelty_score": 62,
        "scoring_notes": [
            "+20: Direct disease-model validation -- calcineurin inhibition (FK506) rescued BDNF transport in two independent HD model systems (mutant-HTT-expressing rat neurons, Hdh(Q111/Q111) knock-in mouse neurons)",
            "+15: First tracked hypothesis to act on the phosphatase side of the S421 phospho-switch directly, rather than the kinase side (h172, h127) or calcineurin activation for an unrelated pathway (h150)",
            "+10: Named, funded, clinical-track program (HuntX Pharma, sublicensed university patent, Phase 1 planned 2026) rather than a purely academic proposal",
            "-15: No published HX127-specific efficacy, PK, or structural data -- underlying mechanistic evidence is from FK506 as a tool compound, not the clinical candidate itself",
            "-20: Calcineurin's broad physiological roles (immune T-cell activation, cardiac signaling) create off-target risk; brain-selectivity of HX127 is unverified in public data",
            "-10: Modest seed funding (EUR 1.7M) relative to typical CNS drug development costs -- meaningful execution and financing risk ahead",
        ],
    },
    {
        "id": "B",
        "name": "IGF-1R/Akt-SGK kinase-side activation (h172, comparator -- trofinetide)",
        "drug": "Trofinetide (DAYBUE) / NNZ-2591 -- IGF-1R-Akt/SGK pathway agonists",
        "rationale": (
            "The already-tracked comparator addressing the same S421 "
            "phospho-switch from the opposite enzymatic side: activating "
            "the kinase pathway that phosphorylates HTT rather than "
            "inhibiting the phosphatase that removes the phosphate."
        ),
        "mechanism": (
            "IGF-1R engagement -> PI3K-Akt signaling -> Akt/SGK-mediated "
            "phosphorylation of huntingtin at Ser421 -> reduced nuclear "
            "import of mHTT, reduced caspase-6 cleavage fragment "
            "generation, and restored axonal transport in medium spiny "
            "neurons"
        ),
        "evidence_score": 60,
        "feasibility_score": 65,
        "novelty_score": 25,
        "scoring_notes": [
            "+20: Trofinetide is already FDA-approved (Rett syndrome, 2023) with an established human safety/PK profile -- stronger repurposing feasibility than HX127's preclinical-only status",
            "+10: Broader downstream effect profile (also reduces caspase-6 cleavage fragment generation, not just transport)",
            "-15: Kinase-side activation is a less direct lever on the phospho-switch than phosphatase inhibition -- Akt/SGK have many substrates beyond HTT-S421, diluting mechanistic specificity",
            "-10: Overlaps conceptually with h182 in endpoint (restored pS421-HTT and BDNF transport), reducing differentiation despite the opposite enzymatic mechanism",
        ],
    },
    {
        "id": "C",
        "name": "TRPML1-calcineurin-TFEB autophagy axis (h150, comparator -- opposite calcineurin direction)",
        "drug": "ML-SA1 / SF22 -- TRPML1 lysosomal calcium channel agonists",
        "rationale": (
            "The already-tracked comparator that also involves calcineurin, "
            "but pharmacologically ACTIVATES it (via TRPML1-triggered "
            "lysosomal calcium efflux) to drive a completely different "
            "downstream program -- TFE3/TFEB nuclear translocation for "
            "autophagy-lysosomal gene induction, not axonal transport."
        ),
        "mechanism": (
            "TRPML1 activation -> lysosomal Ca2+ efflux -> calcineurin "
            "activation -> dephosphorylation of TFE3/TFEB (not HTT) at "
            "GSK3B/mTORC1 phosphosites -> nuclear translocation -> CLEAR "
            "network gene induction -> autophagosome biogenesis and "
            "lysosomal clearance of mHTT aggregates"
        ),
        "evidence_score": 50,
        "feasibility_score": 45,
        "novelty_score": 40,
        "scoring_notes": [
            "+15: Addresses proteostasis (mHTT aggregate clearance) rather than neurotrophic transport -- a genuinely distinct downstream benefit from h182",
            "+10: Supported by a validated analogous mechanism in a related neurodegenerative disease (PD alpha-synuclein clearance via the same TRPML1-calcineurin-TFEB axis)",
            "-20: Same molecular enzyme (calcineurin) engaged in the opposite pharmacological direction from h182, which complicates any future combination strategy and means the two hypotheses cannot simply be pooled as reinforcing evidence",
            "-15: No approved or clinical-stage TRPML1 agonist yet identified for any indication, unlike h182's named clinical-track program",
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
        "# Experiment #117 — HX127 Calcineurin Inhibition for BDNF Axonal Transport in HD",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h182  ",
        "**Target:** Calcineurin (PP2B) -- the huntingtin Ser421 phosphatase  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "Pineda et al. 2009 (Molecular Brain) established that calcineurin "
        "dephosphorylates huntingtin at Ser421, and that in HD models "
        "mutant huntingtin loses its normal function as a positive "
        "regulator of BDNF-containing vesicle transport once dephosphorylated "
        "at this site. Pharmacological calcineurin inhibition with FK506 "
        "restored sustained S421 phosphorylation and rescued BDNF vesicular "
        "transport in both mutant-huntingtin-expressing rat cortical neurons "
        "and cortical neurons from Hdh(Q111/Q111) HD knock-in mice. HuntX "
        "Pharma (Grenoble, France) has advanced this into HX127, a "
        "purpose-built oral small-molecule calcineurin inhibitor, with a "
        "Phase 1 trial planned in France in 2026.",
        "",
        "**Why this differs from mechanisms already tracked:** h172 "
        "(trofinetide/IGF-1R-Akt-SGK) and h127 (GSK3B inhibitors) both "
        "influence HTT-S421 phosphorylation from the kinase side of the "
        "phospho-switch. h182 is the first tracked hypothesis to act "
        "directly on the phosphatase side. h150 (TRPML1 agonists) also "
        "engages calcineurin, but pharmacologically activates it -- the "
        "opposite direction from h182 -- to drive an unrelated downstream "
        "program (TFE3/TFEB autophagy induction rather than motor-mediated "
        "axonal transport).",
        "",
        "**Honest limitation:** the strongest mechanistic evidence uses "
        "FK506 as a pharmacological tool compound, not HX127 itself -- no "
        "published HX127-specific structure, binding data, or efficacy "
        "results were identified. Calcineurin's broad physiological roles "
        "outside the CNS (immune function, cardiac signaling) also mean "
        "brain-selectivity is a key unresolved question for any purpose-built "
        "inhibitor in this class.",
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
        "Calcineurin inhibition (h182) edges out both comparators primarily "
        "on novelty -- it is the only strategy of the three acting directly "
        "on the phosphatase side of the S421 phospho-switch, and the only "
        "one paired with a named, funded clinical-track program for this "
        "specific mechanism. Trofinetide (h172) outscores it on both "
        "evidence and feasibility, since it is already FDA-approved with "
        "an established human safety record, while h182's evidence still "
        "rests on FK506 tool-compound data rather than the clinical "
        "candidate itself. The TRPML1 comparator (h150) scores lowest "
        "overall, reflecting that engaging the same enzyme in the opposite "
        "direction for an unrelated downstream program does not reinforce "
        "h182's transport-rescue thesis.",
        "",
        "Recommended next steps:",
        "1. Look for published HX127-specific preclinical data (structure, "
        "binding affinity, brain penetrance, PK) once HuntX Pharma discloses "
        "it, rather than relying on FK506 as a proxy",
        "2. Characterize brain-selectivity and the therapeutic window between "
        "CNS calcineurin inhibition and systemic immunosuppressive/cardiac "
        "effects before considering trial design",
        "3. Assess whether combining a kinase-side approach (h172 or h127) "
        "with phosphatase-side inhibition (h182) produces additive or "
        "redundant restoration of pS421-HTT levels",
        "4. Track HuntX Pharma's Phase 1 timeline (planned France, 2026) as "
        "the first human data point for this specific mechanism",
        "",
        "**Honest assessment:** this hypothesis is included primarily for "
        "opening a genuinely new angle (phosphatase inhibition) on an "
        "already partially-tracked phosphosite, not because its own "
        "evidence base is stronger than the already-approved comparator "
        "(trofinetide) working the same phospho-switch from the other side.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 117,
        "hypothesis": "h182",
        "date": datetime.utcnow().isoformat(),
        "target": "Calcineurin (PP2B) -- the huntingtin Ser421 phosphatase",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_117_hx127_calcineurin_bdnf_transport_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_117_hx127_calcineurin_bdnf_transport_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #117 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_117_hx127_calcineurin_bdnf_transport_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
