"""
Experiment #114 — SCN4B/Navβ4: Voltage-Gated Sodium Channel Subunit Restoration in HD

Hypothesis h180: SCN4B (Navβ4) is one of the most significantly and
consistently downregulated genes in HD mouse and human patient striatum,
with downregulation detectable presymptomatically. Scn4b knockout in
wild-type mice phenocopies HD-like deficits, while AAV-mediated Scn4b
overexpression in an HD mouse model rescues motor and cognitive phenotypes
-- rare bidirectional causal evidence for a striatal transcriptomic hit.

Target: SCN4B / Navβ4 (voltage-gated sodium channel regulatory beta-4
subunit), striatal medium spiny neuron excitability and dendritic spine
density
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "AAV9-SCN4B gene augmentation (h180, striatal-targeted Navβ4 restoration)",
        "drug": "AAV9-SCN4B gene augmentation / Scn4b mRNA-LNP restoration therapy",
        "rationale": (
            "Striatal-targeted AAV9 or mRNA-LNP delivery of SCN4B to restore Navβ4 "
            "expression toward wild-type levels, reversing the presymptomatic "
            "downregulation documented in HD mouse and human patient striatum, "
            "and directly rescuing the motor/cognitive deficits already shown to "
            "respond to Scn4b overexpression in an HD mouse model."
        ),
        "mechanism": (
            "AAV9 or mRNA-LNP delivered Scn4b -> restored Navβ4 auxiliary subunit "
            "association with striatal MSN voltage-gated sodium channels -> "
            "normalized action-potential initiation kinetics and restored "
            "dendritic spine density/neurite outgrowth -> reversal of MSN "
            "hypoexcitability and synaptic loss, the two convergent readouts "
            "already shown to respond to Scn4b restoration in vivo"
        ),
        "evidence_score": 55,
        "feasibility_score": 45,
        "novelty_score": 60,
        "scoring_notes": [
            "+20: Bidirectional causal evidence (loss phenocopies HD deficits, overexpression rescues them in an HD mouse model) -- stronger than most single-direction correlative HD transcriptomic hits",
            "+10: Downregulation confirmed in both HD mouse models and human patient striatal tissue, and detectable presymptomatically",
            "+15: Dual mechanism (electrophysiology + dendritic spine structure) from restoring one protein",
            "-20: Single 2026 preprint, not yet peer-reviewed; no existing small-molecule activator, so gene/mRNA delivery is required",
            "-15: Theoretical off-target excitability risk (cardiac/peripheral SCN4B expression) if AAV biodistribution is not tightly striatum-restricted",
        ],
    },
    {
        "id": "B",
        "name": "KCC2 positive allosteric modulation (h102, comparator -- chloride homeostasis)",
        "drug": "CLP257 / CLP290 (KCC2 positive allosteric modulators)",
        "rationale": (
            "The already-tracked comparator addressing striatal MSN excitability "
            "from the opposite direction: restoring KCC2-mediated chloride "
            "extrusion to normalize the GABA-A reversal potential, rather than "
            "restoring a sodium channel auxiliary subunit."
        ),
        "mechanism": (
            "Small-molecule KCC2 potentiation -> restored intracellular chloride "
            "extrusion -> hyperpolarizing GABA-A reversal potential restored in "
            "MSNs, correcting HD-associated GABAergic signaling deficits"
        ),
        "evidence_score": 50,
        "feasibility_score": 55,
        "novelty_score": 30,
        "scoring_notes": [
            "+15: Small-molecule route, no gene/viral delivery risk, oral or systemic dosing feasible",
            "-15: Addresses inhibitory (chloride) signaling rather than the excitatory sodium-channel kinetics and structural spine loss SCN4B restoration targets -- narrower mechanistic scope",
            "+10: More clinically precedented modality (small molecule vs. gene therapy)",
        ],
    },
    {
        "id": "C",
        "name": "GLT-1/EAAT2 upregulation (h125, comparator -- astrocytic glutamate clearance)",
        "drug": "Ceftriaxone / MS-153 (GLT-1/EAAT2 upregulators)",
        "rationale": (
            "The already-tracked comparator addressing MSN excitotoxicity from the "
            "astrocytic side: upregulating glutamate transporter expression to "
            "clear excess synaptic glutamate, rather than restoring intrinsic "
            "neuronal sodium channel function."
        ),
        "mechanism": (
            "Beta-lactam-induced GLT-1/EAAT2 transcriptional upregulation in "
            "astrocytes -> increased synaptic glutamate clearance capacity -> "
            "reduced excitotoxic burden on striatal MSNs"
        ),
        "evidence_score": 48,
        "feasibility_score": 50,
        "novelty_score": 28,
        "scoring_notes": [
            "+10: Repurposed FDA-approved compound (ceftriaxone) available for near-term testing",
            "-20: Acts on astrocytic glutamate handling, not neuron-intrinsic excitability or spine structure -- addresses a different upstream node than SCN4B restoration",
            "+5: Well-established mechanism with decades of prior neuroprotection literature across multiple disease models",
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
        "# Experiment #114 — SCN4B/Navβ4: Voltage-Gated Sodium Channel Subunit Restoration in HD",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h180  ",
        "**Target:** SCN4B / Navβ4 (voltage-gated sodium channel regulatory beta-4 subunit)  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "A March 2026 bioRxiv preprint (\"Scn4b Modulates Huntington's Disease "
        "Phenotype Severity in vivo\") identified SCN4B as one of the most "
        "significantly and consistently downregulated genes in HD mouse striatum "
        "and human HD patient striatal tissue, with downregulation detectable at "
        "the presymptomatic stage. The study provides rare bidirectional causal "
        "evidence: Scn4b knockout in wild-type mice phenocopies HD-like motor and "
        "structural deficits, while AAV-mediated Scn4b overexpression in an HD "
        "mouse model rescues motor and cognitive phenotypes.",
        "",
        "**Why this differs from mechanisms already tracked:** h102 (KCC2 "
        "potentiation) and h125 (GLT-1/EAAT2 upregulation) both address striatal "
        "MSN excitability or excitotoxicity, but from different upstream nodes -- "
        "chloride homeostasis and astrocytic glutamate clearance, respectively, "
        "not neuron-intrinsic voltage-gated sodium channel function. SCN4B "
        "restoration is the first tracked hypothesis targeting a sodium channel "
        "auxiliary subunit directly, and uniquely combines an electrophysiological "
        "mechanism (action-potential kinetics) with a structural one (dendritic "
        "spine density), addressing two separately documented HD MSN deficits "
        "through one restored protein.",
        "",
        "**Honest limitation:** the source is a single 2026 preprint, not yet "
        "peer-reviewed. The mechanistic link between mHTT toxicity and SCN4B "
        "transcriptional downregulation is not established -- the preprint "
        "documents the phenotypic rescue, not the upstream causal chain. No "
        "existing small-molecule SCN4B activator exists, so this requires a gene "
        "or mRNA therapy delivery route.",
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
        "SCN4B restoration leads this three-way comparison primarily on the "
        "strength of its bidirectional causal evidence -- loss-of-function and "
        "gain-of-function data pointing the same direction in the same disease "
        "model is uncommon among HD striatal transcriptomic hits, most of which "
        "rest on correlative expression differences alone. Its lower feasibility "
        "score reflects the lack of a small-molecule route relative to the "
        "repurposed comparators (KCC2 modulators, ceftriaxone), which can be "
        "tested sooner but address narrower slices of the excitability/structural "
        "phenotype.",
        "",
        "Recommended next steps:",
        "1. Watch for peer review or journal publication of the Scn4b preprint",
        "2. Look for mechanistic follow-up explaining why mHTT downregulates "
        "SCN4B transcription specifically",
        "3. Evaluate AAV9 striatal biodistribution specificity to minimize "
        "off-target peripheral/cardiac SCN4B overexpression risk",
        "4. Compare relative effect sizes against h102/h125 if a head-to-head or "
        "combination study becomes available",
        "",
        "**Honest assessment:** this hypothesis rests on a single non-peer-"
        "reviewed preprint. It is included because bidirectional causal rescue "
        "data is rare in the HD striatal transcriptomics literature, and because "
        "no other tracked hypothesis addresses voltage-gated sodium channel "
        "subunit restoration -- not because it is closer to the clinic than the "
        "small-molecule comparators.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 114,
        "hypothesis": "h180",
        "date": datetime.utcnow().isoformat(),
        "target": "SCN4B / Navβ4 (voltage-gated sodium channel regulatory beta-4 subunit)",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_114_scn4b_sodium_channel_restoration_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_114_scn4b_sodium_channel_restoration_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #114 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_114_scn4b_sodium_channel_restoration_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
