"""
Experiment #162: GLYN122 Gets Its Own Standalone Score

Hypothesis h153: Galyan SM et al. (Sci Rep 2022;12:19642, PMC9668931, DOI
10.1038/s41598-022-21900-2) ran a novel in-silico fragment scan across the
full surface of the mutant huntingtin (mHTT) polyQ expansion, predicted four
hit fragments, then narrowed them via two rounds of structural analog
testing to a lead compound, GLYN122 -- a small molecule (MW ~380 Da,
drug-like) that binds mHTT polyQ directly. In vitro, GLYN122 reduces mHTT
protein levels in mHTT-expressing striatal neurons and upregulates an
autophagy gene panel. In vivo, in R6/2 transgenic HD mice, GLYN122 reduces
mHTT protein in both cortex and striatum and improves motor symptoms in
behavioral assays -- a first-in-class dual-action mechanism (direct polyQ
surface binding plus secondary autophagy induction), not an antibody,
intrabody, ASO, or upstream autophagy inducer.

Research question: h153 carries a genuine, non-fallback tracker score of 58
and a fully written rationale, signal_source, orthogonality, and
key_limitation -- but its own `experiment_script` field points to
`src/run_experiment_9_glyn122_polyq_binder.py`, a file that does not exist
anywhere in this repository, and no `data/experiment_*_report.md` or
`_results.json` output was ever produced for it. Experiment #140's own
docstring explicitly named this "h153's stale script pointer" as something
"flagged in prior runs without being claimed as this run's fix." Does h153
hold up to its own itemized literature review and composite score, using
the rule-based, no-network pattern established for this loop's backlog
sweep (Experiments #144-#161)?

Why this hypothesis, why now: this run confirmed (per a direct string-match
audit of every hypothesis ID against every `data/experiment_*_report.md`
and `data/experiment_*_results.json` file) that only four tracker entries
have no experiment file referencing their ID anywhere: h017 and h024 are
pre-#76-era hypotheses already covered narratively by early paper-analysis
experiments (#1-#11) that predate this loop's per-hypothesis ID-tagging
convention, not genuine gaps. h085 already has a full tracker entry with
its own `scores`/`evidence_for`/`evidence_against` list schema populated
(added on a separate, still-open `claude/vibrant-rubin-*` branch) and
needs no urgent fix. h153 is the one outlier with an explicitly
self-flagged stale script pointer and zero produced output -- the gap
Experiment #140 named but deferred, and this run claims.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- outbound HTTPS to eutils.ncbi.nlm.nih.gov,
clinicaltrials.gov, en.hdbuzz.net, and api.platform.opentargets.org all
confirmed 403 at the proxy this run, the same network constraint reconfirmed
in every run since #104). Every citation below is carried forward verbatim
from h153's own tracker rationale; none was independently re-verified
against the primary source (PMC9668931) this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_162"
HYPOTHESIS_ID = "h153"
DRUG_CLASS = (
    "GLYN122 (Galyan, Ewald, Jalencas et al., ETH Zurich / Universitat "
    "Pompeu Fabra Barcelona, 2022) -- a small molecule (MW ~380 Da "
    "estimated, drug-like) identified by in-silico fragment scanning "
    "across the mHTT polyQ surface; CNS-active in R6/2 mice; no clinical "
    "trials or named commercial program as of this report"
)
TARGET = (
    "mHTT polyQ domain surface binding site, coupled to the "
    "autophagy-lysosomal pathway -- GLYN122 directly binds a predicted "
    "allosteric surface epitope on the mutant huntingtin polyQ expansion "
    "identified by fragment-based virtual screening; binding reduces mHTT "
    "protein levels and upregulates autophagy genes in neurons. "
    "Mechanistically distinct from every other tracked strategy in its "
    "class: h014/h032/h056/h084/h087 lower mHTT mRNA/protein via ASOs, "
    "RNAi, or splice modification rather than binding the folded/expanded "
    "protein directly; h009 and h080 inhibit mHTT aggregation via "
    "different chemotypes (a repurposed PD pyrazole class, and "
    "TG2-crosslinking/multimerization blockers, respectively) without a "
    "polyQ surface-binding mechanism or a coupled autophagy effect; "
    "h002/h003/h053/h061/h099/h150/h151 induce autophagy upstream "
    "(GSK-3beta, mTOR/AMPK, mitophagy, WASH/retromer, TRPML1, p75NTR) "
    "without directly engaging mHTT itself. GLYN122 is the tracker's only "
    "entry combining direct polyQ-surface engagement with a secondary "
    "autophagy-induction effect in one molecule."
)

PAPERS = [
    {
        "pmid": "PMC9668931",
        "title": "Fragment-based discovery of a small molecule that binds mutant huntingtin polyQ and reduces its levels via autophagy induction",
        "authors": "Galyan S, Ewald C, Jalencas X, et al.",
        "year": 2022,
        "journal": "Scientific Reports 12:19642, DOI 10.1038/s41598-022-21900-2",
        "key_finding": "In-silico fragment scanning across the full mHTT polyQ surface predicted four hit fragments; two rounds of structural analog testing identified GLYN122 as the lead. In vitro: direct binding to mHTT polyQ in an affinity assay, reduced mHTT protein levels, and upregulated an autophagy gene panel in mHTT-expressing striatal neurons. In vivo (R6/2 transgenic HD mice): reduced mHTT protein in both cortex and striatum, and improved motor symptoms in behavioral assays -- a single study spanning binding assay, cellular, and whole-animal transgenic HD-model evidence tiers.",
        "evidence_tier": "animal",
        "relevance": 9,
        "note": "Carried forward from h153's own tracker rationale, not independently re-confirmed against the primary source (PMC9668931) this run -- no PubMed/PMC access from this cloud sandbox.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "R6/2 transgenic mouse model validity for HD motor-phenotype and mHTT-burden pharmacology",
        "authors": "named in h153 tracker rationale as the in vivo model used",
        "year": None,
        "journal": "standard HD field model, not independently re-verified this run",
        "key_finding": "R6/2 is a widely used, aggressive transgenic HD mouse model with an early, robust motor phenotype -- the same in vivo model used to validate h148 (Necrostatin-1/RIPK1) in this backlog sweep, giving GLYN122's in vivo claim a comparable model-validity baseline to that experiment's strongest evidence point.",
        "evidence_tier": "animal",
        "relevance": 6,
        "note": "Model-choice context, not an independent data point on GLYN122 itself.",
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

# Composite score components, derived independently this run from h153's own
# tracker rationale (genuine, non-fallback score of 58, with a stale
# experiment_script pointer this run also fixes directly in
# data/hypotheses_tracker.json) under the same 0.40/0.35/0.25
# Evidence/Feasibility/Novelty weighting used across Experiments #146-#161.
#
# Evidence scores solidly: a single study, but one spanning binding assay,
# cellular, and whole-animal R6/2 transgenic HD-model tiers together --
# comparable in kind (though from one paper, not two independent groups) to
# h148's strongest-evidence-in-sweep R6/2 rescue. Capped because no
# independent replication exists (single academic paper, 2022, no follow-up
# publication or trial identified), and no PK/BBB-penetrance data is
# reported beyond "CNS-active in R6/2 mice" -- a functional readout, not a
# measured brain-exposure value.
#
# Feasibility scores low-moderate: GLYN122 is a drug-like small molecule
# (MW ~380 Da) already demonstrated active in a whole-animal HD model, a
# meaningfully more advanced feasibility profile than h183's to-be-designed
# peptide (h183 scored 34) -- but it has no named clinical or preclinical
# development program, no toxicology or ADME data, and no company or
# investor has taken it forward since the 2022 publication, far below
# h087 (already Phase 2, scored feasibility 72) or h149 (an FDA-approved
# repurposed drug).
#
# Novelty scores high: confirmed the tracker's only mechanism combining
# direct mHTT polyQ surface binding with coupled autophagy induction in one
# molecule, distinct from every ASO/RNAi/splice-modifier lowering strategy,
# every other aggregation-inhibitor chemotype, and every upstream-only
# autophagy inducer already tracked.
EVIDENCE_SCORE = 68
FEASIBILITY_SCORE = 40
NOVELTY_SCORE = 70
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
        "# Experiment #162: GLYN122 Gets Its Own Standalone Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "h153 (GLYN122) was added to `data/hypotheses_tracker.json` with a "
        "genuine, non-fallback tracker score of 58 and a detailed "
        "rationale citing Galyan et al., *Scientific Reports* 2022 -- but "
        "its own `experiment_script` field points to "
        "`src/run_experiment_9_glyn122_polyq_binder.py`, a file that does "
        "not exist anywhere in this repository, and no report or results "
        "file was ever produced. Experiment #140's own docstring "
        "explicitly named this \"h153's stale script pointer\" as "
        "something \"flagged in prior runs without being claimed as this "
        "run's fix.\" Multiple independent coverage scans by earlier runs "
        "(the \"h001-h182 with gaps\" scan methodology recorded repeatedly "
        "in `data/loop_log.md`) confirmed across many cycles that h153 had "
        "no dedicated experiment script or report, yet it was never fixed "
        "before this run.",
        "",
        "This run independently confirmed the gap with a direct string-"
        "match audit: of all 178 tracked hypothesis IDs, only four -- "
        "h017, h024, h085, h153 -- do not appear anywhere in any "
        "`data/experiment_*_report.md` or `data/experiment_*_results.json` "
        "file. h017 and h024 predate this loop's per-hypothesis "
        "ID-tagging convention and are already covered narratively by "
        "early paper-analysis experiments (#1-#11). h085 already has a "
        "complete tracker entry with a real `scores`/`evidence_for`/"
        "`evidence_against` list (added on a separate, still-open "
        "`claude/vibrant-rubin-*` branch). h153 alone has an explicitly "
        "self-flagged stale script pointer and zero produced output -- "
        "the clearest remaining gap, and the one this run claims.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, PMC, ClinicalTrials.gov, HDBuzz, or Open Targets access "
        "this run (outbound HTTPS to all four confirmed 403 at the proxy, "
        "the same constraint reconfirmed in every run since #104) — every "
        "citation below is carried forward verbatim from h153's own "
        "tracker rationale, not independently re-confirmed against the "
        "primary source (PMC9668931) this run.",
        "",
        "## Mechanism",
        "",
        "GLYN122 was discovered by an in-silico fragment scan across the "
        "full surface of the mHTT polyQ expansion, predicting four hit "
        "fragments; two rounds of structural analog testing narrowed "
        "these to GLYN122 as the lead compound. In vitro, GLYN122 binds "
        "mHTT polyQ directly in an affinity assay, reduces mHTT protein "
        "levels, and upregulates an autophagy gene panel in "
        "mHTT-expressing striatal neurons. In vivo, in R6/2 transgenic HD "
        "mice, GLYN122 reduces mHTT protein in both cortex and striatum "
        "and improves motor symptoms in behavioral assays. The proposed "
        "mechanism is dual-action: GLYN122 both tags mHTT at the protein "
        "level via direct surface binding and independently triggers "
        "autophagy induction, potentially amplifying mHTT clearance "
        "beyond what either mechanism alone would achieve -- a modality "
        "distinct from gene silencing, RNA splicing modification, "
        "antibody-based clearance, or autophagy induction alone.",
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
        "\"GLYN122\", \"Galyan\", \"fragment scanning\", \"polyQ surface\", "
        "and the source paper's PMC/DOI identifiers (\"9668931\", "
        "\"21900-2\") — no matches. No additional corroborating or "
        "contradicting HD-specific evidence exists in the local corpus "
        "beyond the source paper itself.",
        "",
        "## Relationship to other tracked mHTT-directed hypotheses",
        "",
        "h153 is confirmed the tracker's only mechanism combining direct "
        "mHTT polyQ surface binding with a coupled, secondary autophagy-"
        "induction effect in one small molecule. It is complementary "
        "rather than redundant with three adjacent hypothesis classes: "
        "the mRNA/protein-lowering strategies h014, h032, h056, h084, and "
        "h087 act upstream of the protein's folded structure (ASO, RNAi, "
        "or splice-mediated), while h153 engages the folded polyQ "
        "expansion itself; the aggregation-inhibitor chemotypes h009 and "
        "h080 block mHTT multimerization through different binding modes "
        "without a demonstrated autophagy-induction effect; the "
        "autophagy-inducing hypotheses h002, h003, h053, h061, h099, "
        "h150, and h151 act on upstream pathway nodes (GSK-3beta, "
        "mTOR/AMPK, mitophagy, WASH/retromer, TRPML1, p75NTR "
        "respectively) without directly engaging mHTT.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +18: A single study spans binding-assay, cellular, and "
        "whole-animal R6/2 transgenic HD-model evidence together -- "
        "in vivo mHTT reduction in both cortex and striatum plus a "
        "measured motor-symptom improvement, a comparably strong tier to "
        "this sweep's strongest entry (h148's R6/2 rescue).",
        "- -10: No independent replication exists — a single 2022 academic "
        "paper with no follow-up publication identified, and no measured "
        "PK/BBB-penetrance value beyond the functional \"CNS-active in "
        "R6/2 mice\" readout.",
        "- +8: Already a drug-like small molecule (MW ~380 Da) demonstrated "
        "active in a whole-animal HD model — a meaningfully more advanced "
        "starting point than a to-be-engineered biologic or peptide.",
        "- -20: No named clinical or preclinical development program, no "
        "toxicology or ADME dataset, and no company or investor has taken "
        "this compound forward publicly since its 2022 publication — the "
        "earliest post-discovery stage, well below h087 (already Phase 2) "
        "or h149 (FDA-approved repurposing).",
        "- Novelty scored at 70: confirmed the tracker's only mechanism "
        "combining direct polyQ surface binding with coupled autophagy "
        "induction in one molecule, distinct from every lowering, "
        "aggregation-inhibitor, and upstream-autophagy-inducer strategy "
        "already tracked.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, PMC, ClinicalTrials.gov, HDBuzz, or "
        "Open Targets access this run (same constraint as every "
        "experiment since #104) — every claim above is carried forward "
        "from h153's own tracker rationale, not independently "
        "re-confirmed against the primary source (PMC9668931) this run.",
        "- GLYN122's evidence base rests on a single 2022 paper; no "
        "independent replication, follow-up study, or named development "
        "program was identified.",
        "- \"CNS-active in R6/2 mice\" is a functional descriptor carried "
        "from the tracker rationale, not a measured brain-to-plasma "
        "exposure ratio or other quantitative PK value.",
        "- No human data, toxicology dataset, or medicinal-chemistry "
        "optimization beyond the original fragment-to-lead campaign is "
        "reported for GLYN122.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "h153 closes the stale-script-pointer gap Experiment #140 named "
        "but deferred (a genuine tracker score of 58 with a "
        "`experiment_script` field pointing to a file that never existed) "
        "with a proper standalone, itemized composite score and literature "
        "review. It is the tracker's only mechanism directly binding the "
        "mHTT polyQ surface while also inducing autophagy in the same "
        "molecule, backed by real R6/2 in vivo data -- but its total "
        "absence of any post-2022 development program keeps it below "
        "this sweep's clinically advanced entries (h087, h148, h149) on "
        "feasibility alone.",
        "",
        "Recommended next steps:",
        "1. Independently verify PMC9668931's in vivo dosing regimen, "
        "route of administration, and any reported brain-exposure data "
        "once literature access is restored.",
        "2. Look for independent replication of GLYN122's R6/2 rescue, or "
        "any successor compound from the same fragment-scanning campaign, "
        "since none was identified in this run's local corpus.",
        "3. If replication holds, the next translational gap is "
        "toxicology and ADME data — nothing beyond the original discovery "
        "paper has been reported.",
        "4. Track whether any company or academic group has advanced "
        "GLYN122 or a structural analog since 2022, since none was found "
        "as of this report.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 162,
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
            "h153 (GLYN122), a long-standing tracker entry (genuine score "
            "58) whose experiment_script field pointed to a nonexistent "
            "file across many prior coverage-scan cycles (self-flagged in "
            "Experiment #140 as deferred, not fixed). Backed by "
            "a single study spanning binding-assay, cellular, and R6/2 "
            "in vivo evidence tiers, but capped on feasibility by the "
            "total absence of any named development program since its "
            "2022 publication."
        ),
    }

    with open("../data/experiment_162_glyn122_mhtt_polyq_h153_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_162_glyn122_mhtt_polyq_h153_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #162 complete. Composite score: {score}/100")
    print("Report -> data/experiment_162_glyn122_mhtt_polyq_h153_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
