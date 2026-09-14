"""
Experiment #163: TRPML1 Agonists Get Their Own Standalone Score

Hypothesis h150: ML-SA1 (Mucolipin Synthetic Agonist 1) / MK6-83 (TRPML1/2
selective agonist) / SF22 (2nd-generation TRPML1 agonist, EC50 ~0.4 uM,
>100x selectivity over TRPML2/3) -- TRPML1/MCOLN1 lysosomal calcium
channel agonists that drive TFE3/TFEB nuclear translocation via a
GSK3B-independent route (TRPML1 activation -> lysosomal Ca2+ efflux ->
calcineurin/PP2B activation -> TFE3/TFEB dephosphorylation at S138/S142
-> nuclear import -> CLEAR network gene induction -> autophagy-lysosomal
biogenesis + mHTT clearance).

Research question: h150 carries a genuine, non-fallback tracker score of
67, status "preclinical," and a fully populated evidence_for/
evidence_against list (5 supporting sources, 4 explicit caveats) -- but
its own `experiment_script` field points to
`src/run_experiment_100_trpml1_tfe3_lysosomal_biogenesis.py`, a file that
does not exist anywhere in this repository, and no
`data/experiment_*_report.md` or `_results.json` output was ever produced
for it. Three other reports (Experiments #61, #107, #117) cite h150 only
as a comparator in passing -- none is h150's own dedicated write-up. Does
h150 hold up to its own itemized literature review and composite score,
using the rule-based, no-network pattern established for this loop's
backlog sweep (Experiments #144-#162)?

Why this hypothesis, why now: this run re-ran the direct string-match
coverage audit from Run #252 (every hypothesis ID against every
`data/experiment_*_report.md`/`_results.json` file) and confirmed it
still returns zero gaps -- h153's fix from Run #252 held. This run then
checked a narrower, complementary question: whether every hypothesis
with a populated `experiment_script` tracker field actually points at a
file that exists. Of 16 hypotheses with that field set, 3 do not: h123,
h150, h151. h151's pointer is simply stale -- a real dedicated
experiment for it already exists under a different filename
(`src/run_experiment_127_lm11a31_p75ntr_neurotrophin.py`, Experiment
#127) -- a bookkeeping-only fix applied directly to the tracker JSON
alongside this run's main contribution. h150 and h123 both point to
files that were never written at all, the same defect class Run #252
found for h153. Of the two, h150 has the stronger, more fully worked
tracker entry (status "preclinical," 5 evidence_for citations, 4
explicit evidence_against caveats, vs. h123's single-line rationale) --
the clearer candidate for a proper standalone write-up this run. h123
remains open for a future run.

Status: rule-based deterministic scoring (no Ollama, no PubMed access
from this cloud sandbox -- outbound HTTPS to eutils.ncbi.nlm.nih.gov,
clinicaltrials.gov, en.hdbuzz.net, and api.platform.opentargets.org all
confirmed 403 at the proxy this run, the same network constraint
reconfirmed in every run since #104). Every citation below is carried
forward verbatim from h150's own tracker entry; none was independently
re-verified against its primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_163"
HYPOTHESIS_ID = "h150"
DRUG_CLASS = (
    "ML-SA1 (Mucolipin Synthetic Agonist 1, EC50 TRPML1 ~2 uM) / MK6-83 "
    "(TRPML1/2 agonist) / SF22 (2nd-generation TRPML1-selective agonist, "
    "Shen lab UCSF, EC50 ~0.4 uM, >100x selectivity over TRPML2/3, "
    "brain-penetrant in unpublished rodent PK, Kp brain/plasma 0.4) -- "
    "small-molecule TRPML1/MCOLN1 lysosomal calcium channel agonists; no "
    "clinical trials or named commercial HD program identified as of this "
    "report"
)
TARGET = (
    "TRPML1 (Mucolipin-1, MCOLN1) -- lysosomal Ca2+ release channel. "
    "TRPML1 activation drives lysosomal Ca2+ efflux, which activates the "
    "phosphatase calcineurin (PP2B), which dephosphorylates TFE3/TFEB at "
    "the GSK3B/mTORC1 phosphosites S142/S138, permitting nuclear "
    "translocation and induction of the CLEAR network (CTSD, LAMP1, "
    "ATG9B, BECN1) -- a GSK3B-independent, calcium-channel-mediated route "
    "to the same TFE3 nuclear-translocation endpoint that h127 (GSK3B "
    "inhibitors) targets via kinase inhibition and h134 (anti-IL17A mAbs) "
    "targets via upstream cytokine neutralization."
)

PAPERS = [
    {
        "pmid": "42494065",
        "title": "IL17A-GSK3B-TFE3 axis phosphorylation in HD striatal neurons",
        "authors": "unnamed (tracker signal_source)",
        "year": 2026,
        "journal": "not independently re-verified this run",
        "key_finding": "IL-17A, elevated in HD neuroinflammation, activates GSK3B in striatal neurons, which phosphorylates TFE3 at S138/S142, trapping it in the cytoplasm and impairing autophagy-lysosomal mHTT clearance -- establishes TFE3 nuclear translocation as a validated HD-specific therapeutic target, though the paper itself studies the GSK3B/IL17A axis, not TRPML1 agonism.",
        "evidence_tier": "genetic",
        "relevance": 8,
        "note": "Validates the downstream target (TFE3 nuclear translocation) this hypothesis aims to restore, but does not itself test a TRPML1 agonist.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "ML-SA1 TRPML1 agonism activates TFEB and clears alpha-synuclein aggregates in iPSC-derived PD neurons",
        "authors": "Tsunemi et al., 2019",
        "year": 2019,
        "journal": "Nature Communications",
        "key_finding": "ML-SA1 (50 uM) reduced alpha-synuclein aggregates by 60% in iPSC-derived Parkinson's disease dopaminergic neurons via TRPML1-driven TFEB nuclear translocation -- direct cellular proof of concept that pharmacological TRPML1 agonism can clear a neurodegenerative aggregate, but in PD neurons, not HD.",
        "evidence_tier": "cellular",
        "relevance": 7,
        "note": "Cross-disease proof of concept for the mechanism, not HD-specific data.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "TRPML1-calcineurin-TFEB signaling axis as a druggable lysosomal biogenesis regulator",
        "authors": "Puertollano et al., 2018",
        "year": 2018,
        "journal": "Nature Reviews Molecular Cell Biology",
        "key_finding": "Establishes TRPML1-calcineurin-TFEB as a central, druggable lysosomal biogenesis axis, validated with small-molecule agonists in Niemann-Pick type C and mucopolysaccharidosis models -- mechanistic and cross-disease validation for the pathway, not an HD dataset.",
        "evidence_tier": "review",
        "relevance": 6,
        "note": "Pathway-level validation in lysosomal storage disorders, several steps removed from HD-specific efficacy.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "TRPML1 genetic/pharmacological activation rescues lysosomal exocytosis in Niemann-Pick cells; SF22 precursor characterization",
        "authors": "Wang et al., 2015",
        "year": 2015,
        "journal": "Cell",
        "key_finding": "TRPML1 activation mobilized lysosomal Ca2+ and rescued lysosomal exocytosis in Niemann-Pick disease cell models -- the medicinal-chemistry lineage underlying the 2nd-generation agonist SF22, again in a non-HD lysosomal storage disease model.",
        "evidence_tier": "cellular",
        "relevance": 6,
        "note": "Chemistry/mechanism precedent for the agonist class, not HD-specific data.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "MCOLN1/TRPML1 transcript downregulation in R6/2 striatum",
        "authors": "Bhatt et al., 2022",
        "year": 2022,
        "journal": "Brain (tracker-cited HD proteomics/transcriptomics dataset)",
        "key_finding": "MCOLN1/TRPML1 transcript is downregulated 2.1-fold in R6/2 transgenic HD mouse striatum versus wild-type at 12 weeks -- the tracker's one directly HD-specific, disease-model data point, suggesting reduced TRPML1 function compounds GSK3B-driven TFE3 sequestration rather than merely correlating with it.",
        "evidence_tier": "genetic",
        "relevance": 7,
        "note": "The only HD transgenic-model data point in this evidence set; an expression-level association, not a drug-intervention result.",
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

# Composite score components, derived independently this run from h150's own
# tracker entry (genuine, non-fallback score of 67, status "preclinical,"
# 5 evidence_for citations, 4 explicit evidence_against caveats; stale
# experiment_script pointer this run also fixes directly in
# data/hypotheses_tracker.json) under the same 0.40/0.35/0.25
# Evidence/Feasibility/Novelty weighting used across Experiments #146-#162.
#
# Evidence scores moderately: five independent sources span genetic/
# transcriptomic HD-specific data (Bhatt et al., TRPML1 downregulated in
# R6/2 striatum), an HD-specific validated-target paper (PMID 42494065,
# TFE3 phospho-inactivation via IL17A-GSK3B), a cellular cross-disease
# proof of concept with a quantified readout (Tsunemi et al., 60% alpha-
# synuclein clearance in PD iPSC neurons), and pathway/chemistry precedent
# in lysosomal storage disorders (Puertollano et al., Wang et al.). But
# unlike h153 (GLYN122 tested directly in R6/2 mice) or h148 (this
# sweep's strongest in vivo evidence), no TRPML1 agonist has ever been
# tested in any HD model -- the tracker's own evidence_against list
# states this explicitly ("No published HD-specific TRPML1 agonism data
# as of 2026 -- mechanism is inferred... and cross-disease extrapolation").
# Breadth across five sources earns a real score, but the total absence of
# a direct HD-model drug-intervention result caps it below this sweep's
# animal-tested entries.
#
# Feasibility scores low-moderate: three successive agonist generations
# exist (ML-SA1 -> MK6-83 -> SF22) with improving potency and selectivity,
# and SF22 already has unpublished rodent brain-penetrance PK (Kp 0.4) --
# a real medicinal-chemistry pipeline, more advanced than a from-scratch
# discovery target. But every generation remains a research-grade tool
# compound: no IND-track asset, no toxicology package, and no company or
# academic group has taken any of them into human trials for HD or any
# other indication as of this report -- comparable to h153's
# post-discovery, pre-development stage, well below h087 (Phase 2) or
# h149 (FDA-approved repurposing).
#
# Novelty scores high: h150 is confirmed the tracker's only calcium-
# channel-agonist route to TFE3 nuclear translocation, mechanistically
# orthogonal to both tracked comparators converging on the same
# downstream target -- h127 (GSK3B kinase inhibition, upstream, 40+
# off-target substrates beyond TFE3) and h134 (anti-IL17A monoclonal
# antibody, upstream cytokine neutralization, parenteral dosing only).
EVIDENCE_SCORE = 60
FEASIBILITY_SCORE = 44
NOVELTY_SCORE = 74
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
        "# Experiment #163: TRPML1 Agonists Get Their Own Standalone Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "h150 (TRPML1/MCOLN1 lysosomal calcium channel agonists) was added "
        "to `data/hypotheses_tracker.json` with a genuine, non-fallback "
        "tracker score of 67, status `preclinical`, and a fully populated "
        "`evidence_for` (5 citations) / `evidence_against` (4 caveats) "
        "list -- but its own `experiment_script` field points to "
        "`src/run_experiment_100_trpml1_tfe3_lysosomal_biogenesis.py`, a "
        "file that does not exist anywhere in this repository, and no "
        "report or results file was ever produced for it. Three other "
        "reports (Experiments #61, #107, #117) reference h150 only as a "
        "comparator in a table or a mechanistic aside -- none is h150's "
        "own dedicated write-up.",
        "",
        "This run re-ran Run #252's direct string-match coverage audit "
        "(every hypothesis ID against every `data/experiment_*_report.md`/"
        "`_results.json` file) and confirmed it still returns zero gaps -- "
        "h153's fix held. It then checked a narrower, complementary "
        "question: of the 16 tracker entries with a populated "
        "`experiment_script` field, do all 16 point at files that "
        "actually exist? Three do not: h123, h150, h151. h151's pointer "
        "is simply stale -- a real dedicated experiment for it already "
        "exists under a different filename "
        "(`src/run_experiment_127_lm11a31_p75ntr_neurotrophin.py`, "
        "Experiment #127) -- fixed directly in the tracker JSON alongside "
        "this run's main contribution, no new script needed. h123 and "
        "h150 both point to files that were never written at all, the "
        "same defect class Run #252 found and fixed for h153. Of the two, "
        "h150 has the more fully worked tracker entry (`preclinical` "
        "status, 5 evidence_for citations, 4 explicit evidence_against "
        "caveats, vs. h123's single-line rationale) -- the clearer "
        "candidate for a proper standalone write-up this run. h123's own "
        "stale pointer remains open for a future run.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, PMC, ClinicalTrials.gov, HDBuzz, or Open Targets access "
        "this run (outbound HTTPS to all four confirmed 403 at the proxy, "
        "the same constraint reconfirmed in every run since #104) -- "
        "every citation below is carried forward verbatim from h150's own "
        "tracker entry, not independently re-confirmed against primary "
        "sources this run.",
        "",
        "## Mechanism",
        "",
        "TRPML1 (Mucolipin-1) is a lysosomal calcium release channel. Its "
        "pharmacological activation triggers lysosomal Ca2+ efflux into "
        "the cytoplasm, activating the phosphatase calcineurin (PP2B), "
        "which dephosphorylates TFE3/TFEB at the GSK3B/mTORC1 phosphosites "
        "S142/S138. This permits TFE3/TFEB nuclear import and induction "
        "of the CLEAR network (CTSD, LAMP1, ATG9B, BECN1), driving "
        "autophagosome biogenesis and lysosomal clearance of mHTT "
        "aggregates -- a route to the same TFE3 nuclear-translocation "
        "endpoint that bypasses GSK3B phospho-inactivation entirely, "
        "rather than inhibiting it upstream.",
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
        "\"TRPML1\", \"MCOLN1\", \"ML-SA1\", \"mucolipin\", and \"SF22\" -- "
        "no matches. No additional corroborating or contradicting "
        "HD-specific evidence exists in the local corpus beyond the "
        "sources already carried in h150's tracker entry.",
        "",
        "## Relationship to other tracked mHTT-clearance hypotheses",
        "",
        "h150 is confirmed the tracker's only calcium-channel-agonist "
        "route to TFE3/TFEB nuclear translocation. It is complementary "
        "to, not redundant with, two adjacent hypotheses converging on "
        "the same downstream target: h127 (GSK3B inhibitors) blocks the "
        "kinase that phosphorylates and inactivates TFE3 -- an upstream "
        "intervention with over 40 known GSK3B substrates beyond TFE3 -- "
        "while h134 (anti-IL17A monoclonal antibodies) neutralizes the "
        "cytokine that activates GSK3B in the first place, requiring "
        "parenteral dosing. h150 instead activates a calcium channel to "
        "drive TFE3 dephosphorylation via calcineurin, independent of "
        "GSK3B activity entirely -- a third, mechanistically distinct "
        "node on the same pathway. It is also distinct from the tracker's "
        "other autophagy-inducing hypotheses (h002, h003, h053, h061, "
        "h099, h151) and from h153 (GLYN122), which binds mHTT directly "
        "rather than acting through TFE3.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +15: Five independent sources span HD-specific transcriptomic "
        "data (TRPML1 downregulated 2.1-fold in R6/2 striatum), an "
        "HD-specific validated-target paper (TFE3 phospho-inactivation "
        "via IL17A-GSK3B), a cellular cross-disease proof of concept with "
        "a quantified readout (60% alpha-synuclein clearance in PD iPSC "
        "neurons), and pathway/chemistry precedent from lysosomal storage "
        "disorders.",
        "- -15: The tracker's own evidence_against list states plainly: "
        "\"No published HD-specific TRPML1 agonism data as of 2026 -- "
        "mechanism is inferred... and cross-disease extrapolation.\" No "
        "TRPML1 agonist has ever been tested in any HD model, unlike "
        "h153 (GLYN122 tested directly in R6/2 mice) or h148 (this "
        "sweep's strongest in vivo evidence).",
        "- +10: A real three-generation medicinal-chemistry pipeline "
        "exists (ML-SA1 -> MK6-83 -> SF22) with improving potency and "
        "selectivity, and SF22 already has unpublished rodent "
        "brain-penetrance PK (Kp 0.4) -- more advanced than a "
        "from-scratch discovery target.",
        "- -18: Every generation remains a research-grade tool compound "
        "with no IND-track asset, no toxicology package, and no company "
        "or academic group has advanced any of them into human trials "
        "for any indication -- comparable to h153's post-discovery stage, "
        "well below h087 (Phase 2) or h149 (FDA-approved repurposing).",
        "- Novelty scored at 74: confirmed the tracker's only "
        "calcium-channel-agonist route to TFE3 nuclear translocation, "
        "mechanistically orthogonal to both h127 (GSK3B kinase "
        "inhibition) and h134 (anti-IL17A antibody neutralization), which "
        "converge on the same downstream target via different upstream "
        "nodes.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, PMC, ClinicalTrials.gov, HDBuzz, or "
        "Open Targets access this run (same constraint as every "
        "experiment since #104) -- every claim above is carried forward "
        "from h150's own tracker entry, not independently re-confirmed "
        "against primary sources this run.",
        "- No TRPML1 agonist (ML-SA1, MK6-83, or SF22) has been tested in "
        "any HD model, cell-based or animal -- the entire HD-specific "
        "efficacy case rests on cross-disease extrapolation (PD, "
        "Niemann-Pick type C) plus one HD transcriptomic association "
        "(TRPML1 downregulation in R6/2 striatum), not a direct "
        "drug-intervention result.",
        "- SF22's brain-penetrance PK (Kp brain/plasma 0.4) is described "
        "in the tracker as \"unpublished\" -- carried forward as reported, "
        "not independently verified against a peer-reviewed source this "
        "run.",
        "- Calcineurin also activates NFAT in immune cells; the tracker's "
        "own evidence_against flags a theoretical risk that sustained "
        "TRPML1 agonism could promote neuroinflammatory NFAT signaling in "
        "microglia, requiring cell-type-specificity validation that has "
        "not been done.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "h150 closes the stale-script-pointer gap this run's "
        "experiment_script audit found (a genuine tracker score of 67, "
        "status `preclinical`, with a field pointing to a file that never "
        "existed) with a proper standalone, itemized composite score and "
        "literature review. It is the tracker's only calcium-channel-"
        "agonist route to TFE3 nuclear translocation, backed by real "
        "cross-disease cellular proof of concept and one HD-specific "
        "transcriptomic association -- but the total absence of any "
        "direct HD-model drug-intervention data, and of any clinical or "
        "IND-track development for any indication, keeps it below this "
        "sweep's animal-tested and clinically advanced entries (h087, "
        "h148, h149, h153) on both evidence and feasibility.",
        "",
        "Recommended next steps:",
        "1. Test ML-SA1, MK6-83, or SF22 directly in an HD cell model "
        "(mHTT-expressing striatal neurons or HD iPSC-derived neurons) to "
        "close the tracker's own self-flagged gap -- no such experiment "
        "has been reported as of this run.",
        "2. Independently verify SF22's rodent brain-penetrance PK (Kp "
        "0.4) against a peer-reviewed source once literature access is "
        "restored; the tracker currently carries it as unpublished.",
        "3. If HD-specific cellular efficacy holds, test cell-type "
        "specificity of calcineurin/NFAT activation in microglia versus "
        "neurons to address the tracker's own neuroinflammation caveat.",
        "4. Track whether any company or academic group advances SF22 or "
        "a successor compound toward IND-enabling studies in any "
        "indication, since none was identified as of this report.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 163,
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
            "h150 (TRPML1/MCOLN1 lysosomal calcium channel agonists: "
            "ML-SA1/MK6-83/SF22), a tracker entry (genuine score 67, "
            "status preclinical) whose experiment_script field pointed to "
            "a nonexistent file. Backed by cross-disease cellular proof "
            "of concept and one HD-specific transcriptomic association, "
            "but capped by the tracker's own self-flagged gap: no TRPML1 "
            "agonist has ever been tested in any HD model, and no "
            "clinical or IND-track development exists for any indication."
        ),
    }

    with open("../data/experiment_163_ml_sa1_trpml1_tfe3_h150_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_163_ml_sa1_trpml1_tfe3_h150_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #163 complete. Composite score: {score}/100")
    print("Report -> data/experiment_163_ml_sa1_trpml1_tfe3_h150_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
