"""
Experiment #110 — Wild-Type C9orf72 → Stat1 → Isg15 Proteasomal Axis in HD

Hypothesis h174: A 2026 Neurotherapeutics paper (PMID 42562736) reports that
wild-type C9orf72 (not the repeat-expanded, loss-of-function form implicated in
ALS/FTD) drives Stat1-dependent Isg15 induction, which ISGylates ubiquitin-
proteasome system components and impairs clearance of mutant Huntingtin (mHTT),
promoting aggregate accumulation.

Target: C9orf72 → Stat1 → Isg15 → proteasome ISGylation axis
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Fludarabine — repurposed direct STAT1 inhibitor",
        "drug": "Fludarabine (2-fluoro-ara-AMP, FDA-approved oncology drug, Frank et al. 1999 Nat Med)",
        "rationale": (
            "Fludarabine blocks STAT1 expression and phosphorylation at sub-cytotoxic "
            "concentrations, independent of its antimetabolite chemotherapy mechanism. "
            "If wt-C9orf72-driven Stat1 activation is upstream of the pathogenic Isg15 "
            "induction reported in PMID 42562736, STAT1 blockade is the most direct "
            "existing pharmacological entry point into this axis, even without an "
            "ISGylation-specific tool compound."
        ),
        "mechanism": (
            "Fludarabine → reduced STAT1 protein level and Tyr701 phosphorylation → "
            "reduced Stat1-dependent Isg15 transcription → less ISGylation of proteasome "
            "subunits (hypothesized) → restored 26S proteasome mHTT clearance capacity"
        ),
        "evidence_score": 35,
        "feasibility_score": 40,
        "novelty_score": 60,
        "scoring_notes": [
            "+15: FDA-approved compound with an established direct (non-JAK) STAT1 inhibition mechanism (Frank 1999)",
            "+10: STAT1 sits directly upstream of Isg15 in the exact axis reported in PMID 42562736",
            "-20: No HD or proteasome-ISGylation data for fludarabine exists — extrapolated from oncology/immunology pharmacology only",
            "-18: Known myelosuppression and neurotoxicity at oncology dosing; a chronic CNS-safe HD dosing regimen is unestablished",
            "-10: STAT1 has broad transcriptional roles beyond Isg15 — off-target immune suppression is a real concern for chronic dosing",
        ],
    },
    {
        "id": "B",
        "name": "Nifuroxazide — repurposed dual STAT1/STAT3 inhibitor",
        "drug": "Nifuroxazide (FDA/EMA-approved antidiarrheal, Nelson et al. 2008 Mol Cancer Ther)",
        "rationale": (
            "Nifuroxazide blocks JAK-independent STAT1 and STAT3 tyrosine phosphorylation "
            "and has a substantially better long-term tolerability profile than fludarabine "
            "(decades of use as an over-the-counter antidiarrheal in some markets). It has "
            "also been explored preclinically in neuroinflammation contexts, giving it more "
            "CNS-relevant precedent than fludarabine despite weaker STAT1 selectivity."
        ),
        "mechanism": (
            "Nifuroxazide → inhibits STAT1/STAT3 tyrosine phosphorylation → reduced "
            "Stat1-dependent Isg15 transcription → hypothesized reduction in proteasome "
            "ISGylation and improved mHTT clearance"
        ),
        "evidence_score": 32,
        "feasibility_score": 55,
        "novelty_score": 55,
        "scoring_notes": [
            "+15: Favorable chronic tolerability profile vs fludarabine (approved for long-term OTC use in some markets)",
            "+12: Prior preclinical use in neuroinflammation/neurodegeneration models gives some CNS-context precedent",
            "-18: Dual STAT1/STAT3 action is less selective for this specific axis than a STAT1-only tool would be",
            "-15: No HD, C9orf72, or ISGylation data exists for nifuroxazide — fully extrapolated",
            "-12: Brain penetrance and CNS pharmacokinetics are not well characterized in public literature",
        ],
    },
    {
        "id": "C",
        "name": "USP18 / ISGylation pathway — target validation only, no compound",
        "drug": "None — undrugged target, flagged for future tool-compound development",
        "rationale": (
            "The most mechanistically precise intervention point is the ISGylation step "
            "itself: USP18 (UBP43) is the principal deconjugating protease that removes "
            "ISG15 from substrate proteins, and HERC5/UBE1L are the conjugating machinery "
            "upstream. Enhancing USP18 deISGylase activity, or blocking HERC5/UBE1L "
            "conjugation, would act directly on proteasome ISGylation rather than through "
            "broad STAT1 transcriptional inhibition. No small-molecule modulator of USP18, "
            "HERC5, or UBE1L has advanced beyond research-tool status for any indication, "
            "so this strategy is included as an honest flag of the most target-precise "
            "option, not a tractable near-term candidate."
        ),
        "mechanism": (
            "Hypothetical USP18 activator or HERC5/UBE1L inhibitor → reduced/reversed "
            "ISGylation of proteasome subunits → direct restoration of 26S proteasome "
            "activity, independent of upstream STAT1 transcriptional effects"
        ),
        "evidence_score": 20,
        "feasibility_score": 15,
        "novelty_score": 85,
        "scoring_notes": [
            "+20: Most mechanistically direct point of intervention in the reported axis (acts on the modification itself, not an upstream transcription factor)",
            "+15: Avoids the broad off-target transcriptional effects of STAT1 inhibition",
            "-30: No USP18, HERC5, or UBE1L-directed compound exists beyond a research tool for any disease, let alone HD",
            "-25: Feasibility is essentially zero on a near-term horizon — would require a full drug-discovery campaign from scratch",
            "-10: Whether enhancing (vs. inhibiting) USP18/deISGylase activity is the correct therapeutic direction cannot be confirmed from the truncated source abstract available to this pipeline run",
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
        "# Experiment #110 — Wild-Type C9orf72 → Stat1 → Isg15 Proteasomal Axis in HD",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h174  ",
        "**Target:** C9orf72 → Stat1 → Isg15 → proteasome ISGylation axis  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "A Neurotherapeutics paper published August 2026 (Chan, Tung, Chang; PMID "
        "42562736) reports that wild-type C9orf72 (wt-C9orf72) drives proteasomal "
        "dysfunction and mutant Huntingtin (mHTT) aggregate accumulation via a "
        "Stat1-Isg15 axis in HD. C9orf72 is best known as an ALS/FTD gene through its "
        "repeat expansion / loss-of-function mechanism — this paper reports the opposite "
        "direction for HD: normal wt-C9orf72 signaling itself appears to drive the "
        "pathogenic axis, transcriptionally activating Stat1, which induces Isg15. "
        "ISG15 is a ubiquitin-like modifier that can be covalently conjugated onto "
        "target proteins (ISGylation); the proposed mechanism is that ISGylation of "
        "ubiquitin-proteasome system components impairs 26S proteasome-mediated "
        "clearance of misfolded mHTT.",
        "",
        "**Why this differs from mechanisms already tracked:** STAT1 already appears "
        "in this tracker as a secondary neuroinflammatory target in h095 (JAK2/STAT3 "
        "inhibitors that also block the IFN-γ/JAK1/STAT1 arm in astrocytes/microglia) "
        "and ISG15 appears in h131 (cGAS-STING pathway) only as a downstream type-I "
        "interferon transcriptional readout. h174 is mechanistically distinct from both: "
        "it describes a cell-autonomous neuronal proteostasis mechanism (ISGylation "
        "degrading proteasome function directly) rather than glia-to-neuron "
        "neuroinflammatory signaling.",
        "",
        "**Honest limitation:** this pipeline run had no network access to retrieve the "
        "full paper text — the cached abstract available was truncated mid-sentence. "
        "Effect sizes, the experimental model (cell line vs. animal), and whether "
        "modulating Stat1/Isg15 actually rescues (rather than merely correlates with) "
        "proteasomal dysfunction could not be independently verified before this entry "
        "was added. It is included as an exploratory, early-stage hypothesis on that basis.",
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
        "Nifuroxazide edges out fludarabine on composite score mainly on feasibility "
        "(better long-term tolerability profile) rather than on stronger mechanistic "
        "evidence — neither compound has any HD-specific data. All three strategies "
        "score modest on evidence (20-35/100) relative to hypotheses elsewhere in this "
        "tracker, reflecting that this entire axis rests on a single, partially-read "
        "2026 publication.",
        "",
        "Recommended next steps:",
        "1. Retrieve the full text of PMID 42562736 (this pipeline run could not reach "
        "PubMed) to confirm the direction of effect and experimental model",
        "2. Check whether the paper itself tests any pharmacological intervention "
        "(STAT1 inhibitor, ISG15 knockdown) rather than only observational C9orf72 "
        "manipulation",
        "3. If confirmed, weigh nifuroxazide's tolerability advantage against "
        "fludarabine's more directly characterized STAT1 mechanism for any future "
        "preclinical follow-up",
        "4. Track whether any USP18/HERC5/ISGylation-directed tool compound emerges "
        "from other disease areas (e.g., autoimmune or antiviral research) that could "
        "be repurposed for HD proteostasis testing",
        "",
        "**Honest assessment:** this is the earliest-stage hypothesis in this tracker "
        "batch. It is included because the wt-C9orf72-as-driver framing is a genuinely "
        "novel angle distinct from the ALS/FTD C9orf72 literature, not because any "
        "candidate here is close to actionable. No claim is made that fludarabine or "
        "nifuroxazide will work in HD — they are flagged only as the nearest existing "
        "pharmacological probes of the upstream node.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 110,
        "hypothesis": "h174",
        "date": datetime.utcnow().isoformat(),
        "target": "C9orf72 -> Stat1 -> Isg15 -> proteasome ISGylation axis",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_110_c9orf72_stat1_isg15_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_110_c9orf72_stat1_isg15_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #110 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_110_c9orf72_stat1_isg15_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
