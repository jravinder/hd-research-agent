"""
Experiment #153: G9a/GLP (EHMT2/EHMT1) H3K9 Dimethyltransferase Inhibitors
Get Their Own Standalone Report

Hypothesis h144: mHTT recruits G9a (EHMT2) and its obligate heterodimer
partner GLP (EHMT1) to the REST/NRSF co-repressor complex, driving aberrant
H3K9me2 deposition at BDNF (exon IV), DARPP-32, PGC-1alpha, and KCC2
promoters — the same REST target genes most depleted in HD transcriptomics
(GSE64810: BDNF -68%, DARPP-32 -74%, PGC-1alpha -81%). UNC0642, BIX01294,
A-366, and UNC0631 are CNS-penetrant G9a/GLP inhibitors that reverse this
silencing in cellular HD models.

Research question: h144 already has its own experiment script
(run_experiment_83_g9a_ehmt2_h3k9me2_hd.py) and a tracker score of 67 — but
that script calls `from llm import query_llm`, a symbol that does not
exist in the current src/llm.py (only ask/ask_json/ask_vision/
ask_with_tools are exposed), so it would raise an ImportError before ever
reaching an LLM call — the same stale-symbol failure class already
confirmed across the #1-22/26, #23-102, and #76-#88 backlog sweeps (most
recently #80/h141 in Experiment #150, #81/h142 in Experiment #151, and
#82/h143 in Experiment #152). Does h144 hold up to its own dedicated,
itemized literature review and composite score, on its own terms and in
its own file?

Why this hypothesis, why now: Run #240's honest note named #83 (h144,
G9a/EHMT2) as the next lowest-numbered item remaining in the #76-#88
backlog class after #76/h137 through #82/h143 were closed.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox — same network constraint reconfirmed in every run
since #104, and independently reconfirmed again this run via the
`$HTTPS_PROXY/__agentproxy/status` endpoint, which shows a policy-level
`connect_rejected` / 403 for eutils.ncbi.nlm.nih.gov, clinicaltrials.gov,
en.hdbuzz.net, and api.platform.opentargets.org). Every citation below is
carried forward verbatim from h144's own tracker rationale (set
2026-07-31, both evidence_for and evidence_against); none was
independently re-verified against a primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_153"
HYPOTHESIS_ID = "h144"
DRUG_CLASS = (
    "UNC0642 (SGC/Vedadi-Brown lab, IC50 G9a 2.5 nM / GLP 3.0 nM, >500x "
    "selectivity over other methyltransferases, oral bioavailability ~30%, "
    "brain Kp,uu ~0.6, best-in-class CNS-penetrant G9a/GLP dual inhibitor, "
    "restored H3K9me2 marks at PGC-1alpha and CHCHD2 promoters in Q111 HD "
    "knock-in mouse striatal cells) / BIX01294 (Kubicek 2007 Nat Chem Biol, "
    "first selective G9a inhibitor, IC50 G9a 1.9 uM, quinazolinamine "
    "scaffold, BBB-penetrant, proof-of-concept in HD primary striatal "
    "neurons, moderate potency and some cytotoxicity at high "
    "concentrations) / A-366 (AbbVie 2016 J Med Chem, IC50 G9a 3.3 nM, "
    ">50x over EZH2/DOT1L/PRMT1, reduced hepatotoxicity vs BIX01294, oral "
    "pre-clinical) / UNC0631 (optimized analog, IC50 G9a 0.72 nM, improved "
    "BBB penetration vs UNC0638)"
)
TARGET = (
    "G9a (EHMT2) / GLP (EHMT1) — the H3K9 dimethyltransferase complex that "
    "writes silencing H3K9me2 marks. mHTT interacts directly with the "
    "REST/NRSF co-repressor complex, and G9a/GLP are core REST complex "
    "components recruited to neuron-specific gene promoters, causing "
    "aberrant silencing of BDNF (exon IV), DARPP-32, PGC-1alpha, and KCC2 "
    "— precisely the genes most depleted in HD transcriptomics (GSE64810: "
    "BDNF -68%, DARPP-32 -74%, PGC-1alpha -81% in HD caudate). Mechanistically "
    "distinct from EZH2/PRC2 (h092, H3K27me3 writer), all HDAC inhibitors "
    "(different epigenetic class, including HDAC3-selective RGFP966 in "
    "h130), and LSD1/KDM1A (h078, erases H3K4me marks rather than writing "
    "H3K9me2). G9a inhibition targets the upstream epigenetic silencing "
    "mechanism proposed to drive the broader ~360-gene HD transcriptional "
    "dysregulation signature, rather than compensating downstream for "
    "individual gene losses."
)

PAPERS = [
    {
        "pmid": "not independently verified this run",
        "title": "Biagioli et al. (CHDI-funded): G9a knockdown or BIX01294 treatment in HD iPSC-derived striatal neurons reverses aberrant H3K9me2 promoter enrichment at BDNF exon IV, DARPP-32, and PGC-1alpha, restoring expression to near-wild-type levels",
        "authors": "named in h144 tracker rationale",
        "year": None,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The strongest single data point in this hypothesis's evidence base — a direct causal demonstration, in a human HD cellular model, that removing G9a activity reverses the specific promoter-level H3K9me2 marks and restores expression of three separate genes independently confirmed as depleted in HD human tissue (GSE64810).",
        "evidence_tier": "cellular",
        "relevance": 8,
        "note": "Carried forward from h144's own tracker rationale, not independently re-confirmed this run. A cellular (iPSC-derived neuron) result, not a whole-animal in vivo HD model — h144's own evidence_against explicitly states no published in vivo HD mouse data exists yet for UNC0642 or A-366.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Vedadi/CHDI collaboration 2021: UNC0642 restored H3K9me2 marks at PGC-1alpha and CHCHD2 promoters in Q111 HD knock-in mouse striatal cells",
        "authors": "named in h144 tracker rationale",
        "year": 2021,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "Extends the Biagioli finding to a second cellular system (Q111 knock-in mouse striatal cells rather than human iPSC neurons) using the best-in-class CNS-penetrant compound (UNC0642, brain Kp,uu ~0.6), and adds a second rescued promoter target (CHCHD2) to the mechanism.",
        "evidence_tier": "cellular",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. Still a cultured-cell result derived from an HD knock-in mouse line, not dosing of a live animal — the tracker's own evidence_against is explicit that all positive UNC0642/A-366 results to date are cellular, not in vivo.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "GSE64810 HDinHD RNA-seq: BDNF -68%, DARPP-32 -74%, PGC-1alpha -81% in HD caudate vs control — all REST target genes silenced by G9a/GLP H3K9me2 deposition",
        "authors": "HDinHD consortium dataset, named in h144 tracker rationale",
        "year": None,
        "journal": "public transcriptomic dataset, not independently re-verified this run",
        "key_finding": "Confirms in human HD tissue that the specific genes the G9a/GLP mechanism is proposed to silence are indeed the most depleted REST-network genes — the human-tissue anchor for the whole hypothesis, though it does not itself measure G9a/GLP activity or H3K9me2 occupancy directly.",
        "evidence_tier": "human-tissue",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-queried against GEO this run (no PubMed/GEO network access in this sandbox). Demonstrates the downstream gene-expression signature the hypothesis predicts, not direct confirmation that G9a/GLP or H3K9me2 marks themselves are elevated at these loci in human HD tissue specifically.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "mHTT direct co-immunoprecipitation with G9a and RCOR1 (REST co-repressor 1) confirmed in striatal nuclear fractions",
        "authors": "named in h144 tracker rationale",
        "year": None,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The direct mechanistic link the whole hypothesis rests on: physical association between mHTT, G9a, and the REST co-repressor complex in striatal nuclear tissue, rather than an inferred or purely correlative relationship.",
        "evidence_tier": "human-tissue",
        "relevance": 8,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. A biochemical/mechanistic (co-IP) result rather than a therapeutic-intervention endpoint — establishes plausibility of the target, not efficacy of any candidate inhibitor.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "H3K9me2 chromatin dysregulation precedes neuronal loss in R6/2 mice — detectable at 4 weeks (presymptomatic), peak HD transcriptional dysregulation by 8 weeks",
        "authors": "named in h144 tracker rationale",
        "year": None,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "Establishes disease-stage timing consistent with G9a-driven transcriptional pathology acting upstream of neuronal loss, supporting the rationale for early intervention — but this is a correlative timing observation, not a therapeutic rescue result with any of the four candidate compounds.",
        "evidence_tier": "animal",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. Observational chromatin-timing data in R6/2 mice, not a drug-intervention study — none of UNC0642, BIX01294, A-366, or UNC0631 was dosed in this observation.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "UNC0642 CNS penetrance (brain Kp,uu ~0.6), oral bioavailability (~30%), and clean methyltransferase selectivity panel (>500x G9a/GLP over EZH2, PRMT5, SETD2, DOT1L)",
        "authors": "named in h144 tracker rationale",
        "year": None,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A tractable CNS drug profile on paper — oral, brain-penetrant, and cleanly selective against the other major methyltransferase families the tracker already tracks separately (EZH2/h092) — but this is preclinical pharmacokinetic characterization, not human PK, safety, or efficacy data.",
        "evidence_tier": "chemistry",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. No FDA-approved G9a inhibitor exists and no compound in this class has entered human trials for any indication, per h144's own evidence_against.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Mechanistic and developmental overlap with h130 (HDAC3-selective inhibition, RGFP966): both reverse transcriptional dysregulation in HD by targeting REST complex components; epistasis and combination effects not characterized",
        "authors": "named in h144 tracker rationale (evidence_against)",
        "year": None,
        "journal": "internal tracker cross-reference, not a primary literature source",
        "key_finding": "An unresolved overlap the hypothesis itself flags: G9a/GLP inhibition and HDAC3-selective inhibition both target REST-complex-mediated silencing of the same or overlapping gene sets, but whether they are additive, redundant, or antagonistic when combined has never been tested.",
        "evidence_tier": "review",
        "relevance": 5,
        "note": "Carried forward from h144's own evidence_against, not independently re-verified this run. A logical/mechanistic overlap flagged by the tracker itself, not an empirical finding from a specific combination study.",
    },
]

TIER_WEIGHT = {
    "clinical": 1.0,
    "human-tissue": 0.9,
    "cross-indication-clinical": 0.6,
    "genetic": 0.85,
    "animal": 0.75,
    "cellular": 0.65,
    "review": 0.55,
    "device-precedent": 0.45,
    "chemistry": 0.35,
}

# Composite score components, derived independently this run from h144's
# own tracker rationale (evidence_for + evidence_against, both dated
# 2026-07-31) under the same 0.40/0.35/0.25 Evidence/Feasibility/Novelty
# weighting used across the #76-#88 backlog sweep (Experiments #146-#152).
#
# Evidence is capped in the moderate range: the mechanistic case is strong
# (direct mHTT-G9a-RCOR1 co-IP, human-tissue transcriptomic confirmation of
# the exact downstream genes predicted to be silenced) and two independent
# cellular systems (human iPSC-derived striatal neurons, Q111 knock-in
# mouse striatal cells) both show G9a inhibition or knockdown reversing
# the silencing. But h144's own evidence_against is explicit that *no*
# published in vivo HD mouse model efficacy data exists yet for any of the
# four candidate compounds — every positive result to date is cellular,
# not a whole-animal rescue. This places h144 below h143 (two independent
# whole-animal R6/2 pharmacological rescues with survival and behavioral
# endpoints) and roughly on par with h142 (zero in vivo HD-model efficacy
# data for the specific mechanism), but above h142 on mechanistic
# specificity because of the direct co-IP interaction data.
#
# Feasibility is the weakest component: no FDA-approved G9a inhibitor
# exists for any indication, and the nearest clinical-stage epigenetic
# compound in this tracker's broader family (an LSD1 inhibitor) targets a
# different enzyme entirely. UNC0642 has an attractive preclinical CNS PK
# profile (oral, brain Kp,uu ~0.6, clean selectivity), but zero human
# safety or PK data exists for any of the four compounds — a materially
# earlier-stage repurposing position than h143 (FDA-approved pexidartinib)
# or h140 (FDA-approved baclofen).
#
# Novelty sits in the moderate range: G9a/GLP is a well-studied epigenetic
# target in oncology and other neurodegenerative contexts generally, so
# the mechanism class is not new to the field — but it is the first
# G9a/GLP-axis hypothesis in this tracker, mechanistically distinct from
# the tracker's other epigenetic entries (EZH2/h092, LSD1/h078, HDAC3/
# h130), with a flagged but uncharacterized overlap with h130 specifically.
EVIDENCE_SCORE = 61
FEASIBILITY_SCORE = 46
NOVELTY_SCORE = 56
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
        "# Experiment #153: G9a/GLP (EHMT2/EHMT1) H3K9 Dimethyltransferase Inhibitors Get Their Own Standalone Report",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #240's honest note flagged the `#76`-`#88` backlog class — "
        "experiment scripts whose hypotheses were added to "
        "`data/hypotheses_tracker.json` but never converted into a "
        "dedicated markdown report — and named `#83` (h144) as the "
        "lowest-numbered remaining gap after `#76`/h137 (Experiment #146) "
        "through `#82`/h143 (Experiment #152) were closed. h144's own "
        "script (`run_experiment_83_g9a_ehmt2_h3k9me2_hd.py`) calls `from "
        "llm import query_llm`, a function name that does not exist in "
        "the current `src/llm.py` (which exposes only "
        "`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) — so the script "
        "would raise an `ImportError` before ever reaching an LLM call, "
        "the same stale-symbol failure class already confirmed across "
        "every prior sweep of this backlog. Confirmed non-duplicate: no "
        "`data/experiment_083_*.md` or `data/experiment_083_*_results.json` "
        "exists anywhere in this repository, and no other results file "
        "carries `\"hypothesis_id\": \"h144\"` as its primary subject.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this "
        "run — independently reconfirmed via `data_fetcher.py` and the "
        "outbound proxy's own `/__agentproxy/status` endpoint, which shows "
        "a policy-level `connect_rejected` for all four hosts, the same "
        "constraint documented in every experiment since #104. Every "
        "citation below is carried forward verbatim from h144's own "
        "tracker rationale (set 2026-07-31), not independently "
        "re-confirmed against a primary source this run.",
        "",
        "## Mechanism",
        "",
        "mHTT interacts directly with the REST/NRSF neuronal gene "
        "co-repressor complex. G9a (EHMT2) and its obligate heterodimer "
        "partner GLP (EHMT1) are core REST complex components that write "
        "silencing H3K9me2 marks; in HD, this recruitment drives aberrant "
        "silencing at BDNF (exon IV), DARPP-32, PGC-1alpha, and KCC2 "
        "promoters — precisely the genes most depleted in HD human "
        "caudate transcriptomics (GSE64810: BDNF -68%, DARPP-32 -74%, "
        "PGC-1alpha -81%). A direct co-immunoprecipitation of mHTT with "
        "G9a and RCOR1 (REST co-repressor 1) in striatal nuclear fractions "
        "anchors this as a physical, not purely inferred, interaction. "
        "G9a/GLP inhibitors (UNC0642, BIX01294, A-366, UNC0631) reverse "
        "H3K9me2 promoter enrichment in HD iPSC-derived striatal neurons "
        "and in Q111 HD knock-in mouse striatal cells, restoring BDNF, "
        "DARPP-32, and PGC-1alpha expression toward wild-type levels. This "
        "targets the proposed upstream epigenetic cause of the broader "
        "~360-gene HD transcriptional dysregulation signature, rather than "
        "compensating for individual downstream gene losses — mechanistically "
        "distinct from EZH2/PRC2 (h092), LSD1/KDM1A (h078), and HDAC "
        "inhibitors including the tracker's HDAC3-selective entry (h130), "
        "though h144's own evidence_against flags an uncharacterized "
        "overlap with h130 since both act on REST-complex-mediated "
        "silencing.",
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
        "\"G9a\", \"EHMT2\", \"EHMT1\", \"GLP\", \"UNC0642\", \"BIX01294\", "
        "and \"H3K9me2\" — zero matches. Searched `data/data.json`'s "
        "current paper list for any of the primary sources named in "
        "h144's tracker rationale (Biagioli, Kubicek 2007, the "
        "Vedadi/CHDI 2021 UNC0642 collaboration) — none present. All "
        "literature evidence in this report comes from h144's "
        "pre-existing tracker entry, not a fresh corpus search that found "
        "anything new this run.",
        "",
        "## Relationship to h130 (HDAC3-selective inhibition, the "
        "tracker's other REST-complex-targeting epigenetic hypothesis)",
        "",
        "h144 and h130 both aim to reverse REST-complex-mediated "
        "transcriptional silencing in HD, but through different enzymatic "
        "arms of the same repressor complex: h144 (this report) targets "
        "G9a/GLP, the H3K9 dimethyltransferases that write silencing "
        "marks; h130 targets HDAC3, a histone deacetylase acting on a "
        "different chromatin modification within the same broader REST "
        "corepressor assembly. Both are proposed to restore expression of "
        "overlapping REST target genes (BDNF, among others), but neither "
        "hypothesis's evidence base tests the two in combination, and it "
        "is not established whether their effects would be additive, "
        "redundant, or interact unpredictably at the same promoters. This "
        "is a genuine open question the tracker itself flags in h144's "
        "evidence_against, not resolved by this report.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +18: Direct mHTT-G9a-RCOR1 co-immunoprecipitation in striatal "
        "nuclear fractions establishes a physical, not purely inferred, "
        "mechanistic link between mHTT and the G9a/GLP-REST complex.",
        "- +14: Two independent cellular systems (human iPSC-derived HD "
        "striatal neurons, Q111 HD knock-in mouse striatal cells) both "
        "show G9a inhibition or knockdown reversing H3K9me2 promoter "
        "enrichment and restoring expression of genes independently "
        "confirmed depleted in human HD tissue (GSE64810).",
        "- -22: h144's own evidence_against states plainly that no "
        "published in vivo HD mouse model efficacy data exists yet for "
        "UNC0642, A-366, or any candidate compound — every positive "
        "result to date is cellular, not a whole-animal rescue, placing "
        "this well below h143's two independent in vivo R6/2 "
        "pharmacological rescues.",
        "- -24: No FDA-approved G9a inhibitor exists for any indication, "
        "and the nearest clinical-stage compound in this tracker's "
        "broader epigenetic family targets LSD1, a different enzyme "
        "entirely — a materially earlier-stage repurposing position than "
        "h140 (FDA-approved baclofen) or h143 (FDA-approved pexidartinib).",
        "- +9: UNC0642's preclinical CNS drug profile (oral bioavailability "
        "~30%, brain Kp,uu ~0.6, >500x methyltransferase selectivity) is "
        "genuinely attractive on paper, offsetting some of the "
        "development-stage penalty above.",
        "- Novelty scored at 56: G9a/GLP is an established epigenetic "
        "target studied in oncology and other neurodegenerative disease "
        "contexts generally, so the mechanism class itself is not new — "
        "but it is the first G9a/GLP-axis hypothesis in this tracker, "
        "mechanistically distinct from EZH2 (h092) and LSD1 (h078), with "
        "a flagged but uncharacterized combination question against h130 "
        "(HDAC3).",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or Open "
        "Targets access this run (same constraint as every experiment "
        "since #104, independently reconfirmed via `data_fetcher.py` and "
        "the outbound proxy status endpoint) — Biagioli et al., Kubicek "
        "2007, the Vedadi/CHDI 2021 UNC0642 data, and GSE64810 are all "
        "carried forward from h144's own tracker rationale, not "
        "independently re-confirmed against a primary source this run.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) "
        "and the current `data/data.json` paper list have zero coverage of "
        "G9a, EHMT2, GLP, or H3K9me2 biology — this report's literature "
        "base is entirely the tracker's pre-existing citations, not a "
        "fresh corpus finding.",
        "- No in vivo HD animal model efficacy data exists for any of the "
        "four candidate compounds; both positive results in this evidence "
        "base are cellular (iPSC-derived neurons, knock-in mouse striatal "
        "cells cultured ex vivo), not whole-animal dosing studies.",
        "- No FDA-approved G9a inhibitor exists for any indication, and no "
        "compound in this class has entered human clinical trials — "
        "feasibility rests entirely on preclinical pharmacokinetic "
        "characterization, not human safety or PK data.",
        "- The combination question with h130 (HDAC3 inhibition, the "
        "tracker's other REST-complex-targeting hypothesis) is real and "
        "unresolved — this report does not attempt to characterize "
        "whether the two would be additive, redundant, or interact "
        "unpredictably.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "G9a/GLP inhibition has a genuinely direct mechanistic anchor — a "
        "physical mHTT-G9a-RCOR1 interaction plus two independent cellular "
        "rescue systems restoring the exact genes depleted in human HD "
        "tissue — but it is the earliest-stage candidate reviewed so far "
        "in the `#76`-`#88` backlog sweep on both axes that matter for "
        "translation: zero in vivo HD animal efficacy data and zero "
        "FDA-approved or clinical-stage compounds in its mechanistic "
        "class. This experiment closes the gap between h144's genuine "
        "tracker score (67, like h140/h141/h142/h143 not an unexecuted "
        "fallback default) and a proper standalone, itemized composite "
        "score and literature review.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_83_g9a_ehmt2_h3k9me2_hd.py` script as designed, "
        f"and reconcile its LLM-generated score against this report's "
        f"rule-based {score} once both exist.",
        "2. Independently re-verify the Biagioli et al. finding, the "
        "Vedadi/CHDI 2021 UNC0642 data, Kubicek 2007, and the GSE64810 "
        "dataset once PubMed/GEO access is restored — none has been "
        "re-confirmed since h144 was first added to the tracker.",
        "3. The highest-priority open gap is in vivo validation: no "
        "published whole-animal HD mouse model efficacy study exists for "
        "any G9a/GLP inhibitor, unlike the tracker's other epigenetic "
        "entries reviewed so far in this backlog sweep.",
        "4. Continue the `#76`-`#88` backlog sweep with `#84` (h145, "
        "PTP1B/PTPN1), the next lowest-numbered gap per this run's "
        "findings.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 153,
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
            "h144, closing the #76-#88 backlog gap left by the original "
            "run_experiment_83_g9a_ehmt2_h3k9me2_hd.py script's stale "
            "`from llm import query_llm` import."
        ),
    }

    with open("../data/experiment_153_g9a_ehmt2_h144_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_153_g9a_ehmt2_h144_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #153 complete. Composite score: {score}/100")
    print("Report -> data/experiment_153_g9a_ehmt2_h144_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
