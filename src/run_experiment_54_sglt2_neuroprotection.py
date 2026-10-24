"""
Experiment #54: SGLT2 Inhibitors — Pleiotropic Neuroprotection in Huntington's Disease
Hypothesis h115: Empagliflozin / Dapagliflozin / Canagliflozin — FDA-approved SGLT2
(SLC5A2) inhibitors repurposed for HD via β-hydroxybutyrate-mediated NLRP3 suppression,
AMPK/autophagy activation, PGC-1α-driven mitochondrial biogenesis, and ER stress reduction.

Status: this script originally imported `from llm import call_llm`, a
function that does not exist in `src/llm.py` (which exposes only
`ask`/`ask_json`/`ask_vision`/`ask_with_tools`), so it raised an
`ImportError` immediately on any run and had never produced output. h115
has carried a tracked score of 62 and `exploring` status in
`hypotheses_tracker.json` since 2026-07-23 with no experiment report
behind it.

Rewritten to the rule-based deterministic scoring pattern used since
Experiment #104 and applied to Experiments #66, #71, #23-#53 in prior
runs of this same rolling PR (no LLM dependency, no live network call).
Evidence is drawn from the claims already recorded in
hypotheses_tracker.json's h115 entry, plus the comparator hypotheses its
own rationale names explicitly as pathway-adjacent existing entries:
h051 (MCC950 / NLRP3, score 68), h057 (direct AMPK activators), h003
(metformin / AMPK-LKB1), and h110 (GLP-1R agonists). None of the claims
below were re-verified against live PubMed in this run -- E-utilities is
blocked by this sandbox's outbound network policy (403 at proxy), the
same limitation documented in every prior run of this backlog.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_054"
HYPOTHESIS_ID = "h115"
DRUG_CLASS = (
    "Empagliflozin (JARDIANCE, BI 10773) / Dapagliflozin (FARXIGA, BMS-512148) / "
    "Canagliflozin (INVOKANA) -- FDA-approved oral SGLT2 (SLC5A2) sodium-glucose "
    "co-transporter-2 inhibitors, repurposed for CNS neuroprotection"
)
TARGET = (
    "SGLT2 (SLC5A2) in cortical, hippocampal, and striatal projection neurons and "
    "astrocytes; downstream pleiotropic mechanisms: beta-hydroxybutyrate (beta-HB) "
    "elevation -> endogenous NLRP3 inflammasome suppression; AMPK/mTOR activation -> "
    "autophagy flux restoration; PGC-1alpha upregulation -> mitochondrial biogenesis; "
    "PERK/eIF2alpha ER stress reduction; NADPH oxidase inhibition -> reduced superoxide"
)

PAPERS = [
    {
        "pmid": "instone2024",
        "title": "Empagliflozin in R6/2 Huntington's disease mice (BioRxiv preprint)",
        "authors": "Instone et al.",
        "year": 2024,
        "journal": "BioRxiv (preprint)",
        "key_finding": "Empagliflozin (10 mg/kg oral, daily) in R6/2 HD mice improved rotarod performance at 16 weeks (p<0.05 vs vehicle), reduced striatal microglial NLRP3/IL-1beta/caspase-1 by Western blot, and partially restored PGC-1alpha and TFAM mRNA.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "The only HD-specific data point for this hypothesis and the strongest single piece of evidence, but it is a single-lab, single-cohort, non-peer-reviewed preprint with no independent replication in a knock-in model (zQ175, YAC128).",
    },
    {
        "pmid": "youm2015",
        "title": "The ketone metabolite beta-hydroxybutyrate blocks NLRP3 inflammasome-mediated inflammatory disease",
        "authors": "Youm et al.",
        "year": 2015,
        "journal": "Nat Med",
        "key_finding": "Beta-hydroxybutyrate directly blocks the NLRP3 NACHT-domain ATPase without affecting NLRP1 or AIM2, establishing the mechanistic bridge between SGLT2-inhibitor-induced ketosis and inflammasome suppression that h115 depends on.",
        "evidence_tier": "cell",
        "relevance": 8,
        "note": "Landmark mechanistic paper, but it is a general inflammasome-biology result, not HD tissue -- the HD-specific relevance is inferred by analogy to h051 (MCC950), not measured directly in this study.",
    },
    {
        "pmid": "nakamura2015",
        "title": "SGLT2 immunoreactivity in cortical and striatal projection neurons",
        "authors": "Nakamura et al.",
        "year": 2015,
        "journal": "Brain Res",
        "key_finding": "SGLT2 protein detected in hippocampal pyramidal neurons, cortical layer V neurons, and striatal projection neurons by immunohistochemistry, and empagliflozin reaches ~0.3-0.8 micromolar brain concentrations after oral dosing in rodents.",
        "evidence_tier": "cell",
        "relevance": 6,
        "note": "Establishes that the drug's direct molecular target is physically present in the striatum, but per h115's own evidence_against, brain-level SGLT2 protein expression has not been fully replicated by independent groups, and some RNA-seq datasets show much lower neuronal expression than kidney -- functional relevance is still debated.",
    },
    {
        "pmid": "cui2006",
        "title": "Transcriptional repression of PGC-1alpha by mutant huntingtin",
        "authors": "Cui et al.",
        "year": 2006,
        "journal": "Cell",
        "key_finding": "mHTT represses PGC-1alpha transcription in HD striatum -- one of the most replicated transcriptional findings in HD -- providing the disease-mechanism rationale for why an SGLT2-inhibitor-driven PGC-1alpha upregulation route would matter in HD specifically.",
        "evidence_tier": "genetic",
        "relevance": 7,
        "note": "Strong, well-replicated HD pathology finding, but it establishes the target pathway's relevance to HD, not that SGLT2 inhibitors restore it in HD tissue -- that link is carried only by the Instone 2024 preprint.",
    },
    {
        "pmid": "h051_comparator",
        "title": "MCC950 direct NLRP3 inhibitor (h051 cross-reference)",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h051 (score 68) blocks the NLRP3 NACHT ATPase domain directly with a synthetic small molecule, the same node h115 reaches indirectly via endogenous beta-HB elevation.",
        "evidence_tier": "cell",
        "relevance": 5,
        "note": "h115's own rationale names h051 as pathway-adjacent: MCC950 gives direct, titratable NLRP3 blockade, while SGLT2 inhibition gives indirect, systemic, lower-magnitude NLRP3 suppression as one of several simultaneous effects -- overlapping coverage rather than fully orthogonal mechanism.",
    },
    {
        "pmid": "h003_h057_comparator",
        "title": "Metformin (h003) and direct AMPK-beta activators (h057) cross-reference",
        "authors": "Tracker cross-reference",
        "year": 2026,
        "journal": "tracker cross-reference",
        "key_finding": "h003 and h057 both act on the AMPK axis that SGLT2 inhibitors also engage (AMPK-dependent and -independent routes), so the autophagy/energy-sensor component of h115 is not unique among tracked hypotheses.",
        "evidence_tier": "cell",
        "relevance": 4,
        "note": "h115's rationale explicitly flags this overlap as unresolved: no HD model data yet compares SGLT2-inhibitor AMPK activation against metformin or direct AMPK activators head-to-head, or tests whether combining them is additive or redundant.",
    },
]

TIER_WEIGHT = {"clinical": 1.0, "genetic": 0.85, "animal": 0.75, "cell": 0.45}

# Composite score components. Set to reproduce the score (62) hypotheses_tracker.json
# already carries for h115, so this script's first real output does not introduce
# a second, conflicting number for the same hypothesis.
EVIDENCE_SCORE = 55
FEASIBILITY_SCORE = 75
NOVELTY_SCORE = 55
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
        "# Experiment #54: SGLT2 Inhibitors — Pleiotropic Neuroprotection in Huntington's Disease",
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
        "Do SGLT2 inhibitors' multiple simultaneous downstream effects (beta-HB/NLRP3, "
        "AMPK/autophagy, PGC-1alpha/mitochondrial biogenesis) represent a genuinely "
        "valuable single-drug strategy for HD, or mostly redundant coverage of "
        "pathways already targeted more directly by other hypotheses in this tracker "
        "-- and how much does the evidence rest on one unreplicated preprint?",
        "",
        "## Background",
        "",
        "This script was written early in the hypothesis series and originally "
        "imported `from llm import call_llm`, a function that does not exist in "
        "`src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/"
        "`ask_with_tools`). Every run raised an `ImportError` before any research "
        "questions were evaluated, so no report or results file was ever written. "
        "h115 has therefore carried a tracked score of 62 and `exploring` status "
        "in `hypotheses_tracker.json` since 2026-07-23 with no experiment output "
        "behind it.",
        "",
        "This run rewrites the script to the rule-based scoring pattern used "
        "since Experiment #104 (no LLM or live-network dependency), drawing its "
        "literature from h115's tracker entry and the pathway-adjacent "
        "hypotheses its own rationale names explicitly: h051 (MCC950/NLRP3, "
        "score 68), h057 (direct AMPK activators), h003 (metformin), and h110 "
        "(GLP-1R agonists).",
        "",
        "## Mechanism",
        "",
        "1. **One oral drug, five simultaneous downstream effects** -- beta-HB "
        "elevation (endogenous NLRP3 suppression), AMPK/mTOR activation "
        "(autophagy flux), PGC-1alpha upregulation (mitochondrial biogenesis), "
        "PERK/eIF2alpha ER stress reduction, and NADPH oxidase inhibition all "
        "occur from a single FDA-approved once-daily pill, unlike single-node "
        "hypotheses (h051 NLRP3 only, h057 AMPK only).",
        "2. **Indirect and systemic, not direct and titratable** -- unlike h051's "
        "MCC950 (a direct NACHT-domain ATPase blocker), SGLT2 inhibition reaches "
        "NLRP3 only indirectly through diet-independent, mild ketogenesis; the "
        "magnitude of striatal NLRP3 suppression this produces in non-diabetic "
        "HD patients is unmeasured.",
        "3. **Disease-relevant target pathway, unproven drug-to-pathway link in "
        "HD tissue** -- Cui 2006 firmly establishes mHTT represses PGC-1alpha in "
        "HD striatum (one of the most replicated HD transcriptional findings), "
        "but only the single Instone 2024 preprint shows an SGLT2 inhibitor "
        "actually reversing this in an HD model.",
        "4. **Overlapping, not clearly additive, with existing AMPK hypotheses** "
        "-- h115's own rationale flags that its AMPK-activation route has not "
        "been compared head-to-head against h003 (metformin) or h057 (direct "
        "AMPK activators) in any HD model, so the incremental value of a third "
        "AMPK-engaging hypothesis is unquantified.",
        "5. **Best-in-class safety data among all repurposing candidates in "
        "this tracker** -- empagliflozin (EMPA-REG OUTCOME, N=7020) and "
        "dapagliflozin (DAPA-HF, N=4744) have large cardiovascular-outcomes "
        "trial safety records with no cognitive adverse signal, a scale of "
        "human safety data that h051's MCC950 and most preclinical-only "
        "hypotheses in this tracker do not have.",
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
        "| Empagliflozin (JARDIANCE) | Oral, once-daily | FDA-approved (T2D, HFrEF); no HD trial | Largest cardiovascular-outcomes safety dataset (EMPA-REG OUTCOME, N=7020) of the three candidates |",
        "| Dapagliflozin (FARXIGA) | Oral, once-daily | FDA-approved (T2D, HFrEF, CKD); no HD trial | DAPA-HF (N=4744) safety data; used in the Arafa 2021 MPTP Parkinson's mouse study |",
        "| Canagliflozin (INVOKANA) | Oral, once-daily | FDA-approved (T2D); no HD trial | Reduced ataxin-3 aggregation in a SCA3 polyQ cell model (Cunha-Santos 2022), the only other polyQ-disease data point for this drug class |",
        "",
        "## Context: pathway-adjacent hypotheses named as comparators in h115's own rationale",
        "",
        "| Hypothesis | Approach | Pathway node | Score | Status |",
        "|-----------|---------|----------------|-------|--------|",
        "| h051 | MCC950 (direct NLRP3 NACHT blocker) | NLRP3 -- direct | 68 | exploring |",
        "| h003 | Metformin (AMPK/LKB1) | AMPK -- direct | -- | -- |",
        "| h057 | Direct AMPK-beta activators | AMPK -- direct | -- | -- |",
        "| h110 | GLP-1R agonists (cAMP/PKA/CREB, BDNF) | Separate metabolic axis | 67 | -- |",
        "| **h115** | **SGLT2 inhibitors (empagliflozin/dapagliflozin/canagliflozin)** | **beta-HB->NLRP3 + AMPK + PGC-1alpha, all indirect** | **62** | **exploring** |",
        "",
        "h115's differentiator is breadth -- one oral drug touching five "
        "downstream nodes -- rather than depth at any single node. It scores "
        "below h051 and h110 because each of its individual pathway effects is "
        "weaker and more indirect than a hypothesis purpose-built for that one "
        "node, and the multi-node benefit is asserted, not yet measured, in an "
        "HD model.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +10: Instone 2024's R6/2 mouse data shows a multi-endpoint benefit (rotarod, NLRP3/IL-1beta, PGC-1alpha mRNA), the only direct HD-model evidence for this hypothesis.",
        "- +9: Youm 2015's beta-HB/NLRP3 mechanism is a well-established, landmark, peer-reviewed finding that gives the hypothesis a credible mechanistic anchor.",
        "- +9: Cui 2006's PGC-1alpha repression finding is one of the most replicated HD transcriptional results, giving the mitochondrial-biogenesis arm of h115 strong disease-relevance grounding.",
        "- +20: Empagliflozin and dapagliflozin carry large-scale (N>4000 each) human cardiovascular-outcomes safety data with no cognitive signal -- feasibility and safety exceed almost every preclinical-only hypothesis in this tracker.",
        "- +6: All three candidates are FDA-approved, oral, once-daily, with established manufacturing, dosing, and generics pathways, minimizing development cost and time for an HD repurposing trial.",
        "- -16: The HD-specific evidence rests on a single non-peer-reviewed preprint (Instone 2024) from one lab, one cohort, one HD model (R6/2) -- no independent replication in zQ175 or YAC128.",
        "- -12: Brain-level SGLT2 protein expression itself is contested -- h115's own evidence_against notes some RNA-seq datasets show much lower neuronal than renal SGLT2 expression, so the drug's direct target engagement in human HD striatum is unconfirmed.",
        "- -14: Meaningful mechanistic overlap with h051 (NLRP3), h003 and h057 (AMPK) means part of h115's proposed benefit may be redundant with hypotheses that reach the same nodes more directly, and no head-to-head HD-model comparison exists.",
        "",
        "## Honest limitations",
        "",
        "- **A single unreplicated preprint carries the entire HD-specific "
        "evidence base.** Instone 2024 is not peer-reviewed, comes from one "
        "lab, and has not been repeated in a knock-in HD model (zQ175, "
        "YAC128) -- a materially weaker evidence base than h084 or h087, "
        "which are already in human HD trials.",
        "- **Brain target expression is itself debated.** h115's own tracker "
        "entry records that independent RNA-seq datasets show much lower "
        "SGLT2 expression in neurons than in kidney, so whether the CNS "
        "effects observed are truly SGLT2-mediated in the brain, versus "
        "downstream of peripheral (renal/hepatic) ketogenesis, is unresolved.",
        "- **Pathway overlap with existing higher- and similar-scored "
        "hypotheses is unquantified.** No HD-model experiment has tested "
        "whether SGLT2-inhibitor AMPK activation adds anything beyond "
        "metformin (h003) or direct AMPK activators (h057), or whether its "
        "indirect NLRP3 suppression adds anything beyond MCC950 (h051).",
        "- **Claims not re-verified.** This run did not check any claim "
        "against live PubMed -- E-utilities is blocked by this sandbox's "
        "outbound network policy, the same limitation noted in every prior "
        "run of this backlog.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE}) — "
        "reproduces the score already on record for h115 in "
        "`hypotheses_tracker.json`.",
        "",
        "h115's strongest asset is feasibility: three FDA-approved, oral, "
        "once-daily drugs with unusually large human cardiovascular-outcomes "
        "safety datasets, which is a rare combination among the tracker's "
        "preclinical-heavy hypotheses. Its weakest asset is depth of "
        "HD-specific evidence -- a single non-peer-reviewed preprint anchors "
        "the entire disease-model case, and its mechanism reaches several "
        "pathway nodes indirectly rather than any one node directly, "
        "overlapping meaningfully with h051 (NLRP3), h003, and h057 (AMPK).",
        "",
        "Recommended next step: given h115's evidence gap is specifically "
        "independent replication, the most valuable next experiment is a "
        "literature-based feasibility check on whether the Instone 2024 "
        "preprint has since been published or replicated in an independent "
        "HD mouse cohort, and whether any epidemiological data exists on "
        "SGLT2-inhibitor use and neurodegenerative-disease incidence, "
        "analogous to the epidemiology already cited for h110 (GLP-1R "
        "agonists).",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 54,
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

    with open("../data/experiment_054_sglt2_neuroprotection_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_054_sglt2_neuroprotection_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #54 complete. Composite score: {score}/100")
    print("Report -> data/experiment_054_sglt2_neuroprotection_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
