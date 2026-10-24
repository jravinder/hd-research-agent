"""
Experiment #132 -- The Silenced-Transcription Node: CDK8/Mediator Kinase
De-repression vs. CREBBP/CBP Acetyl-Writer Restoration vs. LSD1/KDM1A
Demethylase Inhibition

Hypothesis h081: CDK8/CycC (Mediator kinase module) inhibitors, an
uncovered hypothesis with no dedicated experiment, is the only strategy
of the three that pharmacologically de-represses super-enhancer-driven
transcription rather than directly restoring a lost writer or erasing a
repressive mark.

Target: transcriptional silencing of striatal neuroprotective and
neuron-identity genes (BDNF, DARPP-32/PPP1R1B, PDE10A, DRD2) in HD medium
spiny neurons -- three mechanistically orthogonal intervention points on
the same downstream node, each explicitly flagged as distinct from the
other two in its own tracker rationale, but never scored against each
other until now: Mediator kinase-module de-repression (h081), CBP/CREBBP
acetyltransferase "writer" restoration (h070), and LSD1/KDM1A demethylase
"eraser" inhibition of the REST/CoREST co-repressor complex (h078).
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "CDK8/CycC (Mediator kinase module) inhibitors -- pharmacological de-repression of super-enhancer transcription (h081)",
        "drug": "BI-1347 / SEL120-34A / Cortistatin A",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment: a July "
            "2026 Bayesian meta-analysis of four independent HTT "
            "affinity-proteomics datasets (preprint 10.64898/2026.07.06.736704) "
            "found that polyQ expansion strips mHTT of contact with the "
            "Mediator complex, the ASCOM H3K4-methyltransferase (KMT2D), "
            "CREBBP, and CDK9 -- collectively the coactivator machinery "
            "that bridges transcription factors to RNA Pol II at "
            "super-enhancers controlling striatal identity genes. CDK8/19 "
            "is a regulatory kinase pair that normally suppresses "
            "super-enhancer output; inhibiting it de-represses the same "
            "targets silenced by Mediator tail displacement -- an indirect "
            "pharmacological route to the same endpoint h070 targets "
            "directly."
        ),
        "mechanism": (
            "CDK8/CycC (Mediator kinase module) phosphorylates and "
            "destabilizes transcriptional activators, acting as a brake "
            "on super-enhancer output -> small-molecule CDK8/19 inhibition "
            "releases the brake -> de-represses Pol II pause-release at "
            "Mediator-dependent super-enhancers controlling DARPP-32, "
            "PDE10A, and DRD2 -> partial pharmacological compensation for "
            "the coactivator machinery mHTT sequesters away, achieved "
            "without directly re-engaging any lost HTT interactome contact"
        ),
        "evidence_score": 40,
        "feasibility_score": 58,
        "novelty_score": 65,
        "scoring_notes": [
            "+18: Broadest chemical matter of the three -- two independent clinical-stage compounds (BI-1347, SEL120-34A, both Phase 1 oncology) plus cortistatin A as a CNS-penetrant tool compound in rodent models",
            "+16: Genuinely novel mechanism for HD -- no prior HD tracker entry proposes pharmacological Mediator-kinase de-repression; the indirect brake-release logic is unprecedented in this tracker versus h070/h078's more conventional writer/eraser framing",
            "+10: Targets the broadest gene set of the three -- super-enhancers simultaneously control DARPP-32/PPP1R1B, PDE10A, and DRD2, versus h070's narrower BDNF/PGC-1alpha/NRF2 focus and h078's REST-target-specific reach",
            "-24: Weakest direct evidence of the three -- rests entirely on a single 2026 proteomics meta-analysis plus oncology CDK8 biology; zero HD-specific cell or animal validation of CDK8 inhibition has been published",
            "-18: CDK8 has broad regulatory roles outside HD-relevant super-enhancers; de-repressing transcription genome-wide risks activating oncogenic or inflammatory programs in non-neuronal tissue, a liability neither h070 nor h078 carries to the same degree",
        ],
    },
    {
        "id": "B",
        "name": "CREBBP/CBP activators -- direct acetyl-writer restoration at the most consequential lost HTT contact (h070)",
        "drug": "CPI-1612 / NEO2734 / SGC-CBP30",
        "rationale": (
            "Referenced only as a comparator in Experiment #57 and #69, "
            "never itself scored: CBP/CREBBP sequestration by polyQ-"
            "expanded huntingtin is among the longest-established "
            "transcriptional mechanisms in HD (Steffan et al., Science "
            "2000; Nucifora et al., Science 2001; McCampbell et al., PNAS "
            "2000), independently reconfirmed as the single most "
            "consequential loss in the 2026 interactome meta-analysis. CBP "
            "writes H3K27ac marks at BDNF, PGC-1alpha, and NRF2-target "
            "promoters; these marks are globally depleted in HD striatal "
            "neurons. Restoring CBP activity is the most mechanistically "
            "direct of the three fixes -- it re-adds the specific mark "
            "mHTT prevents, rather than de-repressing a downstream brake "
            "(h081) or blocking a separate repressive complex (h078)."
        ),
        "mechanism": (
            "CBP/p300 bromodomain and KAT domain activators restore "
            "CREBBP histone acetyltransferase activity at neuroprotective "
            "gene promoters -> re-establishes H3K27ac marks lost when "
            "polyQ-expanded mHTT sequesters CBP away from chromatin -> "
            "reactivates BDNF, PGC-1alpha, and NRF2-driven transcriptional "
            "programs directly at the writer step, the most upstream and "
            "specific of the three interventions"
        ),
        "evidence_score": 62,
        "feasibility_score": 55,
        "novelty_score": 30,
        "scoring_notes": [
            "+26: Strongest and longest literature base of the three -- CBP sequestration by polyQ mHTT is independently confirmed across three landmark 2000-2001 studies plus the 2026 interactome meta-analysis, a 25-year convergent evidence base neither h081 nor h078 can match",
            "+12: CBP loss is specifically identified as 'the most consequential' interactome loss in the 2026 meta-analysis, giving this target the clearest mechanistic priority ranking of the three",
            "+10: CPI-1612 is CNS-penetrant in rodent models and already Phase 1 oncology-stage, giving real human PK/safety data as a starting point for CNS-adapted development",
            "-30: Least novel of the three by a wide margin -- CBP restoration as an HD strategy has been proposed for over two decades without a clinical candidate reaching HD-specific trials, suggesting a difficulty in drugging CBP activation (versus inhibition) that the field has not yet solved",
            "-8: Selectively activating a specific acetyltransferase pharmacologically is harder than the more tractable kinase-inhibition (h081) or demethylase-inhibition (h078) chemistries -- CBP/p300 bromodomain 'activator' compounds are less validated as a drug class than CDK8 or LSD1 inhibitors",
        ],
    },
    {
        "id": "C",
        "name": "LSD1/KDM1A inhibitors -- REST/CoREST co-repressor de-repression at BDNF and neuron-identity genes (h078)",
        "drug": "Iadademstat (ORY-1001) / Pulrodemstat (CC-90011) / Tranylcypromine",
        "rationale": (
            "Referenced only as a comparator in Experiment #57 and #83, "
            "never itself scored: mHTT drives aberrant nuclear "
            "accumulation of the REST/NRSF co-repressor complex at "
            "neuronal gene promoters, a mechanism established by Zuccato "
            "et al. (Science 2003) and among the most heavily cited "
            "transcriptional findings in the HD field. LSD1 (KDM1A) is "
            "the enzymatic subunit of the CoREST complex that demethylates "
            "H3K4me1/me2 to lock in REST-driven silencing at BDNF and "
            "other striatal neuroprotective promoters. Unlike h070 (a "
            "single-writer restoration) or h081 (a Mediator-specific "
            "brake release), LSD1 inhibition blocks an entirely separate "
            "repressive complex from re-imposing silencing once it forms."
        ),
        "mechanism": (
            "LSD1 (KDM1A) demethylates H3K4me1/me2 as the enzymatic arm "
            "of the CoREST corepressor complex recruited by REST/NRSF at "
            "neuronal gene promoters in HD -> clinical-stage LSD1 "
            "inhibitors block this demethylation step -> H3K4 methylation "
            "is preserved -> BDNF and other REST-target genes remain "
            "transcriptionally accessible despite REST complex "
            "accumulation, blocking a repressive mechanism entirely "
            "distinct from the Mediator (h081) and CBP (h070) coactivator "
            "pathways"
        ),
        "evidence_score": 54,
        "feasibility_score": 50,
        "novelty_score": 50,
        "scoring_notes": [
            "+22: REST/NRSF-driven silencing of BDNF is one of the most extensively validated transcriptional mechanisms in HD, independently replicated across patient tissue, mouse models, and cell culture since Zuccato et al. 2003",
            "+14: Two clinical-stage LSD1 inhibitors exist (iadademstat Phase 2 AML/MDS, pulrodemstat Phase 1/2 oncology), giving real human dosing precedent, though not yet in a CNS indication",
            "+12: Genuinely novel angle on well-validated biology -- despite REST/NRSF being known in HD for over two decades, no LSD1-directed compound has been tested against HD-specific endpoints, unlike CBP restoration (h070) which has been repeatedly attempted",
            "-20: REST complex accumulation itself is not reversed by LSD1 inhibition -- this strategy only blocks one enzymatic consequence of REST recruitment, leaving the upstream mHTT-driven REST mislocalization unaddressed, a narrower fix than h081's broader super-enhancer de-repression",
            "-16: No CNS-penetrance data published for iadademstat or pulrodemstat; both are oncology-optimized and would require reformulation, similar to the CNS-adaptation burden facing h070's CPI-1612",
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
        "# Experiment #132 — The Silenced-Transcription Node: CDK8/Mediator Kinase De-repression vs. CREBBP/CBP Acetyl-Writer Restoration vs. LSD1/KDM1A Demethylase Inhibition",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h081  ",
        "**Target:** transcriptional silencing of striatal neuroprotective and neuron-identity genes (BDNF, DARPP-32/PPP1R1B, PDE10A, DRD2) in HD medium spiny neurons — three mechanistically orthogonal intervention points on the same downstream node, each explicitly flagged as distinct from the other two in its own tracker rationale, but never scored against each other until now  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "A July 2026 Bayesian meta-analysis of four independent HTT "
        "affinity-proteomics datasets (preprint 10.64898/2026.07.06.736704) "
        "established that polyQ expansion strips mHTT of contact with the "
        "transcription-activation machinery it normally scaffolds: "
        "Mediator complex subunits, the ASCOM H3K4-methyltransferase "
        "(KMT2D), CREBBP, and CDK9. This loss converges with a separate, "
        "much older HD transcription mechanism — mHTT-driven nuclear "
        "accumulation of the REST/NRSF co-repressor complex (Zuccato et "
        "al., Science 2003) — on the same downstream endpoint: silencing "
        "of striatal neuroprotective and identity genes. Three tracked "
        "hypotheses target this endpoint by three genuinely different "
        "mechanisms: CDK8/CycC inhibitors (h081) pharmacologically "
        "de-repress Mediator-dependent super-enhancers; CREBBP/CBP "
        "activators (h070) directly restore the specific acetyl-writer "
        "mHTT sequesters away; and LSD1/KDM1A inhibitors (h078) block the "
        "enzymatic arm of the separate REST/CoREST repressive complex. "
        "Experiments #57 and #69 referenced h070 and h078 only as "
        "orthogonality comparators for other primary hypotheses (BRD4 and "
        "HDAC3 respectively) — this is the first experiment to score all "
        "three head-to-head as primary strategies in their own right.",
        "",
        "**Why this differs from mechanisms already tracked:** all three "
        "strategies explicitly distinguish themselves from each other in "
        "their own tracker rationales (h081 names h070 as an "
        "'acetyl-writing' contrast; h078 names h070 as an 'H3K27ac vs. "
        "H3K4me' contrast), but until this experiment none had been "
        "assigned a composite score against the other two.",
        "",
        "**Honest limitation:** none of the three strategies has been "
        "tested against an HD-specific efficacy endpoint. h081 rests "
        "entirely on proteomics inference plus oncology CDK8 biology; "
        "h070's mechanism is 25 years old but has never produced an "
        "HD-specific clinical candidate; h078's REST/NRSF biology is "
        "extremely well validated, but no LSD1 inhibitor has been dosed "
        "in an HD model of any kind. All three clinical-stage compounds "
        "referenced (BI-1347, SEL120-34A, CPI-1612, iadademstat, "
        "pulrodemstat) come from oncology development, not neurology.",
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
    second = results[1]
    third = results[2]
    report_lines += [
        "## Conclusions",
        "",
        f"**Best strategy: {best['name']} (Score: {best['composite_score']}/100)**",
        "",
        f"A near-three-way tie ({results[0]['composite_score']} vs. "
        f"{results[1]['composite_score']} vs. {results[2]['composite_score']}) "
        "— CDK8/Mediator kinase inhibitors (h081) edge out LSD1/KDM1A "
        "inhibitors (h078) and CREBBP/CBP activators (h070) by a hair, "
        "winning on the breadth of clinical-stage chemical matter (two "
        "independent Phase 1 compounds plus a CNS-penetrant tool "
        "compound) and genuine mechanistic novelty for HD, despite having "
        "the weakest direct evidence base of the three. CREBBP/CBP "
        "activators (h070) have by far the deepest and longest literature "
        "— 25 years of convergent evidence naming CBP sequestration as a "
        "core HD mechanism — but that same 25-year window without a "
        "clinical candidate reaching HD trials is itself a signal that "
        "pharmacologically activating (rather than inhibiting) an "
        "acetyltransferase is a harder chemistry problem than kinase or "
        "demethylase inhibition.",
        "",
        "Recommended next steps:",
        "1. Test CDK8 inhibitors (h081) in an HD mouse model measuring "
        "DARPP-32, PDE10A, and DRD2 transcript levels directly — the "
        "single missing data point that would move this hypothesis from "
        "proteomics inference to real HD-specific evidence",
        "2. Investigate whether LSD1 inhibition (h078) and CDK8 inhibition "
        "(h081) are combinable, since they block two independent "
        "repressive mechanisms (REST/CoREST demethylation vs. Mediator "
        "kinase suppression) rather than competing for the same node",
        "3. Treat h070's 25-year translational gap as a cautionary "
        "signal specifically about CBP/p300 activator drug discovery, not "
        "about the underlying CBP-sequestration mechanism, which remains "
        "the best-validated of the three",
        "4. Prioritize CNS-penetrance testing for the two oncology-stage "
        "LSD1 inhibitors (iadademstat, pulrodemstat), since neither has "
        "published brain exposure data despite being furthest along in "
        "human dosing of the non-CDK8 candidates",
        "",
        "**Honest assessment:** this is the closest three-way scoring "
        "result in the tracker to date, and the ranking should not be "
        "read as a claim that Mediator de-repression is mechanistically "
        "superior to direct writer restoration or eraser inhibition — it "
        "reflects a genuine trade-off between evidence depth (h070), "
        "validated-but-indirect biology (h078), and chemical-matter "
        "breadth plus novelty (h081). All three converge on the same "
        "silenced-transcription endpoint from genuinely different "
        "directions, and nothing here rules out combining more than one.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 132,
        "hypothesis": "h081",
        "date": datetime.utcnow().isoformat(),
        "target": "transcriptional silencing of striatal neuroprotective and neuron-identity genes in HD medium spiny neurons — CDK8/Mediator kinase de-repression, CREBBP/CBP acetyl-writer restoration, and LSD1/KDM1A demethylase inhibition",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_132_cdk8_crebbp_lsd1_derepression_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_132_cdk8_crebbp_lsd1_derepression_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #132 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_132_cdk8_crebbp_lsd1_derepression_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
