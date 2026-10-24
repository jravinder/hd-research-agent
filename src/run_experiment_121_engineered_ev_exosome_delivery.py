"""
Experiment #121 -- Engineered Extracellular Vesicles (EVs) / Exosomes as an
HD Blood-Brain-Barrier Delivery Platform

Hypothesis h060: Engineered EVs/exosomes as a BBB-crossing delivery
platform for HD therapeutic cargo (siRNA/mHTT-lowering payloads, BDNF,
neuroprotective factors), supported by an active recruiting clinical
trial ("Extracellular Vesicles for HD"). It is the highest-status
("in_trials") tracked hypothesis with no dedicated experiment.

Target: BBB-crossing nanoparticle delivery platform carrying siRNA/mHTT,
BDNF, or other neuroprotective cargo to striatal neurons.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Engineered EV/exosome delivery platform (h060)",
        "drug": "Engineered extracellular vesicles / exosomes -- BBB-crossing nanoparticle carrier, tested in an active recruiting HD clinical trial",
        "rationale": (
            "An active recruiting clinical trial ('Extracellular "
            "Vesicles for HD') confirms the field is testing EVs as an "
            "HD therapeutic modality. EVs are 50-150 nm lipid-bilayer "
            "particles that cross the BBB via endocytosis, and can be "
            "loaded with siRNA targeting mHTT, BDNF mRNA, or "
            "neuroprotective miRNAs -- or used unloaded as biological "
            "decoys to sequester secreted extracellular mHTT."
        ),
        "mechanism": (
            "Cell-derived EV isolation/engineering -> cargo loading "
            "(siHTT, BDNF mRNA, or neuroprotective miRNA) -> systemic or "
            "intranasal administration -> BBB crossing via endocytosis "
            "-> striatal cargo release, OR unloaded EVs acting as "
            "passive decoys binding secreted extracellular mHTT before "
            "it seeds new cells"
        ),
        "evidence_score": 55,
        "feasibility_score": 60,
        "novelty_score": 68,
        "scoring_notes": [
            "+20: Active recruiting clinical trial confirms the platform is already in human testing, not purely preclinical",
            "+15: Natural BBB crossing solves the primary CNS delivery bottleneck that limits ASOs (h014, h026, h032) and siRNA (h056) to invasive intrathecal dosing",
            "+15: No viral vector required -- avoids AAV seroprevalence exclusion and packaging-capacity limits that constrain h033/h034",
            "+10: Mesenchymal stem cell-derived EVs are immunologically well-tolerated with no anti-DNA/anti-capsid immune response risk",
            "-25: Cargo loading efficiency is low and difficult to standardize -- therapeutic dose per EV is poorly controlled compared to defined-stoichiometry ASO/siRNA dosing",
            "-15: Brain-region targeting specificity is unresolved -- most engineered EVs distribute broadly rather than concentrating in striatum",
            "-10: Clinical-scale EV manufacturing is expensive and not yet standardized across GMP facilities",
            "-10: The recruiting trial's cargo and primary endpoint are not fully disclosed -- it may be a diagnostic/biomarker study rather than a therapeutic one",
        ],
    },
    {
        "id": "B",
        "name": "ALN-HTT02 siRNA/RNAi via intrathecal dosing (h056, comparator)",
        "drug": "ALN-HTT02 (Alnylam siRNA/RNAi therapy) -- double-stranded siRNA loading RISC for HTT mRNA cleavage",
        "rationale": (
            "The already-tracked comparator addressing the same "
            "mHTT-lowering payload class (siRNA against HTT mRNA) but "
            "delivered by conventional intrathecal dosing rather than an "
            "EV carrier -- Phase 1, recruiting since Oct 2024, 66 "
            "patients (NCT06585449)."
        ),
        "mechanism": (
            "Intrathecal siRNA injection -> CNS distribution via CSF "
            "-> RISC loading -> catalytic, sequence-specific HTT mRNA "
            "cleavage, independent of any EV-based BBB-crossing "
            "mechanism"
        ),
        "evidence_score": 62,
        "feasibility_score": 55,
        "novelty_score": 40,
        "scoring_notes": [
            "+20: Defined, standardized siRNA dosing with a conventional, well-characterized delivery route (intrathecal) already used by tominersen and other ASOs",
            "+10: RISC-mediated catalytic cleavage gives durable knockdown per dose compared to single-turnover ASO mechanisms",
            "-20: Intrathecal dosing is invasive and requires repeat lumbar punctures, unlike the systemic/intranasal administration EVs could enable",
            "-15: Delivery is confined to CSF-accessible regions -- does not solve the deep-parenchymal, striatum-specific distribution problem EVs aim to address",
        ],
    },
    {
        "id": "C",
        "name": "BDNF-TrkB pathway activation without a delivery platform (h037, comparator)",
        "drug": "BDNF-TrkB pathway activators (7,8-DHF, LM22A-4, Smarca4/BAF complex modulators)",
        "rationale": (
            "The already-tracked comparator addressing one of the same "
            "candidate EV cargo payloads (BDNF pathway support) but as "
            "a small-molecule/oral intervention requiring no delivery "
            "platform, carrier engineering, or manufacturing at all."
        ),
        "mechanism": (
            "Oral small-molecule TrkB agonism or BAF-complex-mediated "
            "BDNF transcriptional activation -> elevated trophic "
            "signaling in surviving striatal neurons, with no carrier "
            "engineering, no cargo-loading step, and no BBB-crossing "
            "platform dependency"
        ),
        "evidence_score": 48,
        "feasibility_score": 78,
        "novelty_score": 28,
        "scoring_notes": [
            "+25: Conventional oral small-molecule route -- no platform manufacturing, no cargo loading, no novel carrier regulatory pathway to establish",
            "-20: Cannot deliver siRNA/mHTT-lowering cargo at all -- addresses only the trophic-support use case, not the mHTT-lowering or decoy-sequestration mechanisms EVs could enable",
            "-15: BBB penetration and sustained TrkB activation at a therapeutic window remain open pharmacological challenges for this class independent of any delivery innovation",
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
        "# Experiment #121 — Engineered Extracellular Vesicles (EVs) / Exosomes as an HD Delivery Platform",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h060  ",
        "**Target:** BBB-crossing nanoparticle delivery platform carrying siRNA/mHTT, BDNF, or other neuroprotective cargo to striatal neurons  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "An active recruiting clinical trial, 'Extracellular Vesicles "
        "for HD', confirms the field is already testing engineered EVs "
        "as an HD therapeutic delivery modality. EVs are naturally "
        "occurring 50-150 nm lipid-bilayer particles that cross the "
        "blood-brain barrier via endocytosis -- a route that could "
        "solve the CNS delivery bottleneck limiting every ASO and "
        "siRNA therapy in the tracker to invasive intrathecal dosing. "
        "It is the tracked hypothesis with the most clinically advanced "
        "status ('in_trials') that had no dedicated experiment before "
        "this run.",
        "",
        "**Why this differs from mechanisms already tracked:** h056 "
        "(ALN-HTT02) targets the same mHTT-lowering payload class "
        "(siRNA) but through conventional intrathecal dosing, not an "
        "EV carrier -- it says nothing about how to reach the striatum "
        "without repeat lumbar punctures. h037 (BDNF-TrkB activators) "
        "addresses one candidate EV cargo (trophic support) but as an "
        "oral small molecule requiring no delivery platform at all. "
        "h060 is the only tracked hypothesis proposing a general-purpose "
        "BBB-crossing carrier that could, in principle, deliver either "
        "payload class -- or act as a passive decoy for secreted "
        "extracellular mHTT with no genetic cargo at all.",
        "",
        "**Honest limitation:** cargo loading efficiency for engineered "
        "EVs is low and poorly standardized, brain-region targeting "
        "specificity is an open problem (most EVs distribute broadly "
        "rather than concentrating in striatum), and clinical-scale "
        "manufacturing is expensive and non-standardized. The recruiting "
        "trial's actual cargo and primary endpoint are not fully "
        "disclosed in public trial data, so it may prove to be a "
        "diagnostic/biomarker study rather than a therapeutic one.",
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
        "Engineered EVs/exosomes (h060) score highest primarily on "
        "solving the CNS delivery bottleneck non-invasively -- a "
        "platform-level advantage no single-payload comparator can "
        "match -- while losing significant points on unstandardized "
        "cargo loading and unresolved brain-targeting specificity. "
        "ALN-HTT02 (h056) offers a more defined, dosable siRNA payload "
        "but remains bound to invasive intrathecal delivery. BDNF-TrkB "
        "activators (h037) are the most feasible near-term option by "
        "avoiding any delivery-platform dependency, but cannot carry a "
        "genetic mHTT-lowering payload at all.",
        "",
        "Recommended next steps:",
        "1. Track the 'Extracellular Vesicles for HD' recruiting trial "
        "for disclosed cargo composition and primary endpoints as it "
        "progresses",
        "2. Compare EV-delivered siHTT efficacy against ALN-HTT02's "
        "intrathecal dosing once both report human pharmacodynamic data",
        "3. Evaluate whether unloaded EVs functioning as passive mHTT "
        "decoys (per the extracellular mHTT finding, h016) could serve "
        "as a lower-risk first-in-class readout ahead of loaded-cargo "
        "trials",
        "4. Watch for standardization progress in clinical-scale EV "
        "manufacturing, the single biggest practical barrier to broader "
        "adoption of this platform",
        "",
        "**Honest assessment:** this hypothesis ranks highest here on "
        "platform-level potential and being the only route so far shown "
        "to be BBB-crossing and non-invasive, not on demonstrated "
        "clinical efficacy -- the recruiting trial's design and cargo "
        "are not yet public, and EV-based CNS delivery for HD remains "
        "unproven in humans.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 121,
        "hypothesis": "h060",
        "date": datetime.utcnow().isoformat(),
        "target": "BBB-crossing nanoparticle delivery platform carrying siRNA/mHTT, BDNF, or other neuroprotective cargo to striatal neurons",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_121_engineered_ev_exosome_delivery_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_121_engineered_ev_exosome_delivery_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #121 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_121_engineered_ev_exosome_delivery_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
