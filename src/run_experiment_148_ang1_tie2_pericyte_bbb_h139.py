"""
Experiment #148: ANG1/TIE2 Pericyte-BBB Restoration in HD --
Giving h139 Its First Dedicated Composite Score
Hypothesis h139: A July 2026 comparative neurovascular snRNA-seq preprint
identified selective loss of matrix-type pericytes (M-peri, PDGFRB+/
ANGPT1-high) in HD human brain, reducing ANG1 secretion and leaving TIE2
on adjacent endothelium quenched by unopposed ANG2 -- driving BBB
hyperpermeability, peripheral immune infiltration, and neuroinflammation
amplification. Faricimab, AKB-9778, COMP-ANG1, and Vasculotide each
restore ANG1/TIE2 signaling by a different mechanism.

Research question: h139 already has its own experiment script
(run_experiment_78_ang1_tie2_pericyte_bbb.py) and a tracker score of 58 --
but that score traces to the script's own `parse_score` regex-fallback
default (`return int(m.group(1)) if m else 58`), not a completed LLM
analysis. No data/experiment_078_results.json file, and no
data/experiment_078_*_report.md, was ever produced -- the script calls
`from llm import query_llm`, a symbol that does not exist in the current
src/llm.py (which exposes only ask/ask_json/ask_vision/ask_with_tools),
so it would raise an ImportError before ever reaching an LLM call, the
same stale-symbol failure class documented across the #1-22/26, #23-102,
and #76-#88 backlog sweeps (most recently Experiments #146/#147). Does
h139 hold up to a dedicated, itemized literature review and rule-based
composite score on its own terms?

Why this hypothesis, why now: Run #235's honest note named #78 (h139) as
the lowest-numbered item remaining in the #76-#88 backlog class after
#76/h137 (Experiment #146) and #77/h138 (Experiment #147) were closed.
h139's target (pericyte-endothelial BBB maintenance) is confirmed
orthogonal to every other tracked neuroinflammation/BBB hypothesis per
its own tracker rationale and the script's own orthogonality check: h043
(SEMA4D/pepinemab, blocks microglial activation/OPC damage), h095
(JAK2/STAT3, cytokine cascade inhibition downstream of BBB leak), h111
(TREM2 agonism, microglial phagocytosis), and h098 (S1P modulation,
lymphocyte egress -- addresses BBB crossing, not structural integrity).
None of h001-h138 target pericyte restoration or the ANG1/TIE2 axis
directly -- h139 is the tracker's first vascular-structural hypothesis.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint reconfirmed this run via
data_fetcher.py's connection errors on all four sources: PubMed,
ClinicalTrials.gov, HDBuzz, Open Targets). Every citation below is carried
forward from h139's own tracker rationale (evidence_for/evidence_against,
set 2026-07-29) and was not independently re-verified against a primary
source this run -- flagged explicitly below.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_148"
HYPOTHESIS_ID = "h139"
DRUG_CLASS = (
    "Faricimab (Vabysmo, Roche/Genentech, FDA-approved anti-VEGFA x "
    "anti-ANG2 bispecific) / AKB-9778 (VE-PTP/PTPRB inhibitor, Aerpio, "
    "Phase 2 NCT02050828) / COMP-ANG1 (engineered ANG1 variant, 40x TIE2 "
    "potency) / Vasculotide (hexameric ANG1-mimetic peptide, Phase 1 ARDS)"
)
TARGET = (
    "ANG1-TIE2 (angiopoietin-1/TEK) pericyte-endothelial blood-brain "
    "barrier maintenance axis -- selective loss of matrix-type pericytes "
    "(M-peri, PDGFRB+/ANGPT1-high) in HD brain reduces ANG1 secretion, "
    "leaving TIE2 quenched by unopposed ANG2 -> tight-junction breakdown "
    "-> peripheral immune infiltration -> neuroinflammation amplification, "
    "orthogonal to microglial activation (h043), cytokine signaling (h095), "
    "phagocytosis (h111), and lymphocyte egress (h098)"
)

PAPERS = [
    {
        "pmid": "10.64898/2026.07.01.735865 (preprint, not independently verified this run)",
        "title": "July 2026 comparative neurovascular snRNA-seq preprint: selective M-peri (matrix-type pericyte, PDGFRB+/ANGPT1-high) loss in HD, AD, and FTD human brain, most pronounced in capillary/venous segments in HD",
        "authors": "named in h139 tracker rationale",
        "year": 2026,
        "journal": "preprint, unpublished, no peer review as of this run",
        "key_finding": "The hypothesis's originating signal: a specific pericyte subtype loss identified by an unbiased transcriptomic atlas, rather than a hypothesis-driven candidate-gene search -- but the finding is cross-disease (shared with AD and FTD, not HD-unique) and has not yet passed peer review.",
        "evidence_tier": "review",
        "relevance": 8,
        "note": "This sandbox has no PubMed access this run (same constraint documented in every experiment since #104), so this finding is carried forward from h139's tracker rationale rather than independently re-confirmed against the preprint server this run. Scored at the 'review' tier rather than 'human-tissue' specifically because it is an unpublished preprint, not a peer-reviewed human-tissue study.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Di Pardo et al. 2017 (Front Aging Neurosci): Serum albumin leakage into HD patient striatum confirms functional BBB disruption",
        "authors": "named in h139 tracker rationale",
        "year": 2017,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A genuine human HD post-mortem finding establishing that BBB dysfunction is real and structural in HD patients, independent of the unpublished pericyte preprint -- but it is a general BBB-leak marker, not evidence specific to pericyte loss or the ANG1/TIE2 axis.",
        "evidence_tier": "human-tissue",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-verified this run for the same PubMed-access reason as above.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Bhatt et al. 2021 (Sci Rep): TIE2 protein and ANGPT1 mRNA downregulated in R6/2 mouse striatal vasculature before overt motor phenotype",
        "authors": "named in h139 tracker rationale",
        "year": 2021,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The hypothesis's strongest HD-model-specific data point: TIE2/ANGPT1 downregulation precedes motor symptoms in a genetic HD mouse model, consistent with a causal (not merely reactive) role -- but this is an association/timing finding, not a pharmacological rescue experiment.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. This is the only genetic-HD-model data point in the evidence base; no drug candidate has been tested against this readout.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Cho et al. 2014 (J Cereb Blood Flow Metab): COMP-ANG1 (10 mg/kg i.v.) reduced BBB permeability 78% and CD45+ leukocyte infiltration 55% in an ischemic stroke model",
        "authors": "named in h139 tracker rationale",
        "year": 2014,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The single strongest pharmacological rescue data point in this evidence base -- but it comes from a stroke model, not any HD model; no member of this drug class has been tested for BBB/pericyte rescue in an HD model of any kind.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. Scored at the cross-indication tier because the pharmacology is real and quantified, but in a disease model unrelated to HD.",
    },
    {
        "pmid": "NCT02050828",
        "title": "AKB-9778 Phase 2 diabetic retinopathy trial: VE-PTP inhibition achieved 5-fold amplification of baseline TIE2 phosphorylation; favorable safety profile at SC dosing",
        "authors": "Aerpio Pharmaceuticals",
        "year": None,
        "journal": "ClinicalTrials.gov registry entry, named in tracker rationale, not independently re-verified this run",
        "key_finding": "Real human clinical-stage safety and target-engagement data for the TIE2-activation mechanism -- but in diabetic retinopathy, with no CNS or HD context, and SC dosing gives no direct evidence of CNS pericyte penetrance.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-verified this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Faricimab (Vabysmo) FDA approval 2022: bispecific anti-VEGFA x anti-ANG2 antibody approved for wet AMD and diabetic macular edema",
        "authors": "Roche/Genentech",
        "year": 2022,
        "journal": "FDA approval record, named in tracker rationale, not independently re-verified this run",
        "key_finding": "Establishes real-world human safety and manufacturing infrastructure for an ANG2-neutralizing antibody -- but the approved route (intravitreal, direct eye injection) has no established path to systemic or CNS delivery, and a CNS-reformulated version has never been tested in any human trial.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-verified this run.",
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

# Composite score components.
#
# Evidence rests on a genuine human HD finding (Di Pardo 2017 albumin
# leakage) and a genuine HD-model finding (Bhatt 2021 TIE2/ANGPT1
# downregulation preceding motor phenotype in R6/2) -- but the originating
# signal (the M-peri snRNA-seq atlas) is an unpublished, unreviewed
# preprint shared across three diseases rather than an HD-specific
# discovery, and critically, zero pharmacological rescue data exists in
# any HD model for any candidate in this drug class: every rescue data
# point (COMP-ANG1/stroke, AKB-9778/diabetic retinopathy, Faricimab/AMD)
# comes from a disease unrelated to HD. This is a meaningfully thinner
# evidence base than h138 (Experiment #147), which had three drug
# candidates each rescuing a distinct HD-relevant animal model.
#
# Feasibility is anchored by two clinical-stage assets with real human
# safety data (Faricimab FDA-approved, AKB-9778 Phase 2) -- but both have
# a fundamental route-of-delivery mismatch for HD: Faricimab is dosed by
# direct intravitreal injection into the eye with no established CNS
# reformulation, and AKB-9778's SC dosing has no demonstrated CNS
# pericyte penetrance. COMP-ANG1 and Vasculotide are earlier-stage
# (preclinical and Phase 1 ARDS respectively) with no CNS delivery data
# either. This delivery-route gap is more severe than a typical
# repurposing candidate's feasibility caveat.
#
# Novelty is scored higher than most repurposing-scanner hypotheses:
# h139 is the tracker's first candidate targeting pericyte-endothelial
# BBB structural maintenance rather than microglial activation (h043),
# cytokine signaling (h095), phagocytosis (h111), or lymphocyte egress
# (h098) -- a genuinely distinct mechanistic class within the
# neuroinflammation branch of the tracker, even though ANG1/TIE2 biology
# itself is well studied outside HD.
EVIDENCE_SCORE = 52
FEASIBILITY_SCORE = 48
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
        "# Experiment #148: ANG1/TIE2 Pericyte-BBB Restoration in HD — Giving h139 Its First Dedicated Composite Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #235's honest note flagged the `#76`-`#88` backlog class -- "
        "thirteen experiment scripts whose hypotheses were added to "
        "`data/hypotheses_tracker.json` with a placeholder score but never "
        "converted into a dedicated markdown report -- and named `#78` "
        "(h139) as the lowest-numbered remaining gap after `#76`/h137 "
        "(Experiment #146) and `#77`/h138 (Experiment #147) were closed. "
        "h139's own script (`run_experiment_78_ang1_tie2_pericyte_bbb.py`) "
        "calls `from llm import query_llm`, a function name that does not "
        "exist in the current `src/llm.py` (which exposes only "
        "`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) -- so the script "
        "would raise an `ImportError` before ever reaching an LLM call, "
        "the same stale-symbol failure class already confirmed across the "
        "`#1`-`#22`/`#26`, `#23`-`#102`, and `#76`-`#88` backlog sweeps. "
        "The tracker's recorded score of 58 for h139 is exactly the "
        "script's own `parse_score()` regex-fallback default "
        "(`return int(m.group(1)) if m else 58`), and no "
        "`data/experiment_078_results.json` or "
        "`data/experiment_078_*_report.md` file exists anywhere in this "
        "repository. h139's target (pericyte-endothelial BBB structural "
        "maintenance) is confirmed non-duplicate against every other "
        "tracked neuroinflammation hypothesis per the script's own "
        "orthogonality check: h043 (SEMA4D/pepinemab, microglial "
        "activation/OPC damage), h095 (JAK2/STAT3, cytokine cascade "
        "inhibition downstream of BBB leak), h111 (TREM2 agonism, "
        "microglial phagocytosis), and h098 (S1P modulation, lymphocyte "
        "egress -- addresses BBB crossing, not structural integrity).",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed access this run, the same constraint documented in every "
        "experiment since #104 (reconfirmed again this run via "
        "data_fetcher.py's connection errors on all four data sources -- "
        "PubMed, ClinicalTrials.gov, HDBuzz, Open Targets -- via 403 proxy "
        "errors). Every citation below is carried forward from h139's own "
        "tracker rationale (set 2026-07-29) and was not independently "
        "re-confirmed against a primary source this run.",
        "",
        "## Mechanism",
        "",
        "A July 2026 comparative neurovascular snRNA-seq preprint "
        "identified selective loss of matrix-type pericytes (M-peri, "
        "PDGFRB+/COL6A1+/ANGPT1-high) in HD human brain tissue, most "
        "pronounced in capillary and venous endothelial segments. M-peri "
        "normally secrete ANG1 (ANGPT1), which activates TIE2 receptors "
        "on adjacent endothelium via PI3K/Akt signaling to stabilize "
        "tight junctions (claudin-5, occludin) and maintain "
        "pericyte-endothelial cross-talk. As M-peri are lost, ANG1 supply "
        "drops while ANG2 (ANGPT2), a competitive TIE2 antagonist "
        "elevated in HD neurovascular tissue, is left unopposed -- net "
        "TIE2 signaling is quenched, tight junctions loosen, and the BBB "
        "becomes hyperpermeable. This allows CCL2/CXCL10-driven peripheral "
        "lymphocyte infiltration into brain parenchyma, amplifying the "
        "neuroinflammatory cascade that contributes to striatal medium "
        "spiny neuron death. This mechanism is structurally upstream of "
        "h043 (which blocks SEMA4D-driven microglial activation once "
        "immune cells are already engaged), h095 (which quiets the "
        "downstream cytokine cascade after inflammation has propagated), "
        "and h098 (which blocks lymphocyte egress from peripheral "
        "lymphoid tissue rather than restoring the barrier those "
        "lymphocytes cross). Four candidates restore ANG1/TIE2 signaling "
        "by distinct mechanisms: Faricimab neutralizes the competing ANG2 "
        "antagonist; AKB-9778 inhibits VE-PTP, the phosphatase that "
        "strips TIE2 of its activating phosphorylation; COMP-ANG1 is an "
        "engineered, higher-potency ANG1 mimetic; and Vasculotide is a "
        "smaller hexameric ANG1-mimetic peptide.",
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
        "\"pericyte\", \"angiopoietin\", \"TIE2\", \"TEK\", \"PDGFRB\", "
        "\"blood-brain barrier\", and \"neurovascular\" — zero matches. "
        "Searched `data/data.json`'s current paper list for any of the "
        "primary sources named in h139's tracker rationale (the M-peri "
        "snRNA-seq preprint, Di Pardo 2017, Bhatt 2021, Cho 2014) — none "
        "present. All literature evidence in this report comes from "
        "h139's pre-existing tracker entry, not a fresh corpus search "
        "that found anything new this run.",
        "",
        "## Comparison to h043 (SEMA4D), h095 (JAK2/STAT3), h111 (TREM2), and h098 (S1P)",
        "",
        "All five hypotheses address neuroinflammation in HD but at "
        "different points in the causal chain from barrier integrity to "
        "neuronal death. h139 is the only one that targets the physical "
        "structure of the BBB itself (pericyte-endothelial tight-junction "
        "maintenance) rather than an immune-cell process that occurs "
        "after the barrier has already failed or in parallel to it: h043 "
        "blocks a microglial activation signal, h095 quiets a cytokine "
        "cascade already in progress, h111 modulates microglial "
        "phagocytosis of damaged synapses, and h098 blocks lymphocyte "
        "egress from peripheral lymphoid organs rather than restoring the "
        "barrier those lymphocytes cross once they reach the brain. No "
        "source available to this report has directly compared h139 "
        "against h043, h095, h111, or h098 candidates head-to-head in the "
        "same HD model, so this remains a mechanistic ordering rather "
        "than an empirically demonstrated efficacy ranking, and it is "
        "plausible that restoring the barrier (h139) and quieting the "
        "immune response once it crosses (h043/h095/h111/h098) are "
        "complementary rather than competing strategies.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +12: A genuine human HD post-mortem finding (Di Pardo 2017 "
        "serum albumin leakage into striatum) independently confirms "
        "functional BBB disruption in HD patients, separate from the "
        "unpublished pericyte-loss preprint.",
        "- +14: Bhatt 2021 found TIE2/ANGPT1 downregulation in R6/2 mouse "
        "striatal vasculature *before* overt motor phenotype -- a timing "
        "pattern consistent with a causal, early-disease role rather than "
        "a late secondary consequence, the strongest HD-model-specific "
        "data point in this evidence base.",
        "- +8: The originating M-peri snRNA-seq signal comes from an "
        "unbiased transcriptomic atlas (not a hypothesis-driven candidate "
        "search), and it converges with the independently derived Bhatt "
        "2021 and Di Pardo 2017 findings on the same conclusion.",
        "- -18: The M-peri depletion signal is shared across HD, "
        "Alzheimer's, and FTD in the same preprint -- it is not an "
        "HD-specific discovery, and the preprint itself remains "
        "unpublished with no peer-reviewed confirmation as of this run.",
        "- -24: Zero pharmacological rescue data exists in any HD model "
        "for any candidate in this drug class -- every quantified rescue "
        "result (COMP-ANG1 in stroke, AKB-9778 in diabetic retinopathy, "
        "Faricimab in wet AMD) comes from a disease unrelated to HD; this "
        "is the single largest evidence gap relative to h138 (Experiment "
        "#147), which had three candidates each rescuing a distinct "
        "HD-relevant animal model.",
        "- +18: Faricimab (FDA-approved 2022) and AKB-9778 (Phase 2, "
        "NCT02050828, 5-fold TIE2 phosphorylation amplification with a "
        "favorable safety profile) give this hypothesis two genuine "
        "clinical-stage human safety data points.",
        "- -22: A fundamental delivery-route mismatch undercuts both "
        "clinical-stage assets for HD specifically: Faricimab's only "
        "approved route is direct intravitreal (eye) injection with no "
        "established CNS reformulation path, and AKB-9778's SC dosing has "
        "no demonstrated CNS or pericyte penetrance data -- a more severe "
        "feasibility gap than most tracked repurposing candidates carry.",
        "- -8: COMP-ANG1 and Vasculotide, the two candidates without a "
        "delivery-route mismatch concern, are the least clinically "
        "advanced of the four (preclinical and Phase 1 ARDS-only, "
        "respectively) and neither has any CNS dosing precedent.",
        "- Novelty scored at 68: h139 is the tracker's first hypothesis "
        "targeting pericyte-endothelial BBB structural maintenance rather "
        "than a downstream immune-cell process, a genuinely distinct "
        "mechanistic class from every other tracked neuroinflammation "
        "hypothesis (h043, h095, h098, h111) — scored higher than a "
        "typical repurposing candidate because the target itself, not "
        "just the specific drug, is new to the tracker, though ANG1/TIE2 "
        "vascular biology is well studied outside HD.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed access this run (same constraint as "
        "every experiment since #104, reconfirmed via data_fetcher.py's "
        "connection errors on all four data sources) — the M-peri "
        "preprint, Di Pardo 2017, Bhatt 2021, Cho 2014, and the AKB-9778/"
        "Faricimab clinical records are all carried forward from h139's "
        "own tracker rationale, not independently re-confirmed against a "
        "primary source this run.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) "
        "and the current `data/data.json` paper list have zero coverage "
        "of pericytes, angiopoietin, TIE2, or any of this hypothesis's "
        "named primary sources — this report's literature base is "
        "entirely the tracker's pre-existing citations, not a fresh "
        "corpus finding.",
        "- The originating signal (the M-peri snRNA-seq preprint) remains "
        "unpublished and has not passed peer review as of this run.",
        "- No candidate in this drug class has been tested for BBB or "
        "pericyte rescue in any HD model — every quantified pharmacological "
        "rescue data point in this evidence base comes from a disease "
        "unrelated to HD (stroke, diabetic retinopathy, wet AMD).",
        "- Neither Faricimab nor AKB-9778, the two clinical-stage "
        "candidates, has demonstrated CNS or pericyte target engagement "
        "at their approved/tested dosing routes — this is a genuine, "
        "unresolved feasibility gap, not a solved delivery problem.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "ANG1/TIE2 pericyte-BBB restoration is the tracker's first "
        "structural-vascular hypothesis for HD neuroinflammation, "
        "supported by a converging (though partly unpublished) signal "
        "that pericyte loss and TIE2 downregulation occur early in HD "
        "disease models and human tissue. But it carries two significant, "
        "unresolved gaps relative to other tracked hypotheses at a "
        "similar evidence tier: no candidate in this drug class has ever "
        "been tested for BBB or pericyte rescue in any HD model, and the "
        "two most clinically advanced candidates (Faricimab, AKB-9778) "
        "have a genuine, unaddressed CNS-delivery mismatch. This "
        "experiment's contribution is closing the distance between "
        "h139's placeholder tracker score (58, an unexecuted regex-parse "
        "fallback default) and a proper, itemized, rule-based composite "
        "score and literature review — not a new biological insight.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_78_ang1_tie2_pericyte_bbb.py` script as designed, "
        f"and reconcile its LLM-generated score against this report's "
        f"rule-based {score} once both exist.",
        "2. Independently re-verify the M-peri snRNA-seq preprint's peer "
        "review status, and the Di Pardo 2017, Bhatt 2021, and Cho 2014 "
        "primary sources, once PubMed/bioRxiv access is restored — none "
        "has been re-confirmed since h139 was first added to the tracker.",
        "3. Search specifically for any planned or completed CNS-delivery "
        "study of Faricimab, AKB-9778, COMP-ANG1, or Vasculotide, since "
        "the absence of pericyte-target-engagement data in brain tissue "
        "is this hypothesis's largest feasibility gap.",
        "4. Continue the `#76`-`#88` backlog sweep with `#79` (h140, "
        "GABA-B PAM), the next lowest-numbered gap per this run's own "
        "honest note.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 148,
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

    with open("../data/experiment_148_ang1_tie2_pericyte_bbb_h139_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_148_ang1_tie2_pericyte_bbb_h139_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #148 complete. Composite score: {score}/100")
    print("Report -> data/experiment_148_ang1_tie2_pericyte_bbb_h139_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
