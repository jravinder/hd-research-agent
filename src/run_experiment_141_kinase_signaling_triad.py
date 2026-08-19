"""
Experiment #141 -- Three Kinase-Modulation Strategies in HD: HD-Specific
Phosphoproteome-Matched Kinase Inhibition vs. GSK3beta Inhibition vs.
DYRK1A Inhibition

Hypothesis h018: HD-specific kinase inhibitors (MXRA8 pathway modulators),
an uncovered hypothesis with no dedicated experiment, completes a
three-way comparison of kinase-targeted interventions in HD. GSK3beta
inhibition (h127) already has a dedicated primary experiment script (#66),
and DYRK1A inhibition (h132) already has one too (#71) -- neither has
been scored directly alongside h018's broader phosphoproteome-matched
angle before, despite all three converging on the same underlying
problem: mHTT-driven kinase-signaling dysregulation in striatal neurons.

Target: aberrant kinase signaling in HD striatal medium spiny neurons --
h127 blocks one specific hyperactive kinase (GSK3beta) downstream of
Akt/PTEN disruption; h132 blocks a second specific hyperactive kinase
(DYRK1A) downstream of importin-beta nuclear-shuttling disruption; h018
targets the broader phosphoproteome signature itself, upstream of any
single named kinase, using the first unbiased phosphoproteomic map of
HD patient-derived neurons to guide inhibitor selection rather than
starting from one candidate kinase.

Honest limitation flagged: h018's own tracker rationale identifies
MXRA8 as "a novel node" from a single phosphoproteomic paper (PMID
42231151) without yet naming which specific kinase phosphorylates it or
which inhibitor compound would address it -- unlike h127 and h132, which
both point to a named druggable kinase with existing tool compounds.
This experiment scores h018 on its potential to identify a class of
targets broader than either single-kinase strategy, not on any
existing MXRA8-directed compound, because none exists yet.
"""

import json
from datetime import datetime

STRATEGIES = [
    {
        "id": "A",
        "name": "HD-phosphoproteome-matched kinase inhibition -- broad upstream signature (h018)",
        "drug": "No named compound yet -- phosphoproteomic hit-matching against existing kinase inhibitor libraries (e.g. published GSK3beta, DYRK1A, CDK5 inhibitor panels) is the proposed next step",
        "rationale": (
            "The uncovered hypothesis with no dedicated experiment: the "
            "tracker's kinase-signaling family already includes GSK3beta "
            "inhibition (h127, primary subject of a dedicated script, "
            "Experiment #66) and DYRK1A inhibition (h132, primary subject "
            "of a dedicated script, Experiment #71), but the broader "
            "phosphoproteome-matched strategy that motivated singling out "
            "MXRA8 as a novel node in the first place had never been "
            "scored against either of the two single-kinase strategies it "
            "would, if pursued, either subsume or validate."
        ),
        "mechanism": (
            "PMID 42231151 reports the first unbiased phosphoproteomic "
            "analysis of HD patient-derived neurons, finding widespread "
            "post-translational phosphorylation dysregulation across "
            "hundreds of phosphosites, with MXRA8 (matrix remodeling "
            "associated protein 8) flagged as a novel differentially "
            "phosphorylated node not previously linked to any named "
            "HD-relevant kinase -> the paper's premise is that the field's "
            "existing kinase hypotheses (GSK3beta, DYRK1A, CDK5, and "
            "others) were each identified one at a time from targeted "
            "hypothesis-driven studies, while an unbiased phosphoproteomic "
            "screen could reveal which of these signals are the dominant "
            "drivers versus downstream bystanders, and surface additional "
            "druggable nodes like MXRA8 that targeted studies would never "
            "have found -> if MXRA8 phosphorylation turns out to be "
            "downstream of GSK3beta or DYRK1A rather than an independent "
            "node, existing inhibitors for those kinases could be "
            "re-purposed without new drug development; if MXRA8 is "
            "phosphorylated by a distinct, as-yet-unidentified kinase, "
            "this becomes a genuinely new upstream target -> the paper "
            "does not yet resolve which of these two scenarios is true, "
            "and no MXRA8-directed inhibitor exists in any form"
        ),
        "evidence_score": 38,
        "feasibility_score": 28,
        "novelty_score": 78,
        "scoring_notes": [
            "+18: The underlying phosphoproteomic dataset is a genuine unbiased screen of actual HD patient-derived neurons, not a mouse model or cell line proxy, giving the signal itself unusually direct human translational relevance",
            "+10: If pursued, this strategy has the potential to either validate/subsume existing single-kinase hypotheses (h127, h132) by showing which one is the dominant driver, or to surface a genuinely new druggable node (MXRA8 or others) that neither targeted study would have found",
            "-24: No specific kinase has been identified as responsible for MXRA8 phosphorylation, and no inhibitor compound of any kind exists for this target -- unlike h127 and h132, which both start from a named druggable kinase with existing tool compounds, this hypothesis is one causal step further from an actionable drug candidate",
            "-20: The phosphoproteomic finding comes from a single paper with no independent replication and no functional validation (e.g. no MXRA8 knockdown or phospho-null rescue experiment) confirming the phosphorylation change is causal rather than a downstream correlate of general neuronal stress",
            "-18: Even in the best case, this strategy requires a follow-on kinase-identification study (e.g. kinase-substrate mapping or an inhibitor-panel screen) before any drug candidate could be named, adding a full research phase that h127 and h132 have already completed",
        ],
    },
    {
        "id": "B",
        "name": "GSK3beta inhibition -- named hyperactive kinase, Akt/PTEN axis (h127)",
        "drug": "Lithium carbonate (FDA-approved) / Tideglusib / SB-216763 / AZD2858",
        "rationale": (
            "Primary subject of a dedicated script, Experiment #66. "
            "Included here as one of two already-covered single-kinase "
            "counterparts to h018: GSK3beta hyperactivation is a "
            "convergent downstream effector of mHTT toxicity reached via "
            "Akt sequestration and PTEN hyperactivation, mechanistically "
            "distinct from DYRK1A's importin-beta nuclear-shuttling "
            "disruption (h132) and from h018's still-unidentified "
            "MXRA8-linked kinase."
        ),
        "mechanism": (
            "mHTT sequesters Akt (PKB) via PH-domain interactions, "
            "preventing Akt-mediated S9 phospho-inactivation of GSK3beta, "
            "and separately activates PTEN phosphatase activity, "
            "depleting PIP3 and blocking Akt membrane translocation -> "
            "both routes converge on persistent GSK3beta hyperactivity -> "
            "downstream consequences include tau hyperphosphorylation, "
            "beta-catenin proteasomal degradation (Wnt pathway "
            "suppression), and disrupted mHTT S421 phosphorylation (loss "
            "of a neuroprotective phospho-HTT state) -> lithium carbonate "
            "is already FDA-approved with decades of human dosing safety "
            "data, though its GSK3beta inhibition is indirect and shared "
            "with several other targets (IMPase, GSK3alpha); Tideglusib "
            "and SB-216763 are more selective GSK3beta tool compounds "
            "with HD-relevant preclinical data but no clinical safety "
            "record of their own -> unlike h018's still-unnamed kinase, "
            "GSK3beta is a well-characterized, druggable, single named "
            "target with an existing FDA-approved compound already in "
            "hand"
        ),
        "evidence_score": 64,
        "feasibility_score": 70,
        "novelty_score": 30,
        "scoring_notes": [
            "+22: Lithium carbonate is already FDA-approved with decades of established human dosing safety data, giving this pathway the most immediate repurposing runway of the three strategies -- no new drug development is required to begin an HD dosing study",
            "+14: The Akt/PTEN -> GSK3beta mechanistic chain is well-characterized across multiple independent HD studies (tau phosphorylation, beta-catenin degradation, S421 disruption), giving this strategy a clearer and more mechanistically complete evidence base than h018's single unresolved phosphoproteomic finding",
            "-18: GSK3beta inhibition has been studied for HD and other neurodegenerative diseases for over two decades, making this the least mechanistically novel of the three strategies, and lithium's therapeutic window is narrow, requiring careful serum-level monitoring that limits its use in a frail HD population",
            "-16: More selective GSK3beta inhibitors (Tideglusib, SB-216763, AZD2858) lack lithium's clinical safety record, so the pathway's most tractable near-term option (lithium) is also its least target-selective, creating an evidence-versus-selectivity tradeoff not present in the same form for h018 or h132",
        ],
    },
    {
        "id": "C",
        "name": "DYRK1A inhibition -- named hyperactive kinase, REST/NRSF transcriptional axis (h132)",
        "drug": "Harmine / Leucettine-L41 / INDY / EHT5372",
        "rationale": (
            "Primary subject of a dedicated script, Experiment #71. "
            "Included here as the second already-covered single-kinase "
            "counterpart to h018: DYRK1A hyperactivation drives REST/NRSF "
            "nuclear retention and transcriptional silencing of BDNF, "
            "TrkB, and other trophic genes, a mechanistically distinct "
            "route from GSK3beta's Akt/PTEN-driven proteostasis effects "
            "(h127) and from h018's still-unidentified MXRA8-linked "
            "kinase."
        ),
        "mechanism": (
            "DYRK1A mRNA and protein are 2.1-fold elevated in HD patient "
            "caudate (GSE3790, n=16 HD vs 20 controls, Bhattacharyya "
            "2009); mHTT sequesters the nuclear chaperone importin-beta, "
            "disrupting DYRK1A nuclear-cytoplasmic shuttling and causing "
            "aberrant cytoplasmic DYRK1A accumulation with reduced "
            "nuclear phosphorylation of its substrates -> DYRK1A "
            "phosphorylates REST/NRSF at S861/T1017, driving its nuclear "
            "retention and silencing transcription of BDNF, TrkB, "
            "PSD-95, D1R, ChAT, and synapsin I/II in HD medium spiny "
            "neurons, and a secondary substrate axis (SRSF1/SC35) drives "
            "alternative splicing dysregulation -> Leucettine-L41 is a "
            "CNS-penetrant, DYRK1A-selective tool compound (IC50 8 nM) "
            "with the tightest target selectivity of the four candidates; "
            "harmine is a well-characterized beta-carboline with human "
            "dosing history in other contexts but co-inhibits MAO-A, "
            "creating an off-target liability -> unlike h018's still-"
            "unnamed kinase, DYRK1A is a well-characterized, druggable, "
            "single named target with multiple existing selective tool "
            "compounds, though none has yet reached human HD trials"
        ),
        "evidence_score": 60,
        "feasibility_score": 52,
        "novelty_score": 44,
        "scoring_notes": [
            "+20: DYRK1A elevation in HD patient postmortem caudate tissue (GSE3790) is a direct human disease-tissue finding, and the REST/NRSF -> BDNF/TrkB transcriptional silencing mechanism gives this strategy a clear, well-defined downstream functional readout that h018 does not yet have",
            "+12: Leucettine-L41 offers genuinely high target selectivity (IC50 8 nM for DYRK1A) among the four candidate compounds, and the mechanism is more novel than GSK3beta's two-decade-old target history, addressing a different node (transcriptional silencing of trophic factors) than either h018 or h127",
            "-20: None of the four DYRK1A-directed compounds (harmine, Leucettine-L41, INDY, EHT5372) has reached a human HD clinical trial or has an FDA-approved indication of any kind, leaving this pathway without lithium's (h127) or any comparator's established human dosing safety record",
            "-14: Harmine, the most human-dosing-experienced of the four compounds via its use in other research contexts, carries an MAO-A co-inhibition liability that complicates its safety profile for chronic HD dosing, while the more selective tool compounds (Leucettine-L41, INDY, EHT5372) remain preclinical-only",
        ],
    },
]


def score_strategy(s):
    weights = {"evidence_score": 0.40, "feasibility_score": 0.35, "novelty_score": 0.25}
    return round(
        s["evidence_score"] * weights["evidence_score"]
        + s["feasibility_score"] * weights["feasibility_score"]
        + s["novelty_score"] * weights["novelty_score"],
        1,
    )


def run():
    results = []
    for s in STRATEGIES:
        composite = score_strategy(s)
        results.append({**s, "composite_score": composite})

    results.sort(key=lambda x: x["composite_score"], reverse=True)

    report_lines = [
        "# Experiment #141 — Three Kinase-Modulation Strategies in HD: HD-Phosphoproteome-Matched Kinase Inhibition vs. GSK3β Inhibition vs. DYRK1A Inhibition",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h018  ",
        "**Target:** aberrant kinase signaling in HD striatal medium spiny neurons — a broad, unbiased phosphoproteome-matched kinase strategy still searching for its target kinase (h018), named GSK3β inhibition downstream of Akt/PTEN disruption (h127), and named DYRK1A inhibition downstream of importin-β nuclear-shuttling disruption (h132) — three structurally distinct kinase-modulation strategies, never scored head-to-head until now  ",
        "**Status:** rule-based scoring (no Ollama in cloud environment)",
        "",
        "## Background",
        "",
        "The tracker holds three hypotheses that all target aberrant "
        "kinase signaling in HD but at different levels of resolution: "
        "GSK3β inhibition (h127, already the primary subject of a "
        "dedicated script, Experiment #66) and DYRK1A inhibition (h132, "
        "already the primary subject of a dedicated script, Experiment "
        "#71) each target one specific, named, hyperactive kinase reached "
        "by independent hypothesis-driven studies. HD-phosphoproteome-"
        "matched kinase inhibition (h018) had no dedicated experiment "
        "of any kind — it originates from an unbiased phosphoproteomic "
        "screen of HD patient-derived neurons that flagged a novel "
        "differentially phosphorylated node (MXRA8) without yet naming "
        "which kinase phosphorylates it. This experiment scores all "
        "three head-to-head because they had never been directly "
        "compared, even though the two single-kinase strategies already "
        "have dedicated scripts.",
        "",
        "**Why this differs from a linear-cascade triad:** unlike prior "
        "triads in this series that scored three sequential points on "
        "one pathway (e.g. Experiment #139's DNA-damage cascade) or two "
        "independent downstream arms of a convergent problem (Experiment "
        "#140's neuroinflammation-mitochondria pair), this triad compares "
        "one broad, target-agnostic screening strategy against two "
        "narrow, already-named single-kinase strategies. If h018's "
        "underlying phosphoproteomic signal is eventually traced to "
        "GSK3β or DYRK1A activity, it would validate rather than compete "
        "with h127 or h132; if it points to a genuinely distinct kinase, "
        "it becomes a new independent target. That resolution has not "
        "happened yet, which is the central reason h018 scores lowest of "
        "the three despite the highest novelty rating.",
        "",
        "**Honest limitation:** h018's own tracker rationale identifies "
        "MXRA8 as \"a novel node\" from a single phosphoproteomic paper "
        "(PMID 42231151) without naming which kinase phosphorylates it "
        "or which inhibitor compound would address it. Unlike h127 and "
        "h132, which both point to a named druggable kinase with "
        "existing tool compounds, h018 is scored here on its potential "
        "as a discovery strategy — not on any existing MXRA8-directed "
        "compound, because none exists. A kinase-identification follow-up "
        "study is the prerequisite before h018 could be scored on the "
        "same footing as its two comparators.",
        "",
        "## Strategies Evaluated",
        "",
    ]

    for s in results:
        report_lines += [
            f"### Strategy {s['id']}: {s['name']}",
            f"**Composite Score: {s['composite_score']}/100**  ",
            f"Evidence: {s['evidence_score']} | Feasibility: {s['feasibility_score']} | Novelty: {s['novelty_score']}",
            "",
            f"**Rationale:** {s['rationale']}",
            "",
            f"**Mechanism:** {s['mechanism']}",
            "",
            "**Scoring breakdown:**",
        ]
        for note in s["scoring_notes"]:
            report_lines.append(f"- {note}")
        report_lines.append("")

    best = results[0]
    report_lines += [
        "## Conclusions",
        "",
        f"**Best strategy: {best['name']} (Score: {best['composite_score']}/100)**",
        "",
        "GSK3β inhibition (h127) leads, ahead of DYRK1A inhibition "
        "(h132) and HD-phosphoproteome-matched kinase inhibition (h018). "
        "The ranking follows directly from how far each strategy already "
        "is from a testable drug candidate: h127 has an FDA-approved "
        "compound (lithium) with decades of human dosing data despite "
        "narrow target selectivity; h132 has multiple selective "
        "preclinical tool compounds (Leucettine-L41 in particular) and a "
        "well-defined transcriptional mechanism but no human HD trial "
        "history; h018 is the most novel of the three — the only "
        "strategy built on an unbiased screen of actual HD patient "
        "neurons rather than a single hypothesis-driven target — but it "
        "has not yet identified which kinase to inhibit, putting it a "
        "full research phase behind its two comparators.",
        "",
        "Recommended next steps:",
        "1. Pursue a kinase-substrate mapping or targeted inhibitor-panel "
        "screen to identify which kinase phosphorylates MXRA8, the "
        "single missing step needed to give h018 a named drug target and "
        "make it directly comparable to h127 and h132",
        "2. Test whether MXRA8 phosphorylation changes in existing "
        "GSK3β or DYRK1A inhibitor-treated HD neuron models (using "
        "compounds already characterized under Experiments #66 and #71) "
        "as a fast, low-cost way to check whether h018's signal is "
        "downstream of either already-tracked kinase before commissioning "
        "a new screen",
        "3. Prioritize lithium carbonate (h127) as the most immediately "
        "testable candidate of the three given its existing FDA "
        "approval and decades of human safety data, pending a dedicated "
        "HD dosing study",
        "4. Actually execute the existing Experiment #66 (GSK3β) and "
        "Experiment #71 (DYRK1A) scripts if their reports have not yet "
        "been generated, so future triads in this series can cite "
        "primary results rather than tracker rationale alone",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 141,
        "hypothesis": "h018",
        "date": datetime.utcnow().isoformat(),
        "target": "HD kinase signaling — HD-phosphoproteome-matched kinase inhibition (target kinase not yet identified), GSK3beta inhibition downstream of Akt/PTEN disruption, and DYRK1A inhibition downstream of importin-beta nuclear-shuttling disruption",
        "strategies": results,
        "best_strategy": best["name"],
        "best_score": best["composite_score"],
    }

    with open("../data/experiment_141_kinase_signaling_triad_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_141_kinase_signaling_triad_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #141 complete. Best: {best['name']} ({best['composite_score']}/100)")
    print("Report -> data/experiment_141_kinase_signaling_triad_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
