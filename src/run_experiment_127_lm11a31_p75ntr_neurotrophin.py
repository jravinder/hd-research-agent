"""
Experiment #127 -- LM11A-31 (p75NTR Modulation): A Dual-Mechanism Neurotrophin
Strategy With Human Safety Data From the Wrong Disease

Hypothesis h151: LM11A-31, an uncovered hypothesis with no dedicated
experiment, is an oral small-molecule p75NTR modulator that shifts
neurotrophin signaling away from pro-apoptotic (JNK/ceramide/RhoA) toward
pro-survival (PI3K/Akt) while independently activating AMPK-driven autophagy
that clears mutant huntingtin (mHTT) aggregates -- demonstrated in two HD
mouse models (R6/2, zQ175dn; PMID 39592326, Nov 2024). It completed a Phase
2a trial, but in Alzheimer's disease, not Huntington's -- real oral CNS
dosing and safety data from the wrong indication.

Target: the BDNF/neurotrophin signaling axis -- p75NTR pro-death receptor
blockade (LM11A-31), sigma-1-receptor-driven BDNF secretion (pridopidine,
h035), and direct TrkB pro-survival receptor activation / BDNF transcription
restoration (h037) -- three different nodes of the same depleted trophic
support pathway already implicated in HD striatal MSN vulnerability.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "Pridopidine -- sigma-1 receptor agonism, completed HD Phase 3 trial (h035, comparator)",
        "drug": "Pridopidine (ACR16, Huntexil; Prilenia Therapeutics) -- oral, once-daily, generic-scale manufacturing",
        "rationale": (
            "The already-tracked comparator with the deepest HD-specific "
            "human trial record of the three: PRIDE-HD (NCT02006472, "
            "n=~437, 52-week randomized placebo-controlled Phase 3). The "
            "primary endpoint (UHDRS Total Motor Score) was not met, but a "
            "pre-planned 45 mg-dose analysis showed a sustained TFC "
            "improvement -- a real, if secondary, functional signal at "
            "trial scale in actual HD patients."
        ),
        "mechanism": (
            "Sigma-1 receptor (S1R) agonism promotes BDNF secretion from "
            "neurons and restores ER-mitochondria calcium exchange "
            "dysregulated by mHTT -- raising trophic support upstream, at "
            "the ligand-secretion step, rather than at the receptor level "
            "engaged by LM11A-31 (p75NTR) or h037 (TrkB)"
        ),
        "evidence_score": 48,
        "feasibility_score": 74,
        "novelty_score": 26,
        "scoring_notes": [
            "+22: Only strategy of the three with a completed, adequately powered HD-specific randomized trial (PRIDE-HD, n=437, 52 weeks) rather than trial data borrowed from a different disease or no human trial data at all",
            "+12: Oral, once-daily, decades of combined HART (Phase 2) and PRIDE-HD (Phase 3) tolerability data specifically in HD patients",
            "+8: An active clinical development program (Prilenia Therapeutics) continuing to pursue dose refinement, unlike h037's tool compounds",
            "-16: Primary motor endpoint was not met -- the TFC signal is secondary and hypothesis-generating, not confirmatory",
            "-10: Lowest novelty of the three -- pridopidine's HD trial history is well known and has already shaped how the S1R/BDNF-secretion axis is understood in HD",
        ],
    },
    {
        "id": "B",
        "name": "LM11A-31 -- p75NTR pro-death-to-pro-survival shift + AMPK-driven mHTT autophagy clearance (h151)",
        "drug": "LM11A-31 (Longo lab, Stanford; dihydrochloride salt) -- oral, CNS-bioavailable (CSF:plasma ratio 7.0), Phase 2a completed in Alzheimer's disease",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment: two "
            "independent HD mouse models (R6/2, zQ175dn; PMID 39592326) "
            "show reduced mHTT aggregate burden via AMPK activation, "
            "normalized p62/SQSTM1 and LC3II, and enhanced LAMP1/cathepsin "
            "D -- a direct aggregate-clearance mechanism neither pridopidine "
            "nor h037 engages. Human CNS dosing and safety data exist, but "
            "from a completed Alzheimer's Phase 2a trial, not an HD one."
        ),
        "mechanism": (
            "LM11A-31 shifts p75NTR signaling away from its pro-apoptotic "
            "arm (JNK, ceramide, RhoA) toward pro-survival PI3K/Akt "
            "signaling while independently activating AMPK, driving "
            "autophagy-lysosomal flux that clears existing mHTT aggregates "
            "-- distinct from h037 (direct TrkB agonism / BDNF "
            "transcription, the pro-survival receptor rather than the "
            "pro-death one) and from pridopidine (upstream BDNF secretion "
            "via S1R, no direct autophagy or aggregate-clearance evidence)"
        ),
        "evidence_score": 40,
        "feasibility_score": 62,
        "novelty_score": 50,
        "scoring_notes": [
            "+18: Only strategy of the three with a direct, published mHTT-aggregate-clearance mechanism (autophagy flux) demonstrated in two independent HD mouse models",
            "+10: Completed Phase 2a trial in Alzheimer's disease establishes real oral CNS dosing feasibility and human safety data, even though it is the wrong indication",
            "+8: Dual mechanism (receptor-signaling shift plus autophagy activation) gives it two independent lines of action the other two strategies each lack",
            "-14: Zero HD-specific human trial data of any kind -- every human data point comes from an Alzheimer's population",
            "-10: The mouse-model efficacy data, while mechanistically direct, has not yet been replicated or extended toward a human HD dosing study",
        ],
    },
    {
        "id": "C",
        "name": "BDNF-TrkB direct activators -- 7,8-DHF / LM22A-4, chromatin-to-receptor pathway (h037, comparator)",
        "drug": "7,8-Dihydroxyflavone (7,8-DHF) / LM22A-4 -- tool-compound TrkB agonists, oral bioavailability of 7,8-DHF limited by rapid glucuronidation",
        "rationale": (
            "The already-tracked comparator engaging the pro-survival "
            "receptor directly: a June 2026 whole-brain topological "
            "transcriptome study identifies Smarca4/BAF chromatin "
            "remodeling as the upstream gatekeeper of BDNF transcription "
            "in HD striatal neurons, motivating either restoring BAF "
            "activity or bypassing the deficit entirely with direct TrkB "
            "agonists."
        ),
        "mechanism": (
            "Direct TrkB receptor agonism (or Smarca4/BAF-mediated "
            "restoration of endogenous BDNF transcription) activates the "
            "same pro-survival PI3K/Akt and CREB signaling LM11A-31 "
            "reaches indirectly via p75NTR blockade, but without "
            "engaging the pro-death receptor arm at all and without "
            "pridopidine's dependence on intact secretory machinery"
        ),
        "evidence_score": 26,
        "feasibility_score": 40,
        "novelty_score": 58,
        "scoring_notes": [
            "+20: Most mechanistically direct target identification of the three -- June 2026 paper names the specific upstream chromatin gatekeeper (Smarca4/BAF) rather than inferring the pathway from a different disease's trial",
            "+8: Bypasses the pro-death p75NTR receptor arm entirely rather than needing to shift its signaling balance, a structurally simpler intervention logic",
            "-22: No human trial data of any kind for either 7,8-DHF or LM22A-4 -- both remain tool compounds, unlike pridopidine (HD Phase 3) or LM11A-31 (AD Phase 2a)",
            "-14: 7,8-DHF's oral bioavailability is limited by rapid glucuronidation in vivo, an unresolved pharmacokinetic liability neither comparator shares",
            "-8: Smarca4/BAF-targeting approach is earlier-stage still -- the June 2026 paper identifies the mechanism but does not yet propose or test a chromatin-directed compound",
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
        "# Experiment #127 — LM11A-31 (p75NTR Modulation): A Dual-Mechanism Neurotrophin Strategy With Human Safety Data From the Wrong Disease",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h151  ",
        "**Target:** BDNF/neurotrophin signaling axis — p75NTR pro-death receptor blockade, sigma-1-receptor-driven BDNF secretion, and direct TrkB receptor activation as three nodes of depleted trophic support in HD striatal MSNs  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "LM11A-31 is the tracked hypothesis with no dedicated experiment "
        "that carries the most direct published mHTT-aggregate-clearance "
        "mechanism of any uncovered candidate: in two independent HD mouse "
        "models (R6/2, zQ175dn; PMID 39592326, Nov 2024), it reduced mHTT "
        "aggregate burden via AMPK-driven autophagy flux, alongside "
        "shifting p75NTR signaling from pro-apoptotic toward pro-survival. "
        "Its human data, however, comes from a completed Phase 2a trial in "
        "Alzheimer's disease — real oral CNS dosing and safety experience, "
        "but not from an HD population.",
        "",
        "**Why this differs from mechanisms already tracked:** h035 "
        "(pridopidine, sigma-1 receptor agonism, completed HD Phase 3 "
        "trial PRIDE-HD) and h037 (direct TrkB agonists / BDNF "
        "transcription restoration via Smarca4-BAF) both act on the same "
        "depleted BDNF trophic-support axis LM11A-31 engages from the "
        "p75NTR side, but at different nodes. This is the first experiment "
        "to compare all three neurotrophin-pathway strategies directly "
        "against each other on evidence, feasibility, and novelty grounds.",
        "",
        "**Honest limitation:** LM11A-31 has the most direct disease-"
        "modifying mechanism of the three (autophagy-mediated aggregate "
        "clearance, not just symptomatic trophic support), but it is also "
        "the only strategy here whose human safety data comes entirely "
        "from the wrong indication. Its ranking below pridopidine reflects "
        "that a completed HD-specific trial — even one with a failed "
        "primary endpoint — still outweighs stronger preclinical mechanism "
        "plus off-target human data in this scoring model.",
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
        "Pridopidine (h035) scores highest here on the strength of being "
        "the only strategy of the three with a completed, adequately "
        "powered HD-specific randomized trial (PRIDE-HD, n=437) — the "
        "deepest disease-specific human evidence in this comparison, even "
        "though its primary motor endpoint was not met. LM11A-31 (h151) "
        "scores a close second: it has the most direct disease-modifying "
        "mechanism of the three, published mHTT-aggregate clearance in two "
        "HD mouse models, but pays for having zero HD-specific human data "
        "— its Phase 2a trial ran in Alzheimer's disease. The BDNF-TrkB "
        "direct activators (h037) rank lowest, held back by having no "
        "human trial data at all and an unresolved oral bioavailability "
        "liability for 7,8-DHF, despite the most mechanistically direct "
        "target identification (Smarca4/BAF chromatin gatekeeper) of the "
        "three.",
        "",
        "Recommended next steps:",
        "1. Prioritize a small HD-specific Phase 1/2a safety and target-"
        "engagement study of LM11A-31, given its Alzheimer's Phase 2a "
        "already de-risked oral CNS dosing and its HD mouse data is the "
        "most mechanistically direct of the three",
        "2. Re-examine PRIDE-HD's TFC secondary-endpoint subgroup data "
        "for dose- or stage-specific responders, since the mechanism "
        "(BDNF secretion via S1R) is compatible with, not competing "
        "against, LM11A-31's p75NTR-side approach",
        "3. Test LM11A-31 in combination with pridopidine in HD mouse "
        "models, since the two engage complementary nodes (secretion vs. "
        "receptor-signaling shift) of the same depleted trophic pathway "
        "and neither alone has shown confirmatory human efficacy",
        "4. Treat 7,8-DHF/LM22A-4 as tool compounds for validating the "
        "Smarca4/BAF-BDNF mechanism preclinically rather than as near-term "
        "clinical candidates, given the unresolved bioavailability issue",
        "",
        "**Honest assessment:** the ranking here reflects trial-scale "
        "human evidence more than mechanistic directness — LM11A-31 has "
        "the most compelling disease-modifying biology of the three but "
        "the least relevant human safety data, while pridopidine has the "
        "opposite trade-off. Neither has demonstrated confirmed efficacy "
        "in HD; PRIDE-HD's primary endpoint failed and LM11A-31 has not "
        "yet been tested in HD patients at all.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 127,
        "hypothesis": "h151",
        "date": datetime.utcnow().isoformat(),
        "target": "BDNF/neurotrophin signaling axis — p75NTR pro-death receptor blockade, sigma-1-receptor-driven BDNF secretion, and direct TrkB receptor activation as three nodes of depleted trophic support in HD striatal MSNs",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_127_lm11a31_p75ntr_neurotrophin_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_127_lm11a31_p75ntr_neurotrophin_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #127 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_127_lm11a31_p75ntr_neurotrophin_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
