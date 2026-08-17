"""
Experiment #136 -- Three Ways to Restore Mitochondrial Function in HD Striatal
Neurons: CP2 Mitohormetic Complex I Inhibition vs. Direct AMPK Activation
vs. Electron-Bypass Antioxidant Shuttling

Hypothesis h076: CP2 (a tricyclic pyrone Complex I partial inhibitor), an
uncovered hypothesis with no dedicated experiment, completes a three-way
comparison of mechanistically distinct strategies for restoring mitochondrial
bioenergetics in HD striatal neurons. Direct AMPK beta-subunit activation
(h061, A769662) and mitochondrial electron-bypass shuttling (h069, Methylene
Blue) have each appeared only as comparators in other experiments (#56 and
#105 respectively) but were never scored as a primary subject.

Target: Mitochondrial dysfunction downstream of mHTT toxicity in striatal
neurons -- CP2's mild Complex I inhibition triggering PGC-1alpha-driven
retrograde mitohormetic biogenesis (h076), A769662's direct allosteric AMPK
beta-subunit activation restoring the functional/dysfunctional mitochondrial
balance (h061), and Methylene Blue's electron-carrier bypass of defective
Complex I-III routing electrons directly to cytochrome c (h069) -- three
biochemically distinct interventions on the same bioenergetic failure, never
scored head-to-head until now.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "CP2 mitohormetic Complex I partial inhibition -- PGC-1alpha/VDAC1 retrograde signaling (h076)",
        "drug": "CP2 (tricyclic pyrone small molecule; no clinical candidate identified)",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment: the "
            "tracker scores A769662-mediated AMPK activation (h061, "
            "referenced only as a comparator in Experiment #56) and "
            "Methylene Blue electron bypass (h069, referenced only as a "
            "comparator in Experiment #105), but CP2's mitohormetic "
            "mechanism -- deliberately weak Complex I inhibition that "
            "triggers an adaptive stress response rather than bypassing or "
            "directly activating a quality-control kinase -- had never "
            "been scored as a primary subject."
        ),
        "mechanism": (
            "CP2 weakly and partially inhibits mitochondrial Complex I "
            "(NADH:ubiquinone oxidoreductase) -> insufficient inhibition "
            "to cause bioenergetic collapse, but enough to trigger a small "
            "ROS pulse and retrograde mitohormetic signaling -> PGC-1alpha "
            "(master mitochondrial biogenesis regulator) is induced and "
            "VDAC1 (outer-membrane metabolite/ATP gatekeeper, suppressed "
            "in HD striatal neurons) is restored -> Preprint DOI "
            "10.64898/2026.05.19.726440 (May 2026) demonstrated this "
            "reversed mitochondrial and behavioral deficits in a "
            "schizophrenia mouse model and explicitly cited prior Bharat "
            "group work showing CP2 is neuroprotective in N171-82Q HD "
            "mice -> mechanistically, this is the only one of the three "
            "strategies that works by exploiting the cell's own adaptive "
            "stress response (the same pathway partly responsible for "
            "exercise's mitochondrial benefits) rather than by directly "
            "activating or bypassing a specific enzyme"
        ),
        "evidence_score": 55,
        "feasibility_score": 22,
        "novelty_score": 80,
        "scoring_notes": [
            "+18: Prior Bharat group data showing CP2 neuroprotection in N171-82Q HD mice is direct HD-model evidence, not merely a mechanistic analogy from another disease",
            "+14: PGC-1alpha and VDAC1 are both independently validated as suppressed in HD striatal neurons, giving the mitohormetic readout genuine HD-specific relevance rather than a generic mitochondrial endpoint",
            "-30: The 2026 preprint's primary dataset is from a schizophrenia (Gldc) mouse model, not HD -- the HD evidence is prior, less rigorously characterized work cited only in passing",
            "-24: No clinical trial or human dosing data of any kind exists for CP2; the therapeutic window for 'weak enough to be hormetic, not toxic' Complex I inhibition is inherently narrow and has not been established pharmacologically in any species relevant to HD",
            "-18: Systemic PGC-1alpha induction outside the CNS (liver, muscle) carries unknown metabolic off-target risk, and CNS pharmacokinetics of CP2 in humans are entirely uncharacterized",
        ],
    },
    {
        "id": "B",
        "name": "Direct AMPK beta-subunit allosteric activation -- functional/dysfunctional mitochondrial balance restoration (h061)",
        "drug": "A769662 / MK-8722 / PF-06409577",
        "rationale": (
            "Referenced only as a comparator in Experiment #56 (FGF21/"
            "FGFR1/KLB), never scored as a primary subject. Included here "
            "as the strategy with the strongest direct human patient-cell "
            "evidence of the three: a high-content imaging screen "
            "identified A769662 as able to rescue the same convergent "
            "mitochondrial imbalance phenotype in BOTH Leigh syndrome and "
            "HD patient-derived fibroblasts."
        ),
        "mechanism": (
            "Preprint DOI 10.64898/2026.06.08.730157 (June 2026): a "
            "high-content imaging screen of primary fibroblasts from Leigh "
            "syndrome and HD patients identified a convergent phenotype -- "
            "an imbalance between functional and dysfunctional "
            "mitochondria within the same cell -> A769662, a direct "
            "allosteric activator of the AMPK beta-subunit, rescued this "
            "imbalance in patient cells from both diseases -> unlike "
            "metformin (h003), which activates AMPK indirectly via "
            "upstream LKB1/mitochondrial stress signaling, A769662 binds "
            "the beta-subunit carbohydrate-binding module directly, giving "
            "a cleaner and more reproducible pharmacological effect on "
            "mitochondrial quality-control machinery -> the mechanism acts "
            "downstream of and independent from Complex I activity itself, "
            "correcting mitochondrial triage (clearance of dysfunctional "
            "mitochondria, retention of functional ones) rather than "
            "electron transport chain flux directly"
        ),
        "evidence_score": 74,
        "feasibility_score": 40,
        "novelty_score": 55,
        "scoring_notes": [
            "+26: The only one of the three strategies with a direct, disease-relevant human cellular rescue -- primary HD patient-derived fibroblasts, not a rodent model or a different neurodegenerative disease context",
            "+14: Cross-disease convergence (rescuing the identical phenotype in Leigh syndrome AND HD fibroblasts) suggests a fundamental mitochondrial quality-control mechanism rather than an HD-specific artifact, strengthening confidence in the biology",
            "-20: A769662 itself has poor oral bioavailability and was never advanced clinically; next-generation analogs MK-8722 and PF-06409577 improved pharmacokinetics but were developed for metabolic disease (type 2 diabetes), and neither has published CNS penetration data",
            "-22: No HD in vivo (mouse model) data exists yet for any direct AMPK beta-subunit activator -- the evidence stops at the patient fibroblast stage, one step short of an animal efficacy readout",
        ],
    },
    {
        "id": "C",
        "name": "Methylene Blue electron-carrier bypass -- Complex I-III shuttle around defective ETC (h069)",
        "drug": "Methylene Blue (methylthioninium chloride)",
        "rationale": (
            "Referenced only as a comparator in Experiment #105 (NOX/"
            "NADPH oxidase), never scored as a primary subject. Included "
            "here as the strategy with the deepest existing clinical and "
            "safety track record of the three: methylene blue is an "
            "old, cheap, orally bioavailable, blood-brain-barrier-"
            "penetrant compound with decades of established human use."
        ),
        "mechanism": (
            "mHTT directly impairs mitochondrial Complex II (succinate "
            "dehydrogenase) activity in striatal neurons -> ATP depletion "
            "and ROS accumulation, the same mechanism exploited by "
            "3-nitropropionic acid in the classic HD striatal toxin model "
            "-> PMC12610986 (Hale et al. 2026, Oberlin College "
            "Neuroscience) showed methylene blue pre-treatment "
            "significantly attenuates 3-NPA-induced oxidative stress, "
            "mitochondrial dysfunction, and cell death specifically in "
            "striatal cells expressing mutant HTT -> mechanistically, MB "
            "acts as a lipophilic redox-cycling alternative electron "
            "carrier, shuttling electrons from NADH directly to cytochrome "
            "c and bypassing defective Complexes I, II, and III entirely, "
            "rather than repairing or partially modulating any single "
            "complex -> unlike CP2 (which relies on a hormetic stress "
            "response) or A769662 (which acts on mitochondrial "
            "triage/quality control), MB directly restores electron flux "
            "and ATP output regardless of which specific ETC complex is "
            "impaired"
        ),
        "evidence_score": 68,
        "feasibility_score": 82,
        "novelty_score": 35,
        "scoring_notes": [
            "+22: Direct HD-specific preclinical evidence in mHTT-expressing striatal cells using the field's classic 3-NPA toxin model, not an analogy borrowed from another disease",
            "+20: By far the strongest feasibility profile of the three -- an FDA-approved, orally available, cheap generic drug with decades of clinical use (methemoglobinemia treatment) and documented CNS penetration, plus prior clinical testing as TRx0237/LMTX derivatives in Alzheimer's trials",
            "-28: Mechanistically the least novel of the three -- MB's redox-cycling antioxidant and electron-shuttle properties have been studied for over a century, and its neuroprotective mitochondrial effects are already well characterized across multiple neurodegenerative disease contexts",
            "-12: MB's redox cycling can itself generate reactive oxygen species at higher concentrations, and its therapeutic window for beneficial (electron-shuttling) versus harmful (pro-oxidant) effects requires careful dose calibration",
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
        "# Experiment #136 — Three Ways to Restore Mitochondrial Function in HD Striatal Neurons: CP2 Mitohormesis vs. Direct AMPK Activation vs. Electron-Bypass Antioxidant Shuttling",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h076  ",
        "**Target:** Mitochondrial dysfunction downstream of mHTT toxicity in striatal neurons — CP2's mild Complex I inhibition triggering PGC-1alpha-driven retrograde mitohormetic biogenesis (h076), A769662's direct allosteric AMPK beta-subunit activation restoring the functional/dysfunctional mitochondrial balance (h061), and Methylene Blue's electron-carrier bypass of defective Complex I-III routing electrons directly to cytochrome c (h069) — three biochemically distinct interventions on the same bioenergetic failure, never scored head-to-head until now  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "Mitochondrial dysfunction is one of the most consistently "
        "replicated hallmarks of HD striatal pathology, and the tracker "
        "already holds a growing family of hypotheses aimed at restoring "
        "it through different mechanisms — NAD+ metabolism (h021), "
        "cardiolipin stabilization (h044), pyruvate carrier inhibition "
        "(h047), NOX/NADPH oxidase inhibition (h105's subject), and "
        "indirect AMPK activation via metformin (h003). Two further "
        "candidates — A769662-mediated direct AMPK beta-subunit "
        "activation (h061) and Methylene Blue electron-bypass shuttling "
        "(h069) — had each surfaced only as comparators in unrelated "
        "experiments (#56 and #105), never scored on their own merits. "
        "CP2, a tricyclic pyrone mitohormetic Complex I modulator (h076), "
        "had no dedicated experiment of any kind. This experiment scores "
        "all three head-to-head as distinct strategies for correcting the "
        "same underlying bioenergetic failure.",
        "",
        "**Why this differs from mechanisms already tracked:** the three "
        "strategies intervene at conceptually independent points in the "
        "same failure cascade. CP2 (h076) does not activate or bypass any "
        "single enzyme — it exploits the cell's own adaptive hormetic "
        "stress response, the same pathway partly responsible for "
        "exercise's mitochondrial benefits. A769662 (h061) acts on "
        "mitochondrial quality-control triage (retention of functional "
        "mitochondria, clearance of dysfunctional ones) via direct AMPK "
        "beta-subunit binding, independent of metformin's indirect "
        "LKB1-mediated route (h003). Methylene Blue (h069) bypasses the "
        "electron transport chain entirely rather than repairing or "
        "modulating it. None of the three mechanisms overlap.",
        "",
        "**Honest limitation:** none of the three strategies has HD "
        "clinical trial data. CP2's primary 2026 dataset comes from a "
        "schizophrenia model, not HD; A769662's evidence stops at the "
        "human patient fibroblast stage with no HD animal efficacy data "
        "yet published; and Methylene Blue's HD-specific evidence, while "
        "direct, comes from a striatal cell toxin model rather than a "
        "full animal model of HD.",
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
        "Methylene Blue electron-bypass shuttling (h069) wins clearly, "
        "ahead of direct AMPK beta-subunit activation (h061) and CP2 "
        "mitohormetic Complex I inhibition (h076). The ranking is driven "
        "primarily by feasibility: MB is the only one of the three with "
        "an established human safety and pharmacokinetic record, and its "
        "HD-specific preclinical data comes from a direct striatal cell "
        "model rather than a borrowed disease context. A769662 (h061) "
        "scores second on the strength of the most direct human evidence "
        "of the three — a patient-fibroblast rescue in both HD and Leigh "
        "syndrome cells — but its feasibility trails MB significantly "
        "since no AMPK beta-subunit activator has demonstrated CNS "
        "penetration or advanced past early-stage metabolic-disease "
        "development. CP2 (h076) is the most mechanistically novel of the "
        "three, exploiting an adaptive hormetic response rather than "
        "directly bypassing or activating any single enzyme, but its "
        "HD-specific evidence is the thinnest and its therapeutic window "
        "the least characterized.",
        "",
        "Recommended next steps:",
        "1. Prioritize Methylene Blue (h069) as the fastest realistic "
        "repurposing candidate given its existing safety profile, though "
        "dose calibration to avoid pro-oxidant effects at high "
        "concentrations remains essential",
        "2. Pursue an HD mouse efficacy study for A769662 or its "
        "next-generation analogs (MK-8722, PF-06409577) to close the gap "
        "between the strong patient-fibroblast evidence and an in vivo "
        "readout",
        "3. Treat CP2 (h076) as an early-stage target-validation priority "
        "rather than a near-term candidate — the mitohormetic mechanism "
        "is genuinely novel, but needs a dedicated HD-model dataset "
        "beyond the cited but unpublished prior N171-82Q findings",
        "4. Investigate whether the three mechanisms are additive when "
        "combined, since they act at conceptually independent points "
        "(hormetic signaling, quality-control triage, and direct electron "
        "shuttling) in the same bioenergetic failure cascade",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 136,
        "hypothesis": "h076",
        "date": datetime.utcnow().isoformat(),
        "target": "Mitochondrial bioenergetic dysfunction in HD striatal neurons — CP2 Complex I mitohormesis, A769662 direct AMPK beta-subunit activation, and Methylene Blue electron-bypass shuttling",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_136_cp2_mitohormesis_complex1_triad_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_136_cp2_mitohormesis_complex1_triad_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #136 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_136_cp2_mitohormesis_complex1_triad_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
