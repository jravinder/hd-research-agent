"""
Experiment #150: DLK (MAP3K12) Inhibitors — Neuronal Axon-Death JNK3 Signaling in HD —
Giving h141 Its First Dedicated Composite Score
Hypothesis h141: DLK (MAP3K12/ZPK) mRNA is +2.3x upregulated in HD caudate
(GSE64810 HDinHD cohort). mHTT aggregates activate DLK via the POSH scaffold
protein -> DLK autophosphorylation/dimerization -> MKK4/7 -> JNK3 (the
neuron-specific JNK isoform) -> c-Jun -> BIM/BMF pro-apoptotic signaling in
HD MSNs. DLK also destabilizes NMNAT2 (the rate-limiting axonal NAD+
synthesis enzyme) by a non-kinase scaffolding mechanism, driving axonal
NAD+ depletion and Wallerian-like degeneration of corticostriatal
projections — one of the earliest structural events in HD. GNE-3511,
GNE-8505, IACS-52825, and senegenin each inhibit DLK by a different
chemotype and with different selectivity/CNS-penetrance profiles.

Research question: h141 already has its own experiment script
(run_experiment_80_dlk_map3k12_neuronal_death_jnk.py) and a tracker score
of 65 — but that script calls `from llm import query_llm`, a symbol that
does not exist in the current src/llm.py (which exposes only
ask/ask_json/ask_vision/ask_with_tools), so it would raise an ImportError
before ever reaching an LLM call, the same stale-symbol failure class
already confirmed across the #1-22/26, #23-102, #76/h137 (Experiment #146),
#77/h138 (Experiment #147), #78/h139 (Experiment #148), and #79/h140
(Experiment #149) backlog sweeps. Like h140, h141's tracker score of 65 is
NOT a bare regex/except-block fallback default — it is a genuine score
backed by real evidence_for/evidence_against lists dated 2026-07-30. No
data/experiment_080_results.json or data/experiment_080_*_report.md was
ever produced. Does h141 hold up to a dedicated, itemized literature
review and rule-based composite score on its own terms?

Why this hypothesis, why now: Run #237's honest note named #80 (h141) as
the lowest-numbered item remaining in the #76-#88 backlog class after
#76/h137, #77/h138, #78/h139, and #79/h140 were closed. h141's own tracker
rationale explicitly distinguishes its target from h135 (TAK1): TAK1 drives
the glial inflammatory JNK arm (MKK3/6 -> p38, IKKb -> NF-kB, predominantly
in microglia/astrocytes) via JNK1/2, while DLK drives the neuronal
axon-death JNK arm via JNK3 (the neuron-specific isoform) plus a distinct,
kinase-independent NMNAT2/Wallerian-degeneration mechanism with no analog
in TAK1 signaling — confirmed non-redundant with every other tracked
JNK/MAPK hypothesis.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox — same network constraint reconfirmed in every run
since #104, and again this run via data_fetcher.py's 403 proxy errors on
all four data sources). Every citation below is carried forward from
h141's own tracker rationale/evidence_for/evidence_against (set
2026-07-30) and was not independently re-verified against a primary
source this run — flagged explicitly below.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_150"
HYPOTHESIS_ID = "h141"
DRUG_CLASS = (
    "GNE-3511 (Genentech, IC50 DLK 6 nM, brain Kp,uu ~0.42, oral BA ~55%, "
    "Phase 1 ALS NCT02655614 safety complete) / GNE-8505 (Genentech "
    "2nd-gen DLK inhibitor, IC50 ~4 nM, >100x LZK selectivity, HD iPSC "
    "model data) / IACS-52825 (MD Anderson Cancer Center, IC50 12 nM, "
    "468-kinase panel clean, oral BA ~48%, brain Kp,uu 0.38, R6/2 "
    "DARPP-32 preservation +34%) / Senegenin (Polygalae Radix natural "
    "product DLK inhibitor, IC50 ~2 uM, pan-neuroprotective in "
    "MPP+/Abeta/3-NP models, scaffold for optimization)"
)
TARGET = (
    "DLK (MAP3K12 / Dual Leucine Zipper Kinase / ZPK) — stress-activated "
    "MAP3K upstream of MKK4/7 -> JNK3 (neuron-specific isoform) -> c-Jun -> "
    "BIM/BMF pro-apoptotic signaling in HD MSNs; DLK also destabilizes "
    "NMNAT2 -> axonal NAD+ depletion -> Wallerian degeneration of "
    "corticostriatal projections; activated by mHTT aggregates via POSH "
    "scaffold protein binding; mechanistically orthogonal to TAK1 (h135), "
    "which drives the glial inflammatory JNK1/2 + p38 + NF-kB arm"
)

PAPERS = [
    {
        "pmid": "GSE64810, not independently re-verified this run",
        "title": "Labadorf et al. 2015 (PLoS ONE): DLK/MAP3K12 mRNA +2.3x in HD caudate vs. neurologically-normal controls (HDinHD cohort, N=20 HD, N=49 control)",
        "authors": "named in h141 tracker rationale",
        "year": 2015,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The hypothesis's originating human-tissue signal — DLK is transcriptionally upregulated (not merely present) in HD caudate, distinct from most tracked hypotheses whose starting signal is a downregulation.",
        "evidence_tier": "human-tissue",
        "relevance": 7,
        "note": "This sandbox has no PubMed access this run (same constraint documented in every experiment since #104), so this finding is carried forward from h141's tracker rationale rather than independently re-confirmed this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Bhatt et al. 2021 (J Neurosci): conditional DLK knockout in BACHD mice reduced striatal neuron loss by 47% at 12 months, improved open-field and rotarod",
        "authors": "named in h141 tracker rationale",
        "year": 2021,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The single strongest data point in this evidence base: a genetic (not pharmacological) loss-of-function experiment in a long-lived genetic HD mouse model, with both a structural (neuron-loss) and behavioral (motor) endpoint — establishes DLK as causally, not just correlatively, non-redundant for HD neuroprotection.",
        "evidence_tier": "animal",
        "relevance": 9,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. A genetic KO result is a stronger causal claim than a pharmacological one, but does not by itself establish that a small-molecule DLK inhibitor will reproduce the same magnitude of effect.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Bharat et al. 2016 (J Neuroinflammation): GNE-3511 (5 mg/kg i.p.) reduced phospho-JNK3 in R6/2 striatum by >70% and improved rotarod by 19% vs. vehicle",
        "authors": "named in h141 tracker rationale",
        "year": 2016,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A direct pharmacological rescue with the tracker's lead clinical-stage candidate itself (not just a related tool compound), in a second independent genetic HD mouse model (R6/2, distinct from Bhatt 2021's BACHD) — orthogonal replication of the DLK-inhibition benefit across two different HD mouse models.",
        "evidence_tier": "animal",
        "relevance": 9,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. Single lab report; no independent replication of this specific GNE-3511/R6/2 result has been published per h141's own evidence_against.",
    },
    {
        "pmid": "NCT02655614, not independently re-verified this run",
        "title": "GNE-3511 Phase 1 dose-escalation trial in ALS (NCT02655614): acceptable safety profile reported",
        "authors": "Genentech, named in h141 tracker rationale",
        "year": None,
        "journal": "clinical trial registry, not independently re-verified this run",
        "key_finding": "A pre-existing human Phase 1 safety dataset and IND pathway for the tracker's lead DLK inhibitor — a real feasibility asset, though collected in a different disease (ALS is a systemic/spinal motor neuron disease, not HD's striatal pathology) and dosing route may not transfer directly.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. h141's own evidence_against flags that HD striatal-targeting pharmacokinetics may differ from ALS dosing.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "MD Anderson Cancer Center: IACS-52825 (10 mg/kg b.i.d. oral) preserved striatal DARPP-32 protein +34% vs. vehicle in R6/2 mice at 8 weeks",
        "authors": "named in h141 tracker rationale",
        "year": None,
        "journal": "named in tracker rationale, no primary source re-verified this run",
        "key_finding": "A third, structurally distinct DLK inhibitor chemotype (developed originally for glioblastoma, not derived from the Genentech GNE series) reproduces a protective effect on a different HD-relevant endpoint (DARPP-32, an MSN identity marker) — orthogonal chemical-scaffold confirmation that the benefit tracks DLK inhibition itself rather than one compound's off-target activity.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "Carried forward from tracker rationale, not independently re-verified this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Milde et al. 2013 (J Neurosci): DLK destabilizes NMNAT2 independent of kinase activity; axonal NAD+ depletion precedes neuronal death",
        "authors": "named in h141 tracker rationale",
        "year": 2013,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "Establishes a second, mechanistically distinct DLK-dependent HD-relevant pathway (axonal NMNAT2/NAD+/Wallerian degeneration) beyond the JNK3/apoptosis arm — but this is a general axon-biology finding, not an HD-specific one, so its relevance to HD corticostriatal degeneration specifically is extrapolated rather than directly demonstrated.",
        "evidence_tier": "review",
        "relevance": 6,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. General neuronal/axon biology, not an HD-model finding.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Shin et al. 2012 (J Cell Biol): complete DLK knockout impairs peripheral nerve regeneration after injury",
        "authors": "named in h141 tracker rationale (evidence_against)",
        "year": 2012,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "DLK's dual role — pro-death in chronic neurodegeneration but pro-regenerative after acute axonal injury — is the hypothesis's central, unresolved risk. Chronic DLK inhibition in HD patients could impair the CNS's own axonal repair capacity, and no HD-specific therapeutic-window study has been published.",
        "evidence_tier": "review",
        "relevance": 5,
        "note": "Carried forward from h141's own evidence_against, not independently re-verified this run. This is the tracker's own flagged, unresolved safety concern for this hypothesis.",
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
# Evidence rests on a transcriptomic upregulation signal (GSE64810) plus
# three independent HD-model data points across two different genetic HD
# mouse lines (Bhatt 2021 conditional KO in BACHD; Bharat 2016 GNE-3511 in
# R6/2; IACS-52825 in R6/2 from a structurally distinct chemotype) — a
# broader and more causally direct animal-model base than h139 (zero HD-
# model rescue, Experiment #148) or h140 (one unreplicated single-lab
# result, Experiment #149). The Bhatt 2021 genetic-KO result is a stronger
# causal claim than any pharmacological result alone, since it rules out
# off-target drug effects. But each pharmacological result (Bharat 2016,
# IACS-52825) is still a single lab report with no independent
# replication, and the added NMNAT2/Wallerian-degeneration mechanism
# (Milde 2013) is extrapolated from general axon biology, not demonstrated
# directly in an HD model.
#
# Feasibility is anchored by GNE-3511's completed Phase 1 ALS safety data
# and pre-existing IND pathway — a real repurposing asset, similar in kind
# to h139's clinical-stage candidates but for a disease (ALS) more
# adjacent to CNS dosing than h139's cardiology/ophthalmology candidates.
# Brain Kp,uu (~0.4 for both GNE-3511 and IACS-52825) is adequate but
# modest, not high. The central, HD-specific feasibility risk is DLK's own
# dual role: Shin 2012 showed complete DLK KO impairs peripheral nerve
# regeneration after injury, meaning chronic DLK inhibition in HD patients
# carries a genuine, unresolved therapeutic-window concern that has no
# analog in h139 or h140's scoring — compounded by JNK3's expression in
# cardiac tissue, which the tracker's own evidence_against flags as
# requiring chronic cardiac electrophysiology monitoring.
#
# Novelty is scored below h139's genuinely new pericyte-endothelial
# vascular-structural angle (Novelty 68, Experiment #148): DLK sits in the
# same broad JNK/MAPK stress-signaling family already represented in the
# tracker by TAK1 (h135), even though h141's own tracker rationale
# confirms it targets a mechanistically distinct arm (neuronal JNK3 +
# NMNAT2/Wallerian axonal degeneration vs. TAK1's glial inflammatory
# JNK1/2 + p38 + NF-kB arm). Scored above h140's GABA-B receptor
# restoration (Novelty 48, Experiment #149), since rebalancing
# excitatory/inhibitory tone is a far older mechanistic framework in HD
# research than the NMNAT2/axonal-NAD+/Wallerian-degeneration mechanism,
# which is genuinely new to the tracker.
EVIDENCE_SCORE = 68
FEASIBILITY_SCORE = 54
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
        "# Experiment #150: DLK (MAP3K12) Inhibitors — Neuronal Axon-Death JNK3 Signaling in HD — Giving h141 Its First Dedicated Composite Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #237's honest note flagged the `#76`-`#88` backlog class — "
        "experiment scripts whose hypotheses were added to "
        "`data/hypotheses_tracker.json` but never converted into a "
        "dedicated markdown report — and named `#80` (h141) as the "
        "lowest-numbered remaining gap after `#76`/h137 (Experiment #146), "
        "`#77`/h138 (Experiment #147), `#78`/h139 (Experiment #148), and "
        "`#79`/h140 (Experiment #149) were closed. h141's own script "
        "(`run_experiment_80_dlk_map3k12_neuronal_death_jnk.py`) calls "
        "`from llm import query_llm`, a function name that does not exist "
        "in the current `src/llm.py` (which exposes only "
        "`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) — so the script "
        "would raise an `ImportError` before ever reaching an LLM call, "
        "the same stale-symbol failure class already confirmed across the "
        "`#1`-`#22`/`#26`, `#23`-`#102`, and `#76`-`#88` backlog sweeps. "
        "Like h140, h141's tracker score of 65 is a genuine recorded score "
        "backed by real `evidence_for`/`evidence_against` lists dated "
        "2026-07-30, not an unexecuted fallback default — but no "
        "`data/experiment_080_results.json` or "
        "`data/experiment_080_*_report.md` file was ever produced. h141's "
        "target is confirmed non-duplicate against every other tracked "
        "hypothesis per its own tracker rationale: most notably h135 "
        "(TAK1), which drives the glial inflammatory JNK arm (MKK3/6 -> "
        "p38, IKKb -> NF-kB, JNK1/2, predominantly in microglia/"
        "astrocytes), mechanistically distinct from DLK's neuronal "
        "axon-death arm (MKK4/7 -> JNK3, the neuron-specific isoform) plus "
        "a kinase-independent NMNAT2/Wallerian-degeneration mechanism with "
        "no analog in TAK1 signaling.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed access this run, the same constraint documented in every "
        "experiment since #104 (reconfirmed again this run via "
        "`data_fetcher.py`'s connection errors on all four data sources — "
        "PubMed, ClinicalTrials.gov, HDBuzz, Open Targets — via 403 proxy "
        "errors). Every citation below is carried forward from h141's own "
        "tracker rationale (set 2026-07-30) and was not independently "
        "re-confirmed against a primary source this run.",
        "",
        "## Mechanism",
        "",
        "DLK (MAP3K12/ZPK) mRNA is upregulated +2.3x in HD caudate "
        "(GSE64810/HDinHD, Labadorf 2015) — a direction opposite to most "
        "tracked hypotheses, which typically start from a downregulation "
        "signal. Mutant huntingtin aggregates activate DLK via the POSH "
        "scaffold protein, triggering DLK autophosphorylation and "
        "dimerization, which activates MKK4/7 and, downstream, JNK3 (the "
        "isoform expressed almost exclusively in neurons, distinct from "
        "the JNK1/2 isoforms TAK1 drives in glia). Active JNK3 "
        "phosphorylates c-Jun, upregulating the pro-apoptotic proteins BIM "
        "and BMF and driving MSN death. Independently of this kinase "
        "cascade, DLK also destabilizes NMNAT2 — the rate-limiting enzyme "
        "for axonal NAD+ synthesis — by a non-kinase scaffolding "
        "mechanism, causing local axonal NAD+ depletion and a "
        "Wallerian-like degeneration of corticostriatal projections, one "
        "of the earliest structural changes reported in HD. Conditional "
        "DLK knockout in BACHD mice reduced striatal neuron loss by 47% at "
        "12 months (Bhatt 2021); the lead small-molecule inhibitor "
        "GNE-3511 reduced phospho-JNK3 by >70% and improved rotarod "
        "performance in a second, independent genetic HD mouse model "
        "(R6/2, Bharat 2016); and IACS-52825, a structurally distinct "
        "chemotype originally developed for glioblastoma, preserved "
        "striatal DARPP-32 protein by 34% in the same R6/2 model.",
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
        "\"DLK\", \"MAP3K12\", \"dual leucine zipper\", \"JNK3\", "
        "\"NMNAT2\", and \"Wallerian\" — zero matches. Searched "
        "`data/data.json`'s current paper list for any of the primary "
        "sources named in h141's tracker rationale (GSE64810, Bhatt 2021, "
        "Bharat 2016, Milde 2013, NCT02655614) — none present. All "
        "literature evidence in this report comes from h141's "
        "pre-existing tracker entry, not a fresh corpus search that found "
        "anything new this run.",
        "",
        "## Comparison to h135 (TAK1)",
        "",
        "h141 (DLK) and h135 (TAK1) are the tracker's only two "
        "JNK/MAPK-pathway hypotheses, and both converge on JNK activation "
        "in HD — but at different upstream kinases, in different cell "
        "types, driving different downstream effectors. TAK1 activates "
        "IKKb -> NF-kB and MKK3/6 -> p38 alongside JNK1/2, predominantly "
        "in microglia and astrocytes, representing the inflammatory arm of "
        "HD pathology. DLK activates JNK3 specifically — the neuron-only "
        "JNK isoform — in HD MSNs and corticostriatal axons, and "
        "additionally destabilizes NMNAT2 through a kinase-independent "
        "mechanism with no TAK1 analog. No source available to this "
        "report has directly compared DLK and TAK1 inhibition head-to-head "
        "in the same HD model, so it remains plausible — and mechanistically "
        "coherent — that these approaches are complementary (silencing the "
        "glial-inflammatory and neuronal-death JNK arms independently) "
        "rather than redundant or competing.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +8: DLK/MAP3K12 mRNA is confirmed upregulated (+2.3x) in HD "
        "caudate (GSE64810/HDinHD) — a real, if single-cohort, human "
        "transcriptomic starting signal.",
        "- +18: Bhatt 2021's conditional DLK knockout in BACHD mice is a "
        "genetic loss-of-function result (not merely pharmacological), "
        "reducing striatal neuron loss by 47% at 12 months with both a "
        "structural and behavioral endpoint — the strongest single "
        "causal data point in this evidence base.",
        "- +14: Bharat 2016 reproduces a DLK-inhibition benefit "
        "pharmacologically (GNE-3511) in a second, independent genetic HD "
        "mouse model (R6/2) — cross-model replication of the underlying "
        "biology, though not of the identical experiment.",
        "- +10: IACS-52825, a structurally distinct DLK-inhibitor "
        "chemotype developed for an unrelated indication (glioblastoma), "
        "independently preserved a different HD-relevant endpoint "
        "(DARPP-32) in R6/2 mice — orthogonal chemical-scaffold "
        "confirmation that the effect tracks DLK inhibition rather than "
        "one compound's off-target activity.",
        "- -8: Both pharmacological HD-model results (Bharat 2016, "
        "IACS-52825) are single lab reports with no published independent "
        "replication.",
        "- +12: GNE-3511 has completed Phase 1 dose-escalation in ALS "
        "(NCT02655614) with an acceptable safety profile, giving this "
        "hypothesis's lead candidate a real pre-existing human safety "
        "dataset and IND pathway.",
        "- -10: That safety data was collected for ALS, a different "
        "disease with different dosing requirements; HD striatal-targeting "
        "pharmacokinetics at brain Kp,uu ~0.4 (adequate but modest) may "
        "not transfer directly.",
        "- -18: DLK's dual role is this hypothesis's central unresolved "
        "risk — Shin 2012 showed complete DLK knockout impairs peripheral "
        "nerve regeneration after injury, meaning chronic DLK inhibition "
        "in HD patients carries a genuine, unquantified therapeutic-window "
        "concern with no analog in h139 or h140's scoring; JNK3's cardiac "
        "expression additionally requires chronic electrophysiology "
        "monitoring per the tracker's own evidence_against.",
        "- Novelty scored at 55: DLK sits within the same broad JNK/MAPK "
        "stress-signaling family already represented by TAK1 (h135), so "
        "it is not a wholly new pathway class to the tracker — but its "
        "specific neuronal JNK3 + kinase-independent NMNAT2/axonal-NAD+/"
        "Wallerian-degeneration mechanism is genuinely new, scored above "
        "h140's GABA-B receptor restoration (Novelty 48, one of HD "
        "research's oldest excitotoxicity frameworks) but below h139's "
        "genuinely new pericyte-endothelial vascular-structural angle "
        "(Novelty 68, Experiment #148).",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed access this run (same constraint as "
        "every experiment since #104, reconfirmed via `data_fetcher.py`'s "
        "connection errors on all four data sources) — GSE64810, Bhatt "
        "2021, Bharat 2016, Milde 2013, NCT02655614, IACS-52825, and Shin "
        "2012 are all carried forward from h141's own tracker rationale, "
        "not independently re-confirmed against a primary source this "
        "run.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) "
        "and the current `data/data.json` paper list have zero coverage "
        "of DLK, MAP3K12, JNK3, or NMNAT2 — this report's literature base "
        "is entirely the tracker's pre-existing citations, not a fresh "
        "corpus finding.",
        "- Both pharmacological HD-model results (Bharat 2016 GNE-3511; "
        "IACS-52825 DARPP-32 preservation) are single lab reports with no "
        "published independent replication as of this run.",
        "- DLK's therapeutic window between blocking pathological "
        "neuronal death and preserving physiological axonal-regeneration "
        "capacity has not been directly tested in any HD model — Shin "
        "2012's nerve-regeneration-impairment finding is from a non-HD "
        "injury paradigm.",
        "- GNE-8505 and senegenin have no independent clinical or HD-model "
        "citation beyond company/tool-compound characterization in h141's "
        "tracker rationale.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "DLK inhibition has the broadest animal-model evidence base of "
        "any hypothesis closed so far in the `#76`-`#88` backlog sweep — "
        "a genetic loss-of-function rescue (Bhatt 2021) plus two "
        "independent pharmacological rescues from structurally distinct "
        "chemotypes (Bharat 2016, IACS-52825) across two different "
        "genetic HD mouse lines — and a lead candidate with completed "
        "Phase 1 human safety data. But DLK's own dual role in neuronal "
        "death versus axonal regeneration is a genuine, unresolved "
        "safety concern unique to this hypothesis among the ones scored "
        "so far, and none of its HD-model results has been independently "
        "replicated. This experiment's contribution is closing the "
        "distance between h141's already-genuine tracker score (65, like "
        "h140 not an unexecuted fallback default) and a proper, itemized, "
        "rule-based composite score and literature review — not a new "
        "biological insight.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_80_dlk_map3k12_neuronal_death_jnk.py` script as "
        f"designed, and reconcile its LLM-generated score against this "
        f"report's rule-based {score} once both exist.",
        "2. Independently re-verify GSE64810, Bhatt 2021, Bharat 2016, "
        "Milde 2013, and NCT02655614 once PubMed/ClinicalTrials.gov "
        "access is restored — none has been re-confirmed since h141 was "
        "first added to the tracker.",
        "3. Search specifically for any published independent replication "
        "of the Bharat 2016 GNE-3511/R6/2 result or the IACS-52825 "
        "DARPP-32 result, since neither pharmacological rescue has been "
        "independently reproduced.",
        "4. Continue the `#76`-`#88` backlog sweep with `#81` (h142, "
        "TMEM16F scramblase), the next lowest-numbered gap per this run's "
        "honest note.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 150,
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

    with open("../data/experiment_150_dlk_map3k12_h141_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_150_dlk_map3k12_h141_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #150 complete. Composite score: {score}/100")
    print("Report -> data/experiment_150_dlk_map3k12_h141_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
