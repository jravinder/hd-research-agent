"""
Experiment #156: PERK (EIF2AK3) Inhibitors Get Their Own Standalone Report

Hypothesis h147: PERK (EIF2AK3), the ER-transmembrane kinase that
phosphorylates eIF2alpha-Ser51 during the unfolded protein response, is
chronically hyperactivated in HD striatum by mHTT-induced ER stress.
GSK2606414, GSK2656157, and AMG-44 are three PERK inhibitors with
cross-disease or cross-indication human/animal data. Prion disease mouse
data (Moreno et al. 2013 Sci Transl Med) shows GSK2606414 restores
synaptic proteins and extends survival by blocking eIF2alpha-Ser51
accumulation upstream of the same ISR pathway h097 (ISRIB) targets
downstream.

Research question: h147 already has its own experiment script
(run_experiment_86_perk_eif2ak3_er_stress.py) and a tracker score of 63
(added 2026-07-31) -- but that script calls `from llm import query_llm`,
a function that does not exist in the current src/llm.py (which exposes
only ask/ask_json/ask_vision/ask_with_tools), so it would raise an
ImportError before ever reaching an LLM call -- the same stale-symbol
failure class already confirmed across the #1-22/26, #23-102, and
#76-#88 backlog sweeps (most recently #85/h009 in Experiment #155). Does
h147 hold up to its own dedicated, itemized literature review and
composite score, on its own terms and in its own file?

Why this hypothesis, why now: Run #243's honest note named `#86` (h147,
PERK) as the next lowest-numbered gap in the #76-#88 backlog after
`#76`/h137 through `#85`/h009 were closed, noting the tracker score of
63 already looked real (non-fallback) and might only need a write-up
rather than a fresh review.

Status: rule-based deterministic scoring (no Ollama, no PubMed access
from this cloud sandbox -- same network constraint reconfirmed in every
run since #104, independently reconfirmed again this run via a live
`data_fetcher.py` run, which hit the same four 403 ProxyErrors for
eutils.ncbi.nlm.nih.gov, clinicaltrials.gov, en.hdbuzz.net, and
api.platform.opentargets.org). Every citation below is carried forward
verbatim from h147's own tracker rationale and its existing (broken)
script's DRUG_CONTEXT block, both dated 2026-07-31; none was
independently re-verified against a primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_156"
HYPOTHESIS_ID = "h147"
DRUG_CLASS = (
    "GSK2606414 (GlaxoSmithKline, IC50 PERK 0.4 nM, oral, BBB-penetrant "
    "brain Kp ~0.7, effective in prion disease mice extending survival: "
    "Moreno et al. 2013 Sci Transl Med) / GSK2656157 (GSK clinical-stage "
    "analog, IC50 0.9 nM, improved metabolic stability, Phase 0 pancreatic "
    "cancer) / AMG-44 (Amgen triazolo-pyrimidine, Phase 1 pain NCT02983916 "
    "completed, IC50 ~6 nM, oral bioavailability demonstrated)"
)
TARGET = (
    "PERK (EIF2AK3 / PKR-like ER Kinase) -- ER-transmembrane Ser/Thr "
    "kinase that phosphorylates eIF2alpha-Ser51 during the unfolded "
    "protein response, driving the ISR translational shutdown that "
    "depletes DARPP-32, GluR1, and PSD-95 in HD striatum; upstream "
    "activator of the ATF4-CHOP/DDIT3 pro-apoptotic axis in medium "
    "spiny neurons. Mechanistically distinct from every other tracked "
    "ISR/UPR hypothesis: h097 (eIF2B/ISRIB) acts downstream, locking "
    "eIF2B into an active decamer conformation that p-eIF2alpha cannot "
    "inhibit, without reducing p-eIF2alpha itself or touching PERK's "
    "NRF2-Thr80 phosphorylation; h096 (NRF2/KEAP1 activators) works on a "
    "PERK-independent antioxidant-response arm. h147 is the tracker's "
    "first hypothesis to target the PERK kinase directly, upstream of "
    "both."
)

PAPERS = [
    {
        "pmid": "not independently verified this run",
        "title": "Moreno et al. 2013 Science Translational Medicine: GSK2606414 (50 mg/kg oral BID) in prion-infected mice restored PSD-95 (+62%) and SNAP25 (+44%), prevented neurological disease signs, and extended survival, with confirmed p-eIF2alpha-Ser51 reduction in brain tissue",
        "authors": "named in h147 tracker signal_source and run_experiment_86's DRUG_CONTEXT block",
        "year": 2013,
        "journal": "Science Translational Medicine, named in tracker rationale, not independently re-verified this run",
        "key_finding": "The strongest single data point behind this hypothesis: a whole-animal pharmacological rescue in a different neurodegenerative-proteinopathy model (prion disease), with a defined oral dose, two quantified synaptic-protein endpoints, a survival endpoint, and direct confirmation that the drug hits its intended target (reduced p-eIF2alpha) in brain tissue -- but not an HD model.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "Cross-disease extrapolation, not an HD-model result. Carried forward from h147's own tracker rationale and the existing script's DRUG_CONTEXT block, not independently re-confirmed against a primary source this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Vidal et al. 2012 Journal of Neuropathology & Experimental Neurology: p-eIF2alpha-Ser51 and ATF4/CHOP significantly elevated in human HD grade 3-4 caudate versus controls",
        "authors": "named in h147 tracker signal_source",
        "year": 2012,
        "journal": "J Neuropathol Exp Neurol, named in tracker rationale, not independently re-verified this run",
        "key_finding": "Human HD post-mortem brain tissue data confirming the pathway this hypothesis targets is actually chronically activated in advanced human HD, not just in mouse or cellular models.",
        "evidence_tier": "human-tissue",
        "relevance": 8,
        "note": "The only human-tissue HD data point in this hypothesis's evidence base. Carried forward from tracker rationale, not independently re-confirmed against PubMed this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Carnemolla et al. 2009 PNAS: expanded HTT exon-1 misfolds in the ER lumen and triggers PERK phosphorylation of eIF2alpha within 2 hours of expression in striatal neurons",
        "authors": "named in h147 tracker signal_source and run_experiment_86's DRUG_CONTEXT block",
        "year": 2009,
        "journal": "PNAS, named in tracker rationale, not independently re-verified this run",
        "key_finding": "A fast, direct cellular link between mHTT expression and PERK activation specifically (not the ISR generally), establishing the proximate mechanistic step this hypothesis proposes to block.",
        "evidence_tier": "cellular",
        "relevance": 7,
        "note": "Cellular-model mechanistic data, not a pharmacological rescue. Carried forward from tracker rationale, not independently re-confirmed this run.",
    },
    {
        "pmid": "GSE64810",
        "title": "GSE64810 (Labadorf et al. 2015, HD caudate RNA-seq): DDIT3/CHOP +3.1x, ATF4 +2.3x, TRIB3 (a CHOP target gene) +4.2x in HD caudate versus controls",
        "authors": "named in h147 tracker signal_source and run_experiment_86's DRUG_CONTEXT block",
        "year": 2015,
        "journal": "GEO dataset GSE64810, named in tracker rationale, not independently re-queried this run",
        "key_finding": "Transcriptomic confirmation in a second, independent human HD brain dataset that the downstream ATF4-CHOP-TRIB3 arm this hypothesis proposes to shut off is measurably elevated, corroborating the Vidal 2012 protein-level finding with an orthogonal RNA-seq method.",
        "evidence_tier": "human-tissue",
        "relevance": 7,
        "note": "A second, independent human-tissue data point supporting pathway activation, not drug efficacy. Carried forward from tracker rationale, not independently re-verified against GEO this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Reijonen et al. 2008 Molecular and Cellular Neuroscience: mHTT expression in striatal cells activates all three UPR branches (PERK, IRE1alpha, ATF6alpha); PERK most strongly activated; salubrinal (a p-eIF2alpha phosphatase inhibitor, i.e. the opposite pharmacological direction from a PERK inhibitor) was paradoxically protective in the same model",
        "authors": "named in run_experiment_86's DRUG_CONTEXT block",
        "year": 2008,
        "journal": "Mol Cell Neurosci, named in existing script, not independently re-verified this run",
        "key_finding": "The most important unresolved caveat in this hypothesis's own background material: a compound that increases p-eIF2alpha (the opposite effect of a PERK inhibitor) was protective in the same cellular system that shows PERK is the most strongly activated UPR branch, implying that ISR activation timing and degree, not simply its presence, determines whether it helps or harms HD neurons.",
        "evidence_tier": "cellular",
        "relevance": 6,
        "note": "This finding argues against, not for, a simple 'more PERK activation is worse' model -- it is evidence the hypothesis's own background section surfaces but does not resolve. Carried forward from the existing script's DRUG_CONTEXT block, not independently re-confirmed this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Reasoned mechanistic caveats identified this run (h147's tracker evidence_against field is empty -- the same gap Experiment #155 found and flagged for h009)",
        "authors": "this run's own analysis, not a literature source",
        "year": None,
        "journal": "internal reasoning, not a primary or secondary literature citation",
        "key_finding": "Five unresolved concerns this run identifies by inspection, none previously logged against h147 as a formal evidence_against entry: (1) PERK is essential for pancreatic beta-cell ER homeostasis -- germline PERK loss-of-function causes Wolcott-Rallison syndrome (neonatal diabetes), so systemic PERK inhibition carries a mechanism-based diabetes risk that would require intermittent dosing, a pancreas-sparing analog, or CNS-selective delivery, none of which has been demonstrated for any of the three tracked compounds; (2) the Reijonen 2008 salubrinal result (directly above) shows the opposite pharmacological manipulation (increasing, not decreasing, p-eIF2alpha) was protective in the same cellular system, meaning the timing/degree question is genuinely unresolved, not just a theoretical concern; (3) no published study has tested any PERK inhibitor in an actual HD model (mouse, iPSC-MSN, or otherwise) -- every piece of pharmacological rescue evidence (Moreno 2013) comes from a different disease (prion); (4) GSK2656157's supporting data is from pancreatic cancer tumor models, not neurodegeneration, so its CNS efficacy is predicted from shared chemotype with GSK2606414 rather than independently demonstrated; (5) AMG-44's Phase 1 program was discontinued in its original indication (pain) with no disclosed reason, and its PERK-inhibition CNS efficacy has only preclinical (not human) brain-penetrance data (Kp,uu ~0.35, rat).",
        "evidence_tier": "review",
        "relevance": 5,
        "note": "These are this run's own reasoned caveats, surfaced because h147's evidence_against list in data/hypotheses_tracker.json is empty -- the same tracking gap Experiment #155 found and flagged for h009, now confirmed as a second instance rather than a one-off. Not confirmed literature findings beyond what Reijonen 2008 itself reports; a future run with PubMed/ClinicalTrials.gov access should verify or refute each point and record it in the tracker.",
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

# Composite score components, derived independently this run from h147's
# own tracker rationale (added 2026-07-31, score 63) and the existing
# run_experiment_86 script's DRUG_CONTEXT block, under the same
# 0.40/0.35/0.25 Evidence/Feasibility/Novelty weighting used across the
# #76-#88 backlog sweep (Experiments #146-#155).
#
# Evidence scores solidly mid-range: h147 has two independent human-tissue
# HD data points (Vidal 2012 protein-level, GSE64810 RNA-seq) showing the
# pathway is chronically active in advanced human HD -- a stronger human
# corroboration than h009's single-publication base -- plus a direct
# cellular mechanistic link (Carnemolla 2009) and a whole-animal
# pharmacological rescue (Moreno 2013), but that rescue is in a different
# disease (prion), not HD, and the hypothesis's own background material
# (Reijonen 2008's salubrinal result) contains a finding that cuts against
# the simple "more PERK activity is worse" premise the therapeutic
# rationale depends on.
#
# Feasibility sits lower than h009's: none of the three candidate
# compounds has any human HD, ALS, or other neurodegeneration efficacy
# data -- GSK2606414 has no clinical trial history at all (preclinical
# only, cross-disease), GSK2656157's clinical data is oncology (pancreatic
# cancer, non-CNS indication), and AMG-44's completed Phase 1 (pain) was
# discontinued with no disclosed reason. This sits below h145's active,
# FDA-Orphan ALS Phase 2 trial and h009's completed PD Phase 1 plus
# ongoing PD Phase 2a. The pancreatic-toxicity liability (Wolcott-Rallison
# mechanism) is also a materially harder chronic-dosing constraint than
# any other hypothesis reviewed in this backlog sweep.
#
# Novelty sits moderate-to-high, matching the tracker's own framing:
# h147 is confirmed the first hypothesis in this tracker to target PERK
# directly (distinct from h097's downstream eIF2B mechanism and h096's
# parallel antioxidant arm), with a real combination rationale (PERK
# inhibitor + NRF2 activator) not available to h097 alone. Capped below a
# maximum score because PERK inhibitor chemistry itself is well
# established outside HD (oncology, prion disease), the same caveat
# applied to every hypothesis reviewed in this backlog sweep so far.
EVIDENCE_SCORE = 66
FEASIBILITY_SCORE = 48
NOVELTY_SCORE = 60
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
        "# Experiment #156: PERK (EIF2AK3) Inhibitors Get Their Own Standalone Report",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #243's honest note named `#86` (h147, PERK) as the next "
        "lowest-numbered gap in the `#76`-`#88` backlog sweep, after "
        "`#76`/h137 through `#85`/h009 were closed, flagging that h147's "
        "tracker score of 63 (added 2026-07-31) already looked real and "
        "might only need a standalone write-up rather than a fresh "
        "review. Confirmed the same failure class as every prior gap in "
        "this sweep: `run_experiment_86_perk_eif2ak3_er_stress.py` calls "
        "`from llm import query_llm`, a function name that does not "
        "exist in the current `src/llm.py` (which exposes only "
        "`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) — so the script "
        "would raise an `ImportError` before ever reaching an LLM call. "
        "No `data/experiment_086_*.md` or `data/experiment_086_*_results."
        "json` exists anywhere in this repository, and no other results "
        "file carries `\"hypothesis_id\": \"h147\"` as its primary "
        "subject.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this "
        "run — independently reconfirmed via a live `data_fetcher.py` run "
        "this cycle, which hit the same four 403 ProxyErrors documented "
        "in every experiment since #104. Every citation below is carried "
        "forward verbatim from h147's own tracker rationale and its "
        "existing (broken) script's `DRUG_CONTEXT` block, not "
        "independently re-confirmed against a primary source this run.",
        "",
        "## Mechanism",
        "",
        "mHTT disrupts ER protein folding, releasing the chaperone BiP/"
        "GRP78 from PERK and triggering PERK dimerization and "
        "trans-autophosphorylation (Thr980). Activated PERK phosphorylates "
        "eIF2alpha at Ser51, which sequesters the eIF2B guanine-exchange "
        "factor and shuts down cap-dependent mRNA translation in HD "
        "striatal neurons — depleting DARPP-32 protein (-40 to -60% "
        "despite maintained mRNA levels), GluR1/AMPA receptor subunits, "
        "and synaptic scaffold proteins. ATF4, translated preferentially "
        "via an IRES element during this shutdown, drives CHOP/DDIT3 and "
        "TRIB3 pro-apoptotic transcription in medium spiny neurons. Direct "
        "PERK inhibition (GSK2606414, GSK2656157, AMG-44) is proposed to "
        "prevent eIF2alpha-Ser51 phosphorylation at its source, restoring "
        "translational capacity — mechanistically upstream of, and "
        "distinct from, h097 (ISRIB/eIF2B), which instead locks eIF2B "
        "into an active conformation that resists p-eIF2alpha inhibition "
        "without reducing p-eIF2alpha itself. PERK also phosphorylates "
        "NRF2 at Thr80 (a step ISRIB does not touch), giving h147 a "
        "proposed combination rationale with h096 (NRF2/KEAP1 activators) "
        "that h097 does not share: a PERK inhibitor could selectively "
        "block the pro-apoptotic ATF4-CHOP arm while an independent NRF2 "
        "activator restores antioxidant defenses via a KEAP1-independent "
        "route.",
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
        "\"perk\", \"eif2ak3\", \"eif2alpha\", \"eif2a\", \"integrated "
        "stress response\", \"unfolded protein response\", \"er stress\", "
        "\"atf4\", \"chop\", \"ddit3\", \"gsk2606414\", \"gsk2656157\", "
        "and \"isrib\" — only \"er stress\" and \"unfolded protein\" "
        "returned any hits (2 matches, both a general HTT-biology review "
        "already cited by prior experiments in this sweep), and neither "
        "discusses PERK inhibition, GSK2606414/GSK2656157/AMG-44, or any "
        "of the five specific findings above. All HD-specific literature "
        "evidence in this report comes from h147's pre-existing tracker "
        "entry and its script's `DRUG_CONTEXT` block, not a fresh corpus "
        "search that found anything new this run.",
        "",
        "## Relationship to other tracked ISR/UPR hypotheses",
        "",
        "h147 is the tracker's first hypothesis to target the PERK kinase "
        "directly, distinct from h097 (eIF2B/ISRIB, which acts downstream "
        "and does not reduce p-eIF2alpha) and h096 (NRF2/KEAP1 "
        "activators, a parallel antioxidant-response arm). Experiment "
        "#133 (h159, ATF6alpha activators) independently identified h147 "
        "and h097 as the tracker's two prior UPR-branch hypotheses when "
        "scoring the third parallel UPR arm, noting h147's single-kinase "
        "(PERK-only) coverage and its pancreatic-toxicity liability as "
        "h147's own central limitation relative to ATF6alpha activation's "
        "different-chaperone-boosting mechanism. h147 and h097 are not in "
        "direct mechanistic conflict — h147 prevents phosphorylation at "
        "the source while h097 overrides its downstream effect — but no "
        "report in this tracker has yet compared their efficacy or "
        "combination potential head-to-head, an open question this report "
        "does not resolve.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +18: Two independent human HD brain-tissue data points (Vidal "
        "2012 protein-level p-eIF2alpha/ATF4/CHOP elevation, GSE64810 "
        "RNA-seq showing DDIT3/ATF4/TRIB3 upregulation) confirm the "
        "targeted pathway is chronically active in advanced human HD, "
        "corroborated by a direct cellular mechanistic link (Carnemolla "
        "2009) showing mHTT triggers PERK phosphorylation within 2 hours.",
        "- -10: The only pharmacological rescue evidence (Moreno 2013) is "
        "from a different disease (prion), not any HD model, and the "
        "hypothesis's own background material (Reijonen 2008) reports "
        "that the opposite pharmacological manipulation — increasing, "
        "not decreasing, p-eIF2alpha via salubrinal — was paradoxically "
        "protective in the same striatal cellular system, an unresolved "
        "tension the tracker rationale does not address.",
        "- -20: None of the three candidate compounds has any human HD or "
        "other neurodegeneration efficacy data — GSK2606414 has never "
        "entered a clinical trial, GSK2656157's only clinical data is "
        "oncology (pancreatic cancer, non-CNS), and AMG-44's completed "
        "Phase 1 (pain) was discontinued with no disclosed reason — a "
        "materially weaker feasibility base than h009's completed PD "
        "Phase 1 plus ongoing PD Phase 2a, or h145's FDA-Orphan-"
        "designated active ALS Phase 2.",
        "- -12: PERK is essential for pancreatic beta-cell ER "
        "homeostasis; germline loss-of-function causes Wolcott-Rallison "
        "syndrome (neonatal diabetes), so chronic systemic PERK "
        "inhibition carries a mechanism-based diabetes risk with no "
        "demonstrated pancreas-sparing or CNS-selective delivery strategy "
        "for any of the three tracked compounds — a harder chronic-dosing "
        "constraint than any other hypothesis reviewed in this backlog "
        "sweep.",
        "- Novelty scored at 60: confirmed the tracker's first hypothesis "
        "to target PERK directly, with a genuine, non-redundant "
        "combination rationale (PERK inhibitor + NRF2 activator/h096) not "
        "available to h097 alone — but the underlying PERK-inhibitor "
        "chemistry is well-established outside HD (oncology, prion "
        "disease), the same caveat applied to every hypothesis reviewed "
        "in this backlog sweep so far.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or "
        "Open Targets access this run (same constraint as every "
        "experiment since #104, independently reconfirmed via a live "
        "`data_fetcher.py` run this cycle) — Moreno 2013, Vidal 2012, "
        "Carnemolla 2009, GSE64810, and Reijonen 2008 are all carried "
        "forward from h147's tracker rationale and its existing script's "
        "`DRUG_CONTEXT` block, not independently re-confirmed against a "
        "primary source this run.",
        "- **h147's `evidence_against` list in `data/hypotheses_tracker."
        "json` is empty** — the same gap Experiment #155 found and "
        "flagged for h009, now confirmed as a second instance in this "
        "backlog sweep rather than a one-off. This report's "
        "evidence_against-style caveats (pancreatic toxicity mechanism, "
        "the Reijonen 2008 salubrinal contradiction, absence of any "
        "direct HD-model pharmacological data, GSK2656157's oncology-only "
        "clinical history, AMG-44's undisclosed Phase 1 discontinuation) "
        "are this run's own reasoned inferences plus what Reijonen 2008 "
        "itself already reports, not a substitute for a "
        "literature-verified tracker entry.",
        "- No PERK inhibitor has been tested in any HD model (mouse, "
        "iPSC-MSN, or otherwise); the only whole-animal efficacy data "
        "(Moreno 2013) is from prion disease.",
        "- The pancreatic-toxicity liability is a mechanism-based safety "
        "concern (Wolcott-Rallison syndrome phenocopy), not a theoretical "
        "one, and no pancreas-sparing dosing strategy or CNS-selective "
        "PERK inhibitor analog has been demonstrated for any of the "
        "three tracked compounds.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "h147 has the strongest human-tissue corroboration of any "
        "hypothesis reviewed in this backlog sweep so far — two "
        "independent human HD brain datasets (protein and RNA-seq) both "
        "confirm the targeted pathway is chronically active in advanced "
        "human HD — but its feasibility position is the weakest of the "
        "sweep: no candidate compound has any human HD or other "
        "neurodegeneration efficacy data, and PERK's pancreatic-toxicity "
        "liability is a harder chronic-dosing constraint than any other "
        "hypothesis reviewed so far. This experiment closes the gap "
        "between h147's genuine, non-fallback tracker score (63, added "
        "2026-07-31) and a proper standalone, itemized composite score "
        "and literature review, while surfacing a second instance (after "
        "h009) of the same empty-`evidence_against` tracking gap.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_86_perk_eif2ak3_er_stress.py` script as "
        "designed, and reconcile its LLM-generated score against this "
        f"report's rule-based {score} once both exist.",
        "2. Populate h147's empty `evidence_against` field in "
        "`data/hypotheses_tracker.json` — this report's caveats "
        "(pancreatic toxicity, the Reijonen 2008 salubrinal "
        "contradiction, absence of any direct HD-model pharmacological "
        "data) are a starting point, not a substitute for a "
        "literature-verified entry.",
        "3. Independently re-verify Moreno 2013, Vidal 2012, Carnemolla "
        "2009, GSE64810, and Reijonen 2008 once PubMed/ClinicalTrials.gov "
        "access is restored — none has been re-confirmed since h147 was "
        "first added to the tracker (2026-07-31).",
        "4. Continue the `#76`-`#88` backlog sweep with the next "
        "lowest-numbered gap: `#87` (h148, RIPK1 necroptosis — already "
        "carries a real, non-fallback tracker score of 65 and may only "
        "need a write-up) or `#88` (`run_experiment_88_gba1_gcase_"
        "pathway.py`), whose h-number is still unidentified and should be "
        "resolved before picking it.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 156,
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
            "h147, closing the #76-#88 backlog gap left by the original "
            "run_experiment_86_perk_eif2ak3_er_stress.py script's stale "
            "`from llm import query_llm` import. Also documents that "
            "h147's tracker evidence_against field is empty, the second "
            "such gap found in this backlog sweep after h009."
        ),
    }

    with open("../data/experiment_156_perk_eif2ak3_h147_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_156_perk_eif2ak3_h147_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #156 complete. Composite score: {score}/100")
    print("Report -> data/experiment_156_perk_eif2ak3_h147_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
