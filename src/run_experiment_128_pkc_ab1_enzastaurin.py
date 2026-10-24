"""
Experiment #128 -- PKC-α/β1 Inhibitors (Enzastaurin): A Direct Huntingtin-
Interacting Kinase Target With Cancer-Trial-Only Human Data

Hypothesis h074: PKC-α/β1 inhibitors, an uncovered hypothesis with no
dedicated experiment, target a kinase-huntingtin interaction axis identified
by a kinase inhibitor library screen in human HD iPSC-derived striatal
neurons (Jiang et al., bioRxiv Sep 2025). PKC-α and PKC-β1 physically
interact with and colocalize with huntingtin, are elevated in HD cells and
HD brain tissue, and their knockdown is neuroprotective. The lead screen
hit GO6976 has no human data; the clinical-translation candidate,
Enzastaurin (LY317615, Eli Lilly), reached Phase 2/3 trials for glioblastoma
and DLBCL but was never approved.

Target: aberrant kinase signaling at the huntingtin protein interaction
interface -- PKC-α/β1 direct binding to huntingtin (h074), CaMKIIθ
Ca2+-calmodulin-driven NMDA excitotoxicity (h094), and BTK-mediated
microglial neuroinflammatory signaling (h166) -- three distinct kinase
nodes implicated in HD MSN vulnerability, none of which had been scored
against each other on evidence, feasibility, and novelty grounds.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "PKC-α/β1 inhibitors -- direct huntingtin-kinase interaction, human HD iPSC screen hit (h074)",
        "drug": "Enzastaurin (LY317615, Eli Lilly) -- oral, PKCβ-selective, CNS-penetrant; lead screen hit GO6976 (PKC-α/β1, IC50 2.3/6.2 nM) has no human data",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment and the "
            "most direct target-validation data of the three: a kinase "
            "inhibitor library screen in human HD iPSC-derived striatal "
            "neurons (Jiang et al., bioRxiv Sep 2025) found PKC-α and "
            "PKC-β1 physically interact with and colocalize with "
            "huntingtin, are elevated in HD cells and HD brain tissue, and "
            "that knockdown of either isoform is neuroprotective. No other "
            "kinase hypothesis in the tracker has this level of direct "
            "huntingtin-interaction evidence in a disease-relevant human "
            "cell model."
        ),
        "mechanism": (
            "PKC-α/β1 physically bind huntingtin and drive downstream "
            "toxicity in HD striatal neurons; GO6976 selectively inhibits "
            "both isoforms (IC50 2.3 nM / 6.2 nM), and Enzastaurin -- a "
            "PKCβ-selective analog that reached Phase 2/3 oncology trials "
            "-- provides a drug-like, CNS-penetrant repurposing route to "
            "the same target, distinct from CaMKIIθ's NMDA-excitotoxicity "
            "axis (h094) and BTK's microglial inflammatory axis (h166)"
        ),
        "evidence_score": 46,
        "feasibility_score": 58,
        "novelty_score": 62,
        "scoring_notes": [
            "+20: Only strategy of the three with a target identified by direct physical interaction with huntingtin itself, validated in human HD iPSC-derived striatal neurons rather than a downstream inflammatory or excitotoxic proxy",
            "+14: Enzastaurin reached Phase 2/3 human trials (glioblastoma, DLBCL) with established oral dosing and CNS-penetration data, giving GO6976's mechanism a drug-like translation path",
            "+10: Highest novelty of the three -- no existing tracker entry addresses the PKC-α/β1-huntingtin interaction axis before this hypothesis",
            "-18: Enzastaurin's Phase 3 DLBCL trial (PRELUDE) did not meet its primary endpoint and the compound was never approved for any indication",
            "-14: Zero neurodegeneration-specific or CNS-disease human data -- every human data point comes from cancer trials",
        ],
    },
    {
        "id": "B",
        "name": "BTK inhibitors -- microglial neuroinflammation, EMA-approved for a CNS neurodegenerative disease (h166, comparator)",
        "drug": "Tolebrutinib (SAR442168, Sanofi; EMA-approved PPMS 2025) / Ibrutinib (Imbruvica, FDA-approved) -- oral, CNS-penetrant BTK inhibitors",
        "rationale": (
            "The already-tracked comparator with the deepest disease-"
            "relevant regulatory approval of the three: Tolebrutinib is "
            "EMA-approved specifically for primary progressive multiple "
            "sclerosis, a progressive CNS neurodegenerative disease -- not "
            "cancer -- with safety data in over 3,000 MS patients and "
            "confirmed CSF exposure exceeding IC90 in non-human primate "
            "studies (Experiment #106)."
        ),
        "mechanism": (
            "BTK integrates TLR4/FcγR/complement signaling in CNS "
            "microglia to drive NF-κB-mediated pro-inflammatory cytokine "
            "release -- an inflammatory-cascade node downstream of, and "
            "mechanistically distinct from, PKC-α/β1's direct physical "
            "binding to huntingtin in neurons and CaMKIIθ's neuronal "
            "Ca2+-calmodulin excitotoxicity signaling"
        ),
        "evidence_score": 58,
        "feasibility_score": 70,
        "novelty_score": 30,
        "scoring_notes": [
            "+24: Only strategy of the three with a regulatory approval (EMA, Tolebrutinib) specifically for a progressive CNS neurodegenerative disease rather than cancer or no approval at all",
            "+16: Safety data in a large, disease-relevant human population (n>3,000 MS patients) plus confirmed CSF target engagement in NHP studies",
            "+8: A second FDA-approved BTK inhibitor (Ibrutinib) with established CNS-lymphoma penetration data provides a fallback repurposing route",
            "-16: Acts on a downstream microglial inflammatory node rather than the direct huntingtin-protein interaction PKC-α/β1 engages, so is mechanistically one step removed from primary neuronal toxicity",
            "-14: Lowest novelty of the three -- already scored on its own merits as the primary hypothesis of Experiment #106",
        ],
    },
    {
        "id": "C",
        "name": "CaMKIIθ inhibitors -- Ca2+-calmodulin-driven NMDA excitotoxicity (h094, comparator)",
        "drug": "KN-93 -- tool-compound CaMKII inhibitor, no human trial data of any kind, isoform-selective analogues undeveloped",
        "rationale": (
            "The already-tracked comparator engaging the third distinct "
            "kinase node in HD MSN vulnerability: CaMKIIθ (CAMK2T), the "
            "dominant CaMKII isoform in striatal MSNs, is constitutively "
            "activated via dysregulated Thr286/287 autophosphorylation in "
            "HD, driving NMDA-receptor-mediated excitotoxicity and "
            "dendritic spine loss -- referenced as a kinase-target "
            "comparator in Experiment #65's kinase-landscape survey."
        ),
        "mechanism": (
            "CaMKIIθ autophosphorylation dysregulation amplifies NMDA "
            "excitotoxic calcium signaling in MSN dendritic spines -- a "
            "neuronal excitotoxicity axis parallel to, but distinct from, "
            "PKC-α/β1's direct huntingtin binding and BTK's microglial "
            "inflammatory signaling"
        ),
        "evidence_score": 32,
        "feasibility_score": 30,
        "novelty_score": 48,
        "scoring_notes": [
            "+14: Well-characterized biochemical dysregulation (Thr286/287 autophosphorylation) directly demonstrated in HD MSN models",
            "+10: Addresses a third, non-redundant kinase node (Ca2+-calmodulin excitotoxicity) distinct from both PKC-huntingtin binding and BTK-microglial signaling",
            "-20: No human trial data or approved compound of any kind -- KN-93 remains a research tool compound with known off-target CaV channel effects that confound clean target engagement",
            "-14: No isoform-selective clinical-stage analogue exists, unlike PKC-α/β1 (Enzastaurin) or BTK (Tolebrutinib/Ibrutinib), leaving no near-term repurposing path",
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
        "# Experiment #128 — PKC-α/β1 Inhibitors (Enzastaurin): A Direct Huntingtin-Interacting Kinase Target With Cancer-Trial-Only Human Data",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h074  ",
        "**Target:** Aberrant kinase signaling at the huntingtin protein interaction interface — PKC-α/β1 direct huntingtin binding, CaMKIIθ NMDA-excitotoxicity signaling, and BTK microglial inflammatory signaling as three distinct kinase nodes in HD MSN vulnerability  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "PKC-α/β1 inhibitors are the tracked hypothesis with no dedicated "
        "experiment that carries the most direct target-validation "
        "evidence of any uncovered kinase candidate: a kinase inhibitor "
        "library screen in human HD iPSC-derived striatal neurons (Jiang "
        "et al., bioRxiv Sep 2025) found that PKC-α and PKC-β1 physically "
        "interact with and colocalize with huntingtin, that both isoforms "
        "are elevated in HD cells and HD brain tissue, and that knockdown "
        "of either is neuroprotective. The lead screen hit, GO6976, has no "
        "human data at all; the clinical-translation candidate, "
        "Enzastaurin, reached Phase 2/3 trials in glioblastoma and DLBCL "
        "but was never approved for any indication.",
        "",
        "**Why this differs from mechanisms already tracked:** h094 "
        "(CaMKIIθ inhibitors, referenced as a kinase-landscape comparator "
        "in Experiment #65) and h166 (BTK inhibitors, primary hypothesis "
        "of Experiment #106) both engage kinase signaling implicated in HD "
        "MSN vulnerability, but at different nodes — CaMKIIθ drives "
        "downstream NMDA excitotoxicity in neurons, and BTK drives "
        "microglial neuroinflammation, while PKC-α/β1 is the only one of "
        "the three shown to physically bind huntingtin itself. This is "
        "the first experiment to score all three kinase-target strategies "
        "directly against each other on evidence, feasibility, and "
        "novelty grounds.",
        "",
        "**Honest limitation:** PKC-α/β1 has the most direct target-"
        "validation evidence of the three (physical huntingtin binding, "
        "confirmed in human HD iPSC-derived neurons), but its only human "
        "data comes from cancer trials that failed to meet their primary "
        "endpoints and never led to approval — a materially weaker human "
        "evidence base than Tolebrutinib's EMA approval for a genuine CNS "
        "neurodegenerative indication.",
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
        "BTK inhibitors (h166) score highest here on the strength of "
        "Tolebrutinib's EMA approval for primary progressive MS — the "
        "only strategy of the three backed by a regulatory approval in a "
        "genuine CNS neurodegenerative disease rather than cancer or no "
        "approval at all, plus safety data in over 3,000 MS patients and "
        "confirmed CSF target engagement. PKC-α/β1 inhibitors (h074) "
        "score a close second: they have the most direct target-"
        "validation evidence of the three — physical huntingtin binding "
        "confirmed in human HD iPSC-derived striatal neurons — but pay "
        "for Enzastaurin's failed Phase 3 oncology trial and complete "
        "absence of CNS-disease-specific human data. CaMKIIθ inhibitors "
        "(h094) rank lowest, held back by having no human trial data or "
        "clinical-stage compound of any kind, despite addressing a "
        "well-characterized excitotoxicity mechanism.",
        "",
        "Recommended next steps:",
        "1. Prioritize confirming PKC-α/β1-huntingtin binding in a second "
        "independent human HD model (e.g. post-mortem striatal tissue) "
        "given the strength of the iPSC screen finding, before committing "
        "to Enzastaurin repurposing",
        "2. Test Enzastaurin in HD mouse models directly — its Phase 2/3 "
        "oncology failure was on efficacy in cancer, not on CNS safety or "
        "tolerability, so the repurposing safety case remains largely "
        "intact",
        "3. Given BTK (microglial inflammation) and PKC-α/β1 (direct "
        "neuronal huntingtin binding) act on non-overlapping cell "
        "compartments and mechanisms, a combination study is a natural "
        "next step rather than treating them as competing candidates",
        "4. Treat GO6976 and KN-93 as tool compounds for further target "
        "validation rather than near-term clinical candidates, given "
        "neither has any human trial history",
        "",
        "**Honest assessment:** the ranking here reflects regulatory and "
        "trial-scale human evidence more than mechanistic directness — "
        "PKC-α/β1 has the strongest direct target-validation biology of "
        "the three (confirmed huntingtin binding in human HD neurons) but "
        "the weakest clinically relevant human data, while BTK inhibitors "
        "have the opposite trade-off. None of the three has demonstrated "
        "efficacy in HD patients; this scoring reflects translational "
        "readiness, not proven disease-modifying benefit.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 128,
        "hypothesis": "h074",
        "date": datetime.utcnow().isoformat(),
        "target": "Aberrant kinase signaling at the huntingtin protein interaction interface — PKC-α/β1 direct huntingtin binding, CaMKIIθ NMDA-excitotoxicity signaling, and BTK microglial inflammatory signaling",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_128_pkc_ab1_enzastaurin_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_128_pkc_ab1_enzastaurin_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #128 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_128_pkc_ab1_enzastaurin_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
