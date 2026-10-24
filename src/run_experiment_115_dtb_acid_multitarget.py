"""
Experiment #115 — DTB-acid: Multi-Target KMO/Caspase-6/GSK-3β Inhibitor in HD

Hypothesis h181: A February 2026 Scientific Reports paper screened over
695,000 natural product derivatives via molecular docking and induced-fit
docking (IFD), identifying DTB-acid as a compound with stable predicted
binding to three HD-relevant targets simultaneously: Kynurenine
3-Monooxygenase (KMO), Caspase-6, and Glycogen Synthase Kinase 3 Beta
(GSK-3β). GSK-3β showed the most thermodynamically stable interaction of
the three.

Target: KMO (kynurenine pathway neurotoxicity), Caspase-6 (mHTT D586
proteolytic fragment generation), GSK-3β (HTT/tau phosphorylation and
autophagy impairment) -- engaged by a single molecule.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "DTB-acid multi-target inhibitor (h181, KMO + Caspase-6 + GSK-3β)",
        "drug": "DTB-acid (natural-compound-derived, virtual-screen-identified small molecule)",
        "rationale": (
            "A single small molecule simultaneously engaging three independently "
            "HD-relevant targets -- KMO (kynurenine pathway), Caspase-6 (mHTT "
            "fragment generation), and GSK-3β (phosphorylation/autophagy) -- "
            "identified via induced-fit docking across a 695,000+ natural "
            "product derivative library plus ADMET profiling."
        ),
        "mechanism": (
            "DTB-acid binding -> KMO inhibition reduces neurotoxic kynurenine "
            "pathway metabolites -> Caspase-6 inhibition blocks D586 cleavage "
            "of full-length mHTT, reducing toxic N-terminal fragment generation "
            "-> GSK-3β inhibition (most thermodynamically stable of the three "
            "interactions) reduces pathological HTT phosphorylation and restores "
            "autophagic flux -- three convergent mechanisms from one compound"
        ),
        "evidence_score": 35,
        "feasibility_score": 40,
        "novelty_score": 65,
        "scoring_notes": [
            "+15: First tracked hypothesis to directly target Caspase-6, the protease generating the toxic D586 mHTT fragment implicated in striatal neurodegeneration",
            "+15: Rigorous computational funnel (695,000+ compound virtual screen -> induced-fit docking -> ADMET) rather than a single untested construct",
            "+10: Polypharmacology addresses three independent HD pathology arms (kynurenine neurotoxicity, proteolytic fragmentation, phosphorylation/autophagy) simultaneously",
            "-25: Purely in silico -- no in vitro binding assay, no cell-based or in vivo HD model data yet reported",
            "-15: Multi-target engagement compounds off-target/interaction risk and complicates mechanism attribution relative to single-target comparators",
            "-10: No disclosed synthesis route or compound sourcing confirmed for wet-lab follow-up",
        ],
    },
    {
        "id": "B",
        "name": "KMO inhibition (h038, comparator -- kynurenine pathway single-target)",
        "drug": "KMO/IDO1 inhibitors (e.g. Ro 61-8048, JM6-class)",
        "rationale": (
            "The already-tracked single-target comparator: inhibiting KMO alone "
            "to shift kynurenine pathway flux away from neurotoxic metabolites, "
            "without engaging Caspase-6 or GSK-3β."
        ),
        "mechanism": (
            "KMO inhibition -> reduced 3-hydroxykynurenine and quinolinic acid "
            "production -> reduced oxidative stress and NMDA receptor-mediated "
            "excitotoxicity in striatal MSNs"
        ),
        "evidence_score": 55,
        "feasibility_score": 50,
        "novelty_score": 25,
        "scoring_notes": [
            "+15: Single-target mechanism with clearer attribution and dose-response interpretation than a three-target compound",
            "+10: More prior HD-specific pharmacology literature than DTB-acid's brand-new computational discovery",
            "-15: Addresses only the kynurenine pathway arm, missing the proteolytic-fragment and phosphorylation mechanisms DTB-acid engages simultaneously",
        ],
    },
    {
        "id": "C",
        "name": "GSK-3β inhibition (h127, comparator -- phosphorylation/autophagy single-target)",
        "drug": "Tideglusib / lithium / CHIR-99021 (GSK-3β inhibitors)",
        "rationale": (
            "The already-tracked single-target comparator: inhibiting GSK-3β "
            "alone, the target DTB-acid binds most stably, but without the "
            "additional KMO and Caspase-6 engagement."
        ),
        "mechanism": (
            "GSK-3β inhibition -> reduced pathological HTT/tau phosphorylation "
            "-> improved autophagic flux and reduced aggregate burden"
        ),
        "evidence_score": 52,
        "feasibility_score": 55,
        "novelty_score": 22,
        "scoring_notes": [
            "+15: Clinically precedented modality -- tideglusib has Phase 2 data in other neurodegenerative indications, lithium is a decades-old approved drug",
            "+10: Single-target selectivity simplifies safety/tolerability characterization relative to a tri-target compound",
            "-15: Misses the Caspase-6 proteolytic-fragment mechanism entirely -- the one target with no other tracked hypothesis addressing it directly",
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
        "# Experiment #115 — DTB-acid: Multi-Target KMO/Caspase-6/GSK-3β Inhibitor in HD",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h181  ",
        "**Target:** KMO, Caspase-6, GSK-3β (engaged simultaneously by one compound)  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "A February 2026 Scientific Reports paper (\"In silico discovery of "
        "natural compound-derived multi-target inhibitor for Huntington's "
        "disease therapy\", doi:10.1038/s41598-026-38430-w) screened over "
        "695,000 natural product derivatives via molecular docking and virtual "
        "screening, then refined top candidates with induced-fit docking (IFD) "
        "and ADMET profiling. The lead compound, DTB-acid, showed stable binding "
        "to three HD-relevant targets: KMO, Caspase-6, and GSK-3β, with GSK-3β "
        "offering the most thermodynamically stable interaction.",
        "",
        "**Why this differs from mechanisms already tracked:** h038 (KMO/IDO1 "
        "inhibitors) and h127 (GSK-3β inhibitors) each address one of DTB-acid's "
        "three targets in isolation. Neither, nor any other tracked hypothesis, "
        "targets Caspase-6 directly -- the protease that cleaves full-length "
        "mHTT at D586 to generate the toxic N-terminal fragment implicated in "
        "striatal neurodegeneration. DTB-acid is the first tracked entry to "
        "combine all three mechanisms in a single molecule.",
        "",
        "**Honest limitation:** this is a purely computational (in silico) "
        "finding -- molecular docking and ADMET prediction only, with no "
        "reported in vitro binding assay, cell-based HD model data, or in vivo "
        "efficacy/toxicology. Multi-target compounds are also inherently harder "
        "to validate mechanistically than single-target agents, since observed "
        "effects cannot be cleanly attributed to one binding event.",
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
        "The single-target comparators (KMO inhibition, GSK-3β inhibition) "
        "outscore DTB-acid on evidence and feasibility -- both have more prior "
        "HD-specific pharmacology literature and clearer mechanistic attribution "
        "than a freshly-discovered, purely computational tri-target compound. "
        "DTB-acid leads on novelty because it is the only strategy addressing "
        "Caspase-6-mediated mHTT fragmentation, a distinct HD pathology arm with "
        "no other tracked drug candidate, layered on top of the two "
        "already-precedented targets.",
        "",
        "Recommended next steps:",
        "1. Watch for in vitro binding confirmation (SPR/ITC) or cell-based HD "
        "model validation of DTB-acid",
        "2. Determine whether DTB-acid or a close natural-product analogue is "
        "commercially sourceable for wet-lab follow-up",
        "3. Evaluate Caspase-6 inhibition alone (without the KMO/GSK-3β "
        "engagement) to isolate its individual contribution to any observed "
        "phenotypic rescue",
        "4. Compare against h038/h127 single-target agents head-to-head if "
        "in vitro or in vivo data becomes available for any of the three",
        "",
        "**Honest assessment:** this hypothesis rests on a single computational "
        "discovery paper with no wet-lab validation yet. It is included because "
        "no other tracked hypothesis directly targets Caspase-6, and because the "
        "multi-target design is a genuinely different strategic approach from "
        "the single-target KMO and GSK-3β comparators already in the tracker -- "
        "not because it is closer to the clinic than either of them.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 115,
        "hypothesis": "h181",
        "date": datetime.utcnow().isoformat(),
        "target": "KMO, Caspase-6, GSK-3β (single-molecule multi-target)",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_115_dtb_acid_multitarget_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_115_dtb_acid_multitarget_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #115 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_115_dtb_acid_multitarget_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
