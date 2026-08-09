"""
Experiment #111 — HRN001 (Harness Therapeutics): ASO-Driven FAN1 Upregulation in HD

Hypothesis h177: On 2026-02-16, Harness Therapeutics nominated HRN001, an
antisense oligonucleotide (ASO) built on its proprietary MISBA (microRNA
site-blocking ASO) platform, as its lead HD drug candidate. HRN001 is designed
to drive controlled upregulation of FAN1, a genome-wide-significant GeM-HD GWAS
modifier of HD age of onset that cleaves CAG-hairpin intermediates and
counteracts MutS-beta (MSH2/MSH3)-driven somatic CAG repeat expansion.

Target: FAN1 nuclease (protective arm of somatic CAG instability)
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "HRN001 — MISBA-platform ASO FAN1 upregulator (Harness Therapeutics)",
        "drug": "HRN001 (Harness Therapeutics, microRNA site-blocking ASO)",
        "rationale": (
            "HRN001 is a named, platform-based clinical-stage candidate nominated as "
            "Harness Therapeutics' lead HD program in February 2026, with a Clinical "
            "Advisory Board formed to support first-in-human studies targeted for 2027. "
            "It works by blocking a microRNA binding site on FAN1 mRNA, relieving "
            "endogenous microRNA-mediated repression and driving controlled upregulation "
            "of FAN1 protein — a genetically validated protective modifier of HD age of "
            "onset."
        ),
        "mechanism": (
            "HRN001 ASO → blocks microRNA site on FAN1 3'UTR → relieved repression → "
            "increased FAN1 nuclease protein level → enhanced cleavage of CAG-hairpin "
            "intermediates → reduced net somatic CAG repeat expansion in striatal neurons"
        ),
        "evidence_score": 42,
        "feasibility_score": 58,
        "novelty_score": 70,
        "scoring_notes": [
            "+18: FAN1 is a genome-wide-significant GeM-HD GWAS modifier of HD age of onset — the strongest human genetic validation a target can have",
            "+12: Real, named, platform-based candidate (MISBA) with a defined mechanism, not a conceptual placeholder",
            "+10: ASO chemistry has multiple clinical precedents in HD (tominersen, WVE-003/h084), giving the delivery modality translational precedent",
            "-20: Fully preclinical — no human safety, PK, or efficacy data; first-in-human trials not targeted until 2027",
            "-15: No public disclosure yet of route of administration, dosing, or preclinical FAN1-upregulation magnitude / downstream CAG-expansion effect size",
            "-10: Upregulating a DNA-repair-adjacent nuclease systemically carries a theoretical off-target genome-stability risk not yet characterized for HRN001",
        ],
    },
    {
        "id": "B",
        "name": "Small-molecule FAN1 stabilizer (conceptual, h062 framing)",
        "drug": "None — no compound exists; hypothetical small-molecule FAN1 stabilizer/activator",
        "rationale": (
            "The alternative route to the same target is a small molecule that "
            "stabilizes FAN1 protein, enhances its nuclear localization, or increases "
            "its CAG-hairpin cleavage rate directly, rather than upregulating FAN1 "
            "expression via an ASO. FAN1 has published crystal structures (PDB 4RIA, "
            "4R8C), making structure-based small-molecule screening feasible in "
            "principle, and an oral small molecule would avoid the intrathecal/parenteral "
            "delivery burden of an ASO."
        ),
        "mechanism": (
            "Hypothetical small molecule → binds FAN1 nuclease domain → stabilizes "
            "active conformation or increases catalytic rate → enhanced CAG-hairpin "
            "cleavage → reduced somatic CAG expansion, independent of raising total "
            "FAN1 protein level"
        ),
        "evidence_score": 25,
        "feasibility_score": 35,
        "novelty_score": 50,
        "scoring_notes": [
            "+15: FAN1 nuclease domain has published crystal structures, making structure-based drug design tractable in principle",
            "+10: An oral small molecule would avoid ASO delivery burden (intrathecal dosing) if a chronic route is required",
            "-25: No compound exists at any stage — fully hypothetical, unlike HRN001 which is a real nominated candidate",
            "-15: Stabilizing catalytic activity is mechanistically harder to achieve pharmacologically than simply increasing expression via ASO",
            "-10: No company or program is currently pursuing this route, versus HRN001's active clinical-development path",
        ],
    },
    {
        "id": "C",
        "name": "Combination — HRN001 (boost FAN1) + MSH3 ASO/disruptor (suppress MutS-beta)",
        "drug": "HRN001 (Harness Therapeutics) + MSH3-targeting ASO or small-molecule disruptor (h112)",
        "rationale": (
            "FAN1 (protective) and MSH2/MSH3 (pathological) act on the same CAG-hairpin "
            "intermediate from opposite directions: MutS-beta stabilizes and promotes "
            "expansion of the hairpin, while FAN1 cleaves it. Simultaneously boosting "
            "FAN1 (HRN001) and suppressing MSH3 (h112) could in principle produce an "
            "additive or synergistic reduction in somatic CAG expansion rate beyond "
            "either intervention alone, since they are non-redundant nodes on the same "
            "mismatch-repair pathway."
        ),
        "mechanism": (
            "HRN001 (raise FAN1 cleavage capacity) + MSH3 ASO/disruptor (reduce MutS-beta "
            "hairpin-stabilizing activity) → combined shift of the CAG-hairpin "
            "resolution/expansion balance toward net cleavage → potentially greater net "
            "suppression of somatic CAG instability than either monotherapy"
        ),
        "evidence_score": 30,
        "feasibility_score": 25,
        "novelty_score": 65,
        "scoring_notes": [
            "+15: Mechanistically well-motivated — targets opposing nodes of the same experimentally established MMR pathway, not two unrelated mechanisms",
            "+10: Both individual components (HRN001, MSH3-targeting agents in h112) are real, named clinical-stage or advanced-preclinical programs",
            "-25: No combination trial exists or is planned; would require two independent sponsors/programs to align, a major practical barrier",
            "-15: Combining two agents that each modulate DNA mismatch-repair machinery raises compounded genome-stability and off-target risk that neither monotherapy's safety data can address alone",
            "-10: Additive/synergistic benefit is a plausible but entirely untested hypothesis at this stage",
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
        "# Experiment #111 — HRN001 (Harness Therapeutics): ASO-Driven FAN1 Upregulation in HD",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h177  ",
        "**Target:** FAN1 nuclease (protective arm of somatic CAG repeat instability)  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "On 2026-02-16, Harness Therapeutics announced nomination of HRN001 as its "
        "lead drug candidate for Huntington's disease and formed a Clinical Advisory "
        "Board to support its path to first-in-human trials targeted for 2027. HRN001 "
        "is an antisense oligonucleotide built on Harness's proprietary MISBA "
        "(microRNA site-blocking ASO) platform, designed to drive controlled "
        "upregulation of FAN1 — a structure-specific endonuclease and genome-wide-"
        "significant GeM-HD GWAS modifier of HD age of onset. FAN1 cleaves CAG-hairpin "
        "intermediates formed during DNA repair, directly counteracting the net CAG "
        "expansion driven by MutS-beta (MSH2/MSH3). FAN1 loss-of-function variants "
        "accelerate somatic expansion in human HD cohorts; FAN1 gain-of-function delays "
        "clinical onset.",
        "",
        "**Why this differs from mechanisms already tracked:** h062 already tracks "
        "'FAN1 pathway stabilizers' as a purely conceptual hypothesis — no compound, "
        "company, or delivery platform attached. HRN001 is the first real, named, "
        "platform-based clinical-stage candidate built specifically to upregulate FAN1, "
        "so this experiment evaluates it directly rather than the generic small-"
        "molecule framing in h062. It is also mechanistically complementary to (not "
        "redundant with) h013/h086 (CRISPR ablation of the pathological MSH3 arm) and "
        "h112 (MSH3 ASO/small-molecule disruptors), which all suppress the expansion-"
        "DRIVING side of the same pathway rather than boosting the expansion-"
        "SUPPRESSING FAN1 side.",
        "",
        "**Honest limitation:** Harness Therapeutics has disclosed only the nomination "
        "milestone and mechanism class (MISBA-platform ASO upregulating FAN1). No "
        "public preclinical efficacy data (e.g. magnitude of FAN1 upregulation, "
        "resulting change in CAG-expansion rate, or route of administration) is "
        "available as of this pipeline run. Scores below reflect that gap.",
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
        "HRN001 leads on composite score primarily because it is a real, named, "
        "actively-developed clinical-stage candidate with a genetically validated "
        "target, not because HD-specific efficacy data exists yet — none does. The "
        "small-molecule alternative (Strategy B) remains fully hypothetical with no "
        "program behind it, and the combination approach (Strategy C) is scientifically "
        "motivated but has no trial precedent and compounds genome-stability risk.",
        "",
        "Recommended next steps:",
        "1. Monitor Harness Therapeutics disclosures for preclinical efficacy data "
        "(FAN1 upregulation magnitude, CAG-expansion rate change in animal models)",
        "2. Track IND-enabling study progress ahead of the targeted 2027 first-in-human "
        "trial start",
        "3. Watch for any public statement on route of administration (intrathecal vs. "
        "systemic), given the CNS delivery challenges other HD ASOs have faced",
        "4. Re-evaluate the combination hypothesis (Strategy C) if both HRN001 and an "
        "MSH3-targeting program (h112) reach clinical stage with published safety data",
        "",
        "**Honest assessment:** this hypothesis rests entirely on a February 2026 "
        "corporate nomination announcement, not on any published preclinical or "
        "clinical dataset. It is included because FAN1 itself has strong independent "
        "human genetic validation (GeM-HD GWAS) and because HRN001 is the first real "
        "compound in this tracker built specifically to act on FAN1 — not because "
        "efficacy in HD patients has been shown. No claim is made that HRN001 will "
        "succeed in clinical trials.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 111,
        "hypothesis": "h177",
        "date": datetime.utcnow().isoformat(),
        "target": "FAN1 nuclease (protective arm of somatic CAG repeat instability)",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_111_hrn001_fan1_upregulation_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_111_hrn001_fan1_upregulation_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #111 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_111_hrn001_fan1_upregulation_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
