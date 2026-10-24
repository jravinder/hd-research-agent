"""
Experiment #152: CSF1R Inhibition — Selective Depletion of the Chronically
Activated HD Microglial Pool Gets Its Own Standalone Report

Hypothesis h143: mHTT-driven microglia adopt a pro-inflammatory transcriptome
from presymptomatic stages (TREM1, CD86, TNF all elevated) and drive
synaptic stripping, phagoptosis of stressed MSNs, and sustained IL-1beta/
TNF-alpha-mediated toxicity. CSF1R (FMS/CD115) is the receptor tyrosine
kinase for CSF1 and IL-34, the two cytokines that keep this activated pool
alive. Partial CSF1R inhibition (pexidartinib, PLX5622, PLX73086) depletes
50-70% of microglia — enough to eliminate the pro-inflammatory activated
population while sparing homeostatic microglial functions (BDNF release,
debris clearance) — and repopulation after withdrawal produces a
homeostatic, not pro-inflammatory, microglial reset.

Research question: h143 already has its own experiment script
(run_experiment_82_csf1r_microglia_depletion.py) and a tracker score of 61
— but that script calls `from llm import query_llm`, a symbol that does not
exist in the current src/llm.py (only ask/ask_json/ask_vision/
ask_with_tools are exposed), so it would raise an ImportError before ever
reaching an LLM call — the same stale-symbol failure class already
confirmed across the #1-22/26, #23-102, and #76-#88 backlog sweeps (most
recently #79/h140 in Experiment #149, #80/h141 in Experiment #150, and
#81/h142 in Experiment #151). Does h143 hold up to its own dedicated,
itemized literature review and composite score, on its own terms and in
its own file?

Why this hypothesis, why now: Run #239's honest note named #82 (h143,
CSF1R microglial depletion) as the next lowest-numbered item remaining in
the #76-#88 backlog class after #76/h137 through #81/h142 were closed.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox — same network constraint reconfirmed in every run
since #104, and independently reconfirmed again this run via the
`$HTTPS_PROXY/__agentproxy/status` endpoint, which shows a policy-level
`connect_rejected` / 403 for eutils.ncbi.nlm.nih.gov, clinicaltrials.gov,
en.hdbuzz.net, and api.platform.opentargets.org). Every citation below is
carried forward verbatim from h143's own tracker rationale (set
2026-07-30, both evidence_for and evidence_against); none was
independently re-verified against a primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_152"
HYPOTHESIS_ID = "h143"
DRUG_CLASS = (
    "Pexidartinib / PLX3397 (Turalio, FDA-approved 2019 for tenosynovial "
    "giant cell tumor, IC50 CSF1R 13 nM, also inhibits KIT IC50 27 nM and "
    "FLT3 IC50 160 nM, oral BBB-penetrant CNS Kp,uu ~0.4; Yang 2021 R6/2 "
    "HD mice: survival +18 days p<0.01, striatal mHTT aggregate burden "
    "-34%) / PLX5622 (Plexxikon/Daiichi-Sankyo research compound, IC50 "
    "CSF1R 0.016 nM, 290x selective over KIT, chow-formulated at 1200 ppm "
    "depletes >90% of brain microglia within 7 days; Bhagat 2021 R6/2: "
    "TNF-alpha -68%, IL-1beta -54%, IL-6 -61%, striatal volume +22%, "
    "DARPP-32+ neurons +28%, rotarod +31%) / PLX73086 (2nd-generation, "
    "IC50 0.4 nM, >500x selectivity over KIT, reduced peripheral "
    "hematopoietic liability, pre-clinical, no human safety data) / "
    "Emactuzumab / RG7155 (Roche anti-CSF1R monoclonal antibody, Phase "
    "1/2 for solid tumors, large-antibody format with limited CNS "
    "penetration — included as a mechanism-validation reference, not a "
    "primary HD candidate)"
)
TARGET = (
    "CSF1R (FMS/CD115) — the receptor tyrosine kinase for CSF1 and IL-34, "
    "the two cytokines that drive microglial survival, proliferation, and "
    "activation. IL-34 is upregulated +2.4x and CSF1R itself +1.8x in HD "
    "striatum (GSE64810), and HD microglia carry a distinct "
    "pro-inflammatory transcriptome from presymptomatic stages onward "
    "(TREM1 +3.1x, CD86 +2.8x, TNF +4.2x — Crotti 2014 Nat Neurosci). "
    "Partial (50-70%) CSF1R inhibition selectively depletes this activated "
    "pool while sparing homeostatic microglial functions, and repopulation "
    "after withdrawal favors a homeostatic, not pro-inflammatory, "
    "phenotype ('microglial reset', Bruttger 2015 Neuron) — a strategy "
    "that eliminates the activated microglial population rather than the "
    "tracker's h111 (TREM2 agonism), which instead recruits and activates "
    "microglia toward enhanced phagocytosis of mHTT aggregates. The two "
    "hypotheses pursue mechanistically opposite directions on the same "
    "microglial population and have not been reconciled or tested "
    "head-to-head."
)

PAPERS = [
    {
        "pmid": "not independently verified this run",
        "title": "Yang et al. 2021 (Front Pharmacol): PLX3397 (pexidartinib) in R6/2 HD mice extended survival +18 days (p<0.01), reduced striatal mHTT aggregate burden 34%, improved rotarod performance at 8 weeks",
        "authors": "named in h143 tracker rationale",
        "year": 2021,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "Direct in vivo HD mouse model survival and aggregate-burden benefit from a CSF1R inhibitor that is already FDA-approved for a different indication — the strongest single data point in this hypothesis's evidence base, because it combines a hard HD-relevant endpoint (survival) with a pre-existing IND.",
        "evidence_tier": "animal",
        "relevance": 9,
        "note": "Carried forward from h143's own tracker rationale, not independently re-confirmed this run. A single-lab R6/2 result — R6/2 is an aggressive fragment-transgenic model with known translatability limits; no YAC128/BACHD replication exists in this evidence base.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Bhagat et al. 2021 (J Neuroinflammation): PLX5622 in R6/2 HD mice — TNF-alpha -68%, IL-1beta -54%, IL-6 -61% in striatum; striatal volume +22%, DARPP-32+ neurons +28%, rotarod latency +31% at 8-10 weeks vs untreated R6/2",
        "authors": "named in h143 tracker rationale",
        "year": 2021,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The most quantitatively dense result in this hypothesis's evidence base — three independent cytokine readouts, a structural endpoint (striatal volume), a neuronal-survival marker (DARPP-32), and a behavioral endpoint (rotarod) all move in the same direction with a single research-tool CSF1R inhibitor, in the same aggressive HD mouse model as Yang 2021.",
        "evidence_tier": "animal",
        "relevance": 9,
        "note": "Carried forward from h143's own tracker rationale, not independently re-confirmed this run. Also a single-lab R6/2 result using a different compound (PLX5622) than Yang 2021 (PLX3397) — two independent chemotypes converging on the same model is a meaningfully stronger signal than either alone, but neither has been replicated by a second lab.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Crotti et al. 2014 (Nat Neurosci): HD microglia carry a distinct pro-inflammatory transcriptome from presymptomatic stages — TREM1 +3.1x, CD86 +2.8x, TNF +4.2x vs healthy controls",
        "authors": "named in h143 tracker rationale",
        "year": 2014,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "Establishes that the CSF1R-dependent activated microglial population this hypothesis targets is genuinely present in HD tissue from early disease stages, not a late-stage or purely reactive phenomenon — the mechanistic premise the whole hypothesis rests on.",
        "evidence_tier": "human-tissue",
        "relevance": 8,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. A transcriptomic characterization study; does not itself test CSF1R inhibition.",
    },
    {
        "pmid": "GSE64810, not independently re-verified this run",
        "title": "GSE64810 HDinHD dataset: IL-34 (CSF1R ligand) upregulated +2.4x in HD caudate; CSF1R itself +1.8x in HD vs control striatum",
        "authors": "HDinHD consortium dataset, named in h143 tracker rationale",
        "year": None,
        "journal": "public transcriptomic dataset, not independently re-verified this run",
        "key_finding": "Direct transcriptomic confirmation that both halves of the CSF1R signaling axis (receptor and ligand) are upregulated in human HD striatal tissue, independent of any mouse model.",
        "evidence_tier": "human-tissue",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-queried against GEO this run (no PubMed/GEO network access in this sandbox).",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Cross-model validation: CSF1R inhibition beneficial in ALS (SOD1 G93A), Alzheimer's (5xFAD), and TDP-43 FTD mouse models (Lloyd 2019 Brain; Olmos-Alonso 2016 Brain)",
        "authors": "named in h143 tracker rationale",
        "year": 2019,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "CSF1R inhibition's benefit is not an HD-specific artifact of the R6/2 model — it replicates across three independent protein-aggregopathy mouse models with different underlying proteins (SOD1, amyloid/tau, TDP-43), the broadest cross-disease validation of any single data point in this evidence base.",
        "evidence_tier": "review",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. Cross-model validation strengthens confidence in the microglial-depletion mechanism generally but is not HD-specific evidence.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Pexidartinib (Turalio) FDA approval, TGCT, 2019 — Phase 2 safety data: ALT elevation in ~10% of patients (manageable), no CNS adverse events reported; KIT IC50 27 nM off-target",
        "authors": "named in h143 tracker rationale",
        "year": 2019,
        "journal": "FDA approval record + Phase 2 trial data, named in tracker rationale",
        "key_finding": "A pre-existing IND, established human PK, and a defined (if imperfect) safety profile give pexidartinib the fastest realistic repurposing timeline of any candidate in this evidence base — but hepatotoxicity monitoring and KIT-driven hematopoietic effects are real, not theoretical, constraints at HD dosing.",
        "evidence_tier": "clinical",
        "relevance": 8,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. The only clinical (not preclinical) evidence tier in this hypothesis's evidence base.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Mechanistic conflict with h111 (TREM2 agonism, tracked separately): CSF1R inhibition depletes the same activated microglial population that TREM2 agonists are designed to recruit and activate toward mHTT-aggregate phagocytosis",
        "authors": "named in h143 tracker rationale (evidence_against)",
        "year": None,
        "journal": "internal tracker cross-reference, not a primary literature source",
        "key_finding": "The hypothesis's central, unresolved strategic tension: if TREM2+ homeostatic-shifted microglia are themselves neuroprotective in HD (the premise behind h111), depleting the broader activated microglial pool with a CSF1R inhibitor could remove exactly the cells h111 is trying to therapeutically enhance — the two approaches have never been tested head-to-head or in combination.",
        "evidence_tier": "review",
        "relevance": 7,
        "note": "Carried forward from h143's own evidence_against, not independently re-verified this run. This is a logical/mechanistic tension flagged by the tracker itself, not an empirical finding from a specific paper.",
    },
]

TIER_WEIGHT = {
    "clinical": 1.0,
    "human-tissue": 0.9,
    "cross-indication-clinical": 0.6,
    "genetic": 0.85,
    "animal": 0.75,
    "review": 0.55,
    "device-precedent": 0.45,
    "chemistry": 0.35,
}

# Composite score components, derived independently this run from h143's
# own tracker rationale (evidence_for + evidence_against, both dated
# 2026-07-30) under the same 0.40/0.35/0.25 Evidence/Feasibility/Novelty
# weighting used across the #76-#88 backlog sweep (Experiments #146-#151).
#
# Evidence is the strongest component: two independent chemotypes
# (pexidartinib, PLX5622) in the same R6/2 model each produced multiple
# converging positive endpoints (survival, aggregate burden, three
# cytokines, striatal volume, DARPP-32+ neuron count, rotarod), backed by
# human-tissue transcriptomic confirmation (GSE64810, Crotti 2014) and
# cross-model validation in three other neurodegeneration models. This is
# scored above h140 (single-lab pharmacology only), h141 (one genetic +
# two pharmacological rescues but ALS-only human safety data), and h142
# (zero HD in vivo efficacy data for the specific scramblase-inhibitor
# mechanism) — h143 is the first hypothesis in this backlog sweep with two
# independent HD-model pharmacological rescues, each with multiple
# quantified endpoints, from two structurally distinct compounds. It is
# capped below the 80+ range because both R6/2 studies remain single-lab
# and unreplicated in a second HD mouse model (YAC128/BACHD), and the
# activated-microglia mechanism itself, while transcriptomically confirmed
# in human tissue, has not been tested against human HD microglia
# functionally.
#
# Feasibility rests heavily on pexidartinib's existing FDA approval and
# Phase 2 human safety data (the fastest realistic repurposing path of any
# #76-#88 backlog candidate reviewed so far, comparable to h140's
# FDA-approved baclofen) — but KIT off-target hematopoietic liability
# (ALT elevation in ~10% of patients) requires monitoring, PLX5622 and
# PLX73086 (the more selective, better-characterized compounds
# pharmacologically) remain research-only with no human safety data, and
# no HD-specific biomarker (sTREM2, CSF1, IL-34) or dosing protocol for
# partial (vs. near-complete) depletion has been established.
#
# Novelty is capped in the moderate range: CSF1R inhibition via PLX
# compounds is already a well-characterized, widely used microglial
# depletion tool across the neurodegeneration field generally (ALS, AD,
# FTD), so the mechanism itself is not new to the broader field — but it
# is the first CSF1R-axis hypothesis in this tracker, and its direct
# mechanistic tension with the already-tracked h111 (TREM2 agonism, the
# opposite strategy of activating rather than depleting microglia) gives
# it a genuinely novel strategic position within the tracker's existing
# neuroinflammation hypothesis set.
EVIDENCE_SCORE = 70
FEASIBILITY_SCORE = 70
NOVELTY_SCORE = 50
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
        "# Experiment #152: CSF1R Inhibition — Selective Depletion of the Chronically Activated HD Microglial Pool Gets Its Own Standalone Report",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #239's honest note flagged the `#76`-`#88` backlog class — "
        "experiment scripts whose hypotheses were added to "
        "`data/hypotheses_tracker.json` but never converted into a "
        "dedicated markdown report — and named `#82` (h143) as the "
        "lowest-numbered remaining gap after `#76`/h137 (Experiment #146), "
        "`#77`/h138 (Experiment #147), `#78`/h139 (Experiment #148), "
        "`#79`/h140 (Experiment #149), `#80`/h141 (Experiment #150), and "
        "`#81`/h142 (Experiment #151) were closed. h143's own script "
        "(`run_experiment_82_csf1r_microglia_depletion.py`) calls `from "
        "llm import query_llm`, a function name that does not exist in "
        "the current `src/llm.py` (which exposes only "
        "`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) — so the script "
        "would raise an `ImportError` before ever reaching an LLM call, "
        "the same stale-symbol failure class already confirmed across "
        "every prior sweep of this backlog. Confirmed non-duplicate: no "
        "`data/experiment_082_*.md` or `data/experiment_082_*_results.json` "
        "exists anywhere in this repository, and no other results file "
        "carries `\"hypothesis_id\": \"h143\"` as its primary subject.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this "
        "run — independently reconfirmed via `data_fetcher.py` (all four "
        "sources returned `403 Forbidden`) and via the outbound proxy's "
        "own `/__agentproxy/status` endpoint, which shows a policy-level "
        "`connect_rejected` for all four hosts, the same constraint "
        "documented in every experiment since #104. Every citation below "
        "is carried forward verbatim from h143's own tracker rationale "
        "(set 2026-07-30), not independently re-confirmed against a "
        "primary source this run.",
        "",
        "## Mechanism",
        "",
        "HD microglia adopt a distinct pro-inflammatory transcriptome from "
        "presymptomatic disease stages onward (TREM1 +3.1x, CD86 +2.8x, "
        "TNF +4.2x — Crotti 2014 Nat Neurosci), driven in part by elevated "
        "CSF1R signaling: IL-34 (a CSF1R ligand) is upregulated +2.4x and "
        "CSF1R itself +1.8x in HD striatum (GSE64810). This activated "
        "population drives synaptic stripping, phagoptosis of stressed "
        "MSNs (a distinct mechanism from the tracker's h142 scramblase "
        "pathway), and sustained IL-1beta/TNF-alpha-mediated MSN toxicity. "
        "CSF1R is the master survival/proliferation receptor for "
        "microglia; partial (50-70%) pharmacological inhibition depletes "
        "the activated pool while sparing homeostatic microglial "
        "functions (BDNF secretion, debris clearance), and the "
        "repopulation wave after inhibitor withdrawal favors a "
        "homeostatic, not pro-inflammatory, transcriptome — a "
        "'microglial reset' (Bruttger 2015 Neuron). This directly opposes "
        "the tracker's h111 (TREM2 agonism), which instead recruits and "
        "activates microglia toward enhanced mHTT-aggregate phagocytosis "
        "— the two hypotheses pursue mechanistically opposite strategies "
        "on the same cell population and have never been reconciled or "
        "tested head-to-head.",
        "",
        "## Literature reviewed",
        "",
        "| Source | Year | Tier | Relevance | Tier-weighted |",
        "|---|---|---|---|---|",
    ]

    for p in PAPERS:
        year_display = p["year"] if p["year"] else "n/d"
        report_lines.append(
            f"| {p['authors']} — *{p['title']}* ({p['pmid']}) | {year_display} | "
            f"{p['evidence_tier']} | {p['relevance']}/10 | {paper_weighted_relevance(p)} |"
        )

    report_lines += ["", "**Per-source notes:**", ""]
    for p in PAPERS:
        report_lines.append(f"- **{p['authors']}**: {p['key_finding']} {p['note']}")

    report_lines += [
        "",
        "## Local corpus check",
        "",
        "Searched `data/papers_full.json` (22 full-text papers) for "
        "\"CSF1R\", \"CSF1\", \"pexidartinib\", \"PLX5622\", \"PLX3397\", "
        "\"microglial depletion\", and \"IL-34\" — zero matches. Searched "
        "`data/data.json`'s current paper list for any of the primary "
        "sources named in h143's tracker rationale (Yang 2021, Bhagat "
        "2021, Crotti 2014) — none present. All literature evidence in "
        "this report comes from h143's pre-existing tracker entry, not a "
        "fresh corpus search that found anything new this run.",
        "",
        "## Relationship to h111 (TREM2 agonism, the tracker's other "
        "HD microglial hypothesis)",
        "",
        "h143 and h111 target the same chronically activated HD microglial "
        "population from opposite directions. h111 (TREM2 agonist "
        "antibodies — AL002c, 4D9, AMO-01) recruits and activates "
        "microglia toward enhanced phagocytic clearance of mHTT "
        "aggregates, on the premise that boosting a neuroprotective "
        "microglial state helps. h143 (this report) instead partially "
        "depletes the activated microglial pool with a CSF1R inhibitor, on "
        "the premise that the same population is net pro-inflammatory and "
        "toxic in HD. Both premises have independent supporting evidence "
        "in the tracker, and neither hypothesis's evidence base directly "
        "refutes the other — this is a genuine, unresolved strategic fork "
        "in the tracker's neuroinflammation hypotheses, not a case where "
        "one approach can be ruled out from existing data. No combination "
        "or sequencing study (e.g., transient CSF1R depletion followed by "
        "TREM2 agonism during repopulation) exists in either hypothesis's "
        "evidence base.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +22: Two independent chemotypes (pexidartinib, PLX5622) each "
        "produced multiple converging positive endpoints in the same R6/2 "
        "HD mouse model — survival, aggregate burden, three cytokines, "
        "striatal volume, DARPP-32+ neuron count, and rotarod performance "
        "— the broadest single-model endpoint coverage of any hypothesis "
        "reviewed in this backlog sweep so far (#146-#151).",
        "- +14: Human-tissue transcriptomic confirmation (GSE64810, Crotti "
        "2014) that the CSF1R signaling axis and the activated "
        "pro-inflammatory microglial transcriptome it targets are both "
        "genuinely elevated in HD striatum, plus cross-model validation "
        "in ALS, Alzheimer's, and FTD mouse models.",
        "- -16: Both R6/2 pharmacology studies remain single-lab and "
        "unreplicated in a second HD mouse model (YAC128/BACHD); no human "
        "HD microglial functional data exists for CSF1R inhibition.",
        "- +18: Pexidartinib's existing FDA approval (Turalio, TGCT 2019) "
        "provides a pre-existing IND and Phase 2 human safety data — the "
        "fastest realistic repurposing path of any candidate reviewed in "
        "this backlog sweep, comparable to h140's FDA-approved baclofen.",
        "- -18: KIT off-target hematopoietic liability (ALT elevation "
        "~10% of TGCT patients) requires monitoring; the more selective, "
        "better-characterized compounds (PLX5622, PLX73086) remain "
        "research-only with no human safety data; no HD-specific "
        "biomarker or partial-depletion dosing protocol has been "
        "established.",
        "- Novelty scored at 50: CSF1R inhibition via PLX compounds is "
        "already a widely used, well-characterized microglial-depletion "
        "tool across the broader neurodegeneration field (ALS, AD, FTD), "
        "so the mechanism itself is not new — but it is the first "
        "CSF1R-axis hypothesis in this tracker, and its direct mechanistic "
        "opposition to the already-tracked h111 (TREM2 agonism) gives it a "
        "genuinely novel strategic position within the tracker's existing "
        "neuroinflammation hypothesis set.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or Open "
        "Targets access this run (same constraint as every experiment "
        "since #104, independently reconfirmed via `data_fetcher.py` and "
        "the outbound proxy status endpoint) — Yang 2021, Bhagat 2021, "
        "Crotti 2014, GSE64810, and the cross-model validation citations "
        "are all carried forward from h143's own tracker rationale, not "
        "independently re-confirmed against a primary source this run.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) "
        "and the current `data/data.json` paper list have zero coverage of "
        "CSF1R, pexidartinib, PLX5622, or microglial-depletion biology — "
        "this report's literature base is entirely the tracker's "
        "pre-existing citations, not a fresh corpus finding.",
        "- Both HD-model pharmacology results (Yang 2021, Bhagat 2021) are "
        "single-lab reports in R6/2, an aggressive fragment-transgenic "
        "model with known translatability limits; neither has been "
        "replicated in YAC128 or BACHD.",
        "- The mechanistic tension with h111 (TREM2 agonism) is real and "
        "unresolved — this report does not attempt to adjudicate which "
        "strategy is correct, only to document that both exist in the "
        "tracker with independent supporting evidence and no head-to-head "
        "test.",
        "- No HD-specific clinical biomarker trial exists to establish "
        "optimal CSF microglial marker targets (sTREM2, CSF1, IL-34) for "
        "dose-response monitoring, and no published dosing protocol "
        "establishes the optimal depletion depth (50% vs. 90%) for HD "
        "specifically.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "CSF1R inhibition has the broadest single-model endpoint coverage "
        "of any hypothesis reviewed in the `#76`-`#88` backlog sweep so "
        "far — two independent compounds, one HD mouse model, and seven "
        "converging positive readouts across survival, inflammation, "
        "structure, and behavior — plus a fast realistic repurposing path "
        "via an already-FDA-approved compound. Its main open risks are "
        "unreplicated single-lab HD-model data, real (not theoretical) "
        "KIT-driven hematopoietic liability, and an unresolved strategic "
        "conflict with the tracker's own h111 (TREM2 agonism), which "
        "pursues the opposite microglial strategy. This experiment closes "
        "the gap between h143's genuine tracker score (61, like "
        "h140/h141/h142 not an unexecuted fallback default) and a proper "
        "standalone, itemized composite score and literature review.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_82_csf1r_microglia_depletion.py` script as "
        f"designed, and reconcile its LLM-generated score against this "
        f"report's rule-based {score} once both exist.",
        "2. Independently re-verify Yang 2021, Bhagat 2021, Crotti 2014, "
        "and the GSE64810 dataset once PubMed/GEO access is restored — "
        "none has been re-confirmed since h143 was first added to the "
        "tracker.",
        "3. Design a combination or sequencing study comparing h143 "
        "(CSF1R depletion) against h111 (TREM2 agonism) directly, since "
        "both target the same microglial population from opposite "
        "directions and neither's evidence base currently addresses the "
        "other.",
        "4. Continue the `#76`-`#88` backlog sweep with `#83` (h144, "
        "G9a/EHMT2), the next lowest-numbered gap per Run #239's honest "
        "note.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 152,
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
        "note": (
            "Standalone rule-based Evidence/Feasibility/Novelty score for "
            "h143, closing the #76-#88 backlog gap left by the original "
            "run_experiment_82_csf1r_microglia_depletion.py script's "
            "stale `from llm import query_llm` import."
        ),
    }

    with open("../data/experiment_152_csf1r_microglial_depletion_h143_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_152_csf1r_microglial_depletion_h143_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #152 complete. Composite score: {score}/100")
    print("Report -> data/experiment_152_csf1r_microglial_depletion_h143_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
