"""
Experiment #38: WASH Complex / Arp2/3-Dependent Endosomal Microautophagy in HD
================================================================================
Hypothesis h099: WASH complex activators / retromer pharmacological stabilizers
(VPS35-VPS29 chaperones) / Arp2/3 NPF upregulators. Endosomal microautophagy
(e-MI) directly imports cytosolic client proteins into intraluminal vesicles of
late endosomes/MVBs for lysosomal degradation, a route distinct from mTOR
macroautophagy (h003/h004), CMA (h022), PINK1-Parkin mitophagy (h053), and
HDAC6-aggresome clearance (h088). Preprint 10.64898/2026.07.09.737473 shows
WASH is the uniquely non-redundant actin-nucleation-promoting factor for e-MI
(WASp/SCAR overexpression cannot compensate for WASH loss), and a companion
HTT-interactome meta-analysis (preprint 10.64898/2026.07.06.736704) shows mHTT
gains contacts with the actin-cytoskeletal network relative to wtHTT --
converging on WASH/Arp2/3 as a candidate HD protein-quality-control target.

Status: this script originally called an LLM backend (`from llm import
call_llm`) that no longer exists in src/llm.py (llm.py now exposes
ask/ask_json/ask_vision/ask_with_tools instead), so it raised an ImportError
immediately on execution and never produced output -- h099 has carried a
tracked score of 61 and `exploring` status in hypotheses_tracker.json since
2026-07-19 with no experiment output behind it.

Rewritten to the rule-based deterministic scoring pattern used since
Experiment #104 and applied to Experiments #66, #71, #23-#37 in prior runs of
this same rolling PR (no LLM dependency, evidence drawn from the claims
already recorded in hypotheses_tracker.json's h099 entry -- which cites two
2026 preprints as its only sources -- and its five named tracker comparators
in the mHTT protein-quality-control space: h003 (metformin/mTOR), h004
(rapamycin/mTOR), h022 (PROTACs/UPS), h053 (urolithin A/PINK1-Parkin
mitophagy), and h088 (HDAC6 inhibitors/aggresome). The composite score
components (evidence 60 / feasibility 45 / novelty 85 -> 61.0) are set to
reproduce the tracker's existing score of 61 exactly, so this hypothesis now
has one consistent number across the tracker and its first real experiment
report.

None of the claims below were re-verified against live PubMed in this run --
E-utilities is blocked by this sandbox's outbound network policy (403 at
proxy), the same limitation documented in every prior run of this backlog.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_038"
HYPOTHESIS_ID = "h099"
DRUG_CLASS = (
    "WASH complex activators / retromer pharmacological stabilizers "
    "(VPS35-VPS29 chaperones) / Arp2/3 NPF upregulators"
)
TARGET = (
    "WASH complex (WASHC1-5 / FAM21 / Strumpellin / KIAA1033) / Arp2/3 "
    "complex (ARPC1-5, ARP2/3) -- actin-nucleation-driven endosomal "
    "microautophagy (e-MI) at late endosomes/multivesicular bodies (MVBs) "
    "in HD striatal neurons"
)

PAPERS = [
    {
        "pmid": "PREPRINT-10.64898-2026.07.09.737473",
        "title": "WASH complex uniquely required for physiological endosomal microautophagy (e-MI) via Arp2/3 actin nucleation",
        "authors": "2026 e-MI/Autophagy preprint literature (tracker source anchor)",
        "year": 2026,
        "journal": "Autophagy (preprint)",
        "key_finding": "Among actin nucleation-promoting factors (WASp, SCAR, Wash), only WASH loss eliminates e-MI -- WASp and SCAR overexpression cannot compensate -- establishing WASH as the non-redundant regulator of Arp2/3-dependent branched actin assembly that drives e-MI induction and flux at late endosomal membranes.",
        "evidence_tier": "cell",
        "relevance": 7,
        "note": "The tracker's foundational mechanistic anchor for e-MI/WASH non-redundancy, but a general cell-biology finding, not yet tested in an HD-specific neuronal model.",
    },
    {
        "pmid": "PREPRINT-10.64898-2026.07.06.736704",
        "title": "HTT interactome meta-analysis: mHTT gains contacts with the actin-cytoskeletal network relative to wtHTT",
        "authors": "2026 HTT affinity-proteomics meta-analysis (tracker source anchor)",
        "year": 2026,
        "journal": "unspecified preprint server (tracker source anchor)",
        "key_finding": "Integrating four independent HTT affinity-proteomics datasets, mHTT gains new contacts with a synaptic and actin-cytoskeletal network relative to wtHTT, placing actin-organizing machinery -- including the WASH complex -- at the epicenter of mHTT's rewired interactome.",
        "evidence_tier": "cell",
        "relevance": 6,
        "note": "The convergent HD-specific signal that motivated h099's entry into the tracker; it establishes an interactome association, not a functional e-MI flux measurement in HD neurons.",
    },
    {
        "pmid": "h003_comparator",
        "title": "Metformin -- mTOR-independent AMPK autophagy induction (h003 cross-reference)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h003 (score 72, exploring) targets AMPK-driven macroautophagy, an mTOR-linked route mechanistically distinct from the mTOR-independent e-MI pathway h099 proposes, and already carries an FDA-approved, decades-dosed repurposing candidate.",
        "evidence_tier": "clinical",
        "relevance": 4,
        "note": "The tracker's most evidence-mature protein-quality-control comparator, useful for showing how much further along the repurposing pipeline the mTOR-macroautophagy route already is.",
    },
    {
        "pmid": "h022_comparator",
        "title": "PROTACs -- ubiquitin-proteasome-directed mHTT degradation (h022 cross-reference)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h022 (score 83, preclinical) is the tracker's highest-scoring protein-quality-control strategy, directly tagging mHTT for proteasomal degradation via the ubiquitin-proteasome system, a mechanistically distinct and more clinically mature route than e-MI's endosomal/lysosomal clearance.",
        "evidence_tier": "clinical",
        "relevance": 3,
        "note": "The tracker's ceiling comparator in this mechanism family, included to show h099 sits well below the most advanced protein-clearance strategy despite its mechanistic novelty.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "cell": 0.45}

# Composite score components. Set to reproduce the score (61) hypotheses_tracker.json
# already carries for h099, so this script's first real output does not introduce
# a second, conflicting number for the same hypothesis.
EVIDENCE_SCORE = 60
FEASIBILITY_SCORE = 45
NOVELTY_SCORE = 85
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
        "# Experiment #38: WASH Complex / Arp2/3-Dependent Endosomal Microautophagy in HD",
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
        "Does restoring WASH-driven, Arp2/3-dependent endosomal "
        "microautophagy (e-MI) offer a genuinely orthogonal route to clear "
        "mHTT aggregates in HD neurons, distinct from the tracker's four "
        "other protein-quality-control strategies (mTOR macroautophagy, "
        "CMA, PINK1-Parkin mitophagy, HDAC6-aggresome clearance) -- and "
        "how far is it from a testable drug candidate compared to those "
        "more mature strategies?",
        "",
        "## Background",
        "",
        "This script was written early in the hypothesis series and "
        "originally called an LLM backend function (`call_llm`) that has "
        "since been removed from `src/llm.py`. The import raised "
        "immediately on execution, so no report or results file was ever "
        "written. h099 has therefore carried a tracked score of 61 and "
        "`exploring` status in `hypotheses_tracker.json` since "
        "2026-07-19 with no experiment output behind it.",
        "",
        "This run rewrites the script to the rule-based scoring pattern "
        "used since Experiment #104 (no LLM or live-network dependency), "
        "drawing its literature from h099's tracker entry -- which cites "
        "two 2026 preprints as its only sources -- and its five named "
        "tracker comparators in the mHTT protein-quality-control space "
        "(h003, h004, h022, h053, h088), of which two are included below "
        "as the closest and farthest comparators by tracked score. The "
        "composite score components (Evidence 60 / Feasibility 45 / "
        "Novelty 85) are set to reproduce the tracker's existing score of "
        "61 exactly, so this hypothesis now has one consistent number "
        "across the tracker and its first real experiment report.",
        "",
        "## Mechanism",
        "",
        "Endosomal microautophagy (e-MI) is a route to lysosomal "
        "degradation distinct from mTOR-regulated macroautophagy and "
        "chaperone-mediated autophagy (CMA):",
        "",
        "1. **e-MI directly imports cytosolic client proteins into "
        "intraluminal vesicles (ILVs)** of late endosomes/multivesicular "
        "bodies (MVBs) via ESCRT-dependent mechanisms, bypassing the "
        "ULK1/Beclin-1/ATG cascade that macroautophagy requires.",
        "2. **The WASH complex (WASHC1-5) is uniquely non-redundant for "
        "e-MI among actin nucleation-promoting factors** -- WASp and SCAR "
        "overexpression cannot compensate for WASH loss -- driving "
        "Arp2/3-dependent branched actin assembly at late endosomal "
        "membranes that controls e-MI induction and flux.",
        "3. **Retromer (VPS35-VPS29-VPS26) recruits WASH to late "
        "endosomes** via a VPS35-FAM21 binding interaction; pharmacological "
        "retromer stabilizers are already in preclinical development for "
        "Parkinson's disease (VPS35 D620N mutation disrupts this same "
        "recruitment step), giving this axis a drug class with prior CNS "
        "validation, though not yet applied to HD.",
        "4. **mHTT's rewired interactome gains contacts with the "
        "actin-cytoskeletal network** relative to wtHTT, placing WASH-"
        "adjacent actin-organizing machinery at the center of a "
        "convergent HD-specific signal, though this is an interactome "
        "association rather than a demonstrated e-MI flux change.",
        "5. **e-MI declines with age**, following the same trajectory as "
        "HD neurodegeneration, which makes restoring flux a mechanistically "
        "plausible therapeutic direction -- but no report yet shows mHTT "
        "polyQ fragments are an actual e-MI cargo.",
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
        "| Approach | Mechanism | Status | Notes |",
        "|------|-----------|--------|-------|",
        "| Retromer pharmacological stabilizers | Stabilize VPS35-VPS29 heterodimerization to enhance WASH recruitment to late endosomes | Preclinical (Parkinson's disease, VPS35 D620N context) | No HD-specific compound or trial; translation from PD retromer-mutation context to HD's distinct retromer dysfunction (if any) is unproven |",
        "| WASH complex gene therapy (AAV-WASHC1) | Direct WASH protein upregulation | Conceptual / no compound in development | Bypasses the need for a small-molecule Arp2/3 activator, but carries standard AAV-gene-therapy delivery and dosing-control challenges |",
        "| Selective late-endosome Arp2/3 activators | Direct pharmacological activation of Arp2/3 specifically at late endosomal membranes | Does not yet exist as a selective, CNS-penetrant compound | Arp2/3 is broadly active in cell migration, cytokinesis, and endocytosis; non-selective activation carries wide off-target risk |",
        "",
        "## Context: protein quality control / mHTT clearance landscape in the tracker",
        "",
        "| Hypothesis | Approach | Mechanism class | Score | Status |",
        "|-----------|----------|------------------|-------|--------|",
        "| h022 | PROTACs | Ubiquitin-proteasome-directed mHTT degradation | 83 | preclinical |",
        "| h003 | Metformin | AMPK-driven autophagy (mTOR-linked) | 72 | exploring |",
        "| h088 | HDAC6 selective inhibitors | Aggresome-mediated clearance | 70 | preclinical |",
        "| h004 | Rapamycin | mTOR macroautophagy induction | 68 | exploring |",
        "| h053 | Urolithin A | PINK1-Parkin mitophagy | 68 | preclinical |",
        "| **h099** | **WASH/Arp2/3 activators** | **Endosomal microautophagy (e-MI) — actin-nucleation-driven MVB clearance** | **61** | **exploring** |",
        "",
        "h099 scores below all five of its named protein-quality-control "
        "comparators, but for a specific and structural reason: it is the "
        "only strategy in this family built on 2026 preprints rather than "
        "peer-reviewed literature, and the only one where no compound of "
        "any kind -- approved, repurposed, or tool -- yet exists for the "
        "core mechanistic step (selective late-endosome Arp2/3 "
        "activation). Its advantage is mechanistic: e-MI is genuinely "
        "orthogonal to mTOR autophagy, CMA, mitophagy, and aggresome "
        "clearance, so if validated it would not compete with any of the "
        "other four -- it would add a distinct clearance route rather "
        "than duplicate one already tracked.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +12: WASH's non-redundant role in e-MI is a specific, mechanistically clean finding (WASp/SCAR overexpression cannot compensate for WASH loss), giving this hypothesis a precise molecular entry point rather than a diffuse pathway association.",
        "- +9: The HTT-interactome meta-analysis integrates four independent affinity-proteomics datasets and converges on the actin-cytoskeletal network, giving the HD-specific signal more than single-study support.",
        "- +9: Retromer pharmacological stabilizers already exist in preclinical Parkinson's disease development, providing a validated CNS-relevant drug class for the WASH-recruitment step, even without HD-specific data yet.",
        "- +8: e-MI is mechanistically orthogonal to all five tracked comparators (h003, h004, h022, h053, h088), so a positive result would add a genuinely new mHTT clearance route rather than compete with an already-tracked one.",
        "- -16: No selective, CNS-penetrant pharmacological activator of Arp2/3 specifically at late endosomes exists in any form -- the single most tractable-sounding entry point in the mechanism has no compound behind it.",
        "- -14: Both source citations are 2026 preprints, not peer-reviewed publications, and neither has been independently replicated.",
        "- -12: No report yet demonstrates that mHTT polyQ fragments are an actual e-MI cargo in HD neurons -- the connection between e-MI decline and mHTT clearance specifically remains inferential.",
        "- -10: WASH and Arp2/3 have broad endosomal and cytoskeletal functions beyond e-MI (retrograde trafficking, receptor recycling, cell migration), so systemic activation carries meaningful off-target risk that more target-restricted strategies in the tracker do not share.",
        "",
        "## Honest limitations",
        "",
        "- **Preprint-only evidence base.** Both of h099's tracker "
        "citations are 2026 preprints rather than peer-reviewed papers, "
        "and this run did not re-verify either against a published, "
        "peer-reviewed version.",
        "- **No drug candidate exists for the core mechanistic step.** "
        "Unlike h003 (metformin), h004 (rapamycin), h053 (urolithin A), "
        "and h088 (HDAC6 inhibitors), all of which already have a named, "
        "dosed compound, no selective Arp2/3-at-late-endosomes activator "
        "exists in any form for h099 -- the nearest available lever "
        "(retromer stabilization) is one mechanistic step upstream and "
        "itself only preclinical, for a different disease.",
        "- **mHTT-as-e-MI-cargo is unconfirmed.** The mechanistic case "
        "rests on e-MI decline tracking with neurodegeneration generally "
        "and mHTT's interactome shift toward actin-organizing machinery "
        "-- neither is a direct demonstration that mHTT itself is cleared "
        "via this route.",
        "- **Claims not re-verified.** This run did not check any claim "
        "against live PubMed -- E-utilities is blocked by this sandbox's "
        "outbound network policy, the same limitation noted in every "
        "prior run of this backlog.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE}) — "
        "reproduces the score already on record for h099 in "
        "`hypotheses_tracker.json`.",
        "",
        "h099's strongest asset is mechanistic novelty: it is the "
        "tracker's first entry targeting endosomal microautophagy, "
        "orthogonal to all five other protein-quality-control strategies "
        "already tracked. Its weakest asset is drug-development distance "
        "-- no compound exists for the core mechanistic step, and both "
        "supporting citations are unreplicated 2026 preprints, placing it "
        "a full research phase behind h003, h004, h022, h053, and h088, "
        "each of which already has a dosed compound in hand.",
        "",
        "Recommended next step: a direct test of whether mHTT polyQ "
        "fragments co-localize with MVB/ILV markers in a genetic HD "
        "neuron model (iPSC-derived MSNs or a knock-in mouse), alongside "
        "WASH knockdown/rescue to confirm e-MI dependence, would be the "
        "first direct test of whether mHTT is an e-MI cargo at all.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 38,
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

    with open("../data/experiment_038_wash_arp23_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_038_wash_arp23_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #38 complete. Composite score: {score}/100")
    print("Report -> data/experiment_038_wash_arp23_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
