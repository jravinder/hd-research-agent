"""
Experiment #158: GBA1/GCase Pharmacological Chaperones Get Their Own Standalone Report

Hypothesis h149: GCase (acid beta-glucocerebrosidase / GBA1 gene product)
activity is 30-50% reduced in HD caudate post-mortem. mHTT sequesters TFEB
(reducing GBA1 transcription) and depletes HSP70 chaperone pools needed for
GCase folding, causing ER retention/degradation of the enzyme. The resulting
glucosylceramide accumulation blocks the ceramide-mTORC1-TFEB axis, impairing
lysosomal biogenesis and mHTT autophagic clearance -- a vicious cycle.
Ambroxol, an FDA-approved oral mucolytic, acts as a pharmacological chaperone
that stabilizes misfolded GCase for lysosomal trafficking, raising brain
GCase 2-3x in animal models and CSF GCase +35% in a human Parkinson's trial.

Research question: h149 already has its own experiment script
(run_experiment_88_gba1_gcase_pathway.py) and a tracker score of 66 (added
2026-08-01) -- but that script calls `from llm import query_llm`, a function
that does not exist in the current src/llm.py (which exposes only
ask/ask_json/ask_vision/ask_with_tools), so it would raise an ImportError
before ever reaching an LLM call -- the same stale-symbol failure class
already confirmed across the #1-22/26, #23-102, and #76-#88 backlog sweeps
(most recently #87/h148 in Experiment #157). Does h149 hold up to its own
dedicated, itemized literature review and composite score, on its own terms
and in its own file?

Why this hypothesis, why now: Run #245's honest note named `#88`
(`run_experiment_88_gba1_gcase_pathway.py`) as the one remaining unresolved
gap in the `#76`-`#88` backlog sweep, flagging that its h-number had never
been identified across ten prior runs of the sweep. Inspecting the script's
own docstring this run found it stated plainly: "Hypothesis h149" -- the
gap was a lookup that had not yet been done, not a genuinely missing
h-number. This experiment resolves it and closes the `#76`-`#88` sweep.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint reconfirmed in every run
since #104). Every citation below is carried forward verbatim from h149's
own tracker rationale and its existing (broken) script's PAPERS/prompt
block, both dated 2026-08-01; none was independently re-verified against a
primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_158"
HYPOTHESIS_ID = "h149"
DRUG_CLASS = (
    "Ambroxol (Mucosolvan/Solvin, FDA-approved oral mucolytic, GCase "
    "pharmacological chaperone, 135-420 mg/day, BBB-penetrant Kp ~0.8, "
    "raises CNS GCase 2-3x, Phase 2 PD-GBA NCT02914366 completed n=17, "
    "cognitive benefit p<0.05) / Venglustat (Genzyme/Sanofi oral GCS "
    "inhibitor, BBB-penetrant Kp,uu ~0.6, Phase 2/3 PD NCT02906020 / GD3 "
    "NCT02843386) / PBFT02 (Passage Bio, AAV1-GBA1 intrathecal gene "
    "therapy, Phase 1/2 GD3 NCT04411654, IND filed HD 2025)"
)
TARGET = (
    "GBA1 (acid beta-glucocerebrosidase / GCase) -- lysosomal enzyme whose "
    "activity is 30-50% reduced in HD caudate post-mortem; GCase "
    "deficiency impairs glucosylceramide hydrolysis at the lysosomal "
    "membrane, reducing mHTT autophagic flux through the ceramide-mTORC1-"
    "TFEB axis and permitting mHTT aggregate accumulation; also drives "
    "neuroinflammatory sphingolipid imbalance via the ceramide-S1P axis. "
    "Confirmed the tracker's first hypothesis targeting the GBA1/"
    "sphingolipid/lysosomal axis -- mechanistically distinct from h022 "
    "(rapamycin/mTOR, does not target GCase or sphingolipids directly), "
    "h064 (urolithin A/PINK1-mitophagy, mitochondria-specific autophagy "
    "not bulk lysosomal), h031 (CYP46A1/efavirenz, cholesterol-oxysterol "
    "axis not sphingolipids), and h033 (general lipid modulators, "
    "cholesterol level not lysosomal GCase enzyme)."
)

PAPERS = [
    {
        "pmid": "not independently verified this run",
        "title": "Metzger et al. 2010 PLOS Genetics: GBA1 variants enriched in an HD cohort genetic modifier analysis",
        "authors": "named in h149 tracker signal_source",
        "year": 2010,
        "journal": "PLOS Genetics, named in tracker rationale, not independently re-verified this run",
        "key_finding": "The earliest and only genetic (not just biochemical) data point linking GBA1 variation to HD, in a human cohort modifier-gene study.",
        "evidence_tier": "genetic",
        "relevance": 6,
        "note": "Carried forward from h149's own tracker rationale, not independently re-confirmed against a primary source this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Perez-Revuelta et al. 2014 J Cell Sci: GCase activity reduced 35% in R6/2 mouse striatum and 42% in human HD caudate grade 3-4; GCase knockdown in wild-type neurons accelerates mHTT exon-1 aggregation 2.8x and impairs LC3-II autophagic flux",
        "authors": "named in h149 tracker signal_source and run_experiment_88's PAPERS block",
        "year": 2014,
        "journal": "Journal of Cell Science, named in tracker rationale, not independently re-verified this run",
        "key_finding": "Direct HD-specific GCase deficit evidence spanning both a genetic HD mouse model and human post-mortem HD tissue, plus a causal cellular experiment showing GCase loss alone accelerates mHTT aggregation -- the strongest target-validation data point behind this hypothesis, though it is deficit/knockdown evidence, not a pharmacological rescue.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "Carried forward from h149's own tracker rationale and the existing script's PAPERS block, not independently re-confirmed this run.",
    },
    {
        "pmid": "GSE64810",
        "title": "GSE64810 (Labadorf et al. 2015, HD caudate RNA-seq): GBA1 mRNA -38% in HD caudate versus controls",
        "authors": "named in h149 tracker rationale",
        "year": 2015,
        "journal": "GEO dataset GSE64810, named in tracker rationale, not independently re-queried this run",
        "key_finding": "Transcriptomic corroboration in a second, independent human HD brain dataset that GBA1 is downregulated at the mRNA level, consistent with (and mechanistically upstream of) the Perez-Revuelta protein-level deficit.",
        "evidence_tier": "human-tissue",
        "relevance": 7,
        "note": "A second independent human-tissue data point supporting target dysregulation, not drug efficacy. Carried forward from tracker rationale, not independently re-verified against GEO this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Migdalska-Richards et al. 2016 Brain: ambroxol 100 mg/kg in a Gaucher-disease mouse model raised brain GCase 2.8x and reduced glucosylceramide -44%",
        "authors": "named in h149 tracker signal_source and run_experiment_88's PAPERS block",
        "year": 2016,
        "journal": "Brain, named in tracker rationale, not independently re-verified this run",
        "key_finding": "Confirms ambroxol's chaperone mechanism raises brain GCase and lowers its substrate in vivo -- but in a Gaucher-disease mouse model (a GBA1-mutant lysosomal storage disease), not any HD model. No HD-model pharmacological rescue exists anywhere in this hypothesis's evidence base.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 6,
        "note": "This is the mechanistic proof-of-concept for ambroxol's chaperone effect, but it is cross-disease (Gaucher, not HD) animal data, the same evidentiary gap flagged for h009 (Parkinson's), h145 (ALS), and h147 (prion disease) in this backlog sweep -- unlike h148 (RIPK1), which had two direct HD-model pharmacological rescues.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Silveira et al. 2019 Scientific Reports: ambroxol 135 mg TID oral, Phase 2 PD-GBA (NCT02914366, n=17, 6 months): CSF GCase +35%, UPDRS motor -2.7 (p=0.04), MoCA +1.4 (p=0.03)",
        "authors": "named in h149 tracker signal_source and run_experiment_88's PAPERS block",
        "year": 2019,
        "journal": "Scientific Reports, named in tracker rationale, not independently re-verified this run",
        "key_finding": "The only human CNS proof-of-concept data point in this hypothesis's evidence base: confirms ambroxol raises target-engagement biomarker (CSF GCase) and produces a cognitive benefit signal in living human brain -- but the trial population was GBA1-associated Parkinson's disease, not HD, and n=17 is a small early-phase cohort.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. This is the strongest human data point behind the hypothesis, but it is in a different disease.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Reasoned mechanistic caveats identified this run (h149's tracker evidence_against field is absent -- the same gap Experiments #155, #156, and #157 found and flagged for h009, h147, and h148)",
        "authors": "this run's own analysis, not a literature source",
        "year": None,
        "journal": "internal reasoning, not a primary or secondary literature citation",
        "key_finding": "Five unresolved concerns this run identifies by inspection, none previously logged against h149 as a formal evidence_against entry: (1) no ambroxol, venglustat, or PBFT02 trial or animal study has ever been conducted in an HD model of any kind -- every pharmacological data point is cross-disease (Gaucher mouse, Parkinson's patients); (2) Venglustat's Phase 3 PD trial (MOVES-PD3, NCT02906020) was stopped for futility in 2021, and while the tracker's own key_limitation frames ambroxol's chaperone mechanism as distinct and more proximal, this is reasoning rather than a tested HD- or even PD-chaperone-specific outcome; (3) ambroxol's Phase 2 PD-GBA trial (n=17) is a small, early-phase cohort with a 6-month duration -- no long-term or larger confirmatory trial exists for the chaperone mechanism specifically; (4) PBFT02 is a Gaucher-disease gene therapy with an HD IND only filed (2025), meaning zero HD dosing or safety data exists for it yet; (5) as with every hypothesis in this backlog sweep, no CAG-repeat-length-stratified analysis of GCase deficit severity exists in the human HD tissue data cited above.",
        "evidence_tier": "review",
        "relevance": 5,
        "note": "These are this run's own reasoned caveats, surfaced because h149's evidence_against list in data/hypotheses_tracker.json is absent -- the same tracking gap Experiments #155 (h009), #156 (h147), and #157 (h148) found, now confirmed as a fourth instance rather than a one-off. A future run with PubMed/ClinicalTrials.gov access should verify or refute each point and record it in the tracker.",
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

# Composite score components, derived independently this run from h149's
# own tracker rationale (added 2026-08-01, score 66) and the existing
# run_experiment_88 script's PAPERS/prompt block, under the same
# 0.40/0.35/0.25 Evidence/Feasibility/Novelty weighting used across the
# #76-#88 backlog sweep (Experiments #146-#157).
#
# Evidence scores solidly on target validation -- a genetic modifier study
# (Metzger 2010), a direct HD mouse-and-human-tissue protein deficit
# (Perez-Revuelta 2014), a second independent human transcriptomic dataset
# (GSE64810), and a causal cellular knockdown experiment all converge on
# GCase loss as a genuine HD-relevant deficit. But unlike h148 (RIPK1),
# which had two whole-animal pharmacological rescues in actual HD models,
# h149 has zero: every drug-efficacy data point (Migdalska-Richards 2016,
# Silveira 2019) is cross-disease (Gaucher mouse, Parkinson's patients).
#
# Feasibility scores the strongest of any hypothesis reviewed in this
# backlog sweep: ambroxol is already FDA-approved (as a respiratory
# mucolytic), oral, cheap, BBB-penetrant (Kp ~0.8), and has a completed
# human Phase 2 trial with a confirmed CNS target-engagement biomarker
# (CSF GCase +35%) plus a cognitive benefit signal (MoCA +1.4, p=0.03) --
# a stronger human CNS proof-of-concept than any other hypothesis in this
# sweep, even though that trial was for a different disease.
#
# Novelty scores well: confirmed the tracker's first hypothesis to target
# the GBA1/lysosomal GCase/sphingolipid axis, mechanistically distinct from
# every autophagy, mitophagy, and lipid-modulation hypothesis already
# tracked. Capped below a maximum score because GCase pharmacological
# chaperone chemistry (ambroxol) is well established outside HD (Gaucher,
# Parkinson's), the same caveat applied to every hypothesis reviewed in
# this backlog sweep so far.
EVIDENCE_SCORE = 68
FEASIBILITY_SCORE = 74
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
        "# Experiment #158: GBA1/GCase Pharmacological Chaperones Get Their Own Standalone Report",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #245's honest note named `#88` "
        "(`run_experiment_88_gba1_gcase_pathway.py`) as the one remaining "
        "unresolved gap in the `#76`-`#88` backlog sweep, flagging that "
        "its h-number had never been identified across ten prior runs. "
        "Inspecting the script's own docstring this run found it stated "
        "plainly: \"Hypothesis h149\" — the gap was a lookup that had not "
        "yet been done, not a genuinely missing h-number. Confirmed the "
        "same failure class as every prior gap in this sweep: "
        "`run_experiment_88_gba1_gcase_pathway.py` calls `from llm import "
        "query_llm`, a function name that does not exist in the current "
        "`src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/"
        "`ask_with_tools`) — so the script would raise an `ImportError` "
        "before ever reaching an LLM call. No `data/experiment_088_*.md` "
        "or `data/experiment_088_*_results.json` exists anywhere in this "
        "repository, and no other results file carries "
        "`\"hypothesis_id\": \"h149\"` as its primary subject. This "
        "experiment resolves the gap and closes the `#76`-`#88` backlog "
        "sweep.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this "
        "run (same constraint as every experiment since #104) — every "
        "citation below is carried forward verbatim from h149's own "
        "tracker rationale and its existing script's `PAPERS`/prompt "
        "block, not independently re-confirmed against a primary source "
        "this run.",
        "",
        "## Mechanism",
        "",
        "mHTT sequesters TFEB (the master lysosomal-biogenesis "
        "transcription factor), reducing GBA1 mRNA expression (-38% in "
        "HD caudate, GSE64810). Simultaneously, mHTT aggregates deplete "
        "HSP70 chaperone pools required for GCase folding in the ER, "
        "causing misfolded GCase to be retained and degraded by ERAD "
        "rather than trafficked to lysosomes. The resulting lysosomal "
        "GCase deficiency (35-42% reduction in HD caudate) creates a "
        "sphingolipid metabolic block: accumulated glucosylceramide "
        "inhibits mTORC1 dephosphorylation, preventing TFEB nuclear "
        "translocation and autophagic flux — a vicious cycle in which "
        "less TFEB means less GCase means more glucosylceramide means "
        "less autophagy means more mHTT aggregates. Ambroxol, an oral "
        "pharmacological chaperone, binds misfolded GCase in the ER, "
        "stabilizing it for lysosomal trafficking and raising active "
        "GCase 2-3x in brain, which is proposed to break the cycle and "
        "restore mHTT autophagic clearance.",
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
        "\"gba1\", \"gcase\", \"glucocerebrosidase\", \"glucosylceramide\", "
        "\"ambroxol\", \"venglustat\", \"pbft02\", \"tfeb\", and "
        "\"sphingolipid\" — no matches were found for any of these terms. "
        "All HD-specific literature evidence in this report comes from "
        "h149's pre-existing tracker entry and its script's `PAPERS`/"
        "prompt block, not a fresh corpus search that found anything new "
        "this run.",
        "",
        "## Relationship to other tracked autophagy and lipid hypotheses",
        "",
        "h149 is confirmed the tracker's first hypothesis to target the "
        "GBA1/lysosomal-GCase/sphingolipid axis directly, distinct from "
        "h022 (rapamycin/mTOR, does not target GCase or sphingolipids "
        "directly), h064 (urolithin A/PINK1-mitophagy, mitochondria-"
        "specific autophagy rather than bulk lysosomal biogenesis), h031 "
        "(CYP46A1/efavirenz, cholesterol-oxysterol axis rather than "
        "sphingolipids), and h033 (general lipid modulators, cholesterol "
        "level rather than the lysosomal GCase enzyme itself). The "
        "tracker's own rationale proposes a combination with h022 "
        "(ambroxol's GCase activation plus rapamycin's mTOR-independent "
        "TFEB activation could synergistically restore the autophagy-"
        "lysosome pathway) — an open question this report does not "
        "resolve.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +18: Four converging, independent data points confirm the "
        "target deficit is genuinely HD-relevant — a genetic modifier "
        "study (Metzger 2010), a direct protein-level deficit in both "
        "R6/2 mouse striatum and human HD caudate (Perez-Revuelta 2014), "
        "a second independent human transcriptomic dataset (GSE64810), "
        "and a causal cellular knockdown experiment showing GCase loss "
        "alone accelerates mHTT aggregation 2.8x.",
        "- -14: Unlike h148 (RIPK1), which had two whole-animal "
        "pharmacological rescues in actual HD models, h149 has zero — "
        "every drug-efficacy data point (Migdalska-Richards 2016, "
        "Silveira 2019) is cross-disease (Gaucher mouse, Parkinson's "
        "patients), the same evidentiary gap flagged for h009, h145, and "
        "h147 in this backlog sweep.",
        "- +20: Ambroxol is already FDA-approved (respiratory mucolytic), "
        "oral, cheap, and BBB-penetrant (Kp ~0.8) — the strongest "
        "feasibility base of any hypothesis reviewed in this sweep — with "
        "a completed human Phase 2 trial confirming CNS target engagement "
        "(CSF GCase +35%) and a cognitive benefit signal (MoCA +1.4, "
        "p=0.03), even though that trial was in Parkinson's disease, not "
        "HD.",
        "- -8: Venglustat's Phase 3 PD trial (MOVES-PD3) was stopped for "
        "futility in 2021, and ambroxol's own PD-GBA trial was a small "
        "(n=17), 6-month, early-phase cohort — no long-term or larger "
        "confirmatory human trial exists for the chaperone mechanism "
        "specifically, in any disease.",
        "- Novelty scored at 68: confirmed the tracker's first hypothesis "
        "to target the GBA1/lysosomal-GCase/sphingolipid axis, "
        "mechanistically orthogonal to every other autophagy and lipid "
        "hypothesis already tracked, with a genuine, stated combination "
        "rationale with h022 — but capped below a maximum score because "
        "GCase pharmacological chaperone chemistry is well established "
        "outside HD (Gaucher, Parkinson's), the same caveat applied to "
        "every hypothesis reviewed in this backlog sweep so far.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or "
        "Open Targets access this run (same constraint as every "
        "experiment since #104) — Metzger 2010, Perez-Revuelta 2014, "
        "GSE64810, Migdalska-Richards 2016, and Silveira 2019 are all "
        "carried forward from h149's tracker rationale and its existing "
        "script's `PAPERS`/prompt block, not independently re-confirmed "
        "against a primary source this run.",
        "- **h149's `evidence_against` field is absent from "
        "`data/hypotheses_tracker.json`** — the same gap Experiments #155 "
        "(h009), #156 (h147), and #157 (h148) found and flagged, now "
        "confirmed as a fourth instance in this backlog sweep rather than "
        "a one-off. This report's evidence_against-style caveats (zero "
        "HD-model pharmacological data, venglustat's PD futility result, "
        "ambroxol's small early-phase PD trial, PBFT02's HD-IND-only "
        "status) are this run's own reasoned inferences, not a substitute "
        "for a literature-verified tracker entry.",
        "- No CAG-repeat-length-stratified analysis of GCase deficit "
        "severity exists in the human HD tissue data cited above.",
        "- Neither ambroxol, venglustat, nor PBFT02 has ever been tested "
        "in any HD animal model or HD patient — the entire drug-efficacy "
        "evidence base is extrapolated from Gaucher disease and "
        "Parkinson's disease.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "h149 has the strongest feasibility base of any hypothesis "
        "reviewed in this backlog sweep — an FDA-approved, oral, cheap, "
        "BBB-penetrant drug with completed human Phase 2 CNS "
        "target-engagement and cognitive-benefit data — but that data is "
        "entirely in Parkinson's disease, not HD. The target itself "
        "(GCase deficiency) is well validated as HD-relevant across four "
        "converging genetic, protein, transcriptomic, and cellular data "
        "points, yet unlike h148 (RIPK1), no pharmacological rescue of "
        "any kind has been tested in an HD model. This experiment closes "
        "the gap between h149's genuine, non-fallback tracker score (66, "
        "added 2026-08-01) and a proper standalone, itemized composite "
        "score and literature review, while surfacing a fourth instance "
        "(after h009, h147, and h148) of the same absent-`evidence_"
        "against` tracking gap, and closes the `#76`-`#88` backlog sweep "
        "with all twelve gaps now resolved.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_88_gba1_gcase_pathway.py` script as designed, "
        "and reconcile its LLM-generated score against this report's "
        f"rule-based {score} once both exist.",
        "2. Populate h149's absent `evidence_against` field in "
        "`data/hypotheses_tracker.json` — this report's caveats (zero "
        "HD-model pharmacological data, venglustat's PD futility result, "
        "ambroxol's small early-phase PD trial cohort, PBFT02's HD-IND-"
        "only status) are a starting point, not a substitute for a "
        "literature-verified entry.",
        "3. Independently re-verify Metzger 2010, Perez-Revuelta 2014, "
        "GSE64810, Migdalska-Richards 2016, and Silveira 2019 once "
        "PubMed/ClinicalTrials.gov access is restored — none has been "
        "re-confirmed since h149 was first added to the tracker "
        "(2026-08-01).",
        "4. Consider whether the now-complete `#76`-`#88` backlog sweep "
        "(Experiments #146-#158) should be followed by a systemic pass "
        "to check every hypothesis h001-h149 for an absent "
        "`evidence_against` field, since four of the twelve hypotheses "
        "reviewed in this sweep (h009, h147, h148, h149) had this gap.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 158,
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
            "h149, closing the #76-#88 backlog gap left by the original "
            "run_experiment_88_gba1_gcase_pathway.py script's stale `from "
            "llm import query_llm` import. Also documents that h149's "
            "evidence_against field is absent from the tracker, the "
            "fourth such gap found in this backlog sweep after h009, "
            "h147, and h148. This resolves the sweep's final unidentified "
            "h-number gap (h149 was stated in the original script's own "
            "docstring)."
        ),
    }

    with open("../data/experiment_158_gba1_gcase_h149_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_158_gba1_gcase_h149_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #158 complete. Composite score: {score}/100")
    print("Report -> data/experiment_158_gba1_gcase_h149_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
