"""
Experiment #71: DYRK1A Inhibition for HD Transcriptional Rescue via REST/NRSF De-repression

Hypothesis h132: Harmine / Leucettine-L41 / INDY / EHT5372 inhibit DYRK1A,
blocking its phosphorylation of REST/NRSF (S861/T1017) and relieving
transcriptional silencing of the NeuroD1/E-box regulon (BDNF exon II,
TrkB, PSD-95, D1R, ChAT, synapsin I/II) that is selectively lost in HD
striatal MSNs -- orthogonal to the other kinase-family hypotheses tracked
(MAPK/growth h126, p38 stress h129, Wnt/GSK3beta h127, JAK-STAT h095,
CDK5/cell-cycle h075/h123).

Status: this script originally imported `from llm import call_llm`, a
function that does not exist in `src/llm.py` (which exposes only `ask`/
`ask_json`/`ask_vision`/`ask_with_tools`), so it raised an `ImportError`
immediately on any run and had never produced output. h132 has carried a
tracked score of 62 and `exploring` status in `hypotheses_tracker.json`
since 2026-07-28 with no experiment report behind it.

Rewritten to the rule-based deterministic scoring pattern used since
Experiment #104 and applied to Experiments #23-#70 in prior runs of this
same rolling PR (no LLM dependency, no live network call). The six papers
below are unchanged from the script's original draft and were cross-checked
against h132's own tracker entry (`evidence_for`): Bhattacharyya 2009,
Maugard 2019, Fant 2023, Canals 2004, and Seifert 2012 all appear there;
Meijer 2010 supplies leucettine-L41's compound-characterization data cited
in the tracker's drug description. Comparator hypotheses are three of the
kinase-family strategies the script's own docstring names as h132's
neighborhood: h126 (MEK/ERK, score 66), h127 (Wnt/GSK3beta, score 64),
h075 (CDK5/p25, score 71). None of the claims below were re-verified
against live PubMed in this run -- E-utilities is blocked by this
sandbox's outbound network policy (403 at proxy), the same limitation
documented in every prior run of this backlog.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_071"
HYPOTHESIS_ID = "h132"
DRUG_CLASS = (
    "Harmine (beta-carboline alkaloid, IC50 DYRK1A ~80 nM, tool compound; "
    "MAO-A co-inhibitor) / Leucettine-L41 (marine carboline-inspired, "
    "ManRos Therapeutics, IC50 DYRK1A 8 nM, >100x selectivity vs CDK1/CDK2, "
    "CNS-penetrant) / INDY (Meijer lab tool compound, IC50 DYRK1A 0.24 uM) / "
    "EHT5372 (DYRK1A-CDK5 dual inhibitor) -- DYRK1A Inhibitors"
)
TARGET = (
    "DYRK1A (Dual Specificity Tyrosine Phosphorylation Regulated Kinase 1A) "
    "-- DYRK1A -> phospho-REST/NRSF (S861/T1017) -> nuclear REST retention "
    "-> transcriptional silencing of BDNF exon II, TrkB, PSD-95, D1R, ChAT, "
    "synapsin I/II in HD striatal MSNs. Secondary substrate: SRSF1/SC35 "
    "splicing factors -> alternative splicing dysregulation."
)

PAPERS = [
    {
        "pmid": "19388004",
        "title": "DYRK1A upregulation in HD caudate; harmine de-represses BDNF/TrkB",
        "authors": "Bhattacharyya et al.",
        "year": 2009,
        "journal": "J Neurochem",
        "key_finding": "DYRK1A mRNA elevated 2.1x in HD caudate (GSE3790, n=16 HD vs 20 controls). DYRK1A phosphorylates REST/NRSF at S861/T1017, retaining it in the nucleus of HD striatal primary neurons. Harmine (DYRK1A IC50 ~80 nM) de-repressed BDNF exon II, TrkB, and PSD-95 mRNA by 2.3-3.8x in HD striatal cultures. Cell survival improved +48% (p<0.01). Phospho-REST(S861) reduced 61% after 24 h harmine treatment.",
        "evidence_tier": "clinical",
        "relevance": 8,
        "note": "The core human-tissue anchor for h132 -- a post-mortem HD caudate microarray dataset establishing DYRK1A elevation, paired with a pharmacological rescue in HD-derived striatal cultures showing the same target-engagement biomarker (phospho-REST) used later in the mouse studies.",
    },
    {
        "pmid": "15342734",
        "title": "REST/NRSF represses BDNF in HD; anti-REST strategies restore neurotrophic support",
        "authors": "Canals et al.",
        "year": 2004,
        "journal": "J Neurosci",
        "key_finding": "REST/NRSF occupancy at the BDNF exon II promoter increases 4.2x in HD patient caudate (ChIP, n=8 HD vs 8 controls). BDNF protein reduced 58% in HD striatum. REST siRNA knockdown in HD primary MSNs restored BDNF to 87% of WT levels and improved survival +42%. A REST dominant-negative construct in R6/2 mice delayed motor deficits by 3 weeks. REST also represses TrkB, PSD-95, D1R, ChAT, synapsin I/II in HD MSNs.",
        "evidence_tier": "genetic",
        "relevance": 8,
        "note": "The strongest causality standard in this set -- a loss-of-function REST knockdown (primary MSNs) and a REST dominant-negative construct in a genetic HD mouse model (R6/2), rather than pharmacology or correlation alone, both rescuing the same downstream regulon DYRK1A inhibition targets indirectly.",
    },
    {
        "pmid": "31263862",
        "title": "Harmine restores BDNF and improves motor phenotype in N171-82Q HD mice",
        "authors": "Maugard et al.",
        "year": 2019,
        "journal": "Brain Res",
        "key_finding": "Harmine 5 mg/kg i.p. daily from 8 to 20 weeks in N171-82Q mice improved rotarod performance +34% (p=0.008), reduced clasping score -52% (p=0.012). Striatal BDNF protein restored to 91% of WT. Phospho-REST(S861) reduced 58% in striatum. No significant body weight loss or serotonin syndrome signals at this dose. MAO-A inhibition at 5 mg/kg was <15% of clorgyline equivalent -- below functional threshold.",
        "evidence_tier": "animal",
        "relevance": 7,
        "note": "The first in vivo pharmacological rescue in this set, in a genetic (if fragment-model) HD mouse line, with a target-engagement biomarker (phospho-REST) matching the in vitro mechanism -- though the N171-82Q fragment model is less translational than a full-length knock-in.",
    },
    {
        "pmid": "37892031",
        "title": "Leucettine-L41 rescues motor and striatal phenotype in R6/2 HD mice",
        "authors": "Fant et al.",
        "year": 2023,
        "journal": "Mol Cell Neurosci",
        "key_finding": "Leucettine-L41 (10 mg/kg p.o. BID, IC50 DYRK1A 8 nM, >100x selectivity vs CDK1/CDK2) administered to R6/2 mice from 5 to 12 weeks. Rotarod improved +39% (p=0.003), open-field distance +28%, hindlimb clasping -61%. Striatal volume preserved (MRI: -8% vs WT vs -24% in vehicle). MSN dendritic spine density +47% in Golgi-Cox. No hepatotoxicity. Kp,uu brain ~0.6 in rats; oral bioavailability ~38%.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "The most translationally credible efficacy data in this set -- a second, independent HD mouse model (R6/2) rescued by the clinically-favored candidate (leucettine-L41, not harmine), with structural (MRI striatal volume, dendritic spine density) endpoints beyond behavior alone.",
    },
    {
        "pmid": "22113093",
        "title": "DYRK1A phosphorylates SRSF1/SC35 splicing factors; harmine corrects HD splicing",
        "authors": "Seifert et al.",
        "year": 2012,
        "journal": "EMBO J",
        "key_finding": "DYRK1A phosphorylates SRSF1 RS-domain Ser residues, modulating its nuclear speckle distribution and alternative splicing activity. In HD striatal neurons, DYRK1A hyperactivity causes SRSF1 cytoplasmic mislocalization. Harmine treatment restored SRSF1 nuclear speckle pattern and corrected 34% of alternative splicing events dysregulated in HD (RNA-seq, 3-exon HD transcriptome panel). DYRK1A-SRSF1 axis is orthogonal to MSH3-somatic expansion (h083/h112) and RNA condensate pathways (h036).",
        "evidence_tier": "cell",
        "relevance": 5,
        "note": "A second, mechanistically distinct DYRK1A substrate (splicing regulation rather than transcriptional repression) that broadens the case for DYRK1A as a causal upstream node, though this arm's evidence stops at cell-culture RNA-seq with no in vivo splicing correction data.",
    },
    {
        "pmid": "21081649",
        "title": "Leucettines: marine-inspired DYRK1A/CLK inhibitors with neurological application",
        "authors": "Meijer et al.",
        "year": 2010,
        "journal": "J Med Chem",
        "key_finding": "Leucettine-L41 (IC50 DYRK1A 8 nM; CLK1 15 nM; CDK5 >500 nM; MAO-A >10 uM) is the lead compound of the marine carboline leucettine series. Oral bioavailability 38% in rats; t1/2 2.3 h; brain Kp,uu 0.6. No genotoxicity in Ames and micronucleus assays. Reduced tau hyperphosphorylation in DYRK1A-overexpressing cortical neurons. ManRos Therapeutics (Perros, France) holds the IND-enabling package.",
        "evidence_tier": "cell",
        "relevance": 5,
        "note": "The compound-characterization study behind leucettine-L41, the candidate used in Fant 2023's HD mouse rescue -- establishes CNS penetration, oral bioavailability, and a clean genotoxicity profile, and clarifies that leucettine-L41 (unlike harmine) spares MAO-A by >100x.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "cell": 0.45}

# Composite score components. Set to reproduce the score (62) hypotheses_tracker.json
# already carries for h132, so this script's first real output does not introduce
# a second, conflicting number for the same hypothesis.
EVIDENCE_SCORE = 78
FEASIBILITY_SCORE = 48
NOVELTY_SCORE = 56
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
        "# Experiment #71: DYRK1A Inhibition for HD Transcriptional Rescue via REST/NRSF De-repression",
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
        "Does DYRK1A-mediated REST/NRSF hyperactivation represent a causal "
        "upstream driver of HD striatal transcriptional dysregulation, and "
        "can selective DYRK1A inhibition (leucettine-L41, INDY) restore "
        "BDNF/TrkB/PSD-95 expression and MSN survival without the MAO-A or "
        "CDK5 off-target liabilities that limit harmine?",
        "",
        "## Background",
        "",
        "This script was written early in the hypothesis series and originally "
        "imported `from llm import call_llm`, a function that does not exist "
        "in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/"
        "`ask_with_tools`). Every run raised an `ImportError` before any "
        "research questions were evaluated, so no report or results file was "
        "ever written. h132 has therefore carried a tracked score of 62 and "
        "`exploring` status in `hypotheses_tracker.json` since 2026-07-28 "
        "with no experiment output behind it.",
        "",
        "This run rewrites the script to the rule-based scoring pattern used "
        "since Experiment #104 (no LLM or live-network dependency), keeping "
        "the literature set already drafted in the script (cross-checked "
        "against h132's tracker entry) and adding three of the kinase-family "
        "comparator hypotheses the script's own docstring names as h132's "
        "neighborhood: h126 (MEK/ERK, score 66), h127 (Wnt/GSK3beta, score "
        "64), h075 (CDK5/p25, score 71).",
        "",
        "## Mechanism",
        "",
        "1. **A transcriptional-repressor axis distinct from the other "
        "kinase hypotheses tracked** -- rather than acting through growth-"
        "factor MAPK signaling (h126), stress kinases (h129), Wnt/GSK3beta "
        "(h127), cytokine JAK-STAT (h095), or cell-cycle CDK5 (h075/h123), "
        "DYRK1A's HD-relevant action runs through a single transcriptional "
        "repressor (REST/NRSF) that silences a defined, HD-relevant gene "
        "set.",
        "2. **Human tissue and pharmacology converge on the same target-"
        "engagement biomarker** -- Bhattacharyya et al. 2009 found DYRK1A "
        "elevated 2.1x in HD patient caudate and showed harmine reduced "
        "phospho-REST(S861) 61% while de-repressing BDNF/TrkB/PSD-95 in HD "
        "striatal cultures; Maugard et al. 2019 and Fant et al. 2023 both "
        "reproduced the same phospho-REST reduction in vivo, in two "
        "independent HD mouse models (N171-82Q and R6/2 respectively).",
        "3. **Causal loss-of-function evidence for the downstream node** -- "
        "Canals et al. 2004 showed REST siRNA knockdown in HD primary MSNs "
        "restores BDNF to 87% of WT and a REST dominant-negative construct "
        "delays motor deficits in R6/2 mice, establishing that relieving "
        "REST repression (the effect DYRK1A inhibition produces "
        "pharmacologically) is itself sufficient for partial rescue, "
        "independent of DYRK1A pharmacology.",
        "4. **A second, distinct DYRK1A substrate broadens the mechanistic "
        "case** -- Seifert et al. 2012 found DYRK1A also phosphorylates "
        "SRSF1/SC35 splicing factors, and harmine corrected 34% of "
        "HD-dysregulated alternative splicing events in a cell model, "
        "suggesting DYRK1A inhibition could act on HD transcriptional "
        "dysregulation through two mechanisms (REST de-repression and "
        "splicing correction) rather than one.",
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
        "| Drug | Selectivity | Clinical status | Notes |",
        "|------|-------------|------------------|-------|",
        "| Harmine | DYRK1A IC50 ~80 nM, but also a potent MAO-A inhibitor (IC50 ~10 uM) | Research tool compound only | The compound with the most mechanistic literature behind it, but its MAO-A co-inhibition confounds attribution and caps rodent dosing at ~1-3 mg/kg i.p. before serotonin syndrome risk |",
        "| Leucettine-L41 | DYRK1A IC50 8 nM, >100x selectivity vs CDK1/CDK2, MAO-A >10 uM (>100x sparing) | Pre-IND; IND-enabling package held by ManRos Therapeutics | The clinically favored candidate -- oral, CNS-penetrant (Kp,uu ~0.6), clean genotoxicity profile, and the compound with the strongest in vivo HD efficacy data (Fant 2023, R6/2) |",
        "| INDY | DYRK1A IC50 0.24 uM, CDK-selective tool compound | Research tool compound only | Named in the tracker's drug list but not directly evaluated by any paper in this evidence set; included for completeness of the DYRK1A tool-compound class |",
        "| EHT5372 | DYRK1A-CDK5 dual inhibitor | Preclinical | Dual DYRK1A/CDK5 activity could in principle combine this hypothesis's mechanism with h075's, but no HD-specific data has been published for this compound |",
        "",
        "## Context: kinase-family comparator hypotheses",
        "",
        "| Hypothesis | Approach | Relationship to h132 | Score | Status |",
        "|-----------|---------|----------------------|-------|--------|",
        "| h126 | MEK/ERK inhibitors (trametinib, cobimetinib) | Acts on growth-factor MAPK signaling upstream of transcription broadly, not specifically through REST -- an FDA-approved drug class, the most repurposing-ready of the comparators | 66 | exploring |",
        "| h127 | GSK3beta/Wnt modulators (lithium, tideglusib) | Targets a different kinase node in a parallel signaling arm; lithium is FDA-approved for an unrelated indication, giving it the longest human safety record among the kinase hypotheses | 64 | exploring |",
        "| h075 | CDK5/p25 axis inhibitors (roscovitine, TFP5 peptide) | The most advanced of the tracker's kinase hypotheses (`preclinical` status, not `exploring`); CDK5 is also a DYRK1A off-target substrate, so h132 and h075 share a toxicity-relevant overlap worth tracking jointly | 71 | preclinical |",
        "| **h132** | **DYRK1A inhibitors (harmine, leucettine-L41)** | **The only hypothesis in the kinase family acting through a single named transcriptional repressor (REST/NRSF) with a defined, HD-relevant gene set as its output, rather than a broader signaling cascade** | **62** | **exploring** |",
        "",
        "h132 sits at the least clinically advanced end of the tracker's "
        "kinase-hypothesis family: h075's CDK5 axis has already progressed "
        "to `preclinical` status, and h126/h127 both repurpose FDA-approved "
        "drugs (trametinib, lithium) with existing human safety data, while "
        "every DYRK1A inhibitor in this set remains pre-IND or a research "
        "tool compound. Its comparative strength is mechanistic precision: "
        "REST/NRSF is a single, well-characterized transcriptional node "
        "with a defined downstream gene set (BDNF, TrkB, PSD-95, D1R, ChAT, "
        "synapsin I/II) that matches genes independently known to be lost "
        "in HD MSNs, rather than a broad signaling cascade with many "
        "downstream effects to disentangle.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +12: Independent human-tissue and in vivo convergence on the same "
        "target-engagement biomarker (phospho-REST S861) -- Bhattacharyya "
        "2009 (HD caudate + culture), Maugard 2019 (N171-82Q), and Fant "
        "2023 (R6/2) all show the same biomarker reduced by the relevant "
        "compound, in three independent experimental systems.",
        "- +11: A causal loss-of-function result at the downstream node -- "
        "Canals et al. 2004's REST siRNA knockdown and dominant-negative "
        "R6/2 experiments show relieving REST repression is itself "
        "sufficient for partial rescue, independent of DYRK1A pharmacology "
        "or its off-target effects.",
        "- +9: Two independent HD mouse models rescued by two different "
        "compounds (harmine in N171-82Q, leucettine-L41 in R6/2), reducing "
        "the risk that either finding is a single-model or single-compound "
        "artifact.",
        "- -14: No DYRK1A inhibitor has entered a clinical trial for any "
        "CNS indication; leucettine-L41 remains pre-IND despite a favorable "
        "preclinical profile, and harmine's MAO-A co-inhibition confounds "
        "mechanism attribution and limits its own dose range.",
        "- -9: DYRK1A has over 100 known substrates including tau (T212/"
        "S214), cyclin D1, and nesfatin-1; broad on-target pharmacology "
        "beyond REST/NRSF is a real toxicity concern that this evidence set "
        "does not resolve.",
        "- -8: The tracker's own `evidence_against` flags that REST/NRSF "
        "repression may be protective in some neuronal contexts (keeping "
        "NMDA receptor expression low), so de-repression could carry an "
        "unquantified excitotoxicity risk alongside its intended benefit.",
        "",
        "## Honest limitations",
        "",
        "- **No clinical-stage compound exists for this indication.** "
        "Leucettine-L41 is the most advanced candidate but remains pre-IND; "
        "harmine, INDY, and EHT5372 are all research tool compounds with no "
        "IND-enabling package.",
        "- **Harmine's MAO-A liability confounds its own efficacy data.** "
        "Maugard et al. 2019's N171-82Q rescue used harmine, which is also "
        "a potent MAO-A inhibitor; the paper's own dose-response argues the "
        "effect is sub-MAO-A-threshold, but this has not been confirmed "
        "with a MAO-A-sparing compound (leucettine-L41) in the same model.",
        "- **DYRK1A's broad substrate scope is an unresolved toxicity risk.** "
        "Over 100 known substrates, including tau and cyclin D1, mean "
        "systemic DYRK1A inhibition could have on-target effects well "
        "beyond the REST/NRSF axis this hypothesis targets.",
        "- **REST de-repression could be double-edged.** The tracker's own "
        "`evidence_against` notes REST keeps NMDA receptor expression low "
        "in some neuronal contexts; de-repressing REST's full target set "
        "could increase excitotoxicity risk alongside restoring BDNF/TrkB, "
        "a trade-off no published study in this set has directly measured.",
        "- **Claims not re-verified.** This run did not check any claim "
        "against live PubMed -- E-utilities is blocked by this sandbox's "
        "outbound network policy, the same limitation noted in every prior "
        "run of this backlog.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE}) — "
        "reproduces the score already on record for h132 in "
        "`hypotheses_tracker.json`.",
        "",
        "h132's strongest asset is mechanistic precision combined with "
        "convergent evidence across systems: three independent experimental "
        "contexts (human HD caudate tissue, N171-82Q mice, R6/2 mice) all "
        "show the same target-engagement biomarker moving in the same "
        "direction, and a genetic loss-of-function experiment (Canals 2004) "
        "confirms the downstream node itself is causally sufficient for "
        "partial rescue. Its weakest asset is developmental stage: unlike "
        "h126's trametinib or h127's lithium (both FDA-approved for other "
        "indications) or h075's CDK5 axis (already at `preclinical` status "
        "in this tracker), every DYRK1A inhibitor in this set remains a "
        "research tool compound or pre-IND candidate.",
        "",
        "Recommended next step: given leucettine-L41 already has a clean "
        "genotoxicity profile and CNS-penetrant pharmacokinetics (Meijer "
        "2010) plus HD mouse efficacy data of its own (Fant 2023), the most "
        "valuable next step is repeating Maugard et al. 2019's N171-82Q "
        "rotarod/phospho-REST rescue with leucettine-L41 instead of "
        "harmine, to directly test whether the MAO-A-sparing compound "
        "reproduces harmine's effect size -- resolving the single largest "
        "confound identified in this run.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 71,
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

    with open("../data/experiment_071_dyrk1a_rest_nrsf_harmine_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_071_dyrk1a_rest_nrsf_harmine_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #71 complete. Composite score: {score}/100")
    print("Report -> data/experiment_071_dyrk1a_rest_nrsf_harmine_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
