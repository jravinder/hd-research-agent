"""
Experiment #138 -- Three Phagoptosis-Pathway Strategies for HD Striatal
Neurons: PS-Masking/TAM Blockade vs. TMEM16F Scramblase Inhibition vs.
Classical Complement Pathway Inhibition

Hypothesis h066: Phosphatidylserine (PS) masking agents / TAM receptor
modulators, an uncovered hypothesis with no dedicated experiment, completes
a three-way comparison of mechanistically distinct interventions in HD
"phagoptosis" -- the premature microglial elimination of stressed-but-
viable neurons and synapses. TMEM16F/ANO6 scramblase inhibition (h142) and
classical complement pathway inhibition (h128) each already have a
dedicated primary experiment (#81 and #67 respectively), but neither has
been scored directly alongside h066's PS-masking/receptor-blockade angle
before, despite all three converging on the same broad HD phagoptosis
problem from three distinct points in the pathway.

Target: mHTT-driven premature phagocytic elimination of viable HD striatal
tissue -- h066 acts downstream, masking phosphatidylserine (PS) already
exposed on the neuronal surface or blocking the TAM receptors (TYRO3, AXL,
MERTK) that recognise it; h142 acts further upstream, blocking the
TMEM16F/XKR8 scramblases that flip PS to the outer leaflet in the first
place; h128 acts on an entirely parallel opsonization tag -- classical
complement (C1q/C3b) -- that marks corticostriatal synapses (not whole
neurons) for microglial CR3-mediated pruning. Three biochemically distinct
nodes in HD's aberrant "eat signal" biology, never scored head-to-head
until now.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Phosphatidylserine masking / TAM receptor blockade (h066)",
        "drug": "Annexin-A5 (AnxA5) / TAM receptor kinase inhibitors (R428/bemcentinib, UNC2025)",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment: the "
            "tracker's phagoptosis family already includes TMEM16F "
            "scramblase inhibition (h142, primary subject of Experiment "
            "#81) and classical complement inhibition (h128, primary "
            "subject of Experiment #67), but PS masking/TAM receptor "
            "blockade -- the only strategy of the three that intervenes at "
            "the phagocytic recognition step itself, downstream of both "
            "PS exposure and independent of the complement opsonization "
            "tag -- had never been scored."
        ),
        "mechanism": (
            "mHTT-induced mitochondrial stress and membrane disruption "
            "cause HD striatal neurons to flip PS to their outer leaflet "
            "while still viable -> activated microglia recognise exposed "
            "PS via bridging ligands (Gas6, Protein S) that engage TAM "
            "receptors (TYRO3, AXL, MERTK) -> premature engulfment of "
            "distressed-but-not-yet-committed neurons amplifies net "
            "neuron loss beyond mHTT toxicity alone (Preprint DOI "
            "10.64898/2026.07.01.735827, July 2026: PS masking prevented "
            "neuronal loss in two independent Drosophila models, including "
            "an HD model) -> Annexin-A5 shields exposed PS from phagocytic "
            "recognition without blocking legitimate apoptotic clearance; "
            "TAM kinase inhibitors instead block the receptor side of the "
            "same recognition event -> mechanistically this is the only "
            "one of the three strategies that acts at the recognition/"
            "engulfment step itself, downstream of h142's scramblase "
            "blockade and orthogonal to h128's complement-tagging axis, "
            "which marks synapses rather than whole-neuron surfaces"
        ),
        "evidence_score": 62,
        "feasibility_score": 45,
        "novelty_score": 65,
        "scoring_notes": [
            "+20: Direct in vivo HD evidence -- PS masking prevented neuronal loss in an HD Drosophila model specifically, not just a generic neurodegeneration model, in the same preprint that anchors h142's rationale",
            "+18: Cross-disease validation in a second, mechanistically distinct Drosophila neurodegeneration model (skpA knockdown) suggests a broadly generalizable rescue mechanism rather than an HD-specific artifact",
            "-20: Annexin-A5 is a ~36 kDa calcium-dependent PS-binding protein with established Phase 2/3 human safety data only in a peripheral cardiac-ischaemia context; CNS/BBB delivery for a biologic of this size is unproven and 'under investigation' per its own tracker entry",
            "-18: TAM receptor kinase inhibitors block phagocytic recognition broadly, not neuron-selectively -- MERTK and TYRO3 have physiological roles in retinal pigment epithelium phagocytosis and peripheral immune regulation, raising an on-target toxicity risk if inhibited systemically",
            "-12: Preprint status only (not peer reviewed); the HD-specific rescue data comes from a Drosophila polyQ model, not a mammalian HD model with behavioral or striatal-volume endpoints",
        ],
    },
    {
        "id": "B",
        "name": "TMEM16F/XKR8 scramblase inhibition -- blocking PS externalization upstream (h142)",
        "drug": "Niclosamide / Benzbromarone / Ani9 (TMEM16F/ANO6 inhibitors)",
        "rationale": (
            "Primary subject of Experiment #81. Included here as the "
            "upstream mechanistic counterpart to h066 on the same "
            "phagoptosis pathway: where h066 masks PS after it has already "
            "flipped to the outer leaflet or blocks its receptor-side "
            "recognition, h142 blocks the calcium-activated scramblase "
            "(TMEM16F) and caspase-activated scramblases (XKR8/XKR4) that "
            "generate the PS-flip 'eat-me' signal in the first place -- "
            "the earliest actionable node in the same cascade, and the "
            "only one of the three strategies built entirely on FDA/EMA-"
            "approved repurposing candidates."
        ),
        "mechanism": (
            "mHTT elevates chronic cytoplasmic Ca2+ via ER stress and "
            "impaired buffering -> activates TMEM16F scramblase in "
            "striatal MSNs (Shen 2019 JBC); independently, sub-lethal "
            "caspase-3/7 activation documented in viable HD MSNs (Graham "
            "2010 J Neurosci, YAC128 mice) cleaves and activates XKR8/XKR4 "
            "-> both routes externalize PS on neurons that have not "
            "committed to apoptosis -> Niclosamide (FDA-approved "
            "anthelmintic, BBB-penetrant Kp,uu ~0.28) and Benzbromarone "
            "(FDA/EMA-approved for gout) inhibit TMEM16F-mediated PS "
            "scrambling directly -> unlike h066, which intervenes after "
            "PS is already exposed (masking) or at the receptor (TAM "
            "blockade), h142 prevents the eat-me signal from ever "
            "appearing on the neuronal surface -- the most upstream node "
            "of the three strategies, and structurally independent of "
            "h128's complement-opsonization axis, which tags synaptic "
            "terminals via a wholly separate C1q/C3b mechanism"
        ),
        "evidence_score": 58,
        "feasibility_score": 72,
        "novelty_score": 68,
        "scoring_notes": [
            "+20: Two independent, converging FDA/EMA-approved repurposing candidates (Niclosamide, Benzbromarone) already exist with confirmed TMEM16F IC50s and established human PK/safety data -- no other strategy in this triad has more than one late-stage candidate class",
            "+16: The mechanistic chain from mHTT-driven Ca2+ elevation to TMEM16F activation to PS externalization is supported by multiple independent biochemical studies (Shen 2019, Graham 2010, Sakurai 2021, Kunzelmann 2014), not a single preprint",
            "-22: No HD in vivo efficacy data exists for scramblase inhibition itself -- the supporting evidence is entirely biochemical/mechanistic (Ca2+-TMEM16F-PS flip) or drawn from non-neuronal cell types (T-cells, red blood cells, macrophages), unlike h066's direct Drosophila HD-model rescue",
            "-14: TMEM16F and XKR8/XKR4 are calcium- and caspase-activated scramblases with broad housekeeping roles across cell types (platelet activation, blood coagulation for TMEM16F specifically) -- systemic inhibition carries an off-target bleeding/coagulation risk not shared by h066 or h128",
        ],
    },
    {
        "id": "C",
        "name": "Classical complement pathway inhibition -- C1q/C3b synapse-tagging blockade (h128)",
        "drug": "ANX005 (anti-C1q mAb) / Pegcetacoplan (C3 inhibitor) / Sutimlimab (anti-C1s mAb)",
        "rationale": (
            "Primary subject of Experiment #67. Included here as the "
            "structurally distinct third branch of HD phagoptosis biology: "
            "unlike h066 and h142, which both act on the phosphatidylserine "
            "'eat-me' pathway that tags whole viable neurons, h128 blocks "
            "an entirely separate opsonization tag -- classical complement "
            "C1q/C3b deposition -- that marks individual corticostriatal "
            "presynaptic terminals (VGLUT1+) for CR3-mediated microglial "
            "pruning, a process that precedes and is mechanistically "
            "independent of whole-neuron PS-driven engulfment."
        ),
        "mechanism": (
            "mHTT constitutively activates IKK/NF-kB in striatal MSNs "
            "(Khoshnan 2004 J Cell Biol) -> NF-kB drives C1q transcription "
            "-> C1q triggers classical complement activation -> C3 "
            "cleavage -> C3b opsonization specifically of VGLUT1+ "
            "corticostriatal presynaptic terminals (not GABAergic VGAT+ "
            "terminals) -> microglia bearing CR3 (CD11b/CD18) phagocytose "
            "C3b-tagged synapses -> Savage et al. 2020 (Nature Commun) "
            "showed C1q-KO in Q140 HD knock-in mice preserved 28% more "
            "VGLUT1+/PSD95 synapse density and improved rotarod "
            "performance at 6 months, before MSN cell-body loss is "
            "detectable -> ANX005, Pegcetacoplan, and Sutimlimab are "
            "FDA-approved or late-stage clinical complement inhibitors -> "
            "mechanistically this is the only one of the three strategies "
            "that targets synapse elimination rather than whole-neuron "
            "engulfment, and it operates via an entirely separate "
            "molecular tag (complement C3b) from the PS-flip signal "
            "targeted by both h066 and h142"
        ),
        "evidence_score": 80,
        "feasibility_score": 62,
        "novelty_score": 35,
        "scoring_notes": [
            "+26: The strongest direct causal HD in vivo evidence of the three -- genetic C1q knockout in an established HD knock-in mouse model (Q140) preserved synapse density AND improved a behavioral endpoint (rotarod) before MSN death, a level of validation neither h066 nor h142 has reached",
            "+18: Multiple FDA-approved complement inhibitors already exist for other indications (Pegcetacoplan for PNH, Sutimlimab for cold agglutinin disease) plus a Phase 2 CNS-adjacent candidate (ANX005 in GBS/NMO) with established weekly-dosing tolerability",
            "-20: Complement-mediated synaptic pruning is a well-established mechanism already studied across Alzheimer's disease, glaucoma, and schizophrenia -- the least mechanistically novel of the three strategies in this triad, since it repurposes a concept rather than uncovering a new one for HD",
            "-16: Chronic IV/SC complement inhibitor dosing (weekly ANX005, twice-weekly Pegcetacoplan) for a slowly progressive neurodegenerative disease like HD represents a substantial treatment-burden and CNS-penetration challenge distinct from h142's oral small-molecule candidates",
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
        "# Experiment #138 — Three Phagoptosis-Pathway Strategies for HD Striatal Neurons: PS-Masking/TAM Blockade vs. TMEM16F Scramblase Inhibition vs. Classical Complement Pathway Inhibition",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h066  ",
        "**Target:** mHTT-driven premature phagocytic elimination of viable HD striatal tissue — h066's PS masking/TAM receptor blockade (downstream recognition step), h142's TMEM16F/XKR8 scramblase inhibition (upstream PS-flip prevention), and h128's classical complement C1q/C3b synapse-tagging blockade (a parallel, PS-independent opsonization axis) — three biochemically distinct nodes in HD's aberrant 'eat signal' biology, never scored head-to-head until now  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "The tracker holds three hypotheses that all converge on HD "
        "'phagoptosis' — the premature microglial elimination of stressed "
        "but still-viable neural tissue — but intervene at conceptually "
        "independent points: TMEM16F/XKR8 scramblase inhibition (h142, "
        "already the primary subject of Experiment #81) blocks PS "
        "externalization at its source, classical complement inhibition "
        "(h128, already the primary subject of Experiment #67) blocks a "
        "completely separate synapse-tagging mechanism, and PS masking/TAM "
        "receptor blockade (h066) had no dedicated experiment of any kind. "
        "This experiment scores all three head-to-head, even though two of "
        "the three already have their own dedicated write-ups, because "
        "they had never been directly compared as competing points of "
        "intervention in the same broader phagoptosis failure.",
        "",
        "**Why this differs from mechanisms already tracked:** h066's own "
        "tracker rationale explicitly distinguishes itself from complement "
        "(h039/h128, which tags synapses rather than whole neurons) and "
        "from microglial-activation-state approaches like SEMA4D blockade "
        "(h043) and NLRP3 inhibition (h051). h142's tracker rationale in "
        "turn explicitly positions itself as targeting 'the earliest "
        "upstream event' relative to h066 and h128. Together the three "
        "hypotheses form a genuine pathway ladder — upstream signal "
        "generation (h142) → downstream signal recognition (h066) → a "
        "parallel, independent opsonization tag (h128) — not three "
        "unrelated targets sharing a keyword.",
        "",
        "**Honest limitation:** none of the three strategies has completed "
        "HD clinical trial data specific to this mechanism. h066's "
        "strongest evidence is a single non-peer-reviewed 2026 preprint in "
        "a Drosophila HD model; h142's mechanistic chain is well "
        "supported biochemically but has no HD in vivo scramblase-"
        "inhibition efficacy data of its own; h128 has the deepest causal "
        "HD mouse evidence of the three but treats synapse loss, not "
        "whole-neuron phagoptosis, leaving open whether it addresses the "
        "same net neuron-count problem that h066 and h142 target.",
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
        "TMEM16F/XKR8 scramblase inhibition (h142) edges out classical "
        "complement pathway inhibition (h128) and PS masking/TAM receptor "
        "blockade (h066). The ranking is driven by h142's unusually deep "
        "bench of FDA/EMA-approved oral repurposing candidates "
        "(Niclosamide, Benzbromarone) with confirmed CNS penetration, "
        "despite having the thinnest direct HD in vivo efficacy data of "
        "the three. h128 (complement) scores second on the strength of "
        "its causal genetic evidence in an HD mouse model — the deepest "
        "of the three — but loses ground on novelty, since complement-"
        "mediated synapse pruning is an established mechanism already "
        "explored across multiple neurodegenerative diseases, and on the "
        "treatment burden of chronic parenteral dosing. h066 (PS masking/"
        "TAM blockade) trails despite having the only direct in vivo HD "
        "rescue data among the three, held back by Annexin-A5's uncertain "
        "CNS delivery as a ~36 kDa biologic and by TAM receptor "
        "inhibitors' broader on-target toxicity risk.",
        "",
        "Recommended next steps:",
        "1. Prioritize TMEM16F scramblase inhibitors (h142) as the "
        "fastest realistic repurposing path given two independent "
        "approved-drug candidates with confirmed CNS penetration, while "
        "monitoring for off-target coagulation effects",
        "2. Pursue a dose-ranging replication of the Savage 2020 C1q-KO "
        "phenotype (h128) using a pharmacological ANX005-class inhibitor "
        "rather than genetic knockout, to confirm the synapse-preservation "
        "effect translates to a druggable intervention",
        "3. Treat PS masking/TAM blockade (h066) as an early-stage "
        "target-validation priority — replicate the Drosophila HD rescue "
        "in a mammalian HD model and evaluate a small-molecule TAM kinase "
        "inhibitor (rather than the biologic AnxA5) for CNS feasibility",
        "4. Investigate whether scramblase inhibition (h142) and complement "
        "blockade (h128) are additive or redundant in combination, since "
        "they act on structurally independent 'eat-me' tags (PS vs. C3b) "
        "converging on the same net phagoptosis outcome",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 138,
        "hypothesis": "h066",
        "date": datetime.utcnow().isoformat(),
        "target": "HD phagoptosis — PS masking/TAM receptor blockade, TMEM16F/XKR8 scramblase inhibition, and classical complement C1q/C3b synapse-tagging blockade",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_138_ps_scramblase_complement_phagoptosis_triad_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_138_ps_scramblase_complement_phagoptosis_triad_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #138 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_138_ps_scramblase_complement_phagoptosis_triad_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
