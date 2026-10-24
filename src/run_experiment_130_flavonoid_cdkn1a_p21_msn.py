"""
Experiment #130 -- The CDKN1A/p21 MSN Survival Axis: Direct Transcriptional
Induction vs. Indirect p53-Mediated Induction vs. Downstream Protein
Stabilization

Hypothesis h079: Quercetin / luteolin, uncovered hypotheses with no
dedicated experiment, are flavonoids that directly activate CDKN1A/p21
transcription via Sp1 -- a p53-independent pathway -- in striatal medium
spiny neurons (MSNs). PMID 42409247 established that CDKN1A has a
non-canonical, cell-cycle-independent neuroprotective function specific to
MSNs, and that CDKN1A loss accelerates MSN death under mHTT challenge.

Target: the CDKN1A/p21 MSN survival axis -- three different intervention
points on the same protective node: direct p53-independent transcriptional
activation of CDKN1A via Sp1 (h079), indirect p53-mediated transcriptional
activation of CDKN1A via MDM2 blockade (h059), and downstream stabilization
of existing p21 protein by preventing its CDK-mediated degradation (h052).
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "CDK4/6 inhibitors -- downstream p21 protein stabilization, FDA-approved CNS-penetrant scaffold (h052, comparator)",
        "drug": "Palbociclib / Abemaciclib / Ribociclib -- oral CDK4/6 inhibitors",
        "rationale": (
            "The already-tracked comparator furthest along in clinical "
            "use: abemaciclib (Verzenio) is FDA-approved and has "
            "demonstrated CNS penetration in brain-metastasis trials. "
            "CDK4/6 inhibitors act purely downstream -- preventing "
            "CDK-mediated phosphorylation and degradation of whatever p21 "
            "protein is already present -- rather than inducing new "
            "CDKN1A transcription the way h079 and h059 each do."
        ),
        "mechanism": (
            "CDK4/6 inhibition blocks phosphorylation of p21 at "
            "degradation-priming residues, extending the half-life of "
            "existing p21 protein in post-mitotic MSNs -- amplifying the "
            "size of a fixed p21 pool rather than expanding transcription "
            "of the CDKN1A gene, the node both h079 (Sp1-driven) and h059 "
            "(p53-driven) act on instead"
        ),
        "evidence_score": 40,
        "feasibility_score": 74,
        "novelty_score": 22,
        "scoring_notes": [
            "+22: Only strategy of the three that is already FDA-approved with demonstrated human CNS penetration (abemaciclib, brain-metastasis trials) -- no first-in-indication safety unknowns",
            "+12: Oral small molecule, established manufacturing and dosing regimens from oncology use",
            "+8: PMID 42409247's finding that CDKN1A protects MSNs was itself partly motivated by observing p21 protein turnover, giving this mechanism a direct experimental anchor",
            "-16: Acts only on protein stability of existing p21 -- does nothing to increase CDKN1A transcription, so its ceiling is capped by however much p21 mRNA the MSN is still producing",
            "-12: Chronic CDK4/6 inhibition carries class-wide myelosuppression and GI toxicity risk in oncology dosing, an unresolved tolerability question for indefinite CNS use in HD",
        ],
    },
    {
        "id": "B",
        "name": "MDM2 inhibitors -- indirect p53-mediated CDKN1A transcriptional induction, clinical-stage oncology scaffolds (h059)",
        "drug": "Nutlin-3a / Idasanutlin (RG7388) / Navtemadlin (AMG-232) -- MDM2-p53 interaction inhibitors",
        "rationale": (
            "An uncovered hypothesis with no dedicated experiment: MDM2 "
            "inhibitors block MDM2-mediated ubiquitination of p53, "
            "stabilizing p53 which then transcriptionally upregulates "
            "CDKN1A. This is upstream of and distinct from h052 (which "
            "stabilizes existing p21 protein rather than inducing new "
            "transcription), and mechanistically distinct from h079 "
            "(which activates CDKN1A transcription through Sp1, "
            "independent of p53 status)."
        ),
        "mechanism": (
            "MDM2 inhibition at the p53-binding pocket blocks MDM2-"
            "mediated p53 ubiquitination and proteasomal degradation, "
            "stabilizing p53 protein and driving p53-response-element-"
            "mediated transcription of CDKN1A -- new p21 mRNA synthesis "
            "gated entirely by p53 pathway integrity, upstream of h052's "
            "protein-stability node and running parallel to, but "
            "dependent on a different transcription factor than, h079's "
            "Sp1-driven route"
        ),
        "evidence_score": 42,
        "feasibility_score": 52,
        "novelty_score": 48,
        "scoring_notes": [
            "+18: Clinical-stage scaffolds already in human oncology trials -- idasanutlin (Phase 1/2) and navtemadlin (Phase 1) provide real dosing and pharmacokinetic data, even outside HD",
            "+12: Directly induces new CDKN1A transcription rather than only stabilizing existing protein, addressing h052's stated ceiling",
            "+10: Nutlin-3a is orally bioavailable and mechanistically well-characterized, giving a fast preclinical HD-model entry point",
            "-14: p53 pathway activation carries a class-wide apoptosis-induction liability in dividing cells -- MSNs are post-mitotic, but systemic exposure still raises a p53-mediated senescence/apoptosis risk in other tissues that h079's more targeted Sp1 route may not share",
            "-12: CDKN1A induction here is entirely contingent on functional p53 signaling in aging or stressed MSNs, a pathway HD pathology itself may partially compromise -- a dependency neither h052 nor h079 shares",
        ],
    },
    {
        "id": "C",
        "name": "Flavonoids (quercetin / luteolin) -- direct p53-independent Sp1-mediated CDKN1A induction, strong safety record (h079)",
        "drug": "Quercetin / Luteolin -- dietary flavonoids with CDKN1A/p21 transcriptional activation activity",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment that "
            "targets CDKN1A most directly: quercetin and luteolin activate "
            "CDKN1A/p21 transcription via Sp1, a p53-independent pathway, "
            "with established CNS penetrance and strong long-term human "
            "safety records from dietary-supplement and nutraceutical use. "
            "Unlike h052 (downstream protein stabilization) or h059 "
            "(p53-dependent transcriptional induction), this approach "
            "activates CDKN1A directly as a survival factor without "
            "depending on p53 pathway integrity or acting only on the "
            "existing protein pool."
        ),
        "mechanism": (
            "Quercetin and luteolin activate Sp1-dependent transcription "
            "at GC-box elements in the CDKN1A promoter, inducing p21 mRNA "
            "synthesis independent of p53 status -- a route that remains "
            "available even if p53 signaling is degraded by HD pathology "
            "(the dependency h059 carries), and one that expands the p21 "
            "transcript pool rather than only extending the half-life of "
            "protein already present (the ceiling h052 is capped by)"
        ),
        "evidence_score": 34,
        "feasibility_score": 62,
        "novelty_score": 58,
        "scoring_notes": [
            "+16: Only strategy of the three whose CDKN1A induction is p53-independent -- remains available even if HD pathology degrades p53 pathway integrity, a dependency both h052 (indirectly, via p21 turnover) and h059 (directly) do not share",
            "+14: Decades of human dietary and supplement exposure data give an unusually strong baseline safety record for chronic CNS dosing, without oncology-associated apoptosis-induction concerns",
            "+10: CNS-penetrant and orally bioavailable, with no neurosurgical delivery or gene-therapy manufacturing requirement",
            "-18: No dedicated HD animal model or MSN-specific dosing study yet exists for either flavonoid -- the CDKN1A-Sp1 mechanism is established in other tissue contexts, not yet demonstrated in striatal MSNs under mHTT challenge",
            "-10: Flavonoid pharmacokinetics (low bioavailability, rapid glucuronidation/sulfation) are a known class-wide liability that could limit sustained CNS CDKN1A induction at tolerable oral doses",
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
        "# Experiment #130 — The CDKN1A/p21 MSN Survival Axis: Direct Transcriptional Induction vs. Indirect p53-Mediated Induction vs. Downstream Protein Stabilization",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h079  ",
        "**Target:** CDKN1A/p21 MSN survival axis — direct p53-independent Sp1-mediated transcriptional induction, indirect p53-mediated transcriptional induction via MDM2 blockade, and downstream stabilization of existing p21 protein, as three intervention points on the same neuroprotective node in striatal medium spiny neurons  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "PMID 42409247 established that CDKN1A (p21/WAF1/CIP1) has a "
        "non-canonical, cell-cycle-independent neuroprotective function "
        "specific to striatal medium spiny neurons (MSNs) — the neurons "
        "most vulnerable to mHTT toxicity. CDKN1A loss accelerates MSN "
        "death under mHTT challenge; CDKN1A upregulation is protective. "
        "Three tracked hypotheses target this single node at three "
        "different points: quercetin/luteolin (h079) activate CDKN1A "
        "transcription directly via Sp1, independent of p53 status; "
        "MDM2 inhibitors (h059) stabilize p53, which then transcriptionally "
        "upregulates CDKN1A; and CDK4/6 inhibitors (h052) act purely "
        "downstream, preventing degradation of whatever p21 protein "
        "already exists. This is the first experiment to compare all "
        "three CDKN1A-axis strategies directly against each other.",
        "",
        "**Why this differs from mechanisms already tracked:** h052 "
        "(CDK4/6 inhibitors, FDA-approved with demonstrated human CNS "
        "penetration via abemaciclib) is the clinically furthest along, "
        "but only extends the half-life of existing p21 protein — it "
        "cannot increase the size of the p21 pool. h059 (MDM2 inhibitors, "
        "clinical-stage oncology scaffolds) induces new CDKN1A "
        "transcription, but only through a p53-dependent route that HD "
        "pathology itself may compromise. h079 (flavonoids) is the only "
        "strategy that induces new CDKN1A transcription through a "
        "p53-independent path, at the cost of having no HD-specific "
        "animal or MSN dosing data yet.",
        "",
        "**Honest limitation:** none of the three strategies has been "
        "tested in an HD-specific MSN model for CDKN1A induction. h052's "
        "CNS-penetration and safety data come from oncology brain-"
        "metastasis use, not HD. h059's dosing data come entirely from "
        "cancer trials in dividing cells, where p53 pathway activation "
        "has a very different risk profile than in post-mitotic neurons. "
        "h079's Sp1-CDKN1A mechanism is established in other tissue "
        "contexts but not yet demonstrated in striatal MSNs under mHTT "
        "challenge, and flavonoid bioavailability is a known class-wide "
        "pharmacokinetic liability.",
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
        "Flavonoids (h079) edge out the other two strategies by a narrow "
        "margin (49.8 vs. 47.4 vs. 47.0) — the only strategy of the three "
        "whose CDKN1A induction does not depend on p53 pathway integrity, "
        "combined with a strong human safety record from decades of "
        "dietary and supplement exposure, is enough to offset having the "
        "lowest direct evidence score of the three. CDK4/6 inhibitors "
        "(h052) score a close second: being FDA-approved with demonstrated "
        "human CNS penetration gives it the best feasibility of the three, "
        "but acting only on existing p21 protein rather than inducing new "
        "transcription caps its novelty and keeps it from pulling ahead. "
        "MDM2 inhibitors (h059) rank third, essentially tied with h052 — "
        "clinical-stage oncology scaffolds give it real human PK data, but "
        "its CDKN1A induction is entirely contingent on functional p53 "
        "signaling that HD pathology may itself compromise, a dependency "
        "neither of the other two strategies shares.",
        "",
        "Recommended next steps:",
        "1. Test whether flavonoid-driven Sp1 induction and CDK4/6-driven "
        "protein stabilization are additive in HD mouse models, since one "
        "increases the p21 transcript pool and the other extends the "
        "half-life of the resulting protein — complementary rather than "
        "competing mechanisms",
        "2. Measure p53 pathway integrity directly in aged HD mouse "
        "striatal MSNs before advancing MDM2 inhibitors, since h059's "
        "entire mechanism depends on a signaling axis HD pathology may "
        "partially degrade",
        "3. Prioritize a bioavailability-optimized flavonoid formulation "
        "(e.g. quercetin phytosome or luteolin nanoemulsion) for any "
        "in vivo HD dosing study, given the class-wide pharmacokinetic "
        "liability flagged in scoring",
        "4. Evaluate whether CDKN1A mRNA induction (not just p21 protein "
        "level) can be measured directly in HD iPSC-MSN models to "
        "distinguish transcriptional induction (h079, h059) from protein "
        "stabilization (h052) empirically, rather than by mechanism alone",
        "",
        "**Honest assessment:** the composite scores here are close enough "
        "(within 2.8 points across all three strategies) that this ranking "
        "should not be read as a strong recommendation for flavonoids over "
        "the other two — it reflects a narrow scoring-model edge from "
        "p53-independence and safety record, not a demonstrated efficacy "
        "advantage. None of the three strategies has confirmed CDKN1A "
        "induction in an HD-specific MSN model; all three ultimately trace "
        "back to a single supporting citation (PMID 42409247) for the "
        "target's protective role, not for any candidate's efficacy.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 130,
        "hypothesis": "h079",
        "date": datetime.utcnow().isoformat(),
        "target": "CDKN1A/p21 MSN survival axis — direct p53-independent Sp1-mediated transcriptional induction, indirect p53-mediated transcriptional induction via MDM2 blockade, and downstream stabilization of existing p21 protein, as three intervention points on the same neuroprotective node in striatal medium spiny neurons",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_130_flavonoid_cdkn1a_p21_msn_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_130_flavonoid_cdkn1a_p21_msn_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #130 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_130_flavonoid_cdkn1a_p21_msn_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
