"""
Experiment #159: Adenosine A2A Receptor Antagonism Gets Its Own Standalone Report

Hypothesis h050: Adenosine A2A receptors (ADORA2A) are the most highly
expressed GPCRs in indirect-pathway striatal medium spiny neurons (MSNs) --
the exact cells most vulnerable to HD degeneration. A2AR hyperactivation
suppresses Gs/olf-linked cAMP/PKA signaling in these neurons, reducing
BDNF-TrkB responsiveness and promoting vulnerability. A2A antagonism (e.g.
istradefylline) is proposed to restore MSN cAMP tone and improve survival,
converging with PDE10A inhibition (h045) from the opposite direction: PDE10A
inhibitors prevent cAMP breakdown, while A2A antagonists prevent Gi-mediated
cAMP suppression in the first place.

Research question: h050 already has its own experiment script
(run_experiment_22_adenosine_a2a_msnprotection.py) and a tracker score of 69
(added 2026-07-07) -- but that script imports `PubMedFetcher`/`PaperAnalyzer`
from `literature_agent` and `get_llm_client` from `llm`, none of which exist
in the current `src/literature_agent.py` or `src/llm.py` (literature_agent.py
now exposes only `search_pubmed`/`fetch_papers`/`analyze_paper`/`run`; llm.py
exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`), so it would
raise an ImportError before ever reaching a PubMed query or an LLM call --
the same stale-symbol failure class already confirmed across the #1-22/26,
#23-102, and #76-#88 backlog sweeps (most recently #88/h149 in Experiment
#158). Does h050 hold up to its own dedicated, itemized literature review
and composite score, on its own terms and in its own file?

Why this hypothesis, why now: with the #76-#88 sweep fully closed (Run
#246), this run scanned the remaining scripts numbered below #76 for the
same broken-import failure class and found six: #12, #13, #14, #18, #22,
#26. Of these, #12 (kynurenine/h038) and #14 (cognitive pharmacotherapy/h042)
already have merged-to-main or open-PR coverage (Experiment #144 on main;
open PR #268 for #13-complement/h039 and PR #270 for #14 respectively, both
on unrelated claude/vibrant-rubin-* branches this loop does not touch), and
#18 (GLP-1R/h046) was already fully superseded and reconciled into h046 by
Experiment #49 (2026-08-26, merged to main). #22 (Adenosine A2A/h050) is the
first genuinely unaddressed gap in that remaining set: no experiment_022_*
report exists anywhere in the repo, no other results file carries
"hypothesis_id": "h050" as its primary subject, and no open PR (of the ones
visible to this loop) targets it.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint reconfirmed in every run
since #104). Every citation below is carried forward verbatim from h050's
own tracker rationale (added 2026-07-07); none was independently re-verified
against a primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_159"
HYPOTHESIS_ID = "h050"
DRUG_CLASS = (
    "Istradefylline (Nourianz, FDA-approved oral A2A antagonist for "
    "Parkinson's disease, 20-40 mg/day, established CNS safety profile) / "
    "Caffeine (OTC non-selective adenosine receptor antagonist, "
    "epidemiological signal only) / SCH-58261 (selective A2A antagonist, "
    "preclinical tool compound, rodent HD-model data) / Preladenant "
    "(selective A2A antagonist, discontinued after Phase 3 PD futility)"
)
TARGET = (
    "Adenosine A2A receptor (ADORA2A) -- the most highly expressed GPCR in "
    "indirect-pathway striatal MSNs, the neurons most vulnerable to early "
    "HD degeneration; A2AR hyperactivation suppresses Gs/olf-cAMP/PKA "
    "signaling, reducing BDNF-TrkB responsiveness and neurotrophic support. "
    "Converges with h045 (PDE10A inhibitors, already scored in Experiment "
    "#017) from the opposite direction on the same MSN cAMP-restoration "
    "axis -- A2A antagonism prevents Gi-mediated cAMP suppression upstream, "
    "while PDE10A inhibition prevents cAMP hydrolysis downstream -- and is "
    "mechanistically distinct from h037 (BDNF/TrkB direct agonism, does not "
    "act via cAMP/GPCR signaling) and h065 (NMDA receptor antagonism, "
    "targets excitotoxicity rather than cAMP tone)."
)

PAPERS = [
    {
        "pmid": "42380167",
        "title": "Topological gene-expression study (July 2026): MSN-related genes show the most widespread early disruption in HD brain, with BDNF as the primary upstream regulator",
        "authors": "named in h050 tracker source (PMID-42380167-JULY2026)",
        "year": 2026,
        "journal": "named in tracker rationale, not independently re-verified this run",
        "key_finding": "Establishes the target-cell rationale for this hypothesis: the exact MSN population undergoing the most widespread early transcriptional disruption in HD is the same population where A2A receptors are the dominant GPCR, making A2AR a plausible node for intervention in the most vulnerable cells.",
        "evidence_tier": "human-tissue",
        "relevance": 6,
        "note": "Carried forward from h050's own tracker rationale, not independently re-confirmed against a primary source this run. This is a target-cell-vulnerability paper, not A2A-specific pharmacology.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "A2AR knockout and pharmacological A2A antagonism rescue striatal neuronal loss and motor phenotypes in R6/2 HD mice (multiple independent labs, named in h050 tracker evidence_for)",
        "authors": "named in h050 tracker evidence_for, source studies not individually cited by PMID in the tracker entry",
        "year": None,
        "journal": "named in tracker rationale as 'multiple independent labs', not independently re-verified this run",
        "key_finding": "The only direct in vivo HD-model pharmacological/genetic rescue data behind this hypothesis -- both A2AR genetic knockout and pharmacological A2A antagonism reportedly rescue striatal neuronal loss and motor phenotypes in the R6/2 genetic HD mouse model. If independently confirmed, this would place h050 in the same tier as h148 (RIPK1, Experiment #157) as one of the few hypotheses in this loop's backlog with a direct in-model pharmacological rescue rather than cross-disease extrapolation.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "This is the single most important evidentiary claim behind h050 and the tracker entry does not cite a specific PMID for it -- flagged here as unverified pending independent literature access, the same honest-sourcing caveat applied throughout this backlog sweep.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Istradefylline (Nourianz) FDA approval and post-marketing CNS safety data for Parkinson's disease as-needed OFF-time adjunct",
        "authors": "FDA label / post-marketing surveillance, named in h050 tracker evidence_for",
        "year": 2019,
        "journal": "FDA approval record, not independently re-verified this run",
        "key_finding": "Confirms istradefylline is an approved, orally dosed, CNS-penetrant A2A antagonist with an established human safety profile -- the fastest repurposing path of any drug candidate in this hypothesis, but the approval and safety data are for Parkinson's disease OFF-time reduction, not neuroprotection, and not HD.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 6,
        "note": "Regulatory/safety precedent only -- no efficacy claim in any neurodegenerative indication beyond symptomatic PD OFF-time reduction.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Epidemiological cohort signal: caffeine intake associated with delayed HD motor onset in CAG-repeat carriers (named in h050 tracker rationale and evidence_for)",
        "authors": "named in h050 tracker rationale as 'some cohort studies', not individually cited by PMID",
        "year": None,
        "journal": "named in tracker rationale, not independently re-verified this run",
        "key_finding": "An associative human population signal consistent with the A2A-antagonism hypothesis (caffeine is a non-selective adenosine receptor antagonist), but explicitly flagged in the tracker's own evidence_against as confounded by lifestyle factors and not a controlled interventional result.",
        "evidence_tier": "review",
        "relevance": 4,
        "note": "Weakest evidence tier in this hypothesis's base -- observational/epidemiological, not experimental, and the tracker itself already logs this caveat in evidence_against.",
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

# Composite score components, derived independently this run from h050's own
# tracker rationale (added 2026-07-07, score 69, with both evidence_for and
# evidence_against already populated -- unlike h009/h147/h148/h149, this
# hypothesis has no absent evidence_against gap to flag) and the existing
# run_experiment_22 script's SEARCH_QUERIES/prompt block, under the same
# 0.40/0.35/0.25 Evidence/Feasibility/Novelty weighting used across the
# #76-#88 backlog sweep (Experiments #146-#158).
#
# Evidence scores well but rests on one unverified-PMID claim doing most of
# the work: the R6/2 in vivo pharmacological/genetic rescue (if confirmed)
# would be the strongest single data point in this hypothesis's base, on par
# with h148's direct HD-model rescues, but the tracker entry does not name a
# specific citation for it -- the same honest-sourcing gap this backlog
# sweep has surfaced repeatedly. The target-vulnerability rationale (PMID
# 42380167) is solid but indirect (MSN vulnerability generally, not A2A
# receptor changes specifically).
#
# Feasibility scores strong but not top-tier: istradefylline is FDA-approved
# and orally dosed with an established CNS safety record, comparable to
# h149's ambroxol, but its only approved indication is symptomatic
# (Parkinson's OFF-time reduction), not neuroprotection -- weaker
# translational precedent than a drug already shown to move a CNS
# target-engagement biomarker (as ambroxol did in h149's PD-GBA trial).
#
# Novelty scores moderate: confirmed no other tracked hypothesis targets
# ADORA2A directly, and the proposed convergence with PDE10A (h045) on the
# same MSN cAMP axis is a genuine, stated combination rationale -- but
# capped because A2A antagonist chemistry (istradefylline, preladenant,
# SCH-58261) is well established outside HD (Parkinson's) and mechanistic
# overlap with h045 raises an open question about additive versus redundant
# benefit that this report does not resolve.
EVIDENCE_SCORE = 66
FEASIBILITY_SCORE = 68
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
        "# Experiment #159: Adenosine A2A Receptor Antagonism Gets Its Own Standalone Report",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "With the `#76`-`#88` backlog sweep fully closed (Run #246), this "
        "run scanned the remaining pre-#76 experiment scripts for the same "
        "broken-import failure class and found six: `#12`, `#13`, `#14`, "
        "`#18`, `#22`, `#26`. Of these, `#12` (kynurenine/h038) already has "
        "a merged report on main (Experiment #144), `#14` (cognitive "
        "pharmacotherapy/h042) and `#13` (complement/h039) have open PRs on "
        "unrelated `claude/vibrant-rubin-*` branches this loop does not "
        "touch, and `#18` (GLP-1R/h046) was already fully superseded and "
        "reconciled into `h046` by Experiment #49 (merged to main "
        "2026-08-26). `#22` (Adenosine A2A/`h050`) is the first genuinely "
        "unaddressed gap: no `experiment_022_*` report exists anywhere in "
        "this repository, and no other results file carries "
        "`\"hypothesis_id\": \"h050\"` as its primary subject. Confirmed "
        "the same failure class as the rest of this loop's backlog sweeps: "
        "`run_experiment_22_adenosine_a2a_msnprotection.py` imports "
        "`PubMedFetcher`/`PaperAnalyzer` from `literature_agent` and "
        "`get_llm_client` from `llm` — none of which exist in the current "
        "`src/literature_agent.py` (which exposes only "
        "`search_pubmed`/`fetch_papers`/`analyze_paper`/`run`) or "
        "`src/llm.py` (which exposes only "
        "`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) — so it would "
        "raise an `ImportError` before ever reaching a PubMed query.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this "
        "run (same constraint as every experiment since #104) — every "
        "citation below is carried forward verbatim from h050's own "
        "tracker rationale (added 2026-07-07) and its existing script's "
        "`SEARCH_QUERIES`/prompt block, not independently re-confirmed "
        "against a primary source this run.",
        "",
        "## Mechanism",
        "",
        "Adenosine A2A receptors are the most highly expressed GPCRs in "
        "indirect-pathway striatal MSNs, coupled to Gs/olf and constitutively "
        "elevating cAMP/PKA tone in these cells. In HD, A2AR signaling is "
        "proposed to become dysregulated in a way that suppresses rather "
        "than supports cAMP/PKA activity, reducing BDNF-TrkB downstream "
        "responsiveness and increasing MSN vulnerability — the same "
        "vulnerable cell population where PMID 42380167 found the most "
        "widespread early HD transcriptional disruption. A2A antagonism "
        "(istradefylline, SCH-58261) is proposed to restore MSN cAMP tone "
        "and improve BDNF responsiveness through a mechanism that converges "
        "with, but is upstream of and non-redundant with, PDE10A inhibition "
        "(h045, Experiment #017): PDE10A inhibitors block cAMP/cGMP "
        "hydrolysis after it is generated, while A2A antagonists prevent "
        "Gi-mediated cAMP suppression before it happens.",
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
        "\"adenosine\", \"A2A\", \"ADORA2A\", \"istradefylline\", "
        "\"caffeine\", \"preladenant\", and \"SCH-58261\" — no matches were "
        "found for any of these terms. All HD-specific literature evidence "
        "in this report comes from h050's pre-existing tracker entry and "
        "its script's `SEARCH_QUERIES`/prompt block, not a fresh corpus "
        "search that found anything new this run.",
        "",
        "## Relationship to other tracked MSN cAMP and neuroprotection hypotheses",
        "",
        "h050 is confirmed the tracker's only hypothesis targeting ADORA2A "
        "directly. It converges mechanistically with h045 (PDE10A "
        "inhibitors, already scored 65+ in Experiment #017, on main) on the "
        "shared goal of restoring MSN cAMP tone, from opposite ends of the "
        "same signaling axis — a stated combination rationale the tracker "
        "names explicitly but that neither experiment resolves. It is "
        "mechanistically distinct from h037 (direct BDNF/TrkB agonism, "
        "does not act through cAMP/GPCR signaling at all) and h065 "
        "(NMDA receptor antagonism, targets glutamate excitotoxicity rather "
        "than cAMP tone).",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +14: A target-cell-vulnerability paper (PMID 42380167) "
        "converges with a reported (but tracker-unverified-by-PMID) direct "
        "R6/2 in vivo pharmacological/genetic rescue — if independently "
        "confirmed, this rescue claim would place h050 among the strongest "
        "direct-HD-model evidence bases in this loop's backlog, alongside "
        "h148 (RIPK1).",
        "- -10: The single most important evidentiary claim behind this "
        "hypothesis (the R6/2 rescue) is not tied to a specific citation in "
        "the tracker entry — flagged here as unverified pending independent "
        "literature access, the same honest-sourcing gap this backlog "
        "sweep has surfaced repeatedly for other hypotheses' unverified "
        "claims.",
        "- +16: Istradefylline is FDA-approved, orally dosed, and has an "
        "established human CNS safety record from Parkinson's disease use "
        "— a fast repurposing path.",
        "- -8: Istradefylline's only approved indication is symptomatic "
        "(PD OFF-time reduction), not neuroprotection or disease "
        "modification — a weaker translational precedent than a drug "
        "already shown to move a CNS target-engagement biomarker (as "
        "ambroxol did for h149).",
        "- Novelty scored at 60: confirmed the tracker's only hypothesis "
        "targeting ADORA2A directly, with a genuine stated convergence "
        "rationale with h045 — but capped because A2A antagonist chemistry "
        "is well established outside HD (Parkinson's) and the "
        "additive-versus-redundant question against h045 remains open.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or "
        "Open Targets access this run (same constraint as every experiment "
        "since #104) — every citation above is carried forward from h050's "
        "tracker rationale and its existing script's `SEARCH_QUERIES`/"
        "prompt block, not independently re-confirmed against a primary "
        "source this run.",
        "- The R6/2 in vivo rescue claim (this hypothesis's strongest "
        "evidence point) is attributed only to \"multiple independent "
        "labs\" in the tracker rationale with no specific PMID — a future "
        "run with literature access should identify and verify the "
        "underlying study or studies before this claim is weighted as "
        "highly as it is here.",
        "- The caffeine-epidemiology evidence point is observational and "
        "confounded by lifestyle factors, as the tracker's own "
        "evidence_against already notes.",
        "- No experiment in this tracker has directly compared or combined "
        "h050 (A2A antagonism) with h045 (PDE10A inhibition) despite both "
        "targeting the same MSN cAMP-restoration axis — an open question "
        "this report does not resolve.",
        "- Unlike h009/h147/h148/h149 (the four gaps this backlog sweep "
        "previously found with an absent `evidence_against` field), h050's "
        "tracker entry already has both `evidence_for` and "
        "`evidence_against` populated — no new tracking gap of that kind "
        "is flagged by this experiment.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "h050 closes the first genuinely unaddressed gap in the pre-#76 "
        "script backlog (after #12, #13, #14, and #18 were found to already "
        "have coverage elsewhere). Its evidence base rests heavily on one "
        "unverified-by-PMID claim (a direct R6/2 pharmacological/genetic "
        "rescue) that, if confirmed, would be among the strongest in this "
        "loop's backlog; its feasibility rests on an FDA-approved drug "
        "(istradefylline) whose only approved indication is symptomatic "
        "rather than neuroprotective. This experiment closes the gap "
        "between h050's genuine, non-fallback tracker score (69, added "
        "2026-07-07) and a proper standalone, itemized composite score and "
        "literature review.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_22_adenosine_a2a_msnprotection.py` script as "
        "designed, and reconcile its LLM-generated score against this "
        f"report's rule-based {score} once both exist.",
        "2. Identify and verify the specific study or studies behind the "
        "tracker's claim that \"A2AR knockout and pharmacological A2A "
        "antagonism rescue striatal neuronal loss and motor phenotypes in "
        "R6/2 HD mice\" — this is the hypothesis's strongest evidence "
        "point and currently carries no PMID.",
        "3. Run a direct head-to-head or combination analysis of h050 (A2A "
        "antagonism) against h045 (PDE10A inhibition), since both target "
        "the same MSN cAMP-restoration axis from opposite directions and "
        "no experiment in this tracker has yet compared or combined them.",
        "4. Independently re-verify PMID 42380167 and the istradefylline "
        "FDA safety record once PubMed/ClinicalTrials.gov access is "
        "restored — neither has been re-confirmed since h050 was first "
        "added to the tracker (2026-07-07).",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 159,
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
            "h050, closing the first genuinely unaddressed gap in the "
            "pre-#76 broken-script backlog left by the original "
            "run_experiment_22_adenosine_a2a_msnprotection.py script's "
            "stale imports (PubMedFetcher/PaperAnalyzer from "
            "literature_agent, get_llm_client from llm). Flags that this "
            "hypothesis's strongest evidence claim (an R6/2 in vivo "
            "rescue) carries no specific PMID in the tracker and should be "
            "independently verified. Unlike h009/h147/h148/h149, h050's "
            "tracker entry already has both evidence_for and "
            "evidence_against populated."
        ),
    }

    with open("../data/experiment_159_adenosine_a2a_h050_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_159_adenosine_a2a_h050_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #159 complete. Composite score: {score}/100")
    print("Report -> data/experiment_159_adenosine_a2a_h050_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
