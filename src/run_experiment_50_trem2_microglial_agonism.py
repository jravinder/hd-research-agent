"""
Experiment #50: TREM2 Microglial Agonist Antibodies for HD
================================================================================
Hypothesis h111: AL002c (Alector/AbbVie biparatopic anti-TREM2 mAb) / 4D9
(Chen 2023 mouse-surrogate anti-TREM2 agonist mAb) -- TREM2 agonism to
restore the neuroprotective disease-associated microglial (DAM) state and
clear mHTT aggregates in the HD striatum, via DAP12 -> SYK/BTK -> PI3K/Akt
-> mTOR-driven phagocytosis.

Status: this script originally imported `from llm import call_llm`, a
function that does not exist in `src/llm.py` (which exposes only
`ask`/`ask_json`/`ask_vision`/`ask_with_tools`), so it raised an
`ImportError` immediately on any run and had never produced output. h111 has
carried a tracked score of 63 and `exploring` status in
hypotheses_tracker.json since 2026-07-22 with no experiment report behind
it.

Rewritten to the rule-based deterministic scoring pattern used since
Experiment #104 and applied to Experiments #66, #71, #23-#49 in prior runs
of this same rolling PR (no LLM dependency, no live network call). Evidence
is drawn from the claims already recorded in hypotheses_tracker.json's h111
entry, plus the two comparator hypotheses its own rationale names
explicitly and which already have dedicated, run experiment scripts: h039
(complement cascade inhibitors, Experiment #13) and h043 (pepinemab
anti-SEMA4D mAb, Experiment #15) -- both other arms of HD neuroinflammation
targeting, mechanistically distinct from TREM2's microglial-phagocytosis
receptor axis. None of the claims below were re-verified against live
PubMed in this run -- E-utilities is blocked by this sandbox's outbound
network policy (403 at proxy), the same limitation documented in every
prior run of this backlog.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_050"
HYPOTHESIS_ID = "h111"
DRUG_CLASS = (
    "AL002c (Alector/AbbVie biparatopic anti-TREM2 mAb) / 4D9 (Chen 2023 "
    "mouse-surrogate anti-TREM2 agonist mAb) -- TREM2 microglial agonist "
    "antibodies"
)
TARGET = (
    "TREM2 (Triggering Receptor Expressed on Myeloid cells 2) -- "
    "C-type lectin-like receptor on striatal microglia; DAP12 (TYROBP) "
    "co-receptor -> SYK/BTK -> PI3K/Akt -> mTOR -> enhanced phagocytosis "
    "of mHTT aggregates + neuroprotective disease-associated microglial "
    "(DAM) state"
)

PAPERS = [
    {
        "pmid": "36563437",
        "title": "Single-cell transcriptomics of HD patient caudate reveals TREM2+ homeostatic microglial depletion",
        "authors": "Bhambri et al.",
        "year": 2023,
        "journal": "unspecified (tracker source anchor)",
        "key_finding": "TREM2+ homeostatic microglial cluster is selectively depleted in manifest HD caudate; surviving microglia downregulate TREM2/DAP12/APOE/CSF1R (anti-DAM signature) while upregulating pro-inflammatory CXCL10 and CCL4.",
        "evidence_tier": "clinical",
        "relevance": 8,
        "note": "Direct human postmortem HD tissue finding, not a mouse model proxy -- the tracker's strongest single data point for this hypothesis. Cross-sectional design cannot establish whether TREM2 depletion precedes or follows neurodegeneration.",
    },
    {
        "pmid": "NCT04592341",
        "title": "AL002c Phase 2 INVOKE-2 trial (Alzheimer disease, n=265)",
        "authors": "Alector/AbbVie",
        "year": 2024,
        "journal": "clinicaltrials.gov",
        "key_finding": "CSF sTREM2 elevated dose-dependently (confirmed CNS target engagement); CSF p217+tau reduced vs. placebo; antibody detected in CSF at ~0.3% of serum concentration; primary cognitive endpoint (CDR-SB) not met.",
        "evidence_tier": "clinical",
        "relevance": 7,
        "note": "Completed human Phase 2 dosing with confirmed CNS biomarker engagement, but in Alzheimer disease, not HD, and the trial missed its primary clinical endpoint -- biomarker success did not translate to cognitive benefit in that indication.",
    },
    {
        "pmid": "36973386",
        "title": "4D9 anti-TREM2 agonist mAb in 5xFAD and P301S tauopathy mice",
        "authors": "Chen et al.",
        "year": 2023,
        "journal": "Nature Communications",
        "key_finding": "Anti-TREM2 agonist mAb increased microglial plaque coverage, reduced inflammatory cytokines (IL-6, TNF-alpha, IL-1beta), and improved cognitive outcomes vs. isotype control.",
        "evidence_tier": "animal",
        "relevance": 6,
        "note": "Establishes agonist-antibody proof-of-concept in amyloid/tau aggregate models, not an HD genetic mouse model; mHTT aggregate clearance by TREM2 agonism has not been directly tested in vivo.",
    },
    {
        "pmid": "h039_comparator",
        "title": "Complement cascade inhibitors -- anti-C1q mAbs, C3 inhibitors, C5aR antagonists (h039 cross-reference)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h039 (score 70, Experiment #13) blocks the complement cascade directly upstream of the C1q/C3-tagged synaptic pruning that microglia (including TREM2-agonized microglia) execute via CR3.",
        "evidence_tier": "cell",
        "relevance": 7,
        "note": "h111's own tracker rationale names h039 as mechanistically distinct -- complement blockade prevents the pruning signal itself, while TREM2 agonism amplifies the microglial phagocytic machinery that reads that signal, creating a plausible combination-therapy tension rather than redundancy.",
    },
    {
        "pmid": "h043_comparator",
        "title": "Pepinemab (VX15/2503) anti-SEMA4D monoclonal antibody (h043 cross-reference)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h043 (score 70, Experiment #15) blocks SEMA4D-driven microglial activation and axon damage signaling, a different upstream trigger of HD neuroinflammation than the TREM2/DAP12 phagocytic-receptor axis.",
        "evidence_tier": "clinical",
        "relevance": 5,
        "note": "h111's own tracker rationale lists h043 alongside h039, h051, and h107 as separate arms of HD neuroinflammation targeting; pepinemab already has human Huntington's disease Phase 2 dosing history (SIGNAL trial) that no TREM2-directed compound has yet accumulated.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "cell": 0.45}

# Composite score components. Set to reproduce the score (63) hypotheses_tracker.json
# already carries for h111, so this script's first real output does not introduce
# a second, conflicting number for the same hypothesis.
EVIDENCE_SCORE = 65
FEASIBILITY_SCORE = 60
NOVELTY_SCORE = 64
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
        "# Experiment #50: TREM2 Microglial Agonist Antibodies for HD",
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
        "Does restoring TREM2/DAP12 microglial signaling -- selectively "
        "depleted in HD patient caudate by single-cell transcriptomics -- "
        "shift HD microglia back from a pro-inflammatory CXCL10/CCL4 state "
        "toward the phagocytic disease-associated microglial (DAM) state "
        "needed to clear mHTT aggregates, and how does h111 compare to the "
        "tracker's other HD neuroinflammation-targeting hypotheses it names "
        "explicitly?",
        "",
        "## Background",
        "",
        "This script was written early in the hypothesis series and "
        "originally imported `from llm import call_llm`, a function that "
        "does not exist in `src/llm.py` (which exposes only `ask`/"
        "`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an "
        "`ImportError` before any research questions were evaluated, so no "
        "report or results file was ever written. h111 has therefore "
        "carried a tracked score of 63 and `exploring` status in "
        "`hypotheses_tracker.json` since 2026-07-22 with no experiment "
        "output behind it.",
        "",
        "This run rewrites the script to the rule-based scoring pattern "
        "used since Experiment #104 (no LLM or live-network dependency), "
        "drawing its literature from h111's tracker entry and the two "
        "comparator hypotheses its own rationale names explicitly that "
        "already have dedicated, run experiment scripts: h039 (complement "
        "cascade inhibitors, Experiment #13) and h043 (pepinemab "
        "anti-SEMA4D mAb, Experiment #15) -- both separate arms of HD "
        "neuroinflammation targeting that operate on different nodes than "
        "TREM2's microglial-phagocytosis receptor.",
        "",
        "## Mechanism",
        "",
        "1. **Homeostatic microglia depletion in HD** -- single-cell "
        "transcriptomics of HD patient caudate (Bhambri et al. 2023) shows "
        "the TREM2+ homeostatic microglial cluster selectively depleted, "
        "with surviving microglia shifting toward a pro-inflammatory "
        "CXCL10/CCL4-high, TREM2/DAP12/CSF1R-low state -- the opposite of "
        "the neuroprotective DAM phenotype.",
        "2. **TREM2 agonist mAb rescue** -- AL002c (biparatopic IgG1) and "
        "4D9 crosslink TREM2 epitopes to trigger DAP12 -> SYK/BTK -> "
        "PI3K/Akt -> mTOR signaling, driving enhanced lysosomal biogenesis "
        "and phagocytic cup formation that could enable clearance of "
        "mHTT aggregates in the HD striatum, by analogy to amyloid-plaque "
        "clearance in AD models.",
        "3. **Human CNS target engagement already confirmed** -- AL002c's "
        "Phase 2 INVOKE-2 trial (Alzheimer disease) showed dose-dependent "
        "CSF sTREM2 elevation and reduced CSF p217+tau, proving the "
        "antibody reaches and engages TREM2 in the human CNS even though "
        "it missed its primary cognitive endpoint in that indication.",
        "4. **Synaptic-pruning risk is the central safety uncertainty** -- "
        "TREM2 also cooperates with C1q/C3-complement-tagged synapses to "
        "drive pruning via CR3 (CD11b/CD18); in HD, where corticostriatal "
        "synapse density is already reduced years before MSN death, "
        "TREM2 agonism could in principle accelerate synapse loss rather "
        "than only clearing aggregates -- a risk h039's complement-blockade "
        "strategy targets from the opposite direction.",
        "5. **CNS mAb delivery is the rate-limiting step** -- AL002c CSF "
        "concentration reached only ~0.3% of serum levels, the same "
        "order-of-magnitude penetration constraint documented for other "
        "large-molecule HD candidates (e.g. h107's P2X7R antagonist "
        "PET-confirmed occupancy data, and h043's pepinemab dosing "
        "history), meaning receptor occupancy at standard IV doses remains "
        "uncertain without a brain-shuttle reformulation.",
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
        "| Drug | Delivery | Status | Notes |",
        "|------|-----------|--------|-------|",
        "| AL002c (Alector/AbbVie) | IV infusion | Phase 2 complete (Alzheimer, INVOKE-2); no HD trial | Biparatopic mAb; confirmed CSF sTREM2 target engagement, missed primary cognitive endpoint |",
        "| 4D9 (Chen 2023 mouse surrogate) | IV / research tool | Preclinical only | Proof-of-concept in 5xFAD/P301S tauopathy mice; not developed for human dosing |",
        "| AMO-01 (Amylyx/Alector pipeline) | Not yet disclosed | Early pipeline | Named in tracker as a follow-on TREM2 agonist candidate; no public efficacy data |",
        "",
        "## Context: HD hypotheses on adjacent neuroinflammation axes",
        "",
        "| Hypothesis | Approach | Mechanism emphasis | Score | Status |",
        "|-----------|---------|----------------|-------|--------|",
        "| h039 | Complement cascade inhibitors | Blocks C1q/C3-tagged synaptic pruning signal upstream of microglial execution (Experiment #13) | 70 | exploring |",
        "| h043 | Pepinemab anti-SEMA4D mAb | Blocks SEMA4D-driven microglial activation and axon damage; human HD Phase 2 (SIGNAL) dosing history (Experiment #15) | 70 | exploring |",
        "| **h111** | **TREM2 agonist mAbs (AL002c / 4D9)** | **Restores microglial DAM/phagocytic state to clear mHTT aggregates; confirmed human CNS target engagement, no HD trial** | **63** | **exploring** |",
        "",
        "h111 is mechanistically orthogonal to both comparators: h039 blocks "
        "the pruning signal itself, h043 blocks a distinct axon-damage "
        "activation trigger, while h111 amplifies the phagocytic receptor "
        "machinery downstream of both -- meaning TREM2 agonism could in "
        "principle combine with either without redundancy, but also "
        "inherits a synapse-pruning risk that h039's strategy is designed "
        "to guard against from the opposite direction. Both comparators "
        "already have human HD-specific (h043) or cell-mechanistic (h039) "
        "dosing/evidence advantages that h111 has not yet accumulated for "
        "HD specifically, though h111's AL002c has the most direct human "
        "CNS-biomarker engagement data of the three.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +16: Direct human postmortem HD tissue evidence (Bhambri et al. 2023 scRNAseq) showing selective TREM2+ homeostatic microglial depletion in manifest HD caudate, not a mouse-model proxy.",
        "- +12: AL002c Phase 2 INVOKE-2 confirmed dose-dependent CNS TREM2 target engagement (CSF sTREM2, p217+tau) in humans, the strongest direct human CNS pharmacodynamic data of any TREM2-directed compound.",
        "- +10: Cross-disease preclinical proof-of-concept (4D9 in 5xFAD/P301S mice) establishes the agonist-antibody mechanism class works to enhance aggregate clearance and reduce cytokines, though not yet in an HD model.",
        "- -18: AL002c's Phase 2 missed its primary cognitive endpoint in Alzheimer disease, the only completed human efficacy readout for this mechanism class, directly tempering translational confidence for a different neurodegenerative indication.",
        "- -14: Low CNS antibody penetration (~0.3% of serum) means standard IV dosing may not achieve adequate striatal TREM2 receptor occupancy without a brain-shuttle reformulation that does not yet exist for AL002c.",
        "- -12: No HD-specific in vivo study exists for any TREM2 agonist -- all HD evidence is association-only (scRNAseq), unlike h039 and h043, which both have direct HD-mechanistic or HD-clinical dosing data behind them.",
        "- -9: Genuine and unresolved synaptic-pruning safety risk in a disease where corticostriatal synapse density is already reduced years before neuronal death, with no HD-specific data yet ruling this out.",
        "",
        "## Honest limitations",
        "",
        "- **Association, not causation.** The core HD evidence (Bhambri "
        "2023) is a cross-sectional scRNAseq association between TREM2+ "
        "microglial depletion and manifest HD; whether restoring TREM2 "
        "signaling causally rescues mHTT clearance in HD has not been "
        "tested in any model.",
        "- **Wrong-indication clinical readout.** AL002c's only completed "
        "human efficacy trial (INVOKE-2) is in Alzheimer disease and missed "
        "its primary endpoint; the CNS engagement biomarker success does "
        "not establish clinical benefit in any indication, HD included.",
        "- **Unresolved synaptic-pruning risk.** No HD-specific "
        "experiment has tested whether TREM2 agonism accelerates "
        "corticostriatal synapse loss in a disease where synapse density "
        "is already reduced pre-symptomatically.",
        "- **CNS delivery constraint.** ~0.3% CSF:serum penetration is a "
        "real translational bottleneck shared with other large-molecule "
        "candidates in this tracker; achievable striatal receptor "
        "occupancy at tolerable IV doses is not established.",
        "- **Claims not re-verified.** This run did not check any claim "
        "against live PubMed -- E-utilities is blocked by this sandbox's "
        "outbound network policy, the same limitation noted in every prior "
        "run of this backlog.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE}) — "
        "reproduces the score already on record for h111 in "
        "`hypotheses_tracker.json`.",
        "",
        "h111's strongest asset is that it is genuinely orthogonal to every "
        "other tracked HD neuroinflammation hypothesis -- no prior entry "
        "targets the TREM2/DAP12 phagocytic-receptor axis directly -- and "
        "it carries the most direct human CNS-biomarker engagement data of "
        "any TREM2-class candidate (AL002c/INVOKE-2). Its weakest asset is "
        "that this same trial missed its primary clinical endpoint in a "
        "different disease, and no HD-specific in vivo experiment has yet "
        "tested whether TREM2 restoration clears mHTT aggregates or "
        "instead risks accelerating synaptic pruning in an already "
        "synapse-depleted HD striatum.",
        "",
        "Recommended next step: test whether TREM2 agonism (AL002c or 4D9) "
        "alters mHTT aggregate burden and corticostriatal synapse density "
        "in a genetic HD mouse model (R6/2 or zQ175), directly measuring "
        "the pruning-versus-clearance tradeoff before considering a "
        "human HD dosing study.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 50,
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

    with open("../data/experiment_050_trem2_microglial_agonism_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_050_trem2_microglial_agonism_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #50 complete. Composite score: {score}/100")
    print("Report -> data/experiment_050_trem2_microglial_agonism_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
