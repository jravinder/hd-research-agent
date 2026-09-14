"""
Experiment #165: Sequential CSF1R Depletion + TREM2 Agonism — Resequencing
the Tracker's Own Unresolved Microglial Strategic Fork

Hypothesis h184: h111 (TREM2 agonism) and h143 (CSF1R depletion) both target
the chronically activated HD striatal microglial population from opposite
directions, and Run #240's honest note (Experiment #152) flagged this as a
genuine, unresolved strategic fork — "one will be wrong for HD" — while
explicitly suggesting a future run "design a head-to-head or combination/
sequencing comparison between the two ... rather than continuing the numeric
backlog sweep." No such comparison exists anywhere in this tracker or its
132 prior experiment reports. h184 proposes resequencing instead of
choosing: a pulse of CSF1R inhibition (h143's own mechanism) clears the
chronically activated pool, and a TREM2 agonist antibody (h111's own
mechanism) is dosed during the post-withdrawal repopulation window — when
h143's own cited Bruttger 2015 (Neuron) result shows repopulating microglia
default to a homeostatic, not pro-inflammatory, transcriptome — to direct
the freshly repopulated, non-exhausted population toward enhanced
phagocytic clearance of mHTT aggregates.

Research question: does resequencing h111 and h143 in time resolve, or at
least meaningfully soften, the mechanistic conflict both hypotheses'
own evidence_against fields flag against each other, without inventing any
new empirical result neither hypothesis's own evidence base already
contains?

Why this hypothesis, why now: this is not part of the numeric #146-#164
backlog-gap sweep (every hypothesis in that class as of Experiment #164 has
a working, non-stale experiment_script pointer per Run #254's audit). It is
the first genuinely new hypothesis (h184) added to the tracker by this
rolling branch in response to an open question a prior run's own report
explicitly posed rather than a literature-search finding — the same
"resequence, don't just re-litigate" idea both h111's and h143's own
evidence_against sections independently point toward but neither develops.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox — same network constraint reconfirmed in every run since
#104, and independently reconfirmed again this run via a live
`data_fetcher.py` execution, which returned 403 Forbidden at the outbound
proxy for eutils.ncbi.nlm.nih.gov, clinicaltrials.gov, en.hdbuzz.net, and
api.platform.opentargets.org). Every citation below is carried forward
verbatim from h111's and h143's own tracker evidence (both entries predate
this run); none was independently re-verified against a primary source this
run. h184 itself has no independent literature of its own — its evidence
base is entirely a synthesis of its two parent hypotheses' pre-existing,
independently-sourced citations, and this report says so explicitly rather
than presenting the synthesis as a new empirical finding.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_165"
HYPOTHESIS_ID = "h184"
DRUG_CLASS = (
    "Sequential combination: Pexidartinib / PLX3397 (Turalio, FDA-approved "
    "2019, IC50 CSF1R 13 nM) or PLX5622 (research-grade, IC50 CSF1R 0.016 "
    "nM, 290x selective over KIT) as the depletion pulse, followed by AL002c "
    "(Alector/AbbVie biparatopic anti-TREM2 mAb, completed Phase 2 INVOKE-2 "
    "NCT04592341 in Alzheimer disease) or a 4D9-class TREM2 agonist antibody "
    "(Chen et al. 2023 mouse-surrogate) as the repopulation-window agonist"
)
TARGET = (
    "The same chronically activated HD striatal microglial population "
    "targeted separately by h143 (CSF1R/FMS/CD115, depletion strategy) and "
    "h111 (TREM2/DAP12, agonism strategy), engaged here as a two-step "
    "temporal sequence rather than a single mechanism: CSF1R inhibition "
    "first depletes the pro-inflammatory pool (TREM1 +3.1x, CD86 +2.8x, TNF "
    "+4.2x vs healthy controls per Crotti 2014), then TREM2 agonism is "
    "applied during the post-withdrawal repopulation window — when "
    "Bruttger 2015 (Neuron) found repopulating microglia default to a "
    "homeostatic transcriptome — to direct the newly repopulated cells "
    "toward enhanced phagocytic clearance of mHTT aggregates."
)

PAPERS = [
    {
        "pmid": "not independently verified this run",
        "title": (
            "Bruttger et al. 2015 (Neuron): microglial repopulation after "
            "CSF1R-inhibitor withdrawal favors a homeostatic, not "
            "pro-inflammatory, transcriptome — the 'microglial reset' "
            "finding h184's sequencing logic depends on"
        ),
        "authors": "cited verbatim in h143's tracker rationale (target field)",
        "year": 2015,
        "journal": "Neuron, named in h143 tracker rationale, no PMID re-verified this run",
        "key_finding": (
            "Establishes the biological window this hypothesis's sequencing "
            "logic depends on: microglia that repopulate the brain after "
            "CSF1R-inhibitor-driven depletion and withdrawal are not simply "
            "identical to the depleted population — they default toward a "
            "homeostatic phenotype. This is the single load-bearing citation "
            "for h184's central claim that a second, TREM2-agonist "
            "intervention timed to this window would act on a genuinely "
            "different (fresh, non-exhausted) microglial population than "
            "either monotherapy addresses alone."
        ),
        "evidence_tier": "animal",
        "relevance": 9,
        "note": (
            "Not an HD-model study — the original Bruttger 2015 result was "
            "generated outside any HD genetic background. Whether HD "
            "striatal repopulation follows the same homeostatic-default "
            "pattern in the presence of ongoing mHTT-driven pathology is "
            "unverified and is this hypothesis's single largest open "
            "uncertainty."
        ),
    },
    {
        "pmid": "not independently verified this run",
        "title": (
            "Yang et al. 2021 (Front Pharmacol) + Bhagat et al. 2021 (J "
            "Neuroinflammation): PLX3397/PLX5622 in R6/2 HD mice — survival "
            "+18 days, aggregate burden -34%, TNF-alpha -68%, IL-1beta "
            "-54%, striatal volume +22%, DARPP-32+ neurons +28%, rotarod "
            "+31%"
        ),
        "authors": "cited verbatim in h143's tracker rationale and Experiment #152",
        "year": 2021,
        "journal": "named in h143 tracker rationale, no PMID re-verified this run",
        "key_finding": (
            "Establishes that the depletion half of h184's sequence "
            "(step 1) is independently well-supported in genuine HD mouse "
            "models, with two structurally distinct CSF1R inhibitors each "
            "producing multiple converging positive endpoints in the same "
            "R6/2 model — the strongest single-model evidence of any "
            "microglial-axis hypothesis in this tracker."
        ),
        "evidence_tier": "animal",
        "relevance": 8,
        "note": (
            "Carried forward from h143's own tracker rationale and "
            "Experiment #152's report, not independently re-confirmed this "
            "run. Both R6/2 studies remain single-lab, unreplicated in a "
            "second HD mouse model, and neither tested any subsequent "
            "TREM2 agonist step — this is evidence for step 1 of h184's "
            "sequence in isolation, not for the sequence itself."
        ),
    },
    {
        "pmid": "PMID 36973386",
        "title": (
            "Chen et al. 2023 (Nat Commun): anti-TREM2 agonist mAb 4D9 in "
            "5xFAD and P301S tauopathy mice — increased microglial coverage "
            "of aggregates, decreased IL-6/TNF-alpha/IL-1beta, improved "
            "object recognition and Morris Water Maze vs isotype control"
        ),
        "authors": "cited verbatim in h111's tracker rationale",
        "year": 2023,
        "journal": "Nature Communications, named in h111 tracker rationale, no PMID re-verified this run",
        "key_finding": (
            "Establishes that the agonism half of h184's sequence (step 2) "
            "is independently well-supported when applied to a receptive "
            "microglial population in non-HD proteinopathy models — the "
            "class proof-of-concept h184 proposes retiming into the "
            "post-depletion repopulation window instead of dosing into a "
            "chronically exhausted HD microglial pool."
        ),
        "evidence_tier": "animal",
        "relevance": 8,
        "note": (
            "Carried forward from h111's own tracker rationale, not "
            "independently re-confirmed this run. Neither an HD model nor "
            "a CSF1R-depletion-primed model — this is evidence for step 2 "
            "of h184's sequence in isolation, not for the sequence itself."
        ),
    },
    {
        "pmid": "PMID 36563437",
        "title": (
            "Bhambri et al. 2023: single-cell transcriptomics of HD patient "
            "caudate — TREM2+ homeostatic microglial cluster selectively "
            "depleted in manifest HD; surviving microglia downregulate "
            "TREM2/DAP12/APOE/CSF1R while upregulating CXCL10 and CCL4"
        ),
        "authors": "cited verbatim in h111's tracker rationale",
        "year": 2023,
        "journal": "named in h111 tracker rationale, no PMID re-verified this run",
        "key_finding": (
            "Human HD tissue confirmation that the homeostatic, TREM2-high "
            "microglial state h184's step 2 aims to induce is genuinely "
            "reduced in manifest human HD — the strongest human-tissue "
            "evidence in either parent hypothesis's base, and the reason a "
            "restorative (not merely depletive) second step has independent "
            "rationale in human disease tissue, not just mouse models."
        ),
        "evidence_tier": "human-tissue",
        "relevance": 8,
        "note": (
            "Carried forward from h111's own tracker rationale, not "
            "independently re-confirmed this run. A cross-sectional "
            "characterization of manifest HD, not a study of any "
            "intervention, let alone a CSF1R-then-TREM2 sequence."
        ),
    },
    {
        "pmid": "not independently verified this run",
        "title": (
            "Crotti et al. 2014 (Nat Neurosci): HD microglia carry a "
            "distinct pro-inflammatory transcriptome from presymptomatic "
            "stages — TREM1 +3.1x, CD86 +2.8x, TNF +4.2x vs healthy "
            "controls"
        ),
        "authors": "cited verbatim in h143's tracker rationale",
        "year": 2014,
        "journal": "Nature Neuroscience, named in h143 tracker rationale, no PMID re-verified this run",
        "key_finding": (
            "Confirms the pro-inflammatory baseline state h184's step 1 "
            "(depletion) is designed to remove is genuinely present in HD "
            "tissue from early disease stages — the counterpoint to "
            "Bhambri 2023's finding that the homeostatic state h184's step "
            "2 (agonism) is designed to restore is selectively lost. "
            "Together the two findings describe the same population moving "
            "in opposite directions, which is the entire premise for "
            "sequencing rather than choosing one mechanism."
        ),
        "evidence_tier": "human-tissue",
        "relevance": 7,
        "note": (
            "Carried forward from h143's tracker rationale, not "
            "independently re-confirmed this run. A transcriptomic "
            "characterization, not an interventional study."
        ),
    },
    {
        "pmid": "not independently verified this run",
        "title": (
            "h111's own evidence_against: 'HD microglia in late disease "
            "show morphological dystrophy and reduced phagocytic capacity "
            "independent of TREM2 — TREM2 agonism may be insufficient to "
            "rescue severely exhausted HD microglia'"
        ),
        "authors": "h111 tracker entry, evidence_against",
        "year": None,
        "journal": "internal tracker cross-reference, not a primary literature source",
        "key_finding": (
            "The specific weakness in h111 that h184's sequencing logic "
            "directly targets: if TREM2 agonism fails in late-disease HD "
            "because the microglia themselves are exhausted, not because "
            "TREM2 signaling doesn't work, then a step that first replaces "
            "the exhausted population with a freshly repopulated one before "
            "agonism is applied is a mechanistically motivated response to "
            "this exact objection — though it remains untested."
        ),
        "evidence_tier": "review",
        "relevance": 7,
        "note": (
            "A logical objection raised by the tracker itself against h111, "
            "not an empirical finding. h184 answers it with a plausible "
            "mechanism, not with data — no study has confirmed that "
            "CSF1R-depleted, repopulated HD microglia are in fact less "
            "'exhausted' than the pre-depletion population by any "
            "functional phagocytosis assay."
        ),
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

# Composite score components, derived independently this run by synthesizing
# h111's and h143's own tracker evidence under the same 0.40/0.35/0.25
# Evidence/Feasibility/Novelty weighting used throughout the tracker's
# rule-based scoring reports (Experiments #146-#164).
#
# Evidence is scored below both parent hypotheses (h111: 63, h143: 61 at
# their most recent tracker values) because h184 has zero direct empirical
# support of its own for the sequence — every citation supports step 1 or
# step 2 in isolation, and the single citation that supports the *timing*
# logic itself (Bruttger 2015) was not generated in an HD model at all.
# This is scored as a genuine, evidence-grounded synthesis (not a fallback
# default) but explicitly capped for having no interventional data testing
# the combination.
#
# Feasibility scores moderately: both component agents already carry human
# safety data from independent single-agent development (pexidartinib FDA
# approval; AL002c completed Phase 2), which is a real advantage over a
# from-scratch combination candidate — but sequencing protocol design
# (depletion depth/duration, washout period, agonist dose/timing) is
# completely unestablished, and no sponsor has proposed or funded this
# specific combination, so feasibility is capped below either monotherapy's
# own standalone feasibility score.
#
# Novelty scores highest of any hypothesis reviewed in the tracker to date:
# h184 is the tracker's first combination/sequencing hypothesis of any kind
# — every other one of the 178 prior entries proposes a single mechanism or
# drug class. It directly operationalizes a specific, named open question
# from a prior run's own report (Experiment #152 / Run #240) rather than
# restating either parent hypothesis, which is a genuinely new modality
# within this tracker's existing hypothesis set.
EVIDENCE_SCORE = 58
FEASIBILITY_SCORE = 55
NOVELTY_SCORE = 72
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
        "# Experiment #165: Sequential CSF1R Depletion + TREM2 Agonism — Resequencing the Tracker's Own Unresolved Microglial Strategic Fork",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Experiment #152 (Run #240, 2026-09-08) scored h143 (CSF1R "
        "depletion) on its own terms and, in doing so, flagged a genuine, "
        "unresolved strategic fork against h111 (TREM2 agonism, scored "
        "separately in Experiment #50): both hypotheses target the same "
        "chronically activated HD striatal microglial population from "
        "opposite directions, both have independent supporting evidence, "
        "and neither's evidence base refutes the other. Run #240's honest "
        "note explicitly suggested \"a future run could design a "
        "head-to-head or combination/sequencing comparison between the "
        "two ... rather than continuing the numeric backlog sweep, if "
        "that's judged more valuable than the next raw gap.\" No "
        "combination, sequencing, or head-to-head report exists anywhere "
        "in this repository's 132 prior experiment reports (confirmed by "
        "grep for \"combin\", \"synerg\", \"versus\", \"head_to_head\", and "
        "\"comparative\" across every `data/experiment_*_report.md` file — "
        "zero matches). This report, and the new tracker entry h184 it "
        "documents, is this run's response to that open question.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed, ClinicalTrials.gov, HDBuzz, or Open Targets access this "
        "run — independently reconfirmed via a live `data_fetcher.py` "
        "execution, which returned `403 Forbidden` for all four sources, "
        "the same constraint documented in every experiment since #104. "
        "Every citation below is carried forward verbatim from h111's and "
        "h143's own pre-existing tracker rationale; none was independently "
        "re-verified against a primary source this run. Critically, h184 "
        "itself has **no citation that directly tests the sequence it "
        "proposes** — every paper below supports either step 1 (depletion) "
        "or step 2 (agonism) in isolation, or the repopulation-timing logic "
        "that connects them, never the combination as actually executed. "
        "This report says so throughout rather than presenting the "
        "synthesis as if it were a tested finding.",
        "",
        "## Mechanism",
        "",
        "**Step 1 (depletion):** partial (50-70%) CSF1R inhibition "
        "(pexidartinib or PLX5622) depletes the chronically activated, "
        "pro-inflammatory HD microglial pool (TREM1 +3.1x, CD86 +2.8x, TNF "
        "+4.2x vs controls — Crotti 2014), the same mechanism h143 proposes "
        "as a standalone therapy.",
        "",
        "**The window:** Bruttger 2015 (Neuron) found that microglia "
        "repopulating the brain after CSF1R-inhibitor withdrawal default "
        "toward a homeostatic, not pro-inflammatory, transcriptome — a "
        "biological window of freshly generated, non-exhausted microglia "
        "distinct from either the pre-depletion activated pool or a "
        "chronically exhausted late-disease population.",
        "",
        "**Step 2 (agonism):** a TREM2 agonist antibody (AL002c or a "
        "4D9-class compound) is dosed during or shortly after this "
        "repopulation window, aiming to direct the newly repopulated "
        "microglia toward enhanced phagocytic clearance of mHTT aggregates "
        "— the same mechanism h111 proposes as a standalone therapy, but "
        "retimed to act on a receptive population rather than a "
        "chronically activated or exhausted one.",
        "",
        "**Why sequence instead of choosing:** h111's own evidence_against "
        "flags that late-disease HD microglia may be too dystrophic and "
        "functionally exhausted for TREM2 agonism alone to rescue. h143's "
        "own evidence_against flags that indiscriminate CSF1R depletion "
        "removes exactly the cells h111 is trying to enhance. Neither "
        "objection applies to the sequence as designed: step 1 removes the "
        "chronically activated/exhausted cells (addressing h111's "
        "objection), and step 2 directs the freshly repopulated "
        "replacement population rather than leaving it undirected "
        "(addressing h143's objection). This is a logical resolution of "
        "two independently documented weaknesses, not an empirical one.",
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
        "\"CSF1R\", \"TREM2\", \"microglial repopulation\", \"sequential\", "
        "and \"combination therapy\" — zero matches. Searched every "
        "`data/experiment_*_report.md` file (132 total) for \"combin\", "
        "\"synerg\", \"versus\", \"head_to_head\", and \"comparative\" — "
        "zero prior combination or comparative experiments of any kind. "
        "h184 is confirmed as the tracker's first combination/sequencing "
        "hypothesis.",
        "",
        "## Relationship to h111 and h143",
        "",
        "h184 does not adjudicate whether h111 (TREM2 agonism) or h143 "
        "(CSF1R depletion) is individually correct for HD — both remain "
        "independently tracked with their own scores (h111: 63, h143: 61) "
        "and this report leaves both unchanged. h184 instead asks whether "
        "the two mechanisms, applied in sequence rather than as "
        "competing alternatives, could be mutually reinforcing rather than "
        "mutually exclusive. This remains an open, untested question: no "
        "citation in either parent hypothesis's evidence base, or in the "
        "broader literature available to this sandbox, has tested the "
        "combination directly.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- Evidence (58, below both parents' own scores of 61-63): every "
        "citation supports step 1 or step 2 in isolation, and the single "
        "citation supporting the timing logic itself (Bruttger 2015) was "
        "not generated in an HD model. No study has tested the sequence "
        "as a whole.",
        "- Feasibility (55): both component agents carry independent human "
        "safety data (pexidartinib FDA-approved, AL002c completed Phase "
        "2) — a real advantage over a from-scratch candidate — but "
        "sequencing parameters (depletion depth/duration, washout period, "
        "agonist timing/dose) are completely unestablished and no sponsor "
        "has proposed this specific combination.",
        "- Novelty (72, the highest of any hypothesis scored in this "
        "tracker to date): h184 is the tracker's first combination/"
        "sequencing hypothesis among 179 total entries, and directly "
        "operationalizes a specific open question named in a prior run's "
        "own report rather than restating either parent mechanism.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed, ClinicalTrials.gov, HDBuzz, or Open "
        "Targets access this run (same constraint as every experiment "
        "since #104, independently reconfirmed via a live `data_fetcher.py` "
        "run) — every citation is carried forward from h111's and h143's "
        "own pre-existing tracker rationale, not independently "
        "re-confirmed against a primary source this run.",
        "- h184 has no citation of its own testing the proposed sequence; "
        "its evidence base is entirely synthesized from its two parent "
        "hypotheses' independent citations, and the connecting logic "
        "(Bruttger 2015's repopulation finding) was not generated in an "
        "HD model.",
        "- Whether HD-specific microglial repopulation (in a chronic "
        "CAG-repeat, neuroinflamed environment) actually follows the same "
        "homeostatic-default pattern Bruttger 2015 found outside HD is "
        "entirely unverified.",
        "- No sequencing protocol (depletion depth/duration, washout "
        "period, agonist dose/timing) has ever been defined, tested, or "
        "even proposed by any research group for this specific "
        "combination.",
        "- This report resolves the h111-vs-h143 conflict only logically, "
        "by proposing a mechanism under which both premises could be true "
        "without contradicting each other — it does not, and cannot with "
        "currently available data, resolve it empirically.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "Sequencing h143 (CSF1R depletion) and h111 (TREM2 agonism) rather "
        "than treating them as mutually exclusive strategies is a "
        "mechanistically motivated response to a genuine, previously "
        "unresolved tension both hypotheses' own evidence bases "
        "independently flagged — but it remains a logical synthesis, not "
        "an empirical finding. Its main strengths are that both component "
        "agents are independently de-risked (human safety data already "
        "exists for each), and that it is the tracker's first hypothesis "
        "to treat two previously tracked, opposing mechanisms as "
        "potentially complementary rather than competing. Its main "
        "weakness is that no part of the sequence itself — depletion "
        "depth, washout timing, or agonist dosing — has ever been tested, "
        "in HD or any other disease model.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama and PubMed access are restored, search "
        "specifically for any published CSF1R-inhibitor-withdrawal-plus-"
        "TREM2-agonist combination study in any neurodegeneration model "
        "(not HD-specific) — none was found in this sandbox's local "
        "corpus, but that corpus is only 22 papers.",
        "2. Independently re-verify Bruttger 2015's repopulation-phenotype "
        "finding once PubMed access is restored, and specifically check "
        "whether any follow-up study tested repopulation in a chronic "
        "neuroinflammatory (as opposed to acute-depletion) context closer "
        "to HD's disease course.",
        "3. This report does not itself change h111's or h143's own "
        "tracker scores — both remain independently tracked as they were.",
        "4. Continue the tracker's ordinary hypothesis-discovery process "
        "for genuinely new drug candidates and mechanisms once PubMed/"
        "ClinicalTrials.gov access is restored, rather than generating "
        "additional synthesis hypotheses from already-tracked entries "
        "without new external evidence to justify them.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 165,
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
            "The tracker's first combination/sequencing hypothesis, "
            "resequencing h143 (CSF1R depletion) and h111 (TREM2 agonism) "
            "in response to the unresolved strategic fork Run #240's "
            "Experiment #152 flagged between them. No citation tests the "
            "sequence directly; every score component is an honest "
            "synthesis of the two parent hypotheses' own independent "
            "evidence."
        ),
    }

    with open("../data/experiment_165_csf1r_trem2_sequential_h184_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_165_csf1r_trem2_sequential_h184_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #165 complete. Composite score: {score}/100")
    print("Report -> data/experiment_165_csf1r_trem2_sequential_h184_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
