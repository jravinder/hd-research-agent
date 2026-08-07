"""
Experiment #108 — Trofinetide / IGF-1 Tripeptide for mHTT Ser421 Phosphorylation in HD

Hypothesis h172: Trofinetide (FDA-approved GPE / IGF-1 N-terminal tripeptide analog)
activates IGF-1R/PI3K/Akt signaling → phosphorylates mHTT at Ser421 →
reduces nuclear import, aggregate-seeding fragment generation, and restores
axonal transport in HD medium spiny neurons.

Target: IGF-1R/Akt → pS421-HTT axis
pS421-HTT is a CNS pharmacodynamic biomarker detectable in NHP CSF (biorxiv 2025.07.18.665500)
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Trofinetide (DAYBUE) — FDA-approved GPE analog, oral, CNS-penetrant",
        "drug": "Trofinetide (DAYBUE, NNZ-2566)",
        "rationale": (
            "Trofinetide is a synthetic analog of Gly-Pro-Glu (GPE), the N-terminal tripeptide "
            "of IGF-1. FDA approved it for Rett syndrome (RTT) in March 2023 — a rare CNS "
            "disease with MSN dendritic spine loss and synaptic dysfunction overlapping HD. "
            "It activates Akt and ERK1/2 in neurons without engaging the systemic growth "
            "hormone axis, making it safer than recombinant IGF-1. Akt phosphorylates "
            "huntingtin at Ser421 (PMID 12062094), reducing nuclear mHTT accumulation, "
            "caspase-6 fragment generation, and restoring axonal transport. A July 2025 "
            "preprint (biorxiv 2025.07.18.665500) shows pS421-HTT is pharmacologically "
            "modifiable in HD mice and detectable in NHP CSF — a ready-made biomarker endpoint."
        ),
        "mechanism": (
            "Trofinetide GPE → IGF-1R partial agonism → PI3K → Akt phosphorylation → "
            "Ser421 phosphorylation of mHTT → reduced nuclear import of mHTT "
            "→ reduced caspase-6 N586 fragment → restored kinesin/dynein axonal transport "
            "→ MSN survival and synaptic preservation"
        ),
        "evidence_score": 72,
        "feasibility_score": 68,
        "novelty_score": 85,
        "scoring_notes": [
            "+22: IGF-1/Akt → pS421-mHTT is one of the best-validated neuroprotective PTMs in HD (PMID 12062094, 20943919)",
            "+18: Trofinetide is FDA-approved in a rare CNS disease; safety and manufacturing established",
            "+15: pS421-HTT detectable in NHP CSF (2025 preprint) — pharmacodynamic biomarker for Phase 1/2",
            "+12: Dendritic spine and synaptic dysfunction phenotypes shared between RTT and HD MSNs",
            "+10: Intranasal IGF-1 rescues YAC128 HD mice (Springer Mol Neurobiol 2013) — pathway proven in HD",
            "-10: No HD-specific trofinetide preclinical data yet; RTT and HD are mechanistically distinct",
            "-8: mTOR activation via PI3K/Akt/TSC2 may partially antagonize autophagy (h004 rapamycin tension)",
            "-7: Trofinetide CNS bioavailability at RTT doses may not achieve sufficient brain Akt activation for HD",
            "-5: pS421 rescue is one PTM among many — benefit likely additive rather than disease-modifying alone",
        ],
    },
    {
        "id": "B",
        "name": "Intranasal Recombinant IGF-1 (rhIGF-1) — direct YAC128 efficacy, bypasses BBB",
        "drug": "Intranasal rhIGF-1 / Mecasermin (Increlex)",
        "rationale": (
            "Recombinant human IGF-1 (mecasermin, Increlex) is FDA-approved for IGF-1 deficiency. "
            "Delivered intranasally, it bypasses the blood-brain barrier via olfactory/trigeminal "
            "routes and achieves brain parenchyma concentrations 5-10x higher than systemic "
            "injection (Thorne et al., Mol Psychiatry). Intranasal rhIGF-1 at 50 μg/day "
            "for 8 weeks rescued body weight, rotarod performance, and striatal volume in "
            "YAC128 HD mice (Springer Mol Neurobiol 2013) — providing a direct HD proof-of-concept "
            "for the IGF-1/pS421 pathway. The clinical risk: systemic absorption causes "
            "hypoglycemia, edema, and IGF-1-driven growth at high doses."
        ),
        "mechanism": (
            "Intranasal rhIGF-1 → olfactory epithelium → cribriform plate → olfactory bulb → "
            "striatal projection → IGF-1R binding on MSNs → full PI3K/Akt activation → "
            "maximal pS421-mHTT phosphorylation → neuroprotection"
        ),
        "evidence_score": 80,
        "feasibility_score": 52,
        "novelty_score": 55,
        "scoring_notes": [
            "+30: Direct HD efficacy in YAC128 mice via intranasal route — strongest preclinical HD signal in this hypothesis",
            "+20: Full-length IGF-1 achieves maximum Akt phosphorylation vs partial GPE analog activation",
            "+18: FDA-approved drug (Increlex); intranasal route well-characterized for CNS delivery",
            "+12: pS421 phosphorylation maximally driven by full IGF-1R agonism",
            "-20: Systemic absorption causes hypoglycemia and edema; IGF-1 drives cancer growth signaling risk in long-term HD use",
            "-14: Intranasal delivery consistency variable; rhinitis or nasal pathology limits brain delivery",
            "-8: Mecasermin is an expensive biologic; daily intranasal dosing is burdensome vs oral trofinetide",
            "-8: 'IGF-1 for neurodegeneration' has been explored broadly — the GPE analog approach (trofinetide) is more novelty-capturing",
        ],
    },
    {
        "id": "C",
        "name": "NNZ-2591 (Next-gen cyclic GPE analog, Neuren Phase 2) — improved bioavailability",
        "drug": "NNZ-2591 (Neuren Pharmaceuticals)",
        "rationale": (
            "NNZ-2591 is Neuren's next-generation cyclic GPE analog, designed for improved "
            "chemical stability and CNS bioavailability vs linear trofinetide (NNZ-2566). "
            "Currently in Phase 2 trials for Rett syndrome, Phelan-McDermid syndrome, and "
            "Pitt-Hopkins syndrome — a portfolio of rare CNS diseases with overlapping "
            "synaptic/dendritic pathology. If trofinetide achieves sufficient pS421 "
            "induction at RTT doses, NNZ-2591 may achieve equivalent efficacy at lower "
            "doses with fewer GI side effects. Represents a pipeline-within-a-program "
            "opportunity: Neuren's cyclic GPE IP combined with HD pS421 biomarker "
            "data could justify an investigator-sponsored HD trial."
        ),
        "mechanism": (
            "NNZ-2591 (cyclic GPE) → IGF-1R partial agonism → PI3K/Akt/ERK1/2 → "
            "pS421-mHTT phosphorylation; potentially more durable Akt activation "
            "vs linear GPE due to improved metabolic stability"
        ),
        "evidence_score": 52,
        "feasibility_score": 60,
        "novelty_score": 78,
        "scoring_notes": [
            "+18: Cyclic analog improves on trofinetide stability; directly in Phase 2 rare CNS pipeline",
            "+15: Pitt-Hopkins syndrome model showed dendritic and synaptic rescue in Phase 2 enrolled population",
            "+12: Neuren has HD awareness; their Rett/PMS Phase 2 generates safety data usable for HD IND",
            "+10: Cyclic GPE has longer t1/2 → lower dosing frequency vs BID 6g trofinetide",
            "-18: No published NNZ-2591 data in any HD model — even less evidence than trofinetide",
            "-12: Phase 2 trial not completed; DAYBUE (trofinetide) is the lead compound",
            "-7: Cyclic GPE may have altered receptor binding kinetics vs linear GPE — mechanistic assumption not validated",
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
        "# Experiment #108 — Trofinetide / IGF-1 Tripeptide for mHTT Ser421 Phosphorylation in HD",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h172  ",
        "**Target:** IGF-1R/Akt → pS421-mHTT axis  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "IGF-1 signaling is neuroprotective in Huntington's Disease through a direct mechanism: "
        "Akt kinase (downstream of IGF-1R/PI3K) phosphorylates huntingtin at Ser421, reducing "
        "nuclear accumulation of mHTT, blocking the generation of toxic caspase-6 N586 fragments, "
        "and restoring anterograde/retrograde axonal transport in medium spiny neurons.",
        "",
        "**Key evidence anchor:** A July 2025 preprint (biorxiv 2025.07.18.665500) demonstrated "
        "that pS421-HTT can be modulated pharmacologically in a HD mouse model and is detectable "
        "in nonhuman primate CSF — establishing it as a pharmacodynamic biomarker for clinical trials.",
        "",
        "**The trofinetide opportunity:** Trofinetide (DAYBUE, NNZ-2566) is a synthetic analog of "
        "the N-terminal IGF-1 tripeptide Gly-Pro-Glu (GPE). FDA-approved for Rett syndrome in "
        "March 2023, it activates IGF-1 downstream signaling (Akt, ERK1/2) in neurons without "
        "the systemic growth hormone side effects of recombinant IGF-1. Its approval in a rare "
        "CNS disease with overlapping MSN and synaptic pathology makes it a compelling repurposing "
        "candidate for HD.",
        "",
        "**Key differentiators vs existing tracker entries:**",
        "- h003 (Metformin/AMPK): upstream metabolic switch — pS421 is a direct mHTT PTM downstream of IGF-1R",
        "- h004 (Rapamycin/mTOR): mTOR inhibition reduces protein synthesis and autophagy initiation — IGF-1R/pS421 is a distinct protective PTM axis",
        "- h008 (BDNF/TrkB): TrkB agonism activates MAPK/ERK and PLCγ — IGF-1R primarily signals through PI3K/Akt for the pS421 endpoint",
        "- h164 (PDE5/tadalafil): cGMP/PKG signaling axis — orthogonal to IGF-1R/pS421",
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
        "Trofinetide stands out because it is the only FDA-approved CNS drug that directly "
        "activates the IGF-1R/Akt signaling pathway in neurons via a brain-penetrant small "
        "peptide — the same pathway that phosphorylates huntingtin at Ser421 and reduces "
        "mHTT pathology. The 2025 bioRxiv preprint establishing pS421-HTT as a CSF "
        "pharmacodynamic biomarker in NHP makes a Phase 1/2 trial design feasible: "
        "trofinetide dosing + CSF pS421/total-S421 ratio as primary PD endpoint.",
        "",
        "Recommended next steps:",
        "1. Run trofinetide in R6/2 or zQ175 HD mice to measure pS421-HTT in striatal lysates",
        "2. Establish CSF pS421/total-HTT ratio as pharmacodynamic endpoint at RTT-equivalent doses",
        "3. Contact Acadia/Neuren for investigator-initiated IND; leverage existing RTT safety database",
        "4. Consider combination with h004 (low-dose rapamycin): mTOR inhibition counters the PI3K/Akt-mTOR",
        "   feedback that might reduce autophagy, while preserving the pS421-specific benefit",
        "",
        "**Honest assessment:** The pS421 mechanism is one of several mHTT post-translational "
        "modification strategies. It does not lower mHTT levels or CAG repeat count. The benefit "
        "is palliative/neuroprotective rather than disease-modifying in the same sense as ASO "
        "lowering. However, as an add-on to mHTT-lowering therapies, pS421 induction by "
        "trofinetide could protect surviving MSNs from residual mHTT toxicity.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 108,
        "hypothesis": "h172",
        "date": datetime.utcnow().isoformat(),
        "target": "IGF-1R/Akt → pS421-mHTT",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_108_igf1_ser421_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_108_igf1_ser421_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #108 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report → data/experiment_108_igf1_ser421_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
