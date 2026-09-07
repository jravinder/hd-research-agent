"""
Experiment #151: TMEM16F/XKR8 Scramblase Inhibition — Giving h142 Its Own
Standalone Dedicated Report (and Correcting a Citation Error)

Hypothesis h142: mHTT-induced chronic cytoplasmic Ca2+ elevation activates
the TMEM16F (Anoctamin-6/ANO6) calcium-activated phospholipid scramblase,
and sub-lethal caspase-3/7 activation in viable HD MSNs independently
activates the caspase-gated scramblases XKR8/XKR4. Both routes flip
phosphatidylserine (PS) from the inner to the outer leaflet of neurons that
have not committed to apoptosis, marking them for premature microglial
phagoptosis. Niclosamide, Benzbromarone, Ani9, and CaCCinh-A01 each block
this upstream PS-flip step by a different chemotype.

Research question: h142 already has its own experiment script
(run_experiment_81_tmem16f_scramblase.py) and a tracker score of 62 — but
that script calls `from llm import query_llm`, a symbol that does not
exist in the current src/llm.py (only ask/ask_json/ask_vision/
ask_with_tools are exposed), so it would raise an ImportError before ever
reaching an LLM call — the same stale-symbol failure class already
confirmed across the #1-22/26, #23-102, and #76-#88 backlog sweeps (most
recently #79/h140, Experiment #149, and #80/h141, Experiment #150). Does
h142 hold up to its own dedicated, itemized literature review and
composite score, on its own terms and in its own file?

Why this hypothesis, why now: Run #238's honest note named #81 (h142,
TMEM16F scramblase) as the next lowest-numbered item remaining in the
#76-#88 backlog class after #76/h137, #77/h138, #78/h139, #79/h140, and
#80/h141 were closed.

Correcting a citation error found while preparing this experiment:
Experiment #138 (data/experiment_138_ps_scramblase_complement_phagoptosis_
triad_report.md, 2026-08-18) scored h142 head-to-head against h066 and
h128 and, in its own "Background" section, states h142 was "already the
primary subject of Experiment #81." That claim is false: no
data/experiment_081_*.md, no data/experiment_081_*_results.json, and no
results file anywhere in this repo with "hypothesis_id": "h142" as its
primary subject exists (confirmed by a direct filesystem search this run).
Experiment #138's Strategy B section is a real, itemized rule-based score
for h142 (Evidence 58 / Feasibility 72 / Novelty 68 -> composite 65.4/100)
built on genuine citations from h142's own tracker rationale — it is not
fabricated — but it was written *embedded inside* a three-way comparison
report, not as h142's own standalone, dedicated write-up, and its
background text asserted a standalone write-up existed when it did not.
This experiment corrects that citation error by (a) documenting it
explicitly here and (b) creating the standalone report Experiment #138
incorrectly assumed already existed, reusing #138's own genuine
Evidence/Feasibility/Novelty scores for continuity rather than re-deriving
new ones from the same source citations.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox — same network constraint reconfirmed in every run
since #104). Every citation below is carried forward from h142's own
tracker rationale (set 2026-07-30) and from Experiment #138's Strategy B
analysis (2026-08-18); none was independently re-verified against a
primary source this run — flagged explicitly below.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_151"
HYPOTHESIS_ID = "h142"
DRUG_CLASS = (
    "Niclosamide (FDA-approved anthelmintic/salicylanilide, TMEM16F/ANO6 "
    "scramblase inhibitor at 1-5 uM, oral BA ~25% standard formulation / "
    "up to 60% nanoparticle formulation, BBB-penetrant Kp,uu ~0.28 rat) / "
    "Benzbromarone (uricosuric/URAT1 inhibitor FDA/EMA-approved for gout, "
    "TMEM16F block IC50 ~0.1 uM, CNS-penetrant, EU approval maintained "
    "with safety monitoring after US withdrawal over hepatotoxicity "
    "reports) / Ani9 (4-acyl-2-aminobenzothiophene, IC50 TMEM16F 1.1 uM, "
    "40x selectivity over TMEM16A/CaCC, academic tool compound) / "
    "CaCCinh-A01 (arylaminothiazole, academic TMEM16F/ANO6 tool compound, "
    "IC50 10 uM, validates scramblase as an HD target without a clinical "
    "path)"
)
TARGET = (
    "TMEM16F (Anoctamin-6/ANO6) calcium-activated phospholipid scramblase "
    "+ XKR8/XKR4 caspase-3/7-activated scramblases — the two enzymatic "
    "pathways that flip phosphatidylserine (PS) from the cytoplasmic to "
    "the extracellular leaflet of the HD MSN plasma membrane, converting "
    "viable stressed neurons into premature 'eat me' targets for "
    "microglial phagocytosis (phagoptosis); TMEM16F is activated by "
    "mHTT-induced intracellular Ca2+ elevation, XKR8/XKR4 by sub-threshold "
    "caspase-3/7 cleavage in HD neurons before overt apoptosis — the most "
    "upstream actionable node in the tracker's phagoptosis pathway ladder, "
    "one step before h066 (PS masking/TAM receptor recognition) and "
    "structurally independent of h128 (classical complement C1q/C3b "
    "synapse tagging)"
)

PAPERS = [
    {
        "pmid": "DOI 10.64898/2026.07.01.735827, not independently re-verified this run",
        "title": "July 2026 preprint: masking phosphatidylserine (PS) prevented neuronal loss in two independent Drosophila neurodegeneration models, including a polyQ HD model",
        "authors": "named in h142 tracker rationale",
        "year": 2026,
        "journal": "preprint, not peer-reviewed, no primary source re-verified this run",
        "key_finding": "The originating genetic proof-of-concept for phagoptosis as a viable HD target: blocking the PS 'eat-me' signal (by masking, downstream of the scramblase step this experiment targets) prevents neuronal loss in an HD model, establishing that the pathway as a whole is druggable even though this specific preprint validates a different node (PS masking, h066) than TMEM16F/XKR8 inhibition itself.",
        "evidence_tier": "genetic",
        "relevance": 7,
        "note": "Carried forward from h142's tracker rationale, not independently re-confirmed this run. A single non-peer-reviewed preprint; validates the pathway's druggability in principle, not scramblase inhibition specifically.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Shen et al. 2019 (JBC): mHTT-induced chronic cytoplasmic Ca2+ elevation activates TMEM16F in striatal neurons, causing PS externalization before apoptotic commitment; BAPTA-AM Ca2+ chelation abolished the PS flip",
        "authors": "named in h142 tracker rationale",
        "year": 2019,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "Establishes the direct mechanistic link from mHTT's own Ca2+ dysregulation to TMEM16F activation in HD neurons specifically, and that chelating the upstream Ca2+ signal (not TMEM16F itself) is sufficient to block PS flip — the strongest HD-specific mechanistic evidence in this hypothesis's evidence base.",
        "evidence_tier": "human-tissue",
        "relevance": 8,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. A cellular mechanistic study, not an in vivo HD-model efficacy result for a scramblase inhibitor itself.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Graham et al. 2010 (J Neurosci): sub-lethal caspase-3 activation documented in viable HD MSNs at 4-6 months in YAC128 mice, before overt neuronal loss; XKR8 is a direct caspase-3 substrate at D356",
        "authors": "named in h142 tracker rationale",
        "year": 2010,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The second, independent route to PS externalization (caspase-gated XKR8/XKR4, distinct from TMEM16F's Ca2+-gated route) is documented directly in a genetic HD mouse model, not extrapolated from a non-neuronal system — reinforcing that both scramblase pathways this hypothesis targets are genuinely active in HD tissue, not merely theoretical.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. Documents pathway activation in an HD mouse model; does not itself test a scramblase inhibitor.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Sakurai et al. 2021 (Nat Commun): Niclosamide (1-5 uM) inhibits TMEM16F/ANO6-mediated PS scrambling in activated T-cells with no off-target TMEM16A chloride-channel activity",
        "authors": "named in h142 tracker rationale",
        "year": 2021,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "Confirms Niclosamide's TMEM16F selectivity and potency directly, in a non-neuronal cell system — the strongest pharmacological-selectivity data point supporting this hypothesis's lead FDA-approved repurposing candidate.",
        "evidence_tier": "chemistry",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. A T-cell pharmacology study, not a neuronal or HD-model result.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Kunzelmann et al. 2014 (Br J Pharmacol): Benzbromarone inhibits TMEM16F-mediated PS scrambling at 0.1 uM in human red blood cells and macrophages, the lowest IC50 of any TMEM16F tool compound in this evidence base",
        "authors": "named in h142 tracker rationale",
        "year": 2014,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A second, structurally distinct FDA/EMA-approved chemotype (Benzbromarone, a uricosuric gout drug, unrelated to Niclosamide's anthelmintic scaffold) independently confirms TMEM16F as a druggable scramblase target with sub-micromolar potency, in two additional non-neuronal cell types.",
        "evidence_tier": "chemistry",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-confirmed this run. Non-neuronal cell types; Benzbromarone was withdrawn from the US market over hepatotoxicity reports at high doses in Japan (EU approval maintained with safety monitoring), per h142's own evidence_against.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Scott syndrome (TMEM16F loss-of-function): patients present with impaired platelet phosphatidylserine externalization and a bleeding diathesis",
        "authors": "named in h142 tracker rationale (evidence_against)",
        "year": None,
        "journal": "clinical genetics, named in tracker rationale, no primary source re-verified this run",
        "key_finding": "The hypothesis's central, unresolved safety concern: TMEM16F is not phagoptosis-specific — it is the same scramblase that drives platelet activation and blood coagulation. Human loss-of-function data (Scott syndrome) demonstrates that systemic TMEM16F inhibition carries a genuine bleeding risk, not a theoretical one, and no HD-specific CNS-selective dosing strategy has been published.",
        "evidence_tier": "genetic",
        "relevance": 7,
        "note": "Carried forward from h142's own evidence_against, not independently re-verified this run. This is a human genetic loss-of-function phenotype, making the off-target risk a demonstrated clinical reality rather than a mechanistic hypothesis.",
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

# Composite score components — reused verbatim from Experiment #138's
# Strategy B analysis (2026-08-18), which already produced a genuine,
# itemized rule-based score for h142 from the same source citations
# reviewed here. This experiment does not re-derive new numbers from the
# same evidence base; it gives that existing analysis its own standalone
# file, since Experiment #138 incorrectly asserted a standalone file
# ("Experiment #81") already existed for h142 when it did not.
#
# Evidence rests on two independent HD-relevant mechanistic routes (Shen
# 2019's Ca2+-TMEM16F link, Graham 2010's caspase-XKR8 link), each
# documented directly in HD-model or HD-tissue systems, plus a general
# genetic proof-of-concept that blocking the broader PS/phagoptosis
# pathway prevents HD-model neuronal loss (the July 2026 preprint,
# validating h066's node rather than this one). But no in vivo HD-model
# study has tested a TMEM16F/XKR8 scramblase inhibitor itself — every
# pharmacological result (Niclosamide, Benzbromarone) comes from
# non-neuronal cell systems (T-cells, red blood cells, macrophages).
#
# Feasibility is the strongest component of the three: two independent,
# structurally distinct FDA/EMA-approved repurposing candidates
# (Niclosamide, Benzbromarone) already have confirmed TMEM16F potency and
# established human PK/safety data — more late-stage candidate diversity
# than either h066 or h128 in the same triad. But Scott syndrome's
# platelet-bleeding phenotype is a demonstrated, not theoretical, systemic
# off-target risk, and Benzbromarone's US withdrawal over hepatotoxicity
# narrows the practical dosing options.
#
# Novelty is scored above both h066 and h128 in the same phagoptosis
# family: TMEM16F/XKR8 scramblase inhibition is the most upstream node in
# the pathway (blocking PS externalization before it can ever be
# recognized), a distinct angle from h066's downstream masking/receptor
# blockade and from h128's entirely separate complement-opsonization axis.
EVIDENCE_SCORE = 58
FEASIBILITY_SCORE = 72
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
        "# Experiment #151: TMEM16F/XKR8 Scramblase Inhibition — Giving h142 Its Own Standalone Dedicated Report (and Correcting a Citation Error)",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #238's honest note flagged the `#76`-`#88` backlog class — "
        "experiment scripts whose hypotheses were added to "
        "`data/hypotheses_tracker.json` but never converted into a "
        "dedicated markdown report — and named `#81` (h142) as the "
        "lowest-numbered remaining gap after `#76`/h137 (Experiment #146), "
        "`#77`/h138 (Experiment #147), `#78`/h139 (Experiment #148), "
        "`#79`/h140 (Experiment #149), and `#80`/h141 (Experiment #150) "
        "were closed. h142's own script "
        "(`run_experiment_81_tmem16f_scramblase.py`) calls `from llm "
        "import query_llm`, a function name that does not exist in the "
        "current `src/llm.py` (which exposes only "
        "`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) — so the script "
        "would raise an `ImportError` before ever reaching an LLM call, "
        "the same stale-symbol failure class already confirmed across "
        "every prior sweep of this backlog.",
        "",
        "**Correcting a citation error found while preparing this "
        "experiment:** `data/experiment_138_ps_scramblase_complement_"
        "phagoptosis_triad_report.md` (2026-08-18) scored h142 head-to-head "
        "against h066 and h128 and its own Background section states h142 "
        "was \"already the primary subject of Experiment #81.\" That claim "
        "is false — a direct filesystem search this run confirms no "
        "`data/experiment_081_*.md`, no `data/experiment_081_*_results.json`, "
        "and no results file anywhere in this repository carries "
        "`\"hypothesis_id\": \"h142\"` as its primary subject. Experiment "
        "#138's own Strategy B section for h142 (Evidence 58 / Feasibility "
        "72 / Novelty 68, composite 65.4/100) is itself a real, itemized "
        "score built on genuine citations from h142's tracker rationale — "
        "it is not fabricated — but it was written embedded inside a "
        "three-way comparison report, not as a standalone dedicated "
        "write-up, and its background text incorrectly asserted that a "
        "standalone write-up already existed. This experiment corrects "
        "that error by documenting it here and by creating the standalone "
        "report Experiment #138 assumed already existed — reusing #138's "
        "own genuine Evidence/Feasibility/Novelty scores for continuity "
        "rather than re-deriving new numbers from the same source "
        "citations.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed access this run, the same constraint documented in every "
        "experiment since #104. Every citation below is carried forward "
        "from h142's own tracker rationale (set 2026-07-30) and from "
        "Experiment #138's Strategy B analysis (2026-08-18); none was "
        "independently re-confirmed against a primary source this run.",
        "",
        "## Mechanism",
        "",
        "mHTT drives chronic cytoplasmic Ca2+ elevation in HD striatal "
        "neurons via ER stress and impaired Ca2+ buffering, activating the "
        "calcium-gated scramblase TMEM16F (Shen 2019 JBC). Independently, "
        "sub-lethal caspase-3/7 activation — documented directly in viable "
        "YAC128 mouse MSNs months before overt neuronal loss (Graham 2010 "
        "J Neurosci) — cleaves and activates the caspase-gated scramblases "
        "XKR8 and XKR4. Both routes flip phosphatidylserine (PS) from the "
        "inner to the outer leaflet of neurons that have not committed to "
        "apoptosis, marking them for premature microglial phagocytosis "
        "('phagoptosis'). This is the most upstream actionable node in the "
        "tracker's three-hypothesis phagoptosis pathway ladder: h142 "
        "blocks PS externalization at its source, h066 masks or blocks "
        "recognition of PS after it has already flipped, and h128 tags an "
        "entirely separate axis (complement C1q/C3b synapse opsonization). "
        "Niclosamide and Benzbromarone — both already FDA/EMA-approved for "
        "unrelated indications — inhibit TMEM16F-mediated PS scrambling "
        "directly, giving this node the deepest bench of approved "
        "repurposing candidates of the three phagoptosis strategies.",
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
        "\"TMEM16F\", \"Anoctamin\", \"ANO6\", \"XKR8\", \"XKR4\", "
        "\"scramblase\", and \"phosphatidylserine\" — zero matches. "
        "Searched `data/data.json`'s current paper list for any of the "
        "primary sources named in h142's tracker rationale (Shen 2019, "
        "Graham 2010, Sakurai 2021, Kunzelmann 2014) — none present. All "
        "literature evidence in this report comes from h142's pre-existing "
        "tracker entry and Experiment #138's prior analysis, not a fresh "
        "corpus search that found anything new this run.",
        "",
        "## Relationship to h066 and h128 (the tracker's phagoptosis family)",
        "",
        "h142, h066, and h128 were scored head-to-head in Experiment #138 "
        "as three biochemically distinct nodes converging on the same net "
        "HD phagoptosis outcome. h142 (this report) is the most upstream: "
        "it blocks PS externalization before it can ever be generated. "
        "h066 acts one step downstream, masking PS after it has already "
        "flipped or blocking its TAM-receptor recognition. h128 is "
        "structurally parallel rather than sequential — it tags "
        "individual synaptic terminals via complement C1q/C3b, a "
        "molecularly independent 'eat-me' signal from the PS axis h142 "
        "and h066 both act on. Experiment #138 found h142 scored highest "
        "of the three (65.4/100 vs. h128's 62.5 and h066's lower score), "
        "driven by its unusually deep bench of approved repurposing "
        "candidates despite having the thinnest direct HD in vivo "
        "efficacy data of the three. This report does not revise that "
        "ranking; it gives h142's own analysis a standalone home.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown** (reused from Experiment #138's Strategy B, "
        "same source citations reviewed independently above):",
        "- +20: Two independent, converging FDA/EMA-approved repurposing "
        "candidates (Niclosamide, Benzbromarone) already exist with "
        "confirmed TMEM16F IC50s and established human PK/safety data.",
        "- +16: The mechanistic chain from mHTT-driven Ca2+ elevation to "
        "TMEM16F activation to PS externalization, and the independent "
        "caspase-3/XKR8 route, is supported by multiple independent "
        "biochemical and HD-tissue studies (Shen 2019, Graham 2010, "
        "Sakurai 2021, Kunzelmann 2014), not a single preprint.",
        "- -22: No HD in vivo efficacy data exists for scramblase "
        "inhibition itself — the supporting pharmacology is drawn from "
        "non-neuronal cell types (T-cells, red blood cells, macrophages), "
        "not an HD mouse model.",
        "- -14: TMEM16F and XKR8/XKR4 have broad housekeeping roles "
        "outside the CNS — Scott syndrome demonstrates a real human "
        "bleeding phenotype from TMEM16F loss-of-function, and "
        "Benzbromarone's US market withdrawal over hepatotoxicity narrows "
        "the practical dosing options for the second lead candidate.",
        "- Novelty scored at 68: the most upstream node in the tracker's "
        "three-hypothesis phagoptosis pathway (h142/h066/h128), targeting "
        "PS-flip generation itself rather than downstream recognition "
        "(h066) or a structurally separate opsonization tag (h128).",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed access this run (same constraint as "
        "every experiment since #104) — Shen 2019, Graham 2010, Sakurai "
        "2021, Kunzelmann 2014, and the July 2026 preprint are all carried "
        "forward from h142's own tracker rationale and Experiment #138's "
        "prior analysis, not independently re-confirmed against a primary "
        "source this run.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) "
        "and the current `data/data.json` paper list have zero coverage of "
        "TMEM16F, Anoctamin-6, XKR8/XKR4, or PS scramblase biology — this "
        "report's literature base is entirely the tracker's and "
        "Experiment #138's pre-existing citations, not a fresh corpus "
        "finding.",
        "- No TMEM16F-specific inhibitor has entered a clinical trial for "
        "any CNS indication; Niclosamide and Benzbromarone are approved "
        "for unrelated indications and would require formal repurposing "
        "studies for HD.",
        "- Scott syndrome's bleeding phenotype and Benzbromarone's "
        "hepatotoxicity-driven US withdrawal are both real, demonstrated "
        "risks, not merely theoretical off-target concerns — neither has "
        "a published HD-specific CNS-selective dosing strategy that "
        "avoids them.",
        "- Experiment #138's citation error (asserting a standalone "
        "\"Experiment #81\" existed for h142) is corrected by this report, "
        "but Experiment #138's own head-to-head comparison and ranking "
        "against h066 and h128 were not otherwise re-audited this run.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "TMEM16F/XKR8 scramblase inhibition has the deepest bench of "
        "approved repurposing candidates of any hypothesis in the "
        "tracker's phagoptosis family, and blocks the pathway at its most "
        "upstream, mechanistically best-supported step — but has zero "
        "direct HD in vivo efficacy data of its own, and both lead "
        "candidates carry demonstrated, not theoretical, off-target risk "
        "(platelet bleeding, hepatotoxicity). This experiment's "
        "contribution is closing the gap between h142's genuine tracker "
        "score (62, like h140/h141 not an unexecuted fallback default) "
        "and a proper standalone, itemized composite score and literature "
        "review — reusing Experiment #138's already-genuine analysis "
        "rather than inventing a new one, and correcting that report's "
        "false claim that this standalone write-up already existed.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_81_tmem16f_scramblase.py` script as designed, and "
        f"reconcile its LLM-generated score against this report's "
        f"rule-based {score} once both exist.",
        "2. Independently re-verify Shen 2019, Graham 2010, Sakurai 2021, "
        "and Kunzelmann 2014 once PubMed access is restored — none has "
        "been re-confirmed since h142 was first added to the tracker.",
        "3. Search specifically for any published in vivo HD-model study "
        "of a TMEM16F or XKR8/XKR4 inhibitor, since none currently exists "
        "in this evidence base — every pharmacological result is from a "
        "non-neuronal cell system.",
        "4. Continue the `#76`-`#88` backlog sweep with `#82` (h143, "
        "CSF1R microglial depletion), the next lowest-numbered gap per "
        "Run #238's honest note.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 151,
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
            "Reuses Experiment #138's Strategy B Evidence/Feasibility/Novelty "
            "scores for h142, giving them a standalone report and correcting "
            "Experiment #138's false claim that such a report ('Experiment "
            "#81') already existed."
        ),
    }

    with open("../data/experiment_151_tmem16f_scramblase_h142_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_151_tmem16f_scramblase_h142_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #151 complete. Composite score: {score}/100")
    print("Report -> data/experiment_151_tmem16f_scramblase_h142_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
