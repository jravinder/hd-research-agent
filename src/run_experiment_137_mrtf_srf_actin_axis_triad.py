"""
Experiment #137 -- Three Rho-GTPase/Actin-Cytoskeleton Strategies for HD
Striatal Neurons: MRTF/SRF Transcriptional Restoration vs. ROCK Inhibition
vs. WASH/Arp2/3 Endosomal Actin Nucleation

Hypothesis h156: MKL2/MRTFB-SRF axis restoration via Rho GTPase activation
(CNF1 / LPA receptor agonists), an uncovered hypothesis with no dedicated
experiment, completes a three-way comparison of mechanistically distinct
interventions on the actin cytoskeleton in HD striatal neurons. ROCK1/2
inhibition (h100, Fasudil/belumosudil) and WASH/Arp2/3 endosomal actin
nucleation (h099) each already have a dedicated primary experiment
(#39 and #38 respectively), but neither has been scored directly
alongside h156's transcriptional-restoration angle before.

Target: mHTT-driven actin cytoskeleton dysregulation in HD striatal medium
spiny neurons (MSNs) -- h156's MKL2/MRTFB-SRF transcriptional coactivator
release via Rho GTPase activation (pro-polymerization, restoring a
neuroprotective transcriptional program), h100's ROCK1/2 inhibition
(anti-contractility, the opposite direction on the same RhoA axis), and
h099's WASH/Arp2/3-driven endosomal actin nucleation (a structurally
separate branched-actin process governing microautophagy, not
transcription or contractility) -- three biochemically distinct actin-
pathway interventions, never scored head-to-head until now.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "MKL2/MRTFB-SRF transcriptional restoration via Rho GTPase activation (h156)",
        "drug": "CNF1 (Cytotoxic Necrotizing Factor 1) / LPAR1-3 agonists (no clinical candidate identified)",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment: the "
            "tracker's actin-pathway family already includes ROCK1/2 "
            "inhibition (h100, primary subject of Experiment #39) and "
            "WASH/Arp2/3 endosomal nucleation (h099, primary subject of "
            "Experiment #38), but MKL2/MRTFB-SRF transcriptional release -- "
            "the only strategy of the three that acts by restoring lost "
            "gene expression rather than modulating cytoskeletal mechanics "
            "or vesicular trafficking directly -- had never been scored."
        ),
        "mechanism": (
            "mHTT's proline-rich domain (PRD) disrupts actin cytoskeleton "
            "dynamics -> elevated monomeric G-actin sequesters MKL2/MRTFB "
            "in the cytoplasm via its RPEL motifs -> loss of nuclear "
            "MRTFB-SRF coactivation silences MSN identity genes (Penk, "
            "Drd1/2, Arc) -> Preprint DOI 10.64898/2026.07.23.740298 (July "
            "2026) showed restoring MKL2/MRTFB expression directly rescued "
            "HD neuronal phenotypes in organoids and neurons, and "
            "identified CNF1 (a bacterial Rho GTPase deamidase) and LPA "
            "receptor agonists as pharmacological routes to drive Rho -> "
            "mDia formin-mediated F-actin polymerization -> MRTFB nuclear "
            "release -> SRF target gene restoration -> mechanistically this "
            "is the only one of the three strategies that terminates in a "
            "transcriptional readout rather than a structural or "
            "trafficking one, and it deliberately moves the G/F-actin "
            "balance in the OPPOSITE direction from ROCK inhibition (h100), "
            "which relaxes actomyosin contractility rather than promoting "
            "polymerization"
        ),
        "evidence_score": 58,
        "feasibility_score": 20,
        "novelty_score": 85,
        "scoring_notes": [
            "+22: Direct causal rescue evidence -- restoring MKL2/MRTFB expression itself (not just an upstream proxy) reversed HD neuronal phenotypes in the source preprint's organoid and neuron models",
            "+16: MRTF-SRF target genes (Penk, Drd1/2, Arc) are MSN identity genes with independently established relevance to striatal dysfunction in HD, giving the transcriptional readout direct disease specificity",
            "-32: CNF1 is a bacterial protein toxin with no established CNS delivery route at therapeutic scale; intranasal volume limits make reliable brain exposure highly uncertain, and no LPA receptor agonist has been advanced for any neurodegenerative indication",
            "-24: Preprint status only (not peer reviewed) and validated solely in organoid/neuron culture, not HD mouse brain tissue in vivo -- the causal chain from Rho activation to SRF target gene restoration to behavioral benefit is entirely unproven in an animal model",
            "-20: Pharmacologically activating Rho GTPase carries a narrow and poorly characterized therapeutic window -- Rho overactivation is independently neurotoxic at high levels, and LPA signaling is pleiotropic (cell migration, proliferation, survival) with likely off-target effects",
        ],
    },
    {
        "id": "B",
        "name": "ROCK1/2 inhibition -- actomyosin decontraction and cofilin/LIMK1 pathway relief (h100)",
        "drug": "Fasudil (HA-1077) / Y-27632 / ripasudil (K-115) / belumosudil (KD025)",
        "rationale": (
            "Primary subject of Experiment #39. Included here as the "
            "direct mechanistic opposite of h156 on the same RhoA-actin "
            "axis: where h156 seeks to promote Rho-driven F-actin "
            "polymerization to release MRTFB, h100 inhibits ROCK, the "
            "downstream RhoA effector that locks actomyosin in a "
            "contracted state, and additionally has the most mature "
            "clinical/repurposing profile of the three (Fasudil is "
            "approved in Japan and China for cerebral vasospasm; "
            "belumosudil is FDA-approved for chronic GVHD)."
        ),
        "mechanism": (
            "mHTT sequesters RhoGEFs, producing net ROCK1/2 hyperactivation "
            "in HD striatal neurons -> ROCK phosphorylates MLC2 (locking "
            "actomyosin in a contracted state, retracting MSN neurites and "
            "dendritic spines) and phospho-activates LIMK1 (which "
            "inactivates cofilin, preventing F-actin depolymerization and "
            "stiffening the cytoskeleton) -> Fasudil/belumosudil block this "
            "hyperactivation, releasing contractile tension and restoring "
            "MSN structural integrity -> unlike h156, which tries to "
            "increase Rho-pathway output at a downstream transcriptional "
            "branch point (MRTFB-SRF), h100 directly suppresses Rho-pathway "
            "output at the contractility branch point, and unlike h099, it "
            "acts on cytoplasmic/dendritic actomyosin structure rather than "
            "endosomal branched-actin nucleation"
        ),
        "evidence_score": 70,
        "feasibility_score": 78,
        "novelty_score": 30,
        "scoring_notes": [
            "+24: By far the most clinically mature strategy of the three -- Fasudil has decades of approved human use (Japan/China) for cerebral vasospasm, and belumosudil is FDA-approved (Rezurock, chronic GVHD), giving both an established human safety record absent from CNF1 or WASH-targeted approaches",
            "+18: ROCK hyperactivation in HD is supported by a well-characterized multi-substrate mechanism (MLC2, LIMK1/cofilin, tau, Bcl-XL) rather than a single-preprint finding, reflecting a deeper and more replicated evidence base",
            "-18: Global ROCK inhibition is not MSN-selective and carries known cardiovascular effects (vasodilation, hypotension) at systemic exposures relevant to CNS dosing",
            "-14: Mechanistically the least novel of the three -- ROCK inhibition has been explored across many neurodegenerative and CNS injury contexts for over a decade, without an HD-specific clinical trial reaching completion",
        ],
    },
    {
        "id": "C",
        "name": "WASH/Arp2/3 endosomal branched-actin nucleation -- microautophagy restoration (h099)",
        "drug": "WASH complex activators / retromer (VPS35-VPS29) chaperones / Arp2/3 NPF upregulators",
        "rationale": (
            "Primary subject of Experiment #38. Included here as the "
            "structurally distinct third branch of the actin-pathway "
            "family: unlike h156 (transcriptional release) and h100 "
            "(cytoplasmic actomyosin contractility), h099 acts on "
            "Arp2/3-driven branched actin assembly specifically at late "
            "endosomal membranes, governing endosomal microautophagy (e-MI) "
            "-- an ESCRT-dependent clearance route distinct from both "
            "mTOR-regulated macroautophagy and chaperone-mediated "
            "autophagy."
        ),
        "mechanism": (
            "WASH is the non-redundant nucleation-promoting factor (NPF) "
            "required for physiological endosomal microautophagy -> it "
            "drives Arp2/3-dependent branched actin assembly at late "
            "endosome/multivesicular body (MVB) membranes -> this actin "
            "scaffold enables direct import of cytosolic client proteins "
            "into intraluminal vesicles for lysosomal degradation, "
            "bypassing the macroautophagy machinery targeted by h003/h004 "
            "-> pharmacological WASH/retromer stabilization could restore "
            "this clearance route in HD striatal neurons independent of "
            "mTOR signaling -> mechanistically this is the only one of the "
            "three strategies whose actin-nucleation event occurs on an "
            "internal organelle membrane rather than at the plasma "
            "membrane/nucleus (h156) or in the cytoplasmic cortical "
            "cytoskeleton (h100), making it a genuinely separate node "
            "despite sharing the Arp2/3 branched-actin machinery in "
            "principle with formin-driven polymerization in h156"
        ),
        "evidence_score": 52,
        "feasibility_score": 30,
        "novelty_score": 62,
        "scoring_notes": [
            "+16: Identifies WASH as the uniquely non-redundant NPF for e-MI (WASp/SCAR overexpression cannot compensate for WASH loss), giving the mechanism a clean, testable genetic logic",
            "+12: e-MI is mechanistically independent of mTOR-regulated macroautophagy, offering a clearance route that would not be blocked by the same upstream regulatory failures affecting h003/h004-style autophagy induction",
            "-26: No WASH complex activator or retromer chaperone with drug-like, CNS-penetrant properties has been identified -- the tracker entry describes a target and mechanism, not an advanced or even early-stage pharmacological candidate",
            "-20: e-MI's relevance to mHTT clearance specifically (versus general proteostasis) rests on a single 2026 preprint; no HD-specific animal or patient-cell efficacy data exists yet",
            "-12: WASH complex and Arp2/3 have broad housekeeping roles in endosomal trafficking across all cell types, raising a substantial on-target toxicity risk if globally activated rather than neuron- or MSN-selectively",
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
        "# Experiment #137 — Three Rho-GTPase/Actin-Cytoskeleton Strategies for HD Striatal Neurons: MRTF/SRF Transcriptional Restoration vs. ROCK Inhibition vs. WASH/Arp2/3 Endosomal Actin Nucleation",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h156  ",
        "**Target:** mHTT-driven actin cytoskeleton dysregulation in HD striatal medium spiny neurons — h156's MKL2/MRTFB-SRF transcriptional coactivator release via Rho GTPase activation (pro-polymerization, restoring a neuroprotective transcriptional program), h100's ROCK1/2 inhibition (anti-contractility, the opposite direction on the same RhoA axis), and h099's WASH/Arp2/3-driven endosomal actin nucleation (a structurally separate branched-actin process governing microautophagy) — three biochemically distinct actin-pathway interventions, never scored head-to-head until now  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "The tracker holds three hypotheses that all touch the actin "
        "cytoskeleton in HD striatal neurons but intervene at conceptually "
        "independent points: ROCK1/2 inhibition (h100, already the primary "
        "subject of Experiment #39) relaxes actomyosin contractility, "
        "WASH/Arp2/3 endosomal nucleation (h099, already the primary "
        "subject of Experiment #38) governs microautophagy at late "
        "endosomal membranes, and MKL2/MRTFB-SRF transcriptional "
        "restoration (h156) had no dedicated experiment of any kind. This "
        "experiment scores all three head-to-head as distinct actin-pathway "
        "strategies, even though two of the three already have their own "
        "dedicated write-ups, because they had never been directly "
        "compared as competing approaches to the same broader cytoskeletal "
        "failure.",
        "",
        "**Why this differs from mechanisms already tracked:** h156's own "
        "tracker rationale explicitly distinguishes itself from h099 and "
        "h100 — it targets a direct transcriptional coactivator (MKL2/"
        "MRTFB) whose nuclear activity is mechanically coupled to actin "
        "dynamics, rather than modulating contractility (h100) or "
        "vesicular actin nucleation (h099). Notably, h156 and h100 push "
        "the RhoA-actin axis in opposite directions — h156 seeks to "
        "increase Rho-driven F-actin polymerization to release MRTFB, "
        "while h100 blocks the ROCK branch that drives actomyosin "
        "contraction — making this a genuine directional trade-off, not "
        "just three unrelated targets sharing a keyword.",
        "",
        "**Honest limitation:** none of the three strategies has HD "
        "clinical trial data specific to this mechanism. h156's evidence "
        "is a single non-peer-reviewed 2026 preprint validated only in "
        "organoid/neuron culture; h099's e-MI relevance to mHTT clearance "
        "rests on one 2026 preprint with no HD animal data; h100 has the "
        "deepest mechanistic and clinical-repurposing base of the three "
        "but no completed HD-specific trial of its own.",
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
        "ROCK1/2 inhibition (h100) wins clearly, ahead of MKL2/MRTFB-SRF "
        "transcriptional restoration (h156) and WASH/Arp2/3 endosomal "
        "actin nucleation (h099). The ranking is driven primarily by "
        "feasibility: Fasudil and belumosudil are the only compounds "
        "among the three with established human safety records and "
        "approved indications, while neither a CNS-deliverable Rho-GTPase "
        "agonist nor a WASH/retromer activator exists as a drug-like "
        "candidate today. h156 (MKL2/MRTFB-SRF) scores second on the "
        "strength of its novelty and the direct causal rescue shown by "
        "restoring MKL2/MRTFB expression itself, but its evidence is the "
        "thinnest (a single preprint) and CNF1's status as a bacterial "
        "toxin makes CNS delivery the least tractable of the three "
        "strategies' feasibility problems. h099 (WASH/Arp2/3) trails on a "
        "clean, testable genetic mechanism (WASH's non-redundant role in "
        "e-MI) that nonetheless lacks any advanced pharmacological "
        "candidate.",
        "",
        "Recommended next steps:",
        "1. Prioritize ROCK inhibitors (h100) as the fastest realistic "
        "repurposing path given approved human safety data, while "
        "monitoring for systemic cardiovascular effects at CNS-relevant "
        "doses",
        "2. Pursue medicinal chemistry to identify a drug-like WASH "
        "complex activator or retromer chaperone (h099), since the "
        "underlying e-MI biology is mechanistically clean but has no "
        "pharmacological entry point yet",
        "3. Treat MKL2/MRTFB-SRF restoration (h156) as an early-stage "
        "target-validation priority — replicate the causal rescue in an "
        "HD mouse model and identify a non-bacterial-toxin route to Rho "
        "activation (e.g., a selective LPA receptor agonist) before "
        "considering it a near-term candidate",
        "4. Investigate whether ROCK inhibition (h100) and MRTFB-SRF "
        "restoration (h156) are compatible or antagonistic in combination, "
        "since they push the same RhoA-actin axis toward opposite "
        "structural endpoints (relaxed contractility vs. increased "
        "polymerization) despite both aiming to improve MSN health",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 137,
        "hypothesis": "h156",
        "date": datetime.utcnow().isoformat(),
        "target": "Actin cytoskeleton dysregulation in HD striatal neurons — MKL2/MRTFB-SRF transcriptional restoration, ROCK1/2 inhibition, and WASH/Arp2/3 endosomal actin nucleation",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_137_mrtf_srf_actin_axis_triad_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_137_mrtf_srf_actin_axis_triad_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #137 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_137_mrtf_srf_actin_axis_triad_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
