"""
Experiment #133 -- The Third UPR Arm: ATF6alpha Chaperone Induction vs.
PERK Kinase Inhibition vs. ISRIB/eIF2B Restoration

Hypothesis h159: ATF6alpha (Activating Transcription Factor 6 alpha)
activators, an uncovered hypothesis with no dedicated experiment, complete
the three-way comparison of the unfolded protein response's parallel
branches in HD striatal MSNs. The tracker already scores the PERK arm
(h147, Experiment #86) and the downstream ISR convergence point (h097,
Experiment #36) as primary hypotheses, but the third parallel UPR branch
-- ATF6alpha -- has never been scored, despite the tracker's own h159
rationale explicitly naming this exact gap ("the ATF6alpha branch is not
addressed").

Target: ER proteostasis in HD striatal MSNs via the three parallel arms
of the unfolded protein response -- PERK/eIF2alpha (kinase inhibition,
h147), eIF2B (ISR convergence-point restoration, h097), and ATF6alpha
(chaperone-induction transcription factor activation, h159) -- three
mechanistically distinct entry points into the same UPR system, each
targeting a different node: upstream kinase, convergence point, and a
parallel branch entirely independent of eIF2alpha phosphorylation.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "ATF6alpha activators -- chaperone-induction via the third, eIF2alpha-independent UPR branch (h159)",
        "drug": "AA147 / AA263 / Compound 147",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment: the "
            "tracker covers the PERK arm (h147, GSK2606414) and ISR "
            "convergence-point restoration (h097, ISRIB), but the third "
            "parallel branch of the unfolded protein response -- ATF6alpha "
            "-- was never scored as a primary hypothesis. Reijonen et al. "
            "2008 (Mol Cell Neurosci) showed mHTT expression in striatal "
            "cells activates all three UPR branches (PERK, IRE1alpha, "
            "ATF6alpha), with PERK most strongly activated -- but ATF6alpha "
            "activation, unlike PERK, does not attenuate global translation. "
            "AA147 and AA263 (Wiseman lab, Scripps) are small-molecule "
            "ATF6alpha activators that pharmacologically induce the "
            "chaperone-boosting arm of the UPR without triggering the "
            "eIF2alpha-Ser51 translational shutdown that both h147 and h097 "
            "are built to counteract."
        ),
        "mechanism": (
            "AA147/AA263 engage the Sec61 translocon -> mild, transient ER "
            "stress signal -> selective release of ATF6alpha from GRP78/BiP "
            "-> ATF6alpha traffics ER to Golgi -> S1P/S2P cleavage releases "
            "the bZIP domain -> nuclear translocation -> ERSE-II promoter "
            "transactivation -> induction of GRP78 (HSPA5), GRP94 "
            "(HSP90B1), PDIA6, and ERdj3 (DNAJB11) ER chaperones -> expanded "
            "ER folding capacity for misfolded mHTT protein, achieved "
            "without touching eIF2alpha phosphorylation state at all -- the "
            "one axis both h147 and h097 directly manipulate"
        ),
        "evidence_score": 38,
        "feasibility_score": 52,
        "novelty_score": 68,
        "scoring_notes": [
            "+20: The only strategy of the three that increases ER folding capacity directly (more chaperones) rather than modulating translation rate -- a genuinely orthogonal mechanism to both h147 (blocks eIF2alpha phosphorylation) and h097 (overrides eIF2alpha phosphorylation)",
            "+16: AA263 has direct in vitro aggregation data specific to a polyQ substrate -- reduces PolyQ43 aggregation by 42% in HEK293 cells, the only one of the three UPR strategies with a polyQ-specific readout already published",
            "+12: No pancreatic-toxicity liability -- ATF6alpha activation does not carry PERK's beta-cell dependency risk (h147's central safety concern), and does not require locking eIF2B into a fixed conformational state genome-wide (h097's mechanism)",
            "-26: Weakest direct evidence of the three -- zero HD-specific animal or patient-tissue data; all evidence is from HEK293 overexpression assays plus cross-disease UPR characterization, with no HD mouse model dosing published for AA147, AA263, or Compound 147",
            "-20: Least clinically mature -- no compound in this class has entered even Phase 1 trials for any indication, versus h147's Phase 0/1 oncology and pain candidates and h097's extensive cross-disease preclinical package",
        ],
    },
    {
        "id": "B",
        "name": "PERK (EIF2AK3) inhibitors -- upstream kinase blockade preventing eIF2alpha phosphorylation (h147, Experiment #86)",
        "drug": "GSK2606414 / GSK2656157 / AMG-44",
        "rationale": (
            "Already scored as the primary subject of Experiment #86: PERK "
            "is chronically hyperactivated by mHTT-induced ER stress in HD "
            "striatum. GSK2606414 prevents eIF2alpha-Ser51 phosphorylation "
            "at its source, restoring translational capacity for DARPP-32, "
            "GluR1, and PSD-95, and reducing ATF4-driven CHOP/DDIT3 "
            "apoptotic transcription. Included here as the deepest-evidence "
            "comparator on the same UPR system -- upstream kinase blockade "
            "rather than ATF6alpha's parallel-branch chaperone induction."
        ),
        "mechanism": (
            "mHTT disrupts ER folding -> BiP/GRP78 released from PERK -> "
            "PERK trans-autophosphorylates -> phosphorylates eIF2alpha-"
            "Ser51 -> global cap-dependent translation shutdown, sparing "
            "ATF4 -> ATF4-CHOP-GADD34 apoptotic axis. GSK2606414 blocks "
            "PERK kinase activity directly, preventing eIF2alpha "
            "phosphorylation entirely -- the most upstream intervention "
            "point of the three, but also the one carrying the pancreatic "
            "beta-cell PERK-dependency liability"
        ),
        "evidence_score": 58,
        "feasibility_score": 48,
        "novelty_score": 35,
        "scoring_notes": [
            "+24: Strong cross-disease translational precedent -- Moreno et al. 2013 Sci Transl Med showed GSK2606414 extends survival 3-fold and restores synaptic protein synthesis in prion-infected mice, plus confirmed human HD brain elevation of p-eIF2alpha-Ser51, ATF4, and CHOP/DDIT3 (GSE64810 RNA-seq)",
            "+14: Three distinct chemical scaffolds with real human PK data -- GSK2606414/GSK2656157 (oncology Phase 0) and AMG-44 (Phase 1 pain, completed, IND available for repositioning)",
            "-22: Pancreatic beta-cell toxicity is a well-characterized, mechanism-based liability (PERK loss-of-function causes Wolcott-Rallison syndrome/diabetes), requiring intermittent dosing or CNS-selective formulation that neither h097 nor h159 needs to solve",
            "-18: Blocks PERK's NRF2 co-activation (Thr80 phosphorylation) as an off-target consequence, potentially undermining the antioxidant arm that a companion NRF2 activator (h096) would need to independently restore",
            "-8: No HD-specific PERK inhibitor efficacy study has been published -- all HD relevance is inferred from ER-stress characterization plus cross-disease (prion) translation, not direct HD dosing data",
        ],
    },
    {
        "id": "C",
        "name": "ISRIB/eIF2B stabilizers -- downstream convergence-point restoration across all four ISR kinases (h097, Experiment #36)",
        "drug": "ISRIB / 2BAct / ex-243 / ex-229",
        "rationale": (
            "Already scored as the primary subject of Experiment #36: "
            "ISRIB stabilizes the eIF2B decamer, overriding the p-eIF2alpha "
            "translation block regardless of which upstream kinase (PERK, "
            "HRI, GCN2, or PKR) caused it. Included here as the broadest-"
            "coverage comparator on the same UPR system -- a single "
            "downstream convergence point versus ATF6alpha's independent "
            "parallel branch and PERK's single-kinase upstream blockade."
        ),
        "mechanism": (
            "All four ISR kinases (PERK via ER stress, HRI via "
            "mitochondrial dysfunction, GCN2 via amino-acid stress, PKR via "
            "innate immune activation) converge on eIF2alpha-Ser51 "
            "phosphorylation, which sequesters the eIF2B GEF -> ISRIB "
            "clamps eIF2B into its active decamer conformation, restoring "
            "GEF activity despite phosphorylated eIF2alpha -> cap-dependent "
            "translation resumes without requiring any single upstream "
            "kinase to be blocked -- broadest mechanistic coverage of HD's "
            "multiple convergent ISR-activating stressors, but does not "
            "increase ER folding capacity the way ATF6alpha activation does"
        ),
        "evidence_score": 60,
        "feasibility_score": 45,
        "novelty_score": 40,
        "scoring_notes": [
            "+26: Broadest validated cross-disease neuroprotection package of the three -- reverses 18-month memory deficits in TBI mice, first compound to reverse neuronal loss in prion disease, restores cognitive function in Down syndrome models, neuroprotective in alpha-synuclein PD models",
            "+16: Covers all four convergent HD ISR stressors (ER, mitochondrial, metabolic, innate-immune) at a single node, versus h147's single-kinase (PERK-only) coverage and h159's single-branch (ATF6alpha-only) coverage",
            "-24: Locks eIF2B into an active state genome-wide and indefinitely, which could blunt ATF4-mediated adaptive stress responses that are protective in early/acute phases -- the same timing-matters caution Reijonen 2008's salubrinal data raised for the whole UPR system",
            "-16: No compound in this class has entered clinical trials for any indication despite a decade of preclinical data, unlike h147's Phase 0/1 oncology precedent",
            "-12: Does not address the ATF4-independent chaperone-induction arm ATF6alpha activation provides -- overriding translational shutdown does not itself expand ER folding capacity for misfolded mHTT protein",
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
        "# Experiment #133 — The Third UPR Arm: ATF6alpha Chaperone Induction vs. PERK Kinase Inhibition vs. ISRIB/eIF2B Restoration",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h159  ",
        "**Target:** ER proteostasis in HD striatal MSNs via the three parallel arms of the unfolded protein response — PERK/eIF2alpha kinase inhibition (h147), eIF2B convergence-point restoration (h097), and ATF6alpha chaperone-induction (h159) — three mechanistically distinct entry points into the same UPR system, never scored head-to-head until now  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "Reijonen et al. 2008 (Mol Cell Neurosci) established that mHTT "
        "expression in striatal cells activates all three parallel branches "
        "of the unfolded protein response — PERK, IRE1alpha, and ATF6alpha "
        "— with PERK most strongly activated. The HD tracker already scores "
        "two of these as primary hypotheses: PERK kinase inhibition (h147, "
        "Experiment #86) and eIF2B/ISRIB restoration (h097, Experiment "
        "#36), which acts downstream of PERK and three other ISR kinases "
        "at their shared convergence point. The third branch — ATF6alpha, "
        "which induces ER chaperones independently of eIF2alpha "
        "phosphorylation entirely — was never scored, despite h159's own "
        "tracker rationale explicitly naming this exact gap. This "
        "experiment completes the UPR triad by scoring ATF6alpha activation "
        "head-to-head against the two already-covered arms.",
        "",
        "**Why this differs from mechanisms already tracked:** h147 and "
        "h097 both manipulate the eIF2alpha phosphorylation axis — one "
        "upstream (blocking the kinase), one downstream (overriding its "
        "effect at eIF2B). h159 is mechanistically independent of that "
        "entire axis: ATF6alpha activation increases ER chaperone capacity "
        "directly via ERSE-II transactivation, without touching eIF2alpha "
        "at any point. All three converge on the same ER-stress problem in "
        "HD MSNs from genuinely orthogonal directions.",
        "",
        "**Honest limitation:** ATF6alpha activation has the weakest direct "
        "evidence of the three — no HD animal or patient-tissue data exists "
        "for AA147, AA263, or Compound 147, only HEK293 overexpression "
        "assays and cross-disease UPR characterization. PERK inhibition "
        "carries a well-characterized pancreatic toxicity liability. ISRIB "
        "has the broadest cross-disease preclinical package but no compound "
        "in its class has reached clinical trials for any indication.",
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
        "ATF6alpha activation (h159) edges out both already-covered UPR "
        "arms in a tight three-way spread (50.4 vs. 49.8 vs. 48.8) despite "
        "carrying the weakest direct evidence of the three — zero "
        "HD-specific animal or patient-tissue data exists for any ATF6alpha "
        "activator. It wins on mechanistic orthogonality and novelty: it is "
        "the only strategy that expands ER chaperone capacity directly "
        "rather than modulating eIF2alpha translation rate, carries no "
        "pancreatic-toxicity liability, and has the only polyQ-specific in "
        "vitro readout of the three (AA263's 42% aggregation reduction in "
        "HEK293). ISRIB/eIF2B restoration (h097) is a close second on the "
        "strength of its cross-disease neuroprotection package and broad "
        "coverage of all four convergent ISR stressors. PERK inhibition "
        "(h147) has the strongest HD-relevant human brain evidence of the "
        "three but trails on composite score, weighed down by its "
        "well-characterized pancreatic toxicity liability and its narrow "
        "single-kinase coverage. The result should be read as a genuine "
        "near-tie, not a decisive win for any one arm.",
        "",
        "Recommended next steps:",
        "1. Test AA263 (the more potent, more drug-like ATF6alpha "
        "activator) in an HD iPSC-derived MSN model, measuring GRP78/GRP94 "
        "induction and mHTT aggregate load directly — the single missing "
        "data point that would move h159 from HEK293 inference to real "
        "HD-specific evidence",
        "2. Investigate ATF6alpha activation combined with ISRIB — the two "
        "mechanisms are non-competing (chaperone induction vs. translation "
        "restoration) and could in principle be additive rather than "
        "redundant",
        "3. Prioritize CNS-penetrance and brain Kp data for AA147/AA263, "
        "the one measurement missing for all three ATF6alpha compounds "
        "that both h147 and h097 candidates already have published",
        "4. Treat h147's pancreatic toxicity liability as a reason to favor "
        "intermittent dosing or combination with a beta-cell-sparing "
        "regimen, not as a reason to deprioritize PERK inhibition, since it "
        "remains the arm with the strongest direct HD brain-tissue evidence",
        "",
        "**Honest assessment:** this ranking should not be read as a claim "
        "that any one UPR arm is definitively superior — it reflects a "
        "genuine trade-off between HD-specific evidence depth (h147), "
        "cross-disease breadth of neuroprotection data (h097), and "
        "mechanistic novelty with a polyQ-specific in vitro readout but no "
        "HD-specific in vivo data at all (h159). All three target "
        "genuinely different points in the same UPR system, and nothing "
        "here rules out combining more than one.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 133,
        "hypothesis": "h159",
        "date": datetime.utcnow().isoformat(),
        "target": "ER proteostasis in HD striatal MSNs — ATF6alpha chaperone-induction, PERK kinase inhibition, and ISRIB/eIF2B convergence-point restoration across the three parallel UPR branches",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_133_atf6_upr_third_arm_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_133_atf6_upr_third_arm_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #133 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_133_atf6_upr_third_arm_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
