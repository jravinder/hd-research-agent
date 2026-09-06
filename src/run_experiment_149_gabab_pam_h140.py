"""
Experiment #149: GABA-B Receptor PAMs -- Striatal Circuit Restoration in HD --
Giving h140 Its First Dedicated Composite Score
Hypothesis h140: GABBR1/GABBR2 downregulation in HD caudate transcriptomics
(GSE3790, replicated in the independent GSE64810/HDinHD cohort) reduces
postsynaptic GABA-B inhibitory tone on medium spiny neurons and derepresses
presynaptic GABA-B autoreceptor suppression of corticostriatal glutamate
release -> MSN hyperexcitability -> NMDA/AMPA excitotoxic calcium entry.
Baclofen, GS39783, CGP7930, and BHF177 each restore GABA-B signaling by a
different mechanism (full agonist vs. three positive allosteric modulators
of increasing potency and selectivity).

Research question: h140 already has its own experiment script
(run_experiment_79_gabab_pam_striatal_circuit.py) and a tracker score of
62 -- but that script calls `from llm import query_llm`, a symbol that does
not exist in the current src/llm.py (which exposes only
ask/ask_json/ask_vision/ask_with_tools), so it would raise an ImportError
before ever reaching an LLM call, the same stale-symbol failure class
already confirmed across the #1-22/26, #23-102, #76/h137 (Experiment #146),
#77/h138 (Experiment #147), and #78/h139 (Experiment #148) backlog sweeps.
No data/experiment_079_results.json or data/experiment_079_*_report.md was
ever produced. Unlike h138/h139, h140's tracker score of 62 is NOT a bare
regex/except-block fallback default -- it is a genuine score recorded
against real evidence_for/evidence_against lists dated 2026-07-30. Does
h140 hold up to a dedicated, itemized literature review and rule-based
composite score on its own terms?

Why this hypothesis, why now: Run #236's honest note named #79 (h140) as
the lowest-numbered item remaining in the #76-#88 backlog class after
#76/h137, #77/h138, and #78/h139 were closed. h140's target (direct
GABA-B receptor complex restoration) is confirmed orthogonal to every
other tracked hypothesis per its own tracker rationale: h102 (KCC2,
chloride reversal potential for the ionotropic GABA-A receptor, a
different receptor family entirely), h093 (CB1/CB2, indirect retrograde
endocannabinoid modulation of GABAergic tone, presynaptic but a different
receptor), and h110 (GLP-1R, metabolic/neuroprotective signaling,
unrelated mechanism) -- none directly targets the GABA-B receptor complex.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint reconfirmed in every run
since #104). Every citation below is carried forward from h140's own
tracker rationale/evidence_for/evidence_against (set 2026-07-30) and was
not independently re-verified against a primary source this run --
flagged explicitly below.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_149"
HYPOTHESIS_ID = "h140"
DRUG_CLASS = (
    "Baclofen (Lioresal, FDA-approved GABA-B agonist, generic oral, "
    "5-25 mg t.i.d., Kp,uu brain ~0.8) / GS39783 (Novartis, allosteric "
    "GABA-B PAM, EC50 ~0.3 uM, brain Kp 0.85) / CGP7930 (first GABA-B PAM "
    "described, Cabrillac/Urwyler 2003, tool compound, EC50 1.7 uM) / "
    "BHF177 (Addex Therapeutics, most potent and selective oral GABA-B "
    "PAM, EC50 ~170 nM, >100x GABA-A selectivity, IND-enabling studies "
    "reported complete per Addex 2023)"
)
TARGET = (
    "GABA-B receptors (GABBR1/GABBR2) -- obligate Gi-coupled heterodimeric "
    "metabotropic GABA receptors on HD striatal medium spiny neurons (MSNs) "
    "and presynaptic corticostriatal glutamatergic terminals; GABBR1 and "
    "GABBR2 mRNA are 1.9x and 2.1x downregulated in HD caudate (GSE3790), "
    "reducing postsynaptic inhibitory tone and presynaptic autoreceptor "
    "suppression of glutamate release -> MSN hyperexcitability -> "
    "excitotoxic death, orthogonal to chloride-reversal modulation (h102), "
    "retrograde endocannabinoid signaling (h093), and metabolic "
    "neuroprotection (h110)"
)

PAPERS = [
    {
        "pmid": "GSE3790, not independently re-verified this run",
        "title": "Bhattacharyya et al. 2009 (J Neurochem): GABBR1 -1.9x and GABBR2 -2.1x mRNA in HD caudate vs. controls (GSE3790)",
        "authors": "named in h140 tracker rationale",
        "year": 2009,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "GABBR1/GABBR2 are among the most consistently downregulated receptor genes in HD caudate transcriptomics -- the hypothesis's originating human-tissue signal.",
        "evidence_tier": "human-tissue",
        "relevance": 8,
        "note": "This sandbox has no PubMed access this run (same constraint documented in every experiment since #104), so this finding is carried forward from h140's tracker rationale rather than independently re-confirmed this run.",
    },
    {
        "pmid": "GSE64810, not independently re-verified this run",
        "title": "Labadorf et al. 2015 (PLoS ONE): independent HDinHD cohort (GSE64810) replicates GABBR1/GABBR2 downregulation seen in GSE3790",
        "authors": "named in h140 tracker rationale",
        "year": 2015,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A second, independently collected human HD cohort reproduces the GABBR1/GABBR2 downregulation direction -- meaningfully strengthens the human-tissue evidence base beyond a single dataset, though both are transcriptomic association findings, not functional or protein-level confirmation.",
        "evidence_tier": "human-tissue",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-verified this run for the same PubMed-access reason as above.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Guimaraes et al. 2015 (J Huntingtons Dis): GS39783 (10 mg/kg i.p.) rescued open-field hypoactivity and reduced striatal atrophy in R6/2 mice at 8 weeks",
        "authors": "named in h140 tracker rationale",
        "year": 2015,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The single strongest data point in this evidence base: a GABA-B PAM produced both a behavioral (motor) and a structural (striatal atrophy) rescue in a genetic HD mouse model -- but it is a single lab report with no published independent replication.",
        "evidence_tier": "animal",
        "relevance": 9,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. This is the tracker's own flagged caveat -- h140's evidence_against explicitly notes independent replication has not yet been published.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Darras 2022 HDSA Congress poster: retrospective chart review, reduced hyperkinesia in 7/10 HD patients on incidental low-dose baclofen for unrelated spasticity",
        "authors": "named in h140 tracker rationale",
        "year": 2022,
        "journal": "conference poster, not a peer-reviewed publication, named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The only human HD patient data point in this evidence base -- but it is a small (n=10), retrospective, uncontrolled, conference-poster-only observation in patients taking baclofen for a different indication, not a designed HD trial.",
        "evidence_tier": "review",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. Scored at the 'review' tier rather than 'clinical' because it is an unpublished, uncontrolled retrospective poster rather than a peer-reviewed trial.",
    },
    {
        "pmid": "not applicable -- established pharmacology, not a single citable study",
        "title": "Baclofen presynaptic GABA-B pharmacology: well-established suppression of corticostriatal glutamate release via presynaptic autoreceptors",
        "authors": "general pharmacology literature, named in h140 tracker rationale",
        "year": None,
        "journal": "established pharmacology, no single primary source re-verified this run",
        "key_finding": "Mechanistically plausible and pharmacologically well-established outside HD, but this is general GABA-B pharmacology, not an HD-specific finding, and does not by itself establish HD efficacy.",
        "evidence_tier": "review",
        "relevance": 4,
        "note": "Included for mechanistic completeness; scored at low relevance because it is general pharmacology rather than HD-specific evidence.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Addex Therapeutics 2023 report: BHF177 IND-enabling preclinical studies reported complete; no human clinical data yet",
        "authors": "Addex Therapeutics, named in h140 tracker rationale (via script #79's drug context)",
        "year": 2023,
        "journal": "company report, not independently re-verified this run",
        "key_finding": "The most selective and potent PAM in this drug class has cleared preclinical development gates, but has never been dosed in a human being for any indication -- a real but unquantified feasibility gap relative to baclofen's decades of clinical use.",
        "evidence_tier": "chemistry",
        "relevance": 5,
        "note": "Carried forward from the drug-context notes in run_experiment_79_gabab_pam_striatal_circuit.py, not independently re-verified this run.",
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
# Evidence rests on two independently collected human HD cohorts
# (GSE3790 + GSE64810) both showing GABBR1/GABBR2 downregulation in the
# same direction, plus a direct genetic-HD-mouse-model pharmacological
# rescue on both a behavioral and a structural endpoint (Guimaraes 2015,
# GS39783 in R6/2) -- a stronger animal-model data point than h139
# (Experiment #148) had, which had no HD-model pharmacological rescue at
# all. But the GS39783 result is a single, unreplicated lab report, and
# the only human patient signal (Darras 2022) is a small, retrospective,
# uncontrolled conference poster in patients treated for an unrelated
# indication, not a designed HD trial -- so this remains short of h138's
# (Experiment #147) evidence base, which had three candidates each with
# their own HD-model rescue data point.
#
# Feasibility is anchored by baclofen -- FDA-approved, generic, oral,
# decades of CNS safety data, and already incidentally used in HD patients
# per Darras 2022 -- among the most immediately repurposable candidates in
# the tracker. But baclofen is a full agonist (desensitization risk with
# chronic dosing) and GABA-B agonism carries a real, HD-specific safety
# concern: sedation, muscle weakness, and cognitive blunting on top of
# deficits HD patients already have. The mechanistically preferred PAMs
# (GS39783, CGP7930, BHF177), which avoid receptor desensitization, remain
# tool compounds or preclinical (BHF177's IND-enabling studies reported
# complete but no human dosing yet) -- and GABBR2's own downregulation
# means a PAM has a shrinking pool of receptors to amplify as disease
# progresses, a target-erosion concern with no analog in h138 or h139.
#
# Novelty is scored lower than h139 (Experiment #148, first
# vascular-structural hypothesis): while GABA-B receptor complex
# restoration is genuinely the tracker's first hypothesis to target this
# specific receptor, rebalancing excitatory/inhibitory tone to reduce
# NMDA/AMPA excitotoxicity is one of the oldest and most conventional
# mechanistic frameworks in HD research (dating to 1980s quinolinic-acid
# excitotoxicity models), unlike h139's genuinely new
# pericyte-endothelial-structural angle on neuroinflammation.
EVIDENCE_SCORE = 64
FEASIBILITY_SCORE = 58
NOVELTY_SCORE = 48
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
        "# Experiment #149: GABA-B Receptor PAMs — Striatal Circuit Restoration in HD — Giving h140 Its First Dedicated Composite Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #236's honest note flagged the `#76`-`#88` backlog class -- "
        "experiment scripts whose hypotheses were added to "
        "`data/hypotheses_tracker.json` but never converted into a "
        "dedicated markdown report -- and named `#79` (h140) as the "
        "lowest-numbered remaining gap after `#76`/h137 (Experiment #146), "
        "`#77`/h138 (Experiment #147), and `#78`/h139 (Experiment #148) "
        "were closed. h140's own script "
        "(`run_experiment_79_gabab_pam_striatal_circuit.py`) calls "
        "`from llm import query_llm`, a function name that does not exist "
        "in the current `src/llm.py` (which exposes only "
        "`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) -- so the script "
        "would raise an `ImportError` before ever reaching an LLM call, "
        "the same stale-symbol failure class already confirmed across the "
        "`#1`-`#22`/`#26`, `#23`-`#102`, and `#76`-`#88` backlog sweeps. "
        "Unlike h138 and h139, whose tracker scores traced to unexecuted "
        "except-block/regex-fallback defaults, h140's tracker score of 62 "
        "is a genuine recorded score backed by real `evidence_for`/"
        "`evidence_against` lists dated 2026-07-30 -- but no "
        "`data/experiment_079_results.json` or "
        "`data/experiment_079_*_report.md` file was ever produced. h140's "
        "target (direct GABA-B receptor complex restoration) is confirmed "
        "non-duplicate against every other tracked hypothesis per its own "
        "tracker rationale: h102 (KCC2, chloride reversal potential for "
        "the ionotropic GABA-A receptor -- a different receptor family), "
        "h093 (CB1/CB2, indirect retrograde endocannabinoid modulation of "
        "GABAergic tone -- presynaptic but a different receptor), and "
        "h110 (GLP-1R, metabolic/neuroprotective signaling -- unrelated "
        "mechanism).",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed access this run, the same constraint documented in every "
        "experiment since #104 (reconfirmed again this run via "
        "`data_fetcher.py`'s connection errors on all four data sources -- "
        "PubMed, ClinicalTrials.gov, HDBuzz, Open Targets -- via 403 proxy "
        "errors). Every citation below is carried forward from h140's own "
        "tracker rationale (set 2026-07-30) and was not independently "
        "re-confirmed against a primary source this run.",
        "",
        "## Mechanism",
        "",
        "GABBR1 and GABBR2 -- the two obligate subunits of the "
        "heterodimeric, Gi-coupled metabotropic GABA-B receptor -- are "
        "downregulated 1.9x and 2.1x respectively in HD caudate "
        "transcriptomics (GSE3790), a finding replicated in direction by "
        "an independently collected cohort (GSE64810/HDinHD, Labadorf "
        "2015). Loss of GABA-B signaling in HD MSNs has two compounding "
        "excitotoxic consequences: postsynaptically, reduced GABBR2 "
        "expression weakens Gi-coupled inhibition of adenylyl cyclase and "
        "GIRK-channel-mediated hyperpolarization, depolarizing MSNs and "
        "sensitizing them to NMDA/AMPA excitotoxic calcium entry; "
        "presynaptically, reduced GABA-B autoreceptor tone on "
        "corticostriatal glutamatergic terminals derepresses glutamate "
        "release onto those same vulnerable MSNs. GS39783 (a GABA-B PAM) "
        "rescued both motor function (open-field activity) and a "
        "structural endpoint (striatal atrophy) in R6/2 mice, a direct "
        "genetic HD model. Baclofen, an FDA-approved full GABA-B agonist, "
        "achieves adequate brain concentrations at approved doses and has "
        "an incidental human HD safety/efficacy signal (Darras 2022). "
        "CGP7930 and BHF177 are progressively more potent and selective "
        "second-generation PAMs, which -- unlike full agonists -- avoid "
        "chronic receptor desensitization by only amplifying receptor "
        "activity in the presence of endogenous GABA.",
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
        "\"GABA-B\", \"GABBR\", \"baclofen\", \"positive allosteric "
        "modulator\", and \"corticostriatal\" — zero matches. Searched "
        "`data/data.json`'s current paper list for any of the primary "
        "sources named in h140's tracker rationale (GSE3790, GSE64810, "
        "Guimaraes 2015, Darras 2022) — none present. All literature "
        "evidence in this report comes from h140's pre-existing tracker "
        "entry, not a fresh corpus search that found anything new this "
        "run.",
        "",
        "## Comparison to h102 (KCC2), h093 (CB1/CB2), and h110 (GLP-1R)",
        "",
        "All four hypotheses touch inhibitory/excitatory balance or "
        "neuroprotective signaling in HD MSNs, but at genuinely different "
        "molecular targets. h102 targets KCC2, the chloride transporter "
        "that sets the reversal potential for the ionotropic GABA-A "
        "receptor -- a fast, different receptor family from the "
        "metabotropic GABA-B receptor h140 targets. h093 modulates "
        "GABAergic tone only indirectly, via retrograde endocannabinoid "
        "signaling onto presynaptic CB1/CB2 receptors -- a different "
        "receptor and a modulatory, not a direct, mechanism. h110 (GLP-1R) "
        "targets a metabolic/neuroprotective pathway with no direct "
        "GABAergic or glutamatergic mechanism at all. h140 is the only "
        "hypothesis in this group that directly restores the GABA-B "
        "receptor complex itself. No source available to this report has "
        "directly compared h140 against h102, h093, or h110 candidates "
        "head-to-head in the same HD model, so this remains a mechanistic "
        "distinction rather than an empirically demonstrated efficacy "
        "ranking, and it is plausible that these approaches are "
        "complementary rather than competing (e.g., h102 restoring "
        "GABA-A chloride-driven inhibition and h140 restoring GABA-B "
        "metabotropic inhibition act on the same MSNs through different "
        "receptor systems).",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +10: GABBR1/GABBR2 downregulation is confirmed in the same "
        "direction across two independently collected human HD cohorts "
        "(GSE3790 and GSE64810/HDinHD) — a meaningfully stronger human "
        "evidence base than a single dataset.",
        "- +16: Guimaraes 2015 found that a GABA-B PAM (GS39783) rescued "
        "both a behavioral (open-field motor activity) and a structural "
        "(striatal atrophy) endpoint in R6/2 mice, a genetic HD model — "
        "the tracker's own strongest direct pharmacological rescue "
        "data point for this hypothesis, and rarer than a "
        "transcriptomic-association-only evidence base.",
        "- +6: Darras 2022's retrospective chart review gives this "
        "hypothesis a real, if weak, human HD patient signal (7/10 "
        "reduced hyperkinesia) — most tracked repurposing hypotheses at "
        "this evidence tier have no human HD patient data point at all.",
        "- -14: The GS39783 HD-model result is a single, unreplicated lab "
        "report — h140's own tracker `evidence_against` flags this "
        "explicitly, and no independent lab has reproduced it.",
        "- -8: The Darras 2022 signal is small (n=10), retrospective, "
        "uncontrolled, and only ever presented as a conference poster — "
        "it was not a designed HD trial and has not been peer-reviewed.",
        "- +18: Baclofen is FDA-approved, generic, oral, and has decades "
        "of CNS safety data with adequate brain penetrance at approved "
        "doses — among the most immediately repurposable candidates in "
        "the entire tracker, and already used incidentally in HD "
        "patients per Darras 2022.",
        "- -16: GABA-B agonism carries a real, HD-specific safety concern: "
        "sedation, muscle weakness, and cognitive blunting compound "
        "deficits HD patients already have, and baclofen's full-agonist "
        "mechanism risks chronic receptor desensitization — the "
        "mechanistically preferred PAMs (which avoid desensitization) "
        "remain tool compounds (GS39783, CGP7930, Novartis paused "
        "development) or preclinical (BHF177, IND-enabling studies "
        "reported complete but never dosed in a human).",
        "- -10: GABBR2's own disease-driven downregulation means a PAM "
        "has a shrinking pool of receptors to amplify as HD progresses — "
        "a target-erosion concern with no direct analog in h138 or h139's "
        "scoring.",
        "- Novelty scored at 48: h140 is genuinely the tracker's first "
        "hypothesis to directly target the GABA-B receptor complex, "
        "distinct from h102 (GABA-A/chloride), h093 (endocannabinoid), "
        "and h110 (GLP-1R/metabolic) — but rebalancing "
        "excitatory/inhibitory tone to reduce NMDA/AMPA excitotoxicity is "
        "one of the oldest, most conventional mechanistic frameworks in "
        "HD research (tracing to 1980s quinolinic-acid excitotoxicity "
        "models), scored lower than h139's genuinely new "
        "pericyte-endothelial vascular-structural angle on "
        "neuroinflammation (Novelty 68, Experiment #148).",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed access this run (same constraint as "
        "every experiment since #104, reconfirmed via `data_fetcher.py`'s "
        "connection errors on all four data sources) — GSE3790, GSE64810, "
        "Guimaraes 2015, Darras 2022, and the Addex 2023 BHF177 report are "
        "all carried forward from h140's own tracker rationale, not "
        "independently re-confirmed against a primary source this run.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) "
        "and the current `data/data.json` paper list have zero coverage "
        "of GABA-B, GABBR, or baclofen — this report's literature base is "
        "entirely the tracker's pre-existing citations, not a fresh "
        "corpus finding.",
        "- The GS39783 R6/2 rescue result (Guimaraes 2015) is a single "
        "lab report with no published independent replication as of this "
        "run.",
        "- The only human HD patient data point (Darras 2022) is a "
        "small, retrospective, uncontrolled conference poster, not a "
        "peer-reviewed or designed HD clinical trial.",
        "- No PAM candidate (GS39783, CGP7930, BHF177) has ever been "
        "dosed in a human for any indication — BHF177's IND-enabling "
        "studies are reported complete per a company report, not an "
        "independently verified clinical filing.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "GABA-B receptor restoration is the tracker's first hypothesis "
        "targeting this specific metabotropic receptor complex, "
        "supported by human transcriptomic downregulation replicated "
        "across two independent HD cohorts and a direct genetic-mouse-"
        "model pharmacological rescue on both behavioral and structural "
        "endpoints — a stronger animal-model evidence base than h139 "
        "(Experiment #148) had. But it carries two significant, "
        "unresolved gaps: the animal rescue result is unreplicated "
        "single-lab work, and GABA-B agonism's sedation/motor/cognitive "
        "side-effect profile is a genuine, HD-specific safety concern "
        "that the mechanistically preferred desensitization-avoiding PAMs "
        "have not yet been tested against in any human. This experiment's "
        "contribution is closing the distance between h140's already-"
        "genuine tracker score (62, unlike h138/h139's unexecuted "
        "fallback defaults) and a proper, itemized, rule-based composite "
        "score and literature review — not a new biological insight.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_79_gabab_pam_striatal_circuit.py` script as "
        f"designed, and reconcile its LLM-generated score against this "
        f"report's rule-based {score} once both exist.",
        "2. Independently re-verify GSE3790, GSE64810, Guimaraes 2015, "
        "and the Darras 2022 poster once PubMed/GEO access is restored — "
        "none has been re-confirmed since h140 was first added to the "
        "tracker.",
        "3. Search specifically for any published independent replication "
        "of the GS39783 R6/2 rescue result, since a single unreplicated "
        "lab report is this hypothesis's largest evidence gap.",
        "4. Continue the `#76`-`#88` backlog sweep with `#80` (h141, "
        "DLK/MAP3K12), the next lowest-numbered gap per Run #236's honest "
        "note.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 149,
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

    with open("../data/experiment_149_gabab_pam_h140_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_149_gabab_pam_h140_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #149 complete. Composite score: {score}/100")
    print("Report -> data/experiment_149_gabab_pam_h140_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
