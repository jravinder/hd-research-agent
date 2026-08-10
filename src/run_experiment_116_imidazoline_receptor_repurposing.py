"""
Experiment #116 — Imidazoline Receptor Agonists (Moxonidine / Rilmenidine) in HD

Hypothesis h176: Moxonidine and rilmenidine, FDA/EMA-approved I1-preferring
imidazoline receptor agonist antihypertensives, attenuated locomotor,
grip-strength, and learning/memory deficits in a preclinical HD model
(Ageing Research Reviews 2024, PMID 39236858). I2 receptor activation lowers
MAO-B activity, reducing ROS production at its enzymatic source and
improving electron transport chain efficiency -- an upstream node on the
same mitochondrial oxidative-stress axis as h096 (NRF2), h108 (DRP1 fission),
h137 (MFN1/2 fusion), and h138 (MitoQ/SkQ1 direct radical scavenging).

Target: Imidazoline receptors I1 (IRAS/nischarin, neuronal
excitability/apoptosis/neuroinflammation) and I2 (allosteric MAO-B site,
upstream ROS production).
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Imidazoline receptor agonism (h176, moxonidine/rilmenidine repurposing)",
        "drug": "Moxonidine (Physiotens) / Rilmenidine (Tenaxum) -- approved I1-preferring antihypertensives",
        "rationale": (
            "Repurpose two already-approved antihypertensives, engaging an "
            "entirely untracked receptor family (I1/I2 imidazoline receptors) "
            "that acts upstream of mitochondrial ROS production rather than "
            "on fission/fusion machinery or downstream radical scavenging."
        ),
        "mechanism": (
            "I1 agonism (IRAS/nischarin) -> modulated neuronal excitability, "
            "reduced apoptotic signaling and neuroinflammation -> I2 agonism "
            "-> lowered MAO-B activity -> reduced ROS generated as a "
            "byproduct of monoamine catabolism, improved electron transport "
            "chain efficiency -- plus a separate rilmenidine-specific "
            "cAMP-lowering, mTOR-independent autophagy-inducing pathway"
        ),
        "evidence_score": 42,
        "feasibility_score": 62,
        "novelty_score": 58,
        "scoring_notes": [
            "+20: Both compounds are FDA/EMA-approved with decades of human safety and PK data -- unusually strong repurposing profile for an exploratory-stage entry",
            "+15: Engages an entirely untracked receptor family (I1/I2), not a variant of an already-tracked mechanism",
            "+10: Rilmenidine's mTOR-independent autophagy induction is a second, independent mechanism alongside IR engagement",
            "-20: No HD-specific human trial -- evidence is one 2024 preclinical review plus scattered rodent studies, not a coordinated clinical program",
            "-15: Neuroprotective dosing in normotensive HD patients risks symptomatic hypotension; therapeutic window for CNS effect vs. BP effect is uncharacterized",
            "-10: I1/I2 pharmacology specifically in HD striatal neurons (vs. brainstem/cardiovascular tissue) is thinly characterized",
        ],
    },
    {
        "id": "B",
        "name": "MitoQ / SkQ1 direct antioxidant (h138, comparator -- downstream radical scavenging)",
        "drug": "MitoQ (mitoquinone) / SkQ1 -- triphenylphosphonium-conjugated CoQ10 analogues",
        "rationale": (
            "The already-tracked comparator on the same oxidative-stress "
            "axis: scavenging superoxide directly at the inner mitochondrial "
            "membrane after it is produced, rather than reducing ROS "
            "generation at its MAO-B enzymatic source."
        ),
        "mechanism": (
            "TPP+ moiety concentrates the compound in the mitochondrial "
            "matrix -> CoQ10 analogue directly quenches superoxide at "
            "Complex II/IV -> reduced oxidative damage to lipids, proteins, "
            "and mtDNA in HD striatal MSNs"
        ),
        "evidence_score": 58,
        "feasibility_score": 55,
        "novelty_score": 30,
        "scoring_notes": [
            "+15: Direct rodent HD-model efficacy data (rotarod, striatal atrophy, lifespan extension in R6/2), more HD-specific than h176's broader neurodegeneration-model evidence",
            "+10: Mechanism of action (direct radical scavenging) is simpler to attribute than IR agonism's mixed I1/I2/autophagy effects",
            "-20: Acts downstream, after ROS is already produced, rather than reducing production at the MAO-B source the way I2 agonism does",
            "-15: Not an approved drug -- MitoQ is a supplement without regulatory-grade HD trial data, so it lacks h176's decades-of-human-safety-data advantage",
        ],
    },
    {
        "id": "C",
        "name": "NRF2/KEAP1 activation (h096, comparator -- transcriptional antioxidant response)",
        "drug": "Dimethyl fumarate / sulforaphane -- NRF2 pathway activators",
        "rationale": (
            "The already-tracked comparator addressing oxidative stress via "
            "a transcriptional route: upregulating the cell's own antioxidant "
            "gene program rather than acting on a single receptor or "
            "scavenging ROS directly."
        ),
        "mechanism": (
            "KEAP1 inhibition -> NRF2 stabilization and nuclear translocation "
            "-> transcriptional upregulation of glutathione, NQO1, HO-1 and "
            "other antioxidant response element genes -> broad, sustained "
            "cellular antioxidant capacity"
        ),
        "evidence_score": 55,
        "feasibility_score": 60,
        "novelty_score": 20,
        "scoring_notes": [
            "+15: Dimethyl fumarate is already FDA-approved (multiple sclerosis), giving a repurposing profile comparable to h176's",
            "+10: Broad transcriptional program addresses multiple downstream antioxidant genes at once rather than one enzymatic node",
            "-20: Overlaps most heavily of the three comparators with h176's oxidative-stress rationale -- both are indirect/upstream modulators rather than direct scavengers, reducing differentiation",
            "-10: NRF2 pathway is comparatively well-trodden in neurodegeneration research generally, contributing to a lower novelty score than the untracked imidazoline receptor family",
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
        "# Experiment #116 — Imidazoline Receptor Agonists (Moxonidine / Rilmenidine) in HD",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h176  ",
        "**Target:** Imidazoline receptors I1 (IRAS/nischarin) and I2 (allosteric MAO-B site)  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "A November 2024 preclinical overview (Ageing Research Reviews, "
        "PMID 39236858) consolidates evidence that imidazoline receptors "
        "(I1 and I2) are an emerging, largely unexplored neuroprotective "
        "target class in HD. Moxonidine, an I1-preferring agonist already "
        "FDA/EMA-approved for hypertension, significantly attenuated "
        "locomotor activity deficits, grip strength loss, and learning/memory "
        "impairment in a preclinical HD model. I2 receptor activation lowers "
        "MAO-B activity, reducing the ROS byproduct of monoamine catabolism "
        "and improving electron transport chain efficiency.",
        "",
        "**Why this differs from mechanisms already tracked:** h096 (NRF2 "
        "activators), h108 (DRP1 fission inhibitors), h137 (MFN1/2 fusion "
        "activators), and h138 (MitoQ/SkQ1 direct antioxidants) all address "
        "the HD mitochondrial energy-deficit/oxidative-stress axis, but none "
        "act on the I1/I2 imidazoline receptor family, and none reduce ROS "
        "production upstream at its MAO-B enzymatic source the way I2 "
        "agonism does. Rilmenidine's cAMP-lowering, mTOR-independent "
        "autophagy induction is also a distinct angle from h003/h004's "
        "mTOR-dependent autophagy mechanisms.",
        "",
        "**Honest limitation:** evidence is a single 2024 preclinical review "
        "plus scattered primary rodent studies -- there is no coordinated "
        "HD-specific clinical program, and the therapeutic window between "
        "neuroprotective CNS effect and blood-pressure-lowering effect in "
        "normotensive HD patients is uncharacterized.",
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
        "Imidazoline receptor agonism edges out both mitochondrial-oxidative-"
        "stress comparators primarily on feasibility and novelty: moxonidine "
        "and rilmenidine are already-approved drugs with decades of human "
        "safety data, and the I1/I2 receptor family is untouched by any "
        "other tracked hypothesis. MitoQ/SkQ1 (h138) and NRF2 activation "
        "(h096) both outscore it on evidence, since each has more directly "
        "HD-model-specific efficacy data, while h176's evidence rests on a "
        "broader preclinical review rather than a dedicated HD efficacy study.",
        "",
        "Recommended next steps:",
        "1. Look for a dedicated rodent HD-model efficacy study of moxonidine "
        "or rilmenidine (rather than the general preclinical overview) to "
        "strengthen the evidence score",
        "2. Characterize the CNS-effective dose vs. hypotensive dose window "
        "in a normotensive HD model before considering any repurposing trial",
        "3. Test whether rilmenidine's autophagy-inducing effect is additive "
        "with I2-mediated ROS reduction, or whether the two mechanisms "
        "saturate the same downstream benefit",
        "4. Compare head-to-head against MitoQ (h138) and NRF2 activators "
        "(h096) if any HD-specific efficacy data becomes available for either",
        "",
        "**Honest assessment:** this hypothesis is included primarily for its "
        "unusually strong repurposing profile (two approved drugs, decades "
        "of human safety data) and because it opens an entirely untracked "
        "receptor family, not because its HD-specific evidence base is "
        "stronger than the mitochondrial-oxidative-stress hypotheses already "
        "in the tracker.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 116,
        "hypothesis": "h176",
        "date": datetime.utcnow().isoformat(),
        "target": "Imidazoline receptors I1 (IRAS/nischarin) and I2 (allosteric MAO-B site)",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_116_imidazoline_receptor_repurposing_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_116_imidazoline_receptor_repurposing_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #116 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_116_imidazoline_receptor_repurposing_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
