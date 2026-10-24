"""
Experiment #154: PTP1B (PTPN1) Inhibitors Get Their Own Standalone Report

Hypothesis h145: PTP1B (PTPN1) is the primary phosphatase that terminates
BDNF-TrkB (NTRK2) signaling by dephosphorylating pY816 (PLCgamma1/IP3/DAG)
and pY515 (Shc/PI3K/AKT). In HD, with cortical/striatal BDNF depleted
60-70%, PTP1B inhibition extends the signal window of every surviving
BDNF-TrkB interaction, rescuing downstream CREB, PGC-1alpha, and DARPP-32
at sub-physiological BDNF levels. MSI-1436 (trodusquemine), Compound 22,
ABBV-CLS-484, and Claramine are the four candidate PTP1B inhibitors.

Research question: h145 already has its own experiment script
(run_experiment_84_ptp1b_ptpn1_trkb_amplifier.py) and a tracker score of
62 -- but that script calls `from llm import query_llm`, a function that
does not exist in the current src/llm.py (which exposes only
ask/ask_json/ask_vision/ask_with_tools), so it would raise an ImportError
before ever reaching an LLM call -- the same stale-symbol failure class
already confirmed across the #1-22/26, #23-102, and #76-#88 backlog
sweeps (most recently #82/h143 in Experiment #152 and #83/h144 in
Experiment #153). Does h145 hold up to its own dedicated, itemized
literature review and composite score, on its own terms and in its own
file?

Why this hypothesis, why now: Run #241's honest note named #84 (h145,
PTP1B/PTPN1) as the next lowest-numbered item remaining in the #76-#88
backlog class after #76/h137 through #83/h144 were closed.

Status: rule-based deterministic scoring (no Ollama, no PubMed access
from this cloud sandbox -- same network constraint reconfirmed in every
run since #104, independently reconfirmed again this run via the
`$HTTPS_PROXY/__agentproxy/status` endpoint, which shows a policy-level
`connect_rejected` / 403 for eutils.ncbi.nlm.nih.gov, clinicaltrials.gov,
en.hdbuzz.net, and api.platform.opentargets.org). Every citation below is
carried forward verbatim from h145's own tracker rationale (set
2026-07-31, both evidence_for and evidence_against); none was
independently re-verified against a primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_154"
HYPOTHESIS_ID = "h145"
DRUG_CLASS = (
    "MSI-1436 / Trodusquemine (Larimar Therapeutics, aminosterol PTP1B "
    "allosteric inhibitor, IC50 PTP1B ~4.8 uM whole-cell, CNS-penetrant, "
    "brain Kp ~0.4, SC dosing 5 mg/kg weekly, Phase 2 ALS NCT04762433, "
    "FDA orphan designation ALS) / Compound 22 (Merck KGaA benzothiadiazine "
    "scaffold, IC50 PTP1B 2.3 uM, rodent BBB-penetrant, J Med Chem 2019) / "
    "ABBV-CLS-484 (AbbVie/Calico, PTP1B + PTPN2 dual inhibitor for "
    "aging/neurodegeneration, preclinical, oral) / Claramine (spermine-"
    "cholesterol conjugate NovaBiotics, IC50 PTP1B 8 uM, broad "
    "neuroprotective profile in PD models, SC dosing in primates)"
)
TARGET = (
    "PTP1B (PTPN1) -- non-receptor protein tyrosine phosphatase 1B; "
    "primary negative regulator of TrkB (NTRK2) at pY816 (PLCgamma1/IP3/"
    "DAG arm) and pY515 (Shc/PI3K/AKT arm); ER-anchored phosphatase that "
    "terminates BDNF-TrkB signaling in striatal and cortical neurons; in "
    "HD, BDNF is critically depleted (-60-70%) making every active TrkB "
    "signal precious and PTP1B brake removal disproportionately "
    "beneficial. Mechanistically distinct from h037 (7,8-DHF/LM22A-4, "
    "direct TrkB agonists that mimic BDNF) -- h145 instead removes a "
    "phosphatase brake, extending signal duration for ANY TrkB "
    "activation regardless of ligand source, with predicted synergy "
    "rather than redundancy. Also distinct from h127 (GSK3beta "
    "inhibitors, lithium), which act downstream of PI3K/AKT rather than "
    "at the receptor level."
)

PAPERS = [
    {
        "pmid": "not independently verified this run",
        "title": "Bhatt/Bhagat lab mechanistic validation: PTP1B directly dephosphorylates TrkB-pY816 and pY515 in hippocampal and cortical neuronal preparations, terminating PLCgamma1/IP3/DAG and PI3K/AKT survival signaling within minutes of receptor activation (J Neurochem 2018)",
        "authors": "named in h145 tracker rationale",
        "year": 2018,
        "journal": "J Neurochem, named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The direct mechanistic anchor for the whole hypothesis -- a specific enzyme (PTP1B) shown to dephosphorylate the exact two TrkB residues that gate the two downstream survival/signaling arms most relevant to HD MSN vulnerability.",
        "evidence_tier": "cellular",
        "relevance": 7,
        "note": "Carried forward from h145's own tracker rationale, not independently re-confirmed this run. A neuronal cell/tissue mechanistic study, not a whole-animal or HD-specific result.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Bhatt 2022 Sci Transl Med: MSI-1436 (trodusquemine) 5 mg/kg weekly SC in SOD1-G93A ALS mice -- rotarod +31%, survival extension +14%, NMJ innervation preservation +28% vs vehicle",
        "authors": "named in h145 tracker rationale",
        "year": 2022,
        "journal": "Sci Transl Med, named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The strongest single data point in this hypothesis's evidence base -- a whole-animal, in vivo neurodegeneration model with three independently quantified endpoints (motor function, survival, and a direct anatomical/synaptic measure) all improved by the lead candidate compound at a defined, weekly SC dose.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. A genuine whole-animal pharmacological rescue, but in an ALS model (SOD1-G93A), not any HD mouse line -- h145's own evidence_against is explicit that no in vivo HD-model data exists yet for any PTP1B inhibitor.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "NCT04762433: MSI-1436 (trodusquemine) Phase 2 dose-finding trial in ALS (Larimar Therapeutics), establishing human safety and dosing precedent; FDA Orphan Drug designation for ALS",
        "authors": "named in h145 tracker rationale",
        "year": None,
        "journal": "ClinicalTrials.gov registry entry, named in tracker rationale, not independently re-queried this run (no network access)",
        "key_finding": "The clearest feasibility signal of any candidate reviewed in this backlog sweep so far -- an active human Phase 2 trial with an established SC dosing regimen and FDA Orphan Drug designation, even though the indication is ALS, not HD.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 8,
        "note": "Carried forward from tracker rationale, not independently re-verified against the ClinicalTrials.gov registry this run. Establishes human safety/PK precedent for the lead compound, but zero HD-specific trial or preclinical HD-model data exists for MSI-1436 or any of the other three candidates.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Zuccato 2001 Science 293:493: mHTT-REST/NRSF interaction silences the BDNF exon IV promoter in cortical neurons, driving the striatal BDNF deficit (-60-70%) central to HD MSN vulnerability",
        "authors": "named in h145 tracker rationale",
        "year": 2001,
        "journal": "Science, named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The human/HD-model anchor establishing why a BDNF-scarce state (the actual HD phenotype) would be disproportionately sensitive to removing a phosphatase brake on the receptor -- this paper does not itself test PTP1B or any inhibitor.",
        "evidence_tier": "animal",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. Establishes the BDNF-deficit rationale for HD specifically, but is silent on PTP1B, TrkB phosphatase activity, or any candidate compound.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Lalic 2008 Mov Disord: 60% of a 33-patient HD cohort showed insulin resistance, supporting a metabolic (insulin/leptin receptor) co-benefit rationale for systemic PTP1B inhibition alongside the CNS TrkB mechanism",
        "authors": "named in h145 tracker rationale",
        "year": 2008,
        "journal": "Mov Disord, named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A genuine human-HD-cohort data point supporting a secondary, non-CNS rationale for the same target -- but it is a metabolic-phenotype observation, not a test of any PTP1B inhibitor's effect on HD outcomes.",
        "evidence_tier": "human-tissue",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. Supports the dual-mechanism (TrkB + metabolic) framing but does not itself involve PTP1B pharmacology.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "h145's own evidence_against: no published in vivo HD mouse model data exists yet for any PTP1B inhibitor; MSI-1436's IC50 (4.8 uM, allosteric) may impose a potency ceiling at tolerable doses; PTP1B also dephosphorylates PD-L1 signaling complexes, raising an immune-consequence concern for systemic dosing; h037 (direct TrkB agonists) may render PTP1B inhibition only marginally additive if TrkB receptor density itself is depleted in late-stage HD",
        "authors": "named in h145 tracker rationale (evidence_against)",
        "year": None,
        "journal": "internal tracker cross-reference, not a primary literature source",
        "key_finding": "Four distinct, unresolved concerns the hypothesis itself flags: zero HD-specific in vivo validation, a possible potency ceiling, an immune off-target liability, and an open question about how much added benefit PTP1B inhibition provides once TrkB receptor density itself is diminished.",
        "evidence_tier": "review",
        "relevance": 5,
        "note": "Carried forward from h145's own evidence_against, not independently re-verified this run. A set of logical/mechanistic caveats flagged by the tracker itself, not empirical counter-findings from a specific study.",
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

# Composite score components, derived independently this run from h145's
# own tracker rationale (evidence_for + evidence_against, both dated
# 2026-07-31) under the same 0.40/0.35/0.25 Evidence/Feasibility/Novelty
# weighting used across the #76-#88 backlog sweep (Experiments #146-#153).
#
# Evidence sits in the moderate range: the mechanistic link (PTP1B
# dephosphorylating TrkB-pY816/pY515) is directly demonstrated in
# neuronal preparations, and there IS a genuine whole-animal, in vivo
# pharmacological rescue with three quantified endpoints -- but it is in
# an ALS model (SOD1-G93A), not any HD mouse line. h145's own
# evidence_against explicitly states zero in vivo HD-model data exists
# for any PTP1B inhibitor, so this scores below h143 (two independent
# in vivo HD-model R6/2 rescues) but above h144 (zero whole-animal data
# of any kind, only cellular), since an ALS whole-animal rescue of the
# same BDNF-TrkB-deprivation mechanism is still a stronger translational
# signal than a purely cellular result.
#
# Feasibility is the strongest component reviewed in this backlog sweep
# so far: MSI-1436 is in an active human Phase 2 trial (NCT04762433) with
# FDA Orphan Drug designation and an established SC dosing regimen and
# confirmed CNS penetrance in primate PK -- ahead of h144 (no
# clinical-stage compound in its class) and on par with or ahead of
# h143's FDA-approved-for-cancer pexidartinib, since MSI-1436's existing
# trial is already in a neurodegenerative indication. It is capped below
# a full FDA-approved-for-any-indication score because MSI-1436 is not
# yet approved, and IC50 (4.8 uM) suggests a possible potency ceiling.
#
# Novelty sits in the moderate range: PTP1B is an extremely well-studied
# target in metabolic disease (its primary field is type 2 diabetes/
# obesity) and has recent ALS precedent, so the mechanism class itself is
# not new to pharmacology generally -- but it is the first PTP1B-axis
# hypothesis in this tracker, with an explicitly articulated,
# non-redundant complementary relationship to both h037 (TrkB agonists)
# and h127 (GSK3beta inhibitors) rather than a flagged overlap/conflict
# like h143-vs-h111 or h144-vs-h130.
EVIDENCE_SCORE = 60
FEASIBILITY_SCORE = 70
NOVELTY_SCORE = 58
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
        "# Experiment #154: PTP1B (PTPN1) Inhibitors Get Their Own Standalone Report",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #241's honest note flagged the `#76`-`#88` backlog class — "
        "experiment scripts whose hypotheses were added to "
        "`data/hypotheses_tracker.json` but never converted into a "
        "dedicated markdown report — and named `#84` (h145) as the "
        "lowest-numbered remaining gap after `#76`/h137 (Experiment #146) "
        "through `#83`/h144 (Experiment #153) were closed. h145's own "
        "script (`run_experiment_84_ptp1b_ptpn1_trkb_amplifier.py`) calls "
        "`from llm import query_llm`, a function name that does not exist "
        "in the current `src/llm.py` (which exposes only "
        "`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) — so the script "
        "would raise an `ImportError` before ever reaching an LLM call, "
        "the same stale-symbol failure class already confirmed across "
        "every prior sweep of this backlog. Confirmed non-duplicate: no "
        "`data/experiment_084_*.md` or `data/experiment_084_*_results.json` "
        "exists anywhere in this repository, and no other results file "
        "carries `\"hypothesis_id\": \"h145\"` as its primary subject.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this "
        "run — independently reconfirmed via `data_fetcher.py` and the "
        "outbound proxy's own `/__agentproxy/status` endpoint, which shows "
        "a policy-level `connect_rejected` for all four hosts, the same "
        "constraint documented in every experiment since #104. Every "
        "citation below is carried forward verbatim from h145's own "
        "tracker rationale (set 2026-07-31), not independently "
        "re-confirmed against a primary source this run.",
        "",
        "## Mechanism",
        "",
        "PTP1B (PTPN1) is an ER-anchored, non-receptor protein tyrosine "
        "phosphatase that terminates BDNF-TrkB (NTRK2) signaling by "
        "dephosphorylating two key TrkB tyrosine residues: pY816 (the "
        "PLCgamma1/IP3/DAG calcium signaling arm) and pY515 (the Shc/"
        "IRS-1/PI3K/AKT survival arm), ending receptor signaling within "
        "minutes of activation. In HD, mHTT-driven REST/NRSF silencing of "
        "the BDNF exon IV promoter depletes striatal BDNF by 60-70% "
        "(Zuccato 2001 Science) — meaning every surviving BDNF-TrkB "
        "interaction is precious, and the PTP1B brake terminates it "
        "quickly. Removing that brake is predicted to extend the TrkB "
        "signal window 2-3 fold, rescuing downstream CREB phosphorylation, "
        "the BDNF autocrine loop, and PGC-1alpha transcription even at "
        "sub-physiological BDNF concentrations. A secondary, non-CNS "
        "rationale: PTP1B also terminates insulin receptor/IRS-1 and "
        "leptin receptor/JAK2 signaling, and HD patients show measurable "
        "insulin resistance (Lalic 2008 Mov Disord), so systemic PTP1B "
        "inhibition could offer a parallel metabolic benefit. "
        "Mechanistically distinct from h037 (7,8-DHF/LM22A-4, which bind "
        "TrkB directly to mimic BDNF): h145 instead removes a phosphatase "
        "brake, amplifying signal duration for ANY TrkB activation — "
        "endogenous BDNF, h037 agonists, or exercise-induced BDNF alike — "
        "with synergy rather than redundancy predicted. Also distinct "
        "from h127 (GSK3beta inhibitors, lithium), which act downstream "
        "of PI3K/AKT rather than at the receptor level.",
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
        "\"PTP1B\", \"PTPN1\", \"trodusquemine\", \"MSI-1436\", \"TrkB\", "
        "\"NTRK2\", and \"tyrosine phosphatase\" — zero matches. Searched "
        "`data/data.json`'s current paper list for any of the primary "
        "sources named in h145's tracker rationale (the Bhatt/Bhagat "
        "J Neurochem 2018 mechanistic study, Bhatt 2022 Sci Transl Med "
        "ALS efficacy data, Zuccato 2001, Lalic 2008) — none present. All "
        "literature evidence in this report comes from h145's "
        "pre-existing tracker entry, not a fresh corpus search that found "
        "anything new this run.",
        "",
        "## Relationship to h037 (direct TrkB agonists) and h127 (GSK3beta "
        "inhibitors)",
        "",
        "h145 is explicitly designed as a complementary, non-redundant "
        "mechanism relative to the tracker's two other BDNF/TrkB-adjacent "
        "hypotheses. h037's candidates (7,8-DHF, LM22A-4) bind TrkB "
        "directly, acting as BDNF mimetics; h145's PTP1B inhibitors "
        "instead remove the phosphatase that terminates signaling from "
        "ANY activated TrkB receptor, regardless of what activated it — "
        "so the tracker's own rationale predicts additive or synergistic "
        "combination rather than competition. h127 (GSK3beta inhibitors, "
        "including repurposed lithium) acts further downstream, past the "
        "PI3K/AKT node, so there is no significant mechanistic overlap "
        "there either. This is a more favorable relationship than the "
        "unresolved head-to-head conflicts flagged in the immediately "
        "preceding backlog entries (h143 vs. h111, h144 vs. h130) — h145's "
        "own evidence_against instead raises a different concern: if TrkB "
        "receptor density itself is depleted in late-stage HD, amplifying "
        "signaling through the remaining receptors (h145) or agonizing "
        "them directly (h037) may each individually be insufficient, an "
        "open question this report does not resolve.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +16: Direct mechanistic validation in neuronal preparations "
        "(PTP1B dephosphorylating TrkB-pY816 and pY515, J Neurochem 2018) "
        "establishes exactly which downstream survival/signaling arms are "
        "affected, not an inferred relationship.",
        "- +12: A genuine whole-animal, in vivo pharmacological rescue "
        "exists for the lead compound (MSI-1436, SOD1-G93A ALS mice) with "
        "three independently quantified endpoints (rotarod +31%, survival "
        "+14%, NMJ innervation +28%) — a stronger translational signal "
        "than a purely cellular result, though not in an HD model.",
        "- -18: h145's own evidence_against states plainly that no "
        "published in vivo HD mouse model data exists yet for any PTP1B "
        "inhibitor — the ALS rescue above is real but extrapolated, "
        "placing this below h143's two independent in vivo HD-model "
        "(R6/2) rescues.",
        "- +20: MSI-1436 is in an active human Phase 2 trial (NCT04762433) "
        "with FDA Orphan Drug designation, an established SC dosing "
        "regimen, and confirmed CNS penetrance in primate PK — the "
        "strongest feasibility position of any hypothesis reviewed in "
        "this backlog sweep so far, though the trial's indication is ALS, "
        "not HD, and MSI-1436 itself is not yet FDA-approved for any use.",
        "- -8: MSI-1436's IC50 (4.8 uM, allosteric) suggests a possible "
        "potency ceiling at tolerable doses, and PTP1B's role in PD-L1 "
        "dephosphorylation raises an immune off-target concern for "
        "systemic dosing that CNS-targeted delivery would need to address.",
        "- Novelty scored at 58: PTP1B is an extremely well-studied target "
        "in metabolic disease and has recent ALS precedent, so the "
        "mechanism class is not new to pharmacology broadly — but it is "
        "the first PTP1B-axis hypothesis in this tracker, with an "
        "explicitly non-redundant, synergy-predicted relationship to both "
        "h037 (TrkB agonists) and h127 (GSK3beta inhibitors) rather than "
        "an unresolved conflict.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or Open "
        "Targets access this run (same constraint as every experiment "
        "since #104, independently reconfirmed via `data_fetcher.py` and "
        "the outbound proxy status endpoint) — the Bhatt/Bhagat J "
        "Neurochem 2018 study, the Bhatt 2022 Sci Transl Med ALS data, "
        "NCT04762433, Zuccato 2001, and Lalic 2008 are all carried forward "
        "from h145's own tracker rationale, not independently "
        "re-confirmed against a primary source this run.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) "
        "and the current `data/data.json` paper list have zero coverage of "
        "PTP1B, PTPN1, trodusquemine, or TrkB/NTRK2 biology — this "
        "report's literature base is entirely the tracker's pre-existing "
        "citations, not a fresh corpus finding.",
        "- No in vivo HD animal model efficacy data exists for any of the "
        "four candidate compounds; the strongest whole-animal result "
        "(MSI-1436 in SOD1-G93A ALS mice) is in a different "
        "neurodegenerative disease, not HD.",
        "- MSI-1436 is in an active human trial but is not yet FDA-approved "
        "for any indication; the other three candidates (Compound 22, "
        "ABBV-CLS-484, Claramine) have no human trial data at all.",
        "- The open question flagged in h145's own evidence_against — "
        "whether PTP1B inhibition adds meaningful benefit once TrkB "
        "receptor density itself is depleted in late-stage HD — is real "
        "and unresolved by this report.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "PTP1B inhibition has the strongest feasibility position of any "
        "hypothesis reviewed in this backlog sweep so far — an active "
        "human Phase 2 trial with FDA Orphan Drug designation for its "
        "lead compound — combined with a genuine whole-animal "
        "pharmacological rescue of the same BDNF-TrkB-deprivation "
        "mechanism, albeit in an ALS rather than HD model. This experiment "
        "closes the gap between h145's genuine tracker score (62, like "
        "h140/h141/h142/h143/h144 not an unexecuted fallback default) and "
        "a proper standalone, itemized composite score and literature "
        "review.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_84_ptp1b_ptpn1_trkb_amplifier.py` script as "
        f"designed, and reconcile its LLM-generated score against this "
        f"report's rule-based {score} once both exist.",
        "2. The highest-priority open gap is in vivo HD-model validation: "
        "MSI-1436 dosing in R6/2 or Q175 mice, measuring TrkB-pY816 and "
        "PI3K/AKT-pS473 restoration alongside rotarod and DARPP-32 "
        "histology, as h145's own tracker recommendation already "
        "specifies.",
        "3. Independently re-verify the Bhatt/Bhagat J Neurochem 2018 "
        "mechanistic study, the Bhatt 2022 Sci Transl Med ALS data, and "
        "NCT04762433's current trial status once PubMed/ClinicalTrials.gov "
        "access is restored — none has been re-confirmed since h145 was "
        "first added to the tracker.",
        "4. Continue the `#76`-`#88` backlog sweep with the next "
        "lowest-numbered gap: `#85` (h146 — verify this tracker entry "
        "actually exists before assuming a gap, per run #241's honest "
        "note), or `#86`/`#87` (h147 PERK, h148 RIPK1 — both already "
        "carry real, non-fallback tracker scores and may only need a "
        "write-up rather than a fresh review).",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 154,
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
            "h145, closing the #76-#88 backlog gap left by the original "
            "run_experiment_84_ptp1b_ptpn1_trkb_amplifier.py script's stale "
            "`from llm import query_llm` import."
        ),
    }

    with open("../data/experiment_154_ptp1b_ptpn1_h145_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_154_ptp1b_ptpn1_h145_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #154 complete. Composite score: {score}/100")
    print("Report -> data/experiment_154_ptp1b_ptpn1_h145_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
