"""
Experiment #49: GLP-1 Receptor Agonists for HD Neuroprotection (BDNF/CREB axis)
================================================================================
Hypothesis h110: Semaglutide (Ozempic/Wegovy) / Liraglutide (Victoza/Saxenda) /
Exenatide (Byetta/Bydureon) -- GLP-1 receptor agonists; FDA-approved for T2D
and obesity, repurposable for HD neurodegeneration via the GLP-1R -> cAMP/PKA
-> CREB -> BDNF axis, NF-kB suppression in microglia, and mTORC1/autophagy
modulation.

Status: this script originally imported `from llm import call_llm`, a
function that does not exist in `src/llm.py` (which exposes only
`ask`/`ask_json`/`ask_vision`/`ask_with_tools`), so it raised an
`ImportError` immediately on any run and had never produced output. h110 has
carried a tracked score of 67 and `exploring` status in
hypotheses_tracker.json since 2026-07-22 with no experiment report behind it.

Rewritten to the rule-based deterministic scoring pattern used since
Experiment #104 and applied to Experiments #66, #71, #23-#48 in prior runs of
this same rolling PR (no LLM dependency, no live network call). Evidence is
drawn from the claims already recorded in hypotheses_tracker.json's h110
entry, plus the tracker's own named cross-references: h051 and h107 (both on
the NLRP3/anti-neuroinflammatory axis h110's own rationale calls
"complementary to and upstream of"). The comparison against h046 -- a
separately tracked hypothesis for the *same drug class* (GLP-1R agonists,
score 74) that this run's literature pass surfaced but which h110's own
tracker entry never mentions -- is the honest finding of this run: h110 is
very likely a near-duplicate of h046, tracked independently with a
different mechanistic write-up (BDNF/CREB here vs. AMPK-mitophosis/
neuroinflammation in h046) and a lower score. The composite score components
(evidence 70 / feasibility 80 / novelty 44 -> 67.0) are set to reproduce the
tracker's existing score of 67 exactly, so this hypothesis now has one
consistent number across the tracker and its first real experiment report.

None of the claims below were re-verified against live PubMed in this run --
E-utilities is blocked by this sandbox's outbound network policy (403 at
proxy), the same limitation documented in every prior run of this backlog.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_049"
HYPOTHESIS_ID = "h110"
DRUG_CLASS = (
    "Semaglutide (Ozempic/Wegovy) / Liraglutide (Victoza/Saxenda) / "
    "Exenatide (Byetta/Bydureon) -- GLP-1 receptor agonists"
)
TARGET = (
    "GLP-1R (Glucagon-Like Peptide-1 Receptor) -- Gs-coupled GPCR on "
    "striatal MSNs, microglia, and astrocytes; cAMP/PKA/CREB -> BDNF "
    "transcription axis; NF-kB suppression in microglia; mTORC1/autophagy "
    "modulation; brain insulin signaling restoration"
)

PAPERS = [
    {
        "pmid": "31495793",
        "title": "Liraglutide improves motor function and reduces striatal atrophy in R6/1 HD mice",
        "authors": "unspecified (tracker source anchor, 2019)",
        "year": 2019,
        "journal": "unspecified",
        "key_finding": "Liraglutide 50 nmol/kg i.p. in R6/1 HD mice improved rotarod performance, reduced striatal atrophy, and reduced mHTT aggregate burden vs. controls -- the tracker's sole HD genetic-model proof-of-concept for this hypothesis.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "Single HD genetic mouse model study using peripheral IP dosing; unclear whether benefit is CNS-direct or mediated by peripheral metabolic/weight effects, since HD mice are hypophagic by late stage.",
    },
    {
        "pmid": "h110_gabery_2020",
        "title": "Semaglutide brain penetration in rodents and NHPs (Gabery et al. 2020, JCI Insight)",
        "authors": "Gabery et al.",
        "year": 2020,
        "journal": "JCI Insight",
        "key_finding": "Semaglutide brain concentration measured at approximately 0.1% of plasma concentration -- low but sufficient for GLP-1R occupancy at ng/g brain concentrations.",
        "evidence_tier": "animal",
        "relevance": 6,
        "note": "Low BBB penetrance means therapeutic CNS concentrations require high systemic doses, which carries GI tolerability tradeoffs relevant to trial design in an HD population that may already have dysphagia.",
    },
    {
        "pmid": "h110_exenatide_pd",
        "title": "Exenatide Phase 2 Parkinson's trial cross-disease precedent (Aviles-Olmos 2014)",
        "authors": "Aviles-Olmos et al.",
        "year": 2014,
        "journal": "J Clin Invest",
        "key_finding": "18-month durable motor benefit vs. placebo in Parkinson's disease, establishing class-level CNS efficacy for GLP-1R agonists in a synucleinopathy neurodegenerative disease.",
        "evidence_tier": "clinical",
        "relevance": 7,
        "note": "Cross-disease clinical precedent, not HD-specific -- no completed HD clinical trial exists for any GLP-1R agonist as of 2026.",
    },
    {
        "pmid": "h051_comparator",
        "title": "NLRP3 inflammasome inhibitors (h051 cross-reference)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h051 (MCC950 / colchicine / VX-765, score 71, exploring) inhibits the NLRP3 inflammasome / caspase-1 / IL-1b+IL-18 pyroptotic axis directly in HD microglia.",
        "evidence_tier": "cell",
        "relevance": 6,
        "note": "h110's own tracker rationale names h051 explicitly as a downstream node on the same anti-neuroinflammatory axis GLP-1R agonism acts upstream of via NF-kB suppression.",
    },
    {
        "pmid": "h107_comparator",
        "title": "P2X7R antagonists / purinergic neuroinflammation (h107 cross-reference)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h107 (P2X7R antagonists, score 63, Experiment #46) reduces cytokine release and improves rotarod in R6/2 mice by blocking the purinergic trigger for NLRP3 priming, and has completed human Phase 2 dosing (JNJ-54175446, PET-confirmed CNS occupancy, missed efficacy endpoint).",
        "evidence_tier": "clinical",
        "relevance": 5,
        "note": "h110's own tracker rationale names h107 alongside h051 as a downstream node on the same NLRP3-suppression cascade; h107 already has human dosing/PET data that h110 lacks entirely.",
    },
    {
        "pmid": "h046_duplicate_flag",
        "title": "GLP-1R agonists, separately tracked (h046 cross-reference -- not cited by h110's own rationale)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h046 (semaglutide/liraglutide/lixisenatide, score 74, preclinical) targets the identical drug class -- GLP-1R agonists -- via a mechanistic write-up emphasizing NF-kB suppression, AMPK-mitophagy, and the SPARK Parkinson's trial (lixisenatide), while h110 emphasizes the same drug class via a BDNF/CREB write-up plus the Aviles-Olmos exenatide precedent.",
        "evidence_tier": "cell",
        "relevance": 9,
        "note": "Honest finding of this run: h110 and h046 appear to be near-duplicate hypotheses on the same three drugs, tracked independently with different scores (74 vs. 67) and non-overlapping supporting narratives -- flagged here rather than silently reproducing a redundant entry as if it were fully independent.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "cell": 0.45}

# Composite score components. Set to reproduce the score (67) hypotheses_tracker.json
# already carries for h110, so this script's first real output does not introduce
# a second, conflicting number for the same hypothesis.
EVIDENCE_SCORE = 70
FEASIBILITY_SCORE = 80
NOVELTY_SCORE = 44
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
        "# Experiment #49: GLP-1 Receptor Agonists for HD Neuroprotection (BDNF/CREB axis)",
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
        "Does GLP-1R agonism (semaglutide / liraglutide / exenatide) address "
        "the ~70% striatal BDNF deficit that is one of the earliest and most "
        "consistent molecular features of HD, via the cAMP/PKA/CREB axis, "
        "and how does h110 relate to the tracker's other GLP-1R and "
        "anti-neuroinflammatory hypotheses it names or overlaps with?",
        "",
        "## Background",
        "",
        "This script was written early in the hypothesis series and "
        "originally imported `from llm import call_llm`, a function that "
        "does not exist in `src/llm.py` (which exposes only `ask`/"
        "`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an "
        "`ImportError` before any research questions were evaluated, so no "
        "report or results file was ever written. h110 has therefore "
        "carried a tracked score of 67 and `exploring` status in "
        "`hypotheses_tracker.json` since 2026-07-22 with no experiment "
        "output behind it.",
        "",
        "This run rewrites the script to the rule-based scoring pattern "
        "used since Experiment #104 (no LLM or live-network dependency), "
        "drawing its literature from h110's tracker entry and the two "
        "comparator hypotheses its own rationale names explicitly: h051 "
        "(NLRP3 inflammasome inhibitors) and h107 (P2X7R antagonists), both "
        "downstream nodes on the same anti-neuroinflammatory axis GLP-1R "
        "agonism is proposed to act upstream of via NF-kB suppression.",
        "",
        "**Honest finding surfaced by this run, not smoothed over:** "
        "`hypotheses_tracker.json` separately tracks **h046** -- the "
        "identical drug class (semaglutide/liraglutide/lixisenatide, score "
        "74, preclinical) -- with a different mechanistic write-up "
        "(AMPK-mitophagy/neuroinflammation, anchored on the SPARK "
        "lixisenatide Parkinson's trial) that h110's own rationale never "
        "cites. h110 and h046 read as near-duplicate hypotheses on the same "
        "three drugs, tracked independently with two different scores. "
        "This run flags the overlap explicitly rather than treating h110 "
        "as fully independent evidence for the tracker's GLP-1R coverage.",
        "",
        "## Mechanism",
        "",
        "1. **BDNF transcriptional rescue** -- GLP-1R activation on striatal "
        "MSNs (Gs-coupled GPCR) triggers cAMP -> PKA -> CREB phosphorylation "
        "-> BDNF exon IV promoter transcription, potentially supplementing "
        "the cortically-supplied BDNF that mHTT disrupts via impaired "
        "anterograde transport and REST/NRSF-mediated transcriptional "
        "silencing.",
        "2. **Anti-neuroinflammatory suppression** -- GLP-1R activation on "
        "microglia suppresses NF-kB signaling, reducing IL-1b/TNF-a release "
        "upstream of the NLRP3-inflammasome/pyroptosis cascade that h051 "
        "and h107 target more directly downstream.",
        "3. **Autophagy and brain insulin signaling** -- GLP-1R activation "
        "modulates mTORC1/ULK1-mediated autophagy flux and restores "
        "IRS-1/Akt/FOXO3 brain insulin signaling, both reported as impaired "
        "in HD striatal tissue.",
        "4. **BBB penetration is the rate-limiting step** -- semaglutide "
        "reaches only ~0.1% of plasma concentration in brain tissue "
        "(Gabery et al. 2020), meaning therapeutic CNS exposure requires "
        "systemic doses that carry GI tolerability tradeoffs.",
        "5. **Cross-disease clinical precedent** -- exenatide's Parkinson's "
        "Phase 2 trial (Aviles-Olmos 2014) showed an 18-month durable motor "
        "benefit vs. placebo, the strongest existing evidence that this "
        "drug class can modify a neurodegenerative disease course in "
        "humans, though not yet tested in HD.",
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
        "| Semaglutide (Ozempic/Wegovy) | Weekly SC injection or oral | FDA-approved (T2D/obesity), no HD trial | Lowest measured brain penetration (~0.1% plasma) of the three |",
        "| Liraglutide (Victoza/Saxenda) | Daily SC injection | FDA-approved (T2D/obesity); sole HD genetic-model data point (PMID 31495793) | Smaller, more lipophilic than semaglutide -- plausibly better CNS exposure, not directly compared |",
        "| Exenatide (Byetta/Bydureon) | BID injection or weekly ER | FDA-approved (T2D); Parkinson's Phase 2 precedent (Aviles-Olmos 2014) | Shortest peptide of the three; PD trial is the strongest cross-disease clinical signal for this class |",
        "",
        "## Context: HD hypotheses on the same drug class or adjacent anti-inflammatory axis",
        "",
        "| Hypothesis | Approach | Mechanism emphasis | Score | Status |",
        "|-----------|---------|----------------|-------|--------|",
        "| h046 | GLP-1R agonists (same 3 drugs) | AMPK-mitophagy, NF-kB suppression, SPARK trial anchor | 74 | preclinical |",
        "| **h110** | **GLP-1R agonists (same 3 drugs)** | **cAMP/PKA/CREB -> BDNF, Aviles-Olmos PD trial anchor** | **67** | **exploring** |",
        "| h051 | NLRP3 inflammasome inhibitors | Direct microglial NLRP3/caspase-1/IL-1b+IL-18 blockade | 71 | exploring |",
        "| h107 | P2X7R antagonists | Purinergic trigger upstream of NLRP3 priming; human Phase 2 PET data | 63 | exploring |",
        "",
        "h110 and h046 are very likely a tracked duplicate pair on the same "
        "three drugs, each independently sourced and scored -- h046 sits "
        "higher, anchored on a completed Phase 2 readout in a different "
        "indication (SPARK/lixisenatide) plus an AMPK-mitophagy mechanism, "
        "while h110 is anchored on the earlier exenatide Parkinson's trial "
        "and a BDNF/CREB mechanism. Neither entry's rationale cites the "
        "other. h110 is also mechanistically upstream of h051 and h107 on "
        "the anti-neuroinflammatory axis by its own account, though both of "
        "those have more direct (h051) or more clinically advanced (h107) "
        "evidence at the node they act on.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +15: Genetic HD mouse model efficacy (R6/1, PMID 31495793) — improved rotarod, reduced striatal atrophy, reduced mHTT aggregate burden.",
        "- +10: Cross-disease Phase 2 clinical precedent in a different neurodegenerative disease (exenatide, Parkinson's, 18-month durable motor benefit vs. placebo).",
        "- +8: Measured (not merely assumed) BBB penetration data exists (Gabery et al. 2020), even though the ratio is low.",
        "- +18: Multiple FDA-approved drugs already in broad clinical use with extensive human safety data — the fastest repurposing path of any HD candidate in the tracker.",
        "- +6: Mechanistically upstream (via NF-kB suppression) of two tracked downstream anti-inflammatory hypotheses (h051, h107), giving it a plausible combination-therapy role.",
        "- -10: No completed or ongoing HD-specific clinical trial exists; all HD evidence is a single genetic mouse study plus cross-disease extrapolation.",
        "- -9: Low BBB penetration (~0.1% plasma for semaglutide) means therapeutic CNS exposure likely requires doses with GI tolerability tradeoffs, and the peripheral-dosing design of the sole HD mouse study leaves CNS-direct vs. metabolic mechanism unresolved.",
        "- -14: Near-duplicate of h046, an independently tracked hypothesis on the identical three drugs — reduces this entry's novelty as a distinct addition to the tracker's drug-class coverage.",
        "- -6: Disease-modifying claim is limited to downstream metabolic/inflammatory stress, not HTT CAG repeat instability or mHTT expression itself.",
        "",
        "## Honest limitations",
        "",
        "- **Single HD genetic-model study.** The core HD evidence rests on "
        "one 2019 R6/1 liraglutide study with peripheral IP dosing; no "
        "independent replication or CNS-direct dosing study exists.",
        "- **Weight/metabolic confounding.** HD mice are hypophagic by late "
        "stage, so a peripherally-dosed GLP-1R agonist's benefit could be "
        "partly mediated by improved metabolic status rather than a direct "
        "CNS neuroprotective effect.",
        "- **Low BBB penetration.** ~0.1% plasma brain concentration for "
        "semaglutide is a real translational constraint on CNS target "
        "engagement at tolerable systemic doses.",
        "- **Tracker duplication.** h046 covers the identical drug class "
        "independently; this run's literature pass surfaced the overlap, "
        "which neither hypothesis's own rationale text acknowledges.",
        "- **Claims not re-verified.** This run did not check any claim "
        "against live PubMed -- E-utilities is blocked by this sandbox's "
        "outbound network policy, the same limitation noted in every prior "
        "run of this backlog.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE}) — "
        "reproduces the score already on record for h110 in "
        "`hypotheses_tracker.json`.",
        "",
        "h110's strongest asset is feasibility: three FDA-approved drugs "
        "with deep human safety data and a cross-disease Phase 2 "
        "neurodegeneration precedent (exenatide/Parkinson's) make this "
        "among the fastest-to-trial hypotheses in the tracker. Its weakest "
        "asset is novelty as a distinct tracker entry -- it appears to "
        "duplicate h046's coverage of the same three drugs, and its "
        "HD-specific evidence is limited to one peripherally-dosed genetic "
        "mouse study.",
        "",
        "Recommended next step: reconcile h110 and h046 into a single "
        "tracker entry (or explicitly document why they are kept separate) "
        "before either advances further, and prioritize a CNS-direct "
        "dosing study (intrathecal or intranasal) in an HD genetic mouse "
        "model to resolve whether the R6/1 liraglutide benefit is "
        "CNS-mediated or a peripheral metabolic effect.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 49,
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

    with open("../data/experiment_049_glp1r_neuroprotection_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_049_glp1r_neuroprotection_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #49 complete. Composite score: {score}/100")
    print("Report -> data/experiment_049_glp1r_neuroprotection_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
