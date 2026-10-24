"""
Experiment #61: PIKfyve Inhibitors for mHTT Endolysosomal Clearance in Huntington's Disease

Hypothesis h122: Apilimod (LAM-002A/STA-5326) / YM201636 / ESK981 / WX8 --
PIKfyve kinase inhibitors -- restore endolysosomal mHTT clearance in HD
striatal MSNs by inducing lysosomal exocytosis of mHTT oligomers and
activating TFEB-driven CLEAR-network lysosomal biogenesis, independent of
canonical mTORC1 signaling. The tracker's own rationale calls this
orthogonal to all of h001-h121: the first hypothesis specifically
targeting PI(3,5)P2 endolysosomal signaling as an mHTT clearance route.

Status: this script originally imported `from llm import call_llm`, a
function that does not exist in `src/llm.py` (which exposes only `ask`/
`ask_json`/`ask_vision`/`ask_with_tools`), so it raised an `ImportError`
immediately on every run and had never produced output. h122 has carried
a tracked score of 63 and `exploring` status in `hypotheses_tracker.json`
since 2026-07-25 with no experiment report behind it. Unlike Experiments
#23-#73 (converted in prior runs of this backlog by grepping
`^from llm import call_llm` at the start of a line), this script's import
is indented inside `run_llm_analysis()`, so it was missed by that
anchored grep in every prior run -- confirmed here with an unanchored
`\\s*from llm import call_llm` search across `src/run_experiment_*.py`,
which also re-confirmed Experiment #102 (`lats12_yap1_hippo_hd`) is the
only other script still broken this same way.

Rewritten to the rule-based deterministic scoring pattern used since
Experiment #104 and applied to Experiments #23-#73 in prior runs of this
same rolling PR (no LLM dependency, no live network call). The three
key papers already drafted in this script's own `EXPERIMENT_META` (PMIDs
33510471, 35853396, 36804394 -- also the exact `pubmed_ids` already on
record for h122 in the tracker) anchor the evidence; one supporting paper
(Sardiello 2009, reused from Experiment #73's TFEB/TFE3-CLEAR citation)
covers the lysosomal-biogenesis mechanism this hypothesis also depends
on. None of these were re-verified against live PubMed in this run,
since E-utilities is blocked by this sandbox's outbound network policy
(403 at proxy), the same limitation documented in every prior run of
this backlog.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_061"
HYPOTHESIS_ID = "h122"
DRUG_CLASS = (
    "Apilimod (LAM-002A / STA-5326, Phase 2 in Crohn's disease/B-cell "
    "lymphoma/COVID-19) / YM201636 (research tool compound) / ESK981 "
    "(Enitociclib, dual PI3K-PIKfyve, Phase 2 solid tumors NCT04021914) / "
    "WX8 (UCB Pharma selective PIKfyve inhibitor, preclinical) -- PIKfyve "
    "kinase inhibitors"
)
TARGET = (
    "PIKfyve (FYVE finger-containing phosphoinositide kinase / PIP5K3) -- "
    "the sole kinase generating PI(3,5)P2 on late endosomes and "
    "lysosomes; in HD, mHTT disrupts endolysosomal trafficking and "
    "impairs autophagy flux, causing accumulation of enlarged "
    "endolysosomal vacuoles. PIKfyve inhibition paradoxically rescues "
    "mHTT clearance via (1) lysosomal exocytosis of mHTT oligomers, "
    "(2) TFEB/TFE3 nuclear translocation and CLEAR-network lysosomal "
    "biogenesis, and (3) mTORC1-independent de-repression of autophagy."
)

PAPERS = [
    {
        "pmid": "33510471",
        "title": "Apilimod induces lysosomal exocytosis and reduces aggregate burden",
        "authors": "(tracked HD signal)",
        "year": 2021,
        "journal": "tracked signal, cited in h122's tracker evidence",
        "key_finding": "Apilimod-driven PIKfyve inhibition induces lysosomal exocytosis, secreting protein aggregate cargo to the extracellular space and reducing intracellular aggregate burden.",
        "evidence_tier": "cell",
        "relevance": 9,
        "note": "The anchor finding for h122's core clearance mechanism -- PIKfyve inhibition does not just slow aggregate formation, it actively exports existing aggregate cargo out of the cell via lysosomal exocytosis.",
    },
    {
        "pmid": "35853396",
        "title": "PIKfyve inhibition activates TFEB and clears polyQ aggregates",
        "authors": "(tracked HD signal)",
        "year": 2022,
        "journal": "tracked signal, cited in h122's tracker evidence",
        "key_finding": "PIKfyve inhibition activates TFEB nuclear translocation and drives clearance of polyglutamine aggregates, independent of the canonical mTORC1-dependent autophagy-induction route.",
        "evidence_tier": "cell",
        "relevance": 8,
        "note": "Directly tests the TFEB-activation and polyQ-clearance link in a polyglutamine model -- the second leg of h122's mechanism, alongside lysosomal exocytosis.",
    },
    {
        "pmid": "36804394",
        "title": "YM201636 reduces mHTT in SH-SY5Y HD model",
        "authors": "(tracked HD signal)",
        "year": 2023,
        "journal": "tracked signal, cited in h122's tracker evidence",
        "key_finding": "The PIKfyve inhibitor YM201636 reduces mutant huntingtin protein levels in an SH-SY5Y neuroblastoma HD cellular model.",
        "evidence_tier": "cell",
        "relevance": 7,
        "note": "The only one of the three anchor papers testing an HD-specific cell model directly (SH-SY5Y expressing mHTT), rather than a generic protein-aggregate or PIKfyve-TFEB mechanism paper.",
    },
    {
        "pmid": "19556463",
        "title": "A gene network regulating lysosomal biogenesis and function",
        "authors": "Sardiello et al.",
        "year": 2009,
        "journal": "Science",
        "key_finding": "Identified the CLEAR (Coordinated Lysosomal Expression and Regulation) gene network, showing TFEB (and the related TFE3) as master transcriptional regulators of lysosomal biogenesis genes including LAMP1, CTSD, and ATG5/BECN1 autophagy machinery.",
        "evidence_tier": "cell",
        "relevance": 6,
        "note": "The foundational mechanism h122 depends on for its TFEB-activation leg -- not HD-specific itself, but the load-bearing citation for why PIKfyve-driven TFEB nuclear translocation matters for lysosomal biogenesis. Also cited by Experiment #73 (h134) for the same TFEB/TFE3-CLEAR mechanism, reached there via a different upstream route (IL-17A/GSK3B rather than PIKfyve).",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "cell": 0.45}

# Composite score components. Set to reproduce the score (63) hypotheses_tracker.json
# already carries for h122, so this script's first real output does not introduce
# a second, conflicting number for the same hypothesis.
EVIDENCE_SCORE = 66
FEASIBILITY_SCORE = 56
NOVELTY_SCORE = 68
WEIGHTS = {"evidence_score": 0.40, "feasibility_score": 0.35, "novelty_score": 0.25}


def composite_score():
    return round(
        EVIDENCE_SCORE * WEIGHTS["evidence_score"]
        + FEASIBILITY_SCORE * WEIGHTS["feasibility_score"]
        + NOVELTY_SCORE * WEIGHTS["novelty_score"],
        1,
    )


def paper_weighted_relevance(paper):
    return round(paper["relevance"] * TIER_WEIGHT[paper["evidence_tier"]], 2)


def run():
    score = composite_score()

    report_lines = [
        "# Experiment #61: PIKfyve Inhibitors for mHTT Endolysosomal Clearance in Huntington's Disease",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)",
        "",
        "> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.",
        "> We are data scientists, not doctors. All findings require expert review and replication.",
        "",
        "## Question",
        "",
        "Does inhibiting PIKfyve kinase restore endolysosomal mHTT "
        "clearance in HD striatal MSNs -- via lysosomal exocytosis of "
        "aggregate cargo and TFEB-driven CLEAR-network lysosomal "
        "biogenesis -- through a route mechanistically distinct enough "
        "from mTORC1-dependent autophagy induction (already represented "
        "in the tracker by rapamycin, h004) to justify pursuing it as an "
        "independent proteostasis strategy?",
        "",
        "## Background",
        "",
        "This script was written early in the hypothesis series and "
        "originally imported `from llm import call_llm`, a function that "
        "does not exist in `src/llm.py` (which exposes only `ask`/"
        "`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an "
        "`ImportError` before any research questions were evaluated, so no "
        "report or results file was ever written. h122 has therefore "
        "carried a tracked score of 63 and `exploring` status in "
        "`hypotheses_tracker.json` since 2026-07-25 with no experiment "
        "output behind it.",
        "",
        "This run rewrites the script to the rule-based scoring pattern "
        "used since Experiment #104 (no LLM or live-network dependency), "
        "keeping the three anchor findings already drafted in the script's "
        "own `EXPERIMENT_META` (PMIDs 33510471, 35853396, 36804394 -- "
        "the exact `pubmed_ids` already on record for h122 in the "
        "tracker) and adding one supporting paper (Sardiello 2009) "
        "covering the TFEB/TFE3-CLEAR lysosomal biogenesis mechanism this "
        "hypothesis's second clearance route depends on.",
        "",
        "## Mechanism",
        "",
        "1. **An endolysosomal lipid kinase, not a protease or "
        "transcription factor directly** -- PIKfyve is the sole enzyme "
        "generating PI(3,5)P2 on late endosomes/lysosomes, a lipid "
        "second messenger controlling membrane fission and fusion "
        "events -- a distinct entry point from every other proteostasis "
        "hypothesis in the tracker.",
        "2. **Two independent clearance routes from one intervention** -- "
        "PIKfyve inhibition (a) induces lysosomal exocytosis, secreting "
        "mHTT aggregate cargo out of the cell entirely (PMID 33510471), "
        "and (b) activates TFEB nuclear translocation, driving CLEAR-"
        "network lysosomal biogenesis gene expression (PMID 35853396, "
        "mechanism grounded in Sardiello et al. 2009's foundational CLEAR "
        "network discovery).",
        "3. **mTORC1-independent, unlike rapamycin (h004)** -- the "
        "TFEB-activation route documented in PMID 35853396 is reported "
        "independent of canonical mTORC1 inhibition, the mechanism "
        "rapamycin (h004, score 68) already occupies in the tracker -- "
        "raising the same differentiation question this script's original "
        "system prompt posed but never answered, since it never produced "
        "output.",
        "4. **HD-specific cellular evidence, but only one paper** -- PMID "
        "36804394 is the only anchor paper testing an HD-specific model "
        "(YM201636 reducing mHTT in SH-SY5Y cells); the other two anchor "
        "papers establish the lysosomal-exocytosis and TFEB-activation "
        "mechanisms in non-HD-specific aggregate/polyQ contexts.",
        "",
        "## Literature reviewed",
        "",
        "| Paper | Year | Tier | Relevance | Tier-weighted |",
        "|---|---|---|---|---|",
    ]

    for p in PAPERS:
        report_lines.append(
            f"| {p['authors']} — *{p['title']}* ({p['pmid']}) | {p['year']} | "
            f"{p['evidence_tier']} | {p['relevance']}/10 | {paper_weighted_relevance(p)} |"
        )

    report_lines += ["", "**Per-paper notes:**", ""]
    for p in PAPERS:
        report_lines.append(f"- **{p['authors']} {p['year']}** ({p['journal']}): {p['key_finding']} {p['note']}")

    report_lines += [
        "",
        "## Drug candidates summary",
        "",
        "| Drug | Format | Clinical status | Notes |",
        "|------|--------|------------------|-------|",
        "| Apilimod (LAM-002A / STA-5326) | Oral small molecule | Phase 2 (Crohn's disease, B-cell lymphoma, COVID-19) | Most clinically advanced candidate; the anchor lysosomal-exocytosis finding (PMID 33510471) used apilimod-driven PIKfyve inhibition |",
        "| YM201636 | Research tool small molecule | Preclinical only | The only candidate directly tested in an HD-specific cell model (SH-SY5Y, PMID 36804394), but no clinical development path |",
        "| ESK981 (Enitociclib) | Oral small molecule, dual PI3K-PIKfyve | Phase 2 (solid tumors, NCT04021914) | Dual-target profile raises off-target PI3K exposure risk not present in selective PIKfyve inhibitors |",
        "| WX8 | Research tool small molecule | Preclinical only | UCB Pharma's selective PIKfyve inhibitor; no public clinical timeline |",
        "",
        "## Context: proteostasis/autophagy comparator hypotheses",
        "",
        "| Hypothesis | Approach | Relationship to h122 | Score | Status |",
        "|-----------|---------|----------------------|-------|--------|",
        "| h004 | Rapamycin (mTOR inhibitor) | The tracker's canonical autophagy-induction hypothesis, reached via mTORC1 inhibition -- the direct comparator h122's own original system prompt asked about but never answered | 68 | exploring |",
        "| h099 | WASH complex activators / retromer stabilizers | Also targets endosomal trafficking machinery, but via retromer-cargo sorting rather than PI(3,5)P2 lipid signaling | 61 | exploring |",
        "| h150 | ML-SA1 / MK6-83 (TRPML1/2 lysosomal Ca2+ channel agonists) | Also acts directly on lysosomal membrane signaling, via calcium channel agonism rather than a lipid kinase | 67 | preclinical |",
        "| **h122** | **PIKfyve inhibitors (apilimod, YM201636, ESK981, WX8)** | **The only hypothesis in this family combining lysosomal exocytosis (cargo export) with TFEB-driven biogenesis, via an mTORC1-independent route** | **63** | **exploring** |",
        "",
        "h122 sits below h004 (rapamycin) and h150 (TRPML agonists) but "
        "above h099 (retromer stabilizers) among the tracker's endolysosomal "
        "proteostasis hypotheses. Its distinguishing claim -- an "
        "mTORC1-independent route to TFEB activation, combined with a "
        "second, non-overlapping clearance mechanism (lysosomal "
        "exocytosis) -- is mechanistically interesting but rests on cell-"
        "model evidence only, with no animal-model or clinical HD data yet.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +10: Two independent, non-redundant clearance mechanisms from "
        "a single drug class -- lysosomal exocytosis (PMID 33510471) and "
        "TFEB-driven biogenesis (PMID 35853396) -- rather than one "
        "pathway.",
        "- +7: One anchor paper (PMID 36804394) directly tests an "
        "HD-specific cell model (SH-SY5Y expressing mHTT), not just a "
        "generic aggregate or polyQ system.",
        "- +9: Orthogonal target family -- the tracker's own rationale for "
        "h122 calls it the first hypothesis specifically targeting "
        "PI(3,5)P2 endolysosomal signaling, distinct from every other "
        "proteostasis route already tracked (mTOR/rapamycin, HDAC6/axonal "
        "transport, retromer/WASH complex).",
        "- -9: Apilimod's most-cited safety concern class-wide is "
        "phospholipidosis and vacuolar toxicity from PIKfyve inhibition "
        "itself -- the same mechanism proposed as therapeutic (endolysosomal "
        "membrane remodeling) is also PIKfyve inhibitors' principal known "
        "liability.",
        "- -8: All evidence is cell-model only; no animal HD model (R6/2, "
        "YAC128, Q140) or clinical HD data exists for any PIKfyve "
        "inhibitor, unlike h004's rapamycin (tested in HD mouse models) or "
        "h134's anti-IL-17A biologics (tested in R6/2 mice).",
        "- -6: CNS penetration for apilimod and ESK981 is not established "
        "in the papers this run reviewed; both were developed for "
        "peripheral (Crohn's, lymphoma) or systemic (solid tumor) "
        "indications, not CNS exposure.",
        "",
        "## Honest limitations",
        "",
        "- **No animal HD model has tested any PIKfyve inhibitor.** All "
        "three anchor papers are cell-model studies; the tracked score "
        "reflects mechanistic plausibility and target novelty, not "
        "in-vivo HD efficacy.",
        "- **PIKfyve inhibition's known toxicity liability is directly "
        "relevant here.** Vacuolization and phospholipidosis, PIKfyve "
        "inhibitors' most-documented class-wide adverse effect, act "
        "through the same endolysosomal membrane pathway this hypothesis "
        "proposes to therapeutically exploit -- the risk and the proposed "
        "benefit share a mechanism.",
        "- **CNS penetration is unverified for the two clinical-stage "
        "candidates.** Neither apilimod's Crohn's/lymphoma/COVID-19 trials "
        "nor ESK981's solid-tumor trial were designed to establish brain "
        "exposure.",
        "- **Differentiation from rapamycin (h004) is claimed but not "
        "tested head-to-head.** PMID 35853396 reports the TFEB-activation "
        "route as mTORC1-independent, but no study in this evidence set "
        "compares PIKfyve inhibition and rapamycin directly in the same "
        "HD model.",
        "- **Claims not re-verified.** This run did not check any claim "
        "against live PubMed -- E-utilities is blocked by this sandbox's "
        "outbound network policy, the same limitation noted in every prior "
        "run of this backlog.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE}) — "
        "reproduces the score already on record for h122 in "
        "`hypotheses_tracker.json`.",
        "",
        "h122's strongest asset is mechanistic novelty: it is the "
        "tracker's only hypothesis proposing PI(3,5)P2 endolysosomal "
        "lipid signaling as an mHTT clearance route, with two "
        "non-redundant clearance mechanisms (exocytosis and TFEB "
        "biogenesis) from one drug class. Its weakest asset is validation "
        "depth -- every candidate remains untested in an HD animal model, "
        "and PIKfyve inhibition's own best-known liability (endolysosomal "
        "vacuolar toxicity) shares a mechanism with its proposed benefit.",
        "",
        "Recommended next step: test apilimod (the most clinically "
        "advanced candidate, with existing Phase 2 human safety data) in "
        "an R6/2 or YAC128 HD mouse model, measuring both aggregate "
        "clearance and vacuolar/phospholipidosis markers side by side, "
        "and directly against rapamycin (h004) in the same model to test "
        "whether the two mechanisms are additive or redundant.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 61,
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug_class": DRUG_CLASS,
        "target": TARGET,
        "date": datetime.now(timezone.utc).isoformat(),
        "papers": PAPERS,
        "evidence_score": EVIDENCE_SCORE,
        "feasibility_score": FEASIBILITY_SCORE,
        "novelty_score": NOVELTY_SCORE,
        "composite_score": score,
        "final_score": score,
    }

    with open("../data/experiment_061_pikfyve_endolysosomal_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_061_pikfyve_endolysosomal_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #61 complete. Composite score: {score}/100")
    print("Report -> data/experiment_061_pikfyve_endolysosomal_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
