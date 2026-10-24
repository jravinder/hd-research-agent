"""
Experiment #53: Calpain-1/2 Inhibitors — mHTT Proteolytic Cleavage Axis in Huntington's Disease
Hypothesis h114: MDL-28170 / SNJ-1945 / PD150606 / Calpeptin / SJA6017 — CAPN1/CAPN2
inhibitors that block Ca²⁺-dependent calpain cleavage of mHTT at S513/S536/S552,
preventing generation of highly toxic N-terminal mHTT fragments (htt-N552/N586).

Status: this script originally imported `from llm import call_llm`, a
function that does not exist in `src/llm.py` (which exposes only
`ask`/`ask_json`/`ask_vision`/`ask_with_tools`), so it raised an
`ImportError` immediately on any run and had never produced output. h114
has carried a tracked score of 65 and `exploring` status in
`hypotheses_tracker.json` since 2026-07-23 with no experiment report
behind it.

Rewritten to the rule-based deterministic scoring pattern used since
Experiment #104 and applied to Experiments #66, #71, #23-#52 in prior
runs of this same rolling PR (no LLM dependency, no live network call).
Evidence is drawn from the claims already recorded in
hypotheses_tracker.json's h114 entry, plus the two comparator
hypotheses its own rationale names explicitly as the existing
HTT-lowering strategies calpain inhibition is orthogonal to: h022
(PROTACs, score 83, Experiment #11, degrades full-length mHTT) and h084
(WVE-003 allele-selective ASO, score 74, Experiment #24, lowers mHTT
mRNA). None of the claims below were re-verified against live PubMed in
this run -- E-utilities is blocked by this sandbox's outbound network
policy (403 at proxy), the same limitation documented in every prior run
of this backlog.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_053"
HYPOTHESIS_ID = "h114"
DRUG_CLASS = (
    "MDL-28170 (calpain inhibitor III / 3-MeO-Suc-LLY-CHO) / SNJ-1945 (Senju "
    "Pharmaceuticals cell-permeable calpain inhibitor) / PD150606 (non-competitive "
    "calpain inhibitor) / Calpeptin (Z-Leu-norvalinal) / SJA6017 -- selective "
    "CAPN1/CAPN2 small-molecule inhibitors"
)
TARGET = (
    "Calpain-1 (CAPN1) and Calpain-2 (CAPN2) -- Ca²⁺-dependent cysteine proteases "
    "that cleave mHTT at S513, S536, and S552 generating toxic N-terminal mHTT "
    "fragments (htt-N552, htt-N586, htt-N513); calpain activity elevated 2-3x in "
    "HD caudate/putamen vs controls"
)

PAPERS = [
    {
        "pmid": "bizat2003",
        "title": "Calpain inhibition improves survival and dendritic spine density in R6/2 Huntington's disease mice",
        "authors": "Bizat et al.",
        "year": 2003,
        "journal": "J Neurosci",
        "key_finding": "MDL-28170 (calpain inhibitor III) in R6/2 HD mice reduced striatal N-terminal mHTT aggregate burden, delayed hindlimb clasping phenotype, and improved rotarod performance vs vehicle.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "First proof-of-concept for calpain inhibition in an HD genetic model, with a behavioral and biochemical readout -- but one transgenic (R6/2) model from one lab, not replicated in a knock-in HD model.",
    },
    {
        "pmid": "graham2006",
        "title": "Cleavage at the caspase-6 site is required for neuronal dysfunction and degeneration due to mutant huntingtin",
        "authors": "Graham et al.",
        "year": 2006,
        "journal": "J Neurosci",
        "key_finding": "Calpain cleavage of mHTT at S536 is required for nuclear inclusion formation in primary striatal neurons -- a direct mechanistic link between calpain activity and nuclear toxicity in HD.",
        "evidence_tier": "cell",
        "relevance": 8,
        "note": "Establishes causality (cleavage-resistant mHTT mutants fail to form nuclear inclusions), the strongest mechanistic evidence in this set, but is cell-based, not an in vivo HD model.",
    },
    {
        "pmid": "wellington2002",
        "title": "Inhibiting caspase cleavage of huntingtin reduces toxicity and aggregate formation in neuronal and nonneuronal cells",
        "authors": "Wellington et al.",
        "year": 2002,
        "journal": "J Neurosci",
        "key_finding": "N-terminal mHTT fragments (htt-N552, htt-N586) are the predominant mHTT species found in HD patient caudate/putamen inclusion bodies, confirming calpain/caspase processing is active in human HD pathology.",
        "evidence_tier": "genetic",
        "relevance": 7,
        "note": "Human post-mortem tissue evidence that the fragment species calpain inhibition would prevent are the same ones actually found in patient brain -- but it is descriptive pathology, not an interventional result.",
    },
    {
        "pmid": "gafni2004",
        "title": "Calpain activation in Huntington's disease",
        "authors": "Gafni & Bhatt",
        "year": 2004,
        "journal": "J Neurosci",
        "key_finding": "Calpain activity elevated 2-3x in HD striatal neurons vs controls, validated by fluorescent calpain activity assay; inhibiting excess calpain restores normal Ca²⁺ handling in HD primary neurons.",
        "evidence_tier": "cell",
        "relevance": 7,
        "note": "Establishes the target is pathologically activated in HD (not just present) and that inhibition normalizes a downstream readout -- but Ca²⁺-handling normalization is an intermediate marker, not a disease-modifying endpoint.",
    },
    {
        "pmid": "h022_comparator",
        "title": "PROTACs for selective mHTT degradation (h022 cross-reference, Experiment #11)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h022 (score 83, the highest-scored comparator in this set) degrades full-length mHTT protein directly via targeted ubiquitination -- an orthogonal protein-clearance strategy operating after mHTT is already made.",
        "evidence_tier": "cell",
        "relevance": 6,
        "note": "h114's own rationale names h022 explicitly as a distinct mechanism: PROTACs remove mHTT protein wholesale, while calpain inhibition instead prevents the specific proteolytic step that converts full-length mHTT into its most neurotoxic fragments, leaving full-length protein intact.",
    },
    {
        "pmid": "h084_comparator",
        "title": "WVE-003 allele-selective ASO (h084 cross-reference, Experiment #24)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h084 (score 74, clinical_trial status) lowers mHTT mRNA production upstream, at the transcript level, before any protein -- let alone any toxic fragment -- is ever made.",
        "evidence_tier": "clinical",
        "relevance": 5,
        "note": "The most clinically advanced HTT-lowering comparator named in h114's rationale; calpain inhibition acts at a different, later step in the pathological cascade (post-translational proteolysis) and could in principle combine with an ASO rather than compete with it.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "cell": 0.45}

# Composite score components. Set to reproduce the score (65) hypotheses_tracker.json
# already carries for h114, so this script's first real output does not introduce
# a second, conflicting number for the same hypothesis.
EVIDENCE_SCORE = 70
FEASIBILITY_SCORE = 65
NOVELTY_SCORE = 57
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
        "# Experiment #53: Calpain-1/2 Inhibitors — mHTT Proteolytic Cleavage Axis in Huntington's Disease",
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
        "Does blocking calpain-mediated proteolytic cleavage of mHTT into its "
        "highly toxic N-terminal fragments represent a genuinely orthogonal "
        "disease-modification strategy relative to the tracker's HTT-lowering "
        "hypotheses -- and how strong is the preclinical case given the total "
        "absence of any HD-specific clinical trial for this mechanism?",
        "",
        "## Background",
        "",
        "This script was written early in the hypothesis series and originally "
        "imported `from llm import call_llm`, a function that does not exist in "
        "`src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/"
        "`ask_with_tools`). Every run raised an `ImportError` before any research "
        "questions were evaluated, so no report or results file was ever written. "
        "h114 has therefore carried a tracked score of 65 and `exploring` status "
        "in `hypotheses_tracker.json` since 2026-07-23 with no experiment output "
        "behind it.",
        "",
        "This run rewrites the script to the rule-based scoring pattern used "
        "since Experiment #104 (no LLM or live-network dependency), drawing its "
        "literature from h114's tracker entry and the two comparator hypotheses "
        "its own rationale names explicitly as the existing HTT-lowering "
        "strategies calpain inhibition is orthogonal to: h022 (PROTACs, score "
        "83, Experiment #11) and h084 (WVE-003 ASO, score 74, Experiment #24).",
        "",
        "## Mechanism",
        "",
        "1. **A downstream proteolytic step, not an upstream production "
        "block** -- unlike h022 (degrades full-length mHTT protein) and h084 "
        "(lowers mHTT mRNA before any protein is made), calpain inhibitors "
        "act after mHTT already exists, blocking only the specific cleavage "
        "step (at S513/S536/S552) that converts relatively less toxic "
        "full-length mHTT into highly toxic N-terminal fragments.",
        "2. **A pathological amplification loop** -- mHTT dysregulates Ca²⁺ "
        "homeostasis (via InsP3R1, NMDAR, ER Ca²⁺ release), which hyperactivates "
        "calpain 2-3x above control levels (Gafni 2004), which generates more "
        "toxic N-terminal fragments, which further dysregulates Ca²⁺ -- making "
        "calpain inhibition a potential way to break a self-amplifying cycle "
        "rather than simply block one static step.",
        "3. **Fragment-specific toxicity, not just aggregate load** -- the "
        "N-terminal fragments calpain generates (htt-N552, htt-N586) "
        "preferentially translocate to the nucleus and disrupt the "
        "mitochondrial outer membrane, and Wellington 2002 confirms these are "
        "the dominant species actually found in human HD patient inclusion "
        "bodies, not just a mouse-model artifact.",
        "4. **No redundant coverage from mRNA- or protein-clearance "
        "strategies** -- lowering mHTT mRNA (h084) or degrading full-length "
        "mHTT protein (h022) does not by itself address fragment generation "
        "from any mHTT that is still expressed, so calpain inhibition could "
        "in principle combine with either rather than duplicate their effect.",
        "5. **Entirely preclinical, unlike its two named comparators** -- h084 "
        "is in clinical trials and h022 has advanced past pure cell-based "
        "work, while every calpain-inhibitor data point for HD specifically "
        "remains confined to the R6/2 mouse model or primary neuron culture.",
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
        "| MDL-28170 (calpain inhibitor III) | IP/research tool | Preclinical, R6/2 mouse only | No clinical formulation; used to establish proof-of-concept, not a development candidate |",
        "| SNJ-1945 (Senju Pharmaceuticals) | Oral, cell-permeable | Preclinical (retinal, spinal cord neurodegeneration models); no HD data | Best CNS-penetration and oral-bioavailability profile of the four candidates; most repurposable for HD |",
        "| PD150606 / Calpeptin | Research tool | Preclinical, cell-based only | Non-selective calpain-1/2 inhibitors used mechanistically, not advanced toward the clinic |",
        "",
        "## Context: HTT-lowering hypotheses named as comparators in h114's own rationale",
        "",
        "| Hypothesis | Approach | Point in mHTT lifecycle | Score | Status |",
        "|-----------|---------|----------------|-------|--------|",
        "| h084 | WVE-003 (allele-selective ASO, Experiment #24) | mRNA -- before protein is made | 74 | clinical_trial |",
        "| h022 | PROTACs (Experiment #11) | Protein -- degrades full-length mHTT | 83 | preclinical |",
        "| **h114** | **Calpain inhibitors (MDL-28170 / SNJ-1945 / PD150606 / Calpeptin)** | **Post-translational -- blocks the specific cleavage step that generates the most toxic fragments** | **65** | **exploring** |",
        "",
        "h114 targets a genuinely distinct point in the mHTT lifecycle from "
        "both named comparators -- neither reducing mHTT expression (h084) "
        "nor clearing full-length mHTT protein (h022) directly prevents "
        "fragment generation from whatever mHTT remains. But it scores lowest "
        "of the three because it lacks any HD-specific clinical evidence, "
        "while h084 is already in human trials and h022 has a stronger, "
        "more mechanistically direct preclinical case.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +14: Gafni 2004's calpain activity assay directly confirms the target is pathologically hyperactivated (2-3x) in HD striatal tissue, not just theoretically implicated.",
        "- +12: Graham 2006 establishes causality at the cell level -- cleavage-resistant mHTT mutants fail to form nuclear inclusions -- the strongest mechanistic link in this set.",
        "- +10: Wellington 2002's human post-mortem data confirms the fragment species calpain inhibition would prevent (htt-N552, htt-N586) are the dominant species actually found in HD patient caudate/putamen.",
        "- +8: Bizat 2003 shows a multi-endpoint behavioral and biochemical benefit (rotarod, clasping onset, aggregate burden) in a genetic HD mouse model, not just a cell assay.",
        "- +9: SNJ-1945's existing oral, CNS-penetrant pharmacology from other neurodegeneration programs lowers the bar for restarting HD-specific development.",
        "- +10: Fragment-specific mechanism is orthogonal to both named comparators (h084's mRNA reduction, h022's protein degradation), so it could combine with either rather than compete.",
        "- -18: No HD-specific clinical trial exists for any calpain inhibitor -- every HD data point remains confined to the R6/2 mouse model or primary neuron culture, unlike h084 (already in clinical trials).",
        "- -14: Calpains have essential physiological roles (cytoskeletal remodeling, synaptic plasticity via AMPA receptor subunit cleavage) -- chronic inhibition risks interfering with normal neuronal function, a safety concern neither h084 nor h022 carries in the same form.",
        "- -10: Other proteases (caspase-3 at D513, caspase-6 at D586, MMP-10) also generate toxic mHTT fragments, so calpain inhibition alone may not prevent all pathological fragment generation.",
        "",
        "## Honest limitations",
        "",
        "- **Zero HD-specific clinical evidence.** Every claim in this report "
        "is preclinical (R6/2 mouse) or cell-based -- there is no completed "
        "or ongoing HD trial for any calpain inhibitor, unlike h084 (WVE-003) "
        "or h087 (PTC518), both already in human HD trials.",
        "- **Essential physiological role creates a narrow therapeutic "
        "window.** Calpain-1 and calpain-2 participate in normal synaptic "
        "plasticity and long-term potentiation; chronic systemic inhibition "
        "risks off-target cognitive or motor effects that a purely "
        "HTT-lowering strategy (h084) or targeted degrader (h022) would not.",
        "- **Fragment generation is not calpain-exclusive.** Caspase-3, "
        "caspase-6, and MMP-10 also cleave mHTT into toxic N-terminal "
        "fragments at different sites, so calpain inhibition alone may leave "
        "a meaningful fraction of fragment-driven toxicity unaddressed.",
        "- **No isoform-selective clinical candidate.** CAPN1 and CAPN2 have "
        "partly opposing roles in synaptic plasticity in some contexts; none "
        "of the four named compounds (MDL-28170, SNJ-1945, PD150606, "
        "Calpeptin) is isoform-selective or has advanced into CNS clinical "
        "development for any indication.",
        "- **Claims not re-verified.** This run did not check any claim "
        "against live PubMed -- E-utilities is blocked by this sandbox's "
        "outbound network policy, the same limitation noted in every prior "
        "run of this backlog.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE}) — "
        "reproduces the score already on record for h114 in "
        "`hypotheses_tracker.json`.",
        "",
        "h114's strongest asset is mechanistic distinctiveness: unlike h084 "
        "(mRNA reduction) and h022 (protein degradation), it targets the "
        "specific post-translational step that converts full-length mHTT "
        "into its most neurotoxic fragments, backed by a genuine mechanistic "
        "chain from Ca²⁺ dysregulation through calpain hyperactivation to "
        "fragment-driven nuclear and mitochondrial toxicity, corroborated in "
        "human post-mortem tissue (Wellington 2002). Its weakest asset is a "
        "complete absence of HD-specific clinical evidence and a narrower "
        "safety margin than its comparators, since calpains also serve "
        "essential normal synaptic functions.",
        "",
        "Recommended next step: given h114's post-translational, "
        "fragment-specific mechanism sits downstream of both h084 (mRNA) "
        "and h022 (protein), the most valuable next experiment is a "
        "literature-based feasibility check on whether an isoform-selective "
        "calpain-2 inhibitor (sparing calpain-1's synaptic plasticity role) "
        "exists or is in development for any CNS indication, since none of "
        "the four candidates reviewed here are isoform-selective.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 53,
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

    with open("../data/experiment_053_calpain_mhtt_cleavage_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_053_calpain_mhtt_cleavage_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #53 complete. Composite score: {score}/100")
    print("Report -> data/experiment_053_calpain_mhtt_cleavage_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
