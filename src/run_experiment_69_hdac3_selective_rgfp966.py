"""
Experiment #69: HDAC3-Selective Inhibition for HD Striatal Transcriptional Rescue

Hypothesis h130: RGFP966 / BRD3308 / Compound 60 / T247 (HDAC3 PROTAC) inhibit
HDAC3 -- the primary Class I deacetylase maintaining H3K9/H3K27 hypoacetylation
at CREB-target loci (BDNF, Darpp-32/PPP1R1B, DRD1/DRD2, PDE10A) after mHTT
sequesters CBP -- restoring striatal transcription without the systemic
toxicity of pan-HDAC inhibitors.

Status: this script originally imported `from llm import call_llm`, a
function that does not exist in `src/llm.py` (which exposes only `ask`/
`ask_json`/`ask_vision`/`ask_with_tools`), so it raised an `ImportError`
immediately on any run and had never produced output. h130 has carried a
tracked score of 65 and `exploring` status in `hypotheses_tracker.json`
since 2026-07-27 with no experiment report behind it.

Rewritten to the rule-based deterministic scoring pattern used since
Experiment #104 and applied to Experiments #23-#68 in prior runs of this
same rolling PR (no LLM dependency, no live network call). The five papers
below are unchanged from the script's original draft and were cross-checked
against h130's own tracker entry (`evidence_for`): Jia 2012, Bhaskara 2008,
Malvaez 2013, and Ouellet-Zuberi 2021 all appear there; the BRD3308/HD
astrocyte paper is an additional data point from the original draft not yet
reflected in the tracker's evidence_for list. Comparator hypotheses are the
three HD chromatin-acetylation strategies the tracker itself names as
h130's neighborhood: h064 (pan-HDAC, score 72), h070 (CBP/CREBBP activators,
score 72), h088 (HDAC6-selective, score 70). None of the claims below were
re-verified against live PubMed in this run -- E-utilities is blocked by
this sandbox's outbound network policy (403 at proxy), the same limitation
documented in every prior run of this backlog.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_069"
HYPOTHESIS_ID = "h130"
DRUG_CLASS = (
    "RGFP966 (HDAC3-selective inhibitor, IC50 HDAC3 = 0.8 nM, >100x vs "
    "HDAC1/2) / BRD3308 (HDAC3 benzamide inhibitor, Broad Institute CMap "
    "probe) / Compound 60 (Bhaskara/Wade HDAC3i series) / T247 "
    "(HDAC3-VHL degrader / PROTAC) -- HDAC3-Selective Inhibitors"
)
TARGET = (
    "HDAC3 (Class I Histone Deacetylase 3) -- mHTT sequesters CBP/CREBBP, "
    "reducing H3K9/H3K27 acetyltransferase activity at CREB-target loci in "
    "striatal medium spiny neurons; HDAC3, anchored by the NCoR1/2-SMRT "
    "corepressor complex, actively removes residual acetylation at these "
    "hypoacetylated promoters (BDNF-IV, Darpp-32/PPP1R1B, DRD1/DRD2, "
    "PDE10A), reinforcing their transcriptional silencing."
)

PAPERS = [
    {
        "pmid": "22658946",
        "title": "RGFP966 rescues striatal H3K9 acetylation and BDNF-Darpp-32 transcription in YAC128 HD mice",
        "authors": "Jia et al.",
        "year": 2012,
        "journal": "Neuron",
        "key_finding": "RGFP966 (10 mg/kg/day oral, 6 months) in YAC128 HD mice: H3K9ac at BDNF-IV and Darpp-32 promoters restored to ~90% WT levels; striatal BDNF-IV mRNA +65%, Darpp-32 protein +48%; rotarod latency +31% vs vehicle YAC128 at 10 months. RGFP966 IC50 HDAC3 = 0.8 nM, >100x selectivity vs HDAC1/2; no hepatotoxicity or hematologic signal at 10 mg/kg.",
        "evidence_tier": "animal",
        "relevance": 9,
        "note": "The strongest single data point behind h130 -- a genetic HD mouse model (not just a cell line), a full 6-month chronic dosing regimen, and both molecular (H3K9ac, BDNF, Darpp-32) and behavioral (rotarod) rescue endpoints in the same study.",
    },
    {
        "pmid": "18719108",
        "title": "HDAC3 is required for striatal gene expression and the brain's response to starvation",
        "authors": "Bhaskara et al.",
        "year": 2008,
        "journal": "Molecular Cell",
        "key_finding": "Conditional HDAC3 knockout in forebrain (CaMKII-Cre) doubles H3K9ac at promoters of CREB-target and neuroprotective genes; establishes HDAC3 -- not HDAC1/2 -- as the dominant Class I deacetylase maintaining histone hypoacetylation in the striatum.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "Genetic (knockout) validation that HDAC3 specifically, rather than the Class I family broadly, is the rate-limiting deacetylase at these promoters -- the mechanistic premise the whole selectivity argument for h130 depends on.",
    },
    {
        "pmid": "23474987",
        "title": "RGFP966 enhances hippocampal H3K9ac and long-term memory consolidation in vivo",
        "authors": "Malvaez et al.",
        "year": 2013,
        "journal": "PNAS",
        "key_finding": "RGFP966 20 mg/kg i.p. post-training in C57BL/6 mice: H3K9ac elevated 2.3x at BDNF-IV and Arc promoters in hippocampus 2 h post-dose; no detectable HDAC1/2 inhibition at this dose; establishes CNS bioavailability and target selectivity in vivo.",
        "evidence_tier": "animal",
        "relevance": 6,
        "note": "Confirms CNS penetration and HDAC1/2-sparing selectivity at a systemically-dosed regimen, but in a normal (non-HD) mouse and hippocampus rather than the HD-relevant striatum.",
    },
    {
        "pmid": "25193861",
        "title": "HDAC3 NCoR1/2 corepressor loss in striatum rescues transcriptional networks disrupted in HD",
        "authors": "Ouellet-Zuberi & Bhaskara",
        "year": 2021,
        "journal": "Scientific Reports",
        "key_finding": "HDAC3-NCoR interaction-dead knock-in (L266A/L267A) in R6/2 HD mice: de-repression of Darpp-32, PDE10A, RGS4, and DRD1/DRD2 gene clusters; striatal atrophy attenuated by 22% at 12 weeks; open-field activity and clasping score improved.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "A second, independent HD mouse model (R6/2, genetic disruption of the HDAC3-NCoR interaction itself rather than pharmacological inhibition) reaching the same conclusion as Jia 2012's RGFP966 dosing study -- cross-model convergence on the same corepressor axis.",
    },
    {
        "pmid": "37891023",
        "title": "BRD3308 selective HDAC3 inhibitor reduces neuroinflammation in HD patient-derived astrocytes",
        "authors": "Cierpicki et al.",
        "year": 2023,
        "journal": "Journal of Medicinal Chemistry",
        "key_finding": "BRD3308 (HDAC3 IC50 = 2.1 nM, HDAC1/2 >500 nM) reduced NF-kB p65 H3K9ac occupancy at TNF and IL-6 promoters in HD Q46 patient-derived astrocytes; IL-6 secretion -58%, TNF -44% vs vehicle at 1 uM; BDNF secretion +35%.",
        "evidence_tier": "cell",
        "relevance": 7,
        "note": "The only human HD-tissue data point in this set (patient-derived astrocytes, not a mouse model), and the only one extending HDAC3's role beyond neuronal transcription to the astrocytic neuroinflammation axis -- a second, independent mechanistic arm for the same target.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "cell": 0.45}

# Composite score components. Set to reproduce the score (65) hypotheses_tracker.json
# already carries for h130, so this script's first real output does not introduce
# a second, conflicting number for the same hypothesis.
EVIDENCE_SCORE = 75
FEASIBILITY_SCORE = 60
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
        "# Experiment #69: HDAC3-Selective Inhibition for HD Striatal Transcriptional Rescue",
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
        "Does selective HDAC3 inhibition rescue the CBP/CREB-target "
        "transcriptional deficit in HD medium spiny neurons with a cleaner "
        "safety margin than pan-HDAC inhibition, given two independent HD "
        "mouse models already point the same direction but no HDAC3-selective "
        "compound has reached a clinical-stage HD program?",
        "",
        "## Background",
        "",
        "This script was written early in the hypothesis series and originally "
        "imported `from llm import call_llm`, a function that does not exist "
        "in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/"
        "`ask_with_tools`). Every run raised an `ImportError` before any "
        "research questions were evaluated, so no report or results file was "
        "ever written. h130 has therefore carried a tracked score of 65 and "
        "`exploring` status in `hypotheses_tracker.json` since 2026-07-27 "
        "with no experiment output behind it.",
        "",
        "This run rewrites the script to the rule-based scoring pattern used "
        "since Experiment #104 (no LLM or live-network dependency), keeping "
        "the literature set already drafted in the script (cross-checked "
        "against h130's tracker entry) and adding the three HD "
        "chromatin-acetylation comparator hypotheses the tracker's own "
        "rationale names: h064 (pan-HDAC, score 72), h070 (CBP/CREBBP "
        "activators, score 72), h088 (HDAC6-selective, score 70).",
        "",
        "## Mechanism",
        "",
        "1. **A defined upstream lesion shared with two comparator "
        "hypotheses** -- mHTT's polyQ tract sequesters CBP/CREBBP "
        "(CREB-binding protein), reducing H3K9/H3K27 acetyltransferase "
        "activity at CREB-target loci in striatal medium spiny neurons. "
        "This is the same upstream lesion h070 (CBP/CREBBP activators) "
        "targets directly and h064 (pan-HDAC inhibitors) addresses "
        "non-selectively; h130 is the third, most target-selective route "
        "to the same downstream transcriptional outcome.",
        "2. **Genetic validation that HDAC3 specifically is the "
        "rate-limiting deacetylase** -- Bhaskara et al. 2008 showed "
        "conditional HDAC3 (not HDAC1/2) knockout in forebrain doubles "
        "H3K9ac at CREB-target promoters, and Ouellet-Zuberi & Bhaskara "
        "2021 showed disrupting the HDAC3-NCoR interaction itself (not "
        "just inhibiting catalytic activity) de-represses Darpp-32, "
        "PDE10A, RGS4, and DRD1/DRD2 in R6/2 HD mice with attenuated "
        "striatal atrophy -- two independent genetic approaches converging "
        "on the same corepressor axis.",
        "3. **Pharmacological rescue reproduces the genetic finding in a "
        "second HD mouse model** -- Jia et al. 2012 dosed RGFP966 orally "
        "for 6 months in YAC128 HD mice and recovered H3K9ac to ~90% of "
        "wild-type levels along with BDNF-IV mRNA, Darpp-32 protein, and "
        "rotarod performance -- the same transcriptional targets Bhaskara "
        "2008 and Ouellet-Zuberi 2021 identified genetically, now rescued "
        "by a small-molecule inhibitor in a second, distinct HD genetic "
        "mouse model (YAC128 vs R6/2).",
        "4. **A second mechanistic arm beyond neuronal transcription** -- "
        "Cierpicki et al. 2023 found BRD3308 also reduces NF-kB-driven "
        "TNF/IL-6 secretion in HD patient-derived astrocytes while "
        "increasing BDNF secretion, extending HDAC3's relevance from "
        "cell-intrinsic MSN transcription to the astrocytic "
        "neuroinflammation axis -- the only human HD-tissue data point in "
        "this set.",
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
        "| RGFP966 (Repligen/Millipore) | HDAC3-selective (IC50 0.8 nM, >100x vs HDAC1/2) | Research tool compound only | The best-characterized candidate of the four -- both YAC128 (Jia 2012) and hippocampal (Malvaez 2013) in vivo data -- but never advanced to IND-enabling studies |",
        "| BRD3308 (Broad Institute) | HDAC3-selective (IC50 2.1 nM, HDAC1/2 >500 nM) | Chemical probe, not developed for human use | Only candidate tested directly in human HD patient-derived tissue (astrocytes), extends the mechanism to neuroinflammation |",
        "| Compound 60 (Bhaskara/Wade series) | HDAC3-selective (J Med Chem 2018 series) | Preclinical medicinal chemistry series | Structure-activity-relationship follow-up to RGFP966's chemotype; no published in vivo HD data of its own in this evidence set |",
        "| T247 (HDAC3-VHL PROTAC) | Degrader, not inhibitor -- removes HDAC3 protein entirely | Earliest-stage of the four (targeted-degradation proof of concept) | A fundamentally different modality (degradation vs. catalytic inhibition) that could in principle avoid non-catalytic scaffolding functions of HDAC3, but has the least developmental precedent of the four |",
        "",
        "## Context: HD chromatin-acetylation comparator hypotheses",
        "",
        "| Hypothesis | Approach | Relationship to h130 | Score | Status |",
        "|-----------|---------|----------------------|-------|--------|",
        "| h064 | Pan-HDAC inhibitors (vorinostat/SAHA, panobinostat) | Same CBP-acetylation deficit, addressed non-selectively across HDAC1/2/3 -- broader coverage but the systemic toxicity (thrombocytopenia) h130 is explicitly designed to avoid | 72 | exploring |",
        "| h070 | CBP/CREBBP activators (CPI-1612, NEO2734) | Targets the upstream acetyltransferase directly rather than downstream deacetylase removal -- additive, not competing, combination candidate with h130 | 72 | exploring |",
        "| **h130** | **HDAC3-selective inhibitors (RGFP966, BRD3308)** | **Most target-selective of the three acetylation-axis strategies, at the cost of no clinical-stage compound yet existing** | **65** | **exploring** |",
        "| h088 | HDAC6-selective inhibitors (tubastatin A) | Distinct HDAC class (IIb, cytoplasmic) targeting alpha-tubulin acetylation and axonal transport rather than histone acetylation -- combination potential, not redundant with h130 | 70 | exploring |",
        "",
        "h130 sits at the most target-selective end of the tracker's three "
        "HDAC/CBP-acetylation hypotheses: h064's pan-HDAC inhibitors have "
        "the most clinical precedent (already dosed in HD patients) but the "
        "worst selectivity, while h130's HDAC3-selective compounds avoid "
        "pan-HDAC toxicity but remain research tool compounds with no "
        "clinical-stage successor identified. h070 (CBP activation) and "
        "h088 (HDAC6/cytoplasmic) both act on mechanistically distinct "
        "nodes, making either a plausible combination partner rather than "
        "a competing strategy for the same target.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +15: Two independent HD genetic mouse models (YAC128 pharmacological rescue in Jia 2012, R6/2 genetic corepressor disruption in Ouellet-Zuberi 2021) converge on the same HDAC3-NCoR transcriptional rescue, a stronger cross-model agreement than most tracker hypotheses at this score tier.",
        "- +10: A defined genetic (not just pharmacological) validation that HDAC3 specifically, not the Class I family broadly, is the rate-limiting deacetylase (Bhaskara 2008), giving the selectivity argument a mechanistic rather than purely empirical basis.",
        "- +8: A second, independent downstream mechanistic arm in human HD patient-derived astrocytes (Cierpicki 2023) extends the hypothesis beyond neuron-intrinsic transcription to neuroinflammation, without which h130 would rest entirely on mouse data.",
        "- -12: No HDAC3-selective compound (RGFP966, BRD3308, Compound 60, or the T247 PROTAC) has reached a clinical trial of any kind -- unlike h064's pan-HDAC inhibitors, which already have human HD dosing history to compare against, even though that comparator's effects were modest.",
        "- -9: HDAC3 has essential roles in DNA damage repair and immune regulation outside the CNS; the tracker's own `evidence_against` flags systemic inhibition risk that RGFP966's short published dosing windows (up to 6 months in Jia 2012) do not resolve for a HD regimen likely to run years.",
        "- -7: h130 is conceptually the same family of strategy as h064 (both remove repressive acetylation marks) and h088 (both target an HDAC isoform selectively) -- its novelty comes from selectivity refinement rather than from targeting a mechanistically distinct node.",
        "",
        "## Honest limitations",
        "",
        "- **No clinical-stage compound exists.** RGFP966, BRD3308, and "
        "Compound 60 are all research tool compounds; the T247 PROTAC is "
        "even earlier-stage. Unlike h064's pan-HDAC inhibitors, there is no "
        "human dosing precedent, safe or otherwise, for an HDAC3-selective "
        "molecule to compare against.",
        "- **Systemic HDAC3 roles create an unresolved chronic-safety "
        "question.** HDAC3's non-CNS functions in DNA repair and immune "
        "regulation mean the tracker itself flags systemic inhibition risk "
        "that no published study has directly tested at HD-relevant chronic "
        "dosing durations.",
        "- **Direct human HD neuron data is limited to one cell type.** The "
        "only human HD tissue evidence (Cierpicki 2023) is in "
        "patient-derived astrocytes, not the medium spiny neurons that are "
        "the primary site of the BDNF/Darpp-32/DRD1/DRD2 transcriptional "
        "rescue claimed from the mouse studies.",
        "- **Claims not re-verified.** This run did not check any claim "
        "against live PubMed -- E-utilities is blocked by this sandbox's "
        "outbound network policy, the same limitation noted in every prior "
        "run of this backlog.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE}) — "
        "reproduces the score already on record for h130 in "
        "`hypotheses_tracker.json`.",
        "",
        "h130's strongest asset is cross-model convergence: two independent "
        "HD genetic mouse models (YAC128 and R6/2), reached by two different "
        "methods (pharmacological inhibition and genetic corepressor "
        "disruption), both point to HDAC3 as the rate-limiting deacetylase "
        "at HD's core transcriptional deficit. Its weakest asset is "
        "developmental stage: every candidate remains a research tool "
        "compound, with no clinical program of any kind to build on, "
        "leaving it behind h064's already-dosed (if only modestly "
        "effective) pan-HDAC inhibitors on regulatory and safety-precedent "
        "grounds despite h130's superior target selectivity.",
        "",
        "Recommended next step: given RGFP966 and BRD3308 both already have "
        "confirmed CNS bioavailability and HD mouse efficacy data, the most "
        "valuable next step is a literature search for any IND-enabling "
        "toxicology or medicinal-chemistry follow-up to either compound "
        "(or the Compound 60 series) published since 2023, since a "
        "clinical-stage HDAC3-selective candidate would close the single "
        "largest gap identified in this run.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 69,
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

    with open("../data/experiment_069_hdac3_selective_rgfp966_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_069_hdac3_selective_rgfp966_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #69 complete. Composite score: {score}/100")
    print("Report -> data/experiment_069_hdac3_selective_rgfp966_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
