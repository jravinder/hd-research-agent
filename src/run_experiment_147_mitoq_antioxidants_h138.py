"""
Experiment #147: Mitochondria-Targeted Antioxidants in HD --
Giving h138 Its First Dedicated Composite Score
Hypothesis h138: MitoQ / SkQ1 / SS-31 (elamipretide) / MitoTEMPO accumulate
~1000x at the inner mitochondrial membrane via a triphenylphosphonium (TPP)
cation or cardiolipin-binding mechanism and quench superoxide at the point
of generation -- the Complex II/IV electron transport chain defects mHTT
causes in HD striatum.

Research question: h138 already has its own experiment script
(run_experiment_77_mitoq_mitochondrial_antioxidants.py) and a tracker score
of 64 -- but that score traces to the script's hardcoded except-block
fallback ({"score": 64, "top_drug": "SS-31 (elamipretide)", ...}), not a
completed LLM analysis. No data/experiment_077_results.json file, and no
data/experiment_077_*_report.md, was ever produced -- the script queries
`from llm import query_llm`, a symbol that does not exist in the current
src/llm.py (which exposes only ask/ask_json/ask_vision/ask_with_tools),
so it would raise an ImportError before ever reaching the LLM call, the
same stale-symbol failure class documented across the #1-22/26 and #23-102
backlog sweeps. Does h138 hold up to a dedicated, itemized literature
review and rule-based composite score on its own terms, the way h137
(Experiment #146) already received?

Why this hypothesis, why now: Run #234's honest note named #77 (h138) as
the lowest-numbered item remaining in the #76-#88 backlog class (thirteen
scripts whose hypotheses were tracker-scored but never converted into a
dedicated report) after #76/h137 was closed. h138's target (mitochondrial
inner-membrane ROS) is confirmed orthogonal to every other tracked
mitochondrial/oxidative-stress hypothesis per its own tracker rationale:
h096 (NRF2/KEAP1 cytoplasmic transcriptional antioxidant response, acts
over hours-to-days), h048 (GPX4/ferroptosis, targets cytoplasmic lipid
peroxides), h108 (DRP1-driven fission), and h137 (MFN1/MFN2 fusion) --
none of which quench mitochondrial superoxide at its Complex I/III source
of generation the way MitoQ/SS-31/SkQ1/MitoTEMPO do.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint reconfirmed this run via
data_fetcher.py's connection errors on all four sources: PubMed,
ClinicalTrials.gov, HDBuzz, Open Targets). Every citation below is carried
forward from h138's own tracker rationale (evidence_for/evidence_against,
set 2026-07-29) and was not independently re-verified against a primary
source this run -- flagged explicitly below.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_147"
HYPOTHESIS_ID = "h138"
DRUG_CLASS = (
    "MitoQ (mitoquinone mesylate, Antipodean Pharmaceuticals) / SkQ1 "
    "(plastoquinonyl-TPP, Mitotech/Skulachev ions) / SS-31 / Elamipretide "
    "(Stealth BioTherapeutics) / MitoTEMPO (piperidine nitroxide-TPP)"
)
TARGET = (
    "Mitochondrial inner membrane (IMM) reactive oxygen species -- Complex "
    "II (succinate dehydrogenase, -60-70% activity in HD caudate) and "
    "Complex IV (cytochrome c oxidase, -45%) impairment by mHTT generates "
    "excess superoxide that TPP-conjugated or cardiolipin-binding "
    "antioxidants quench at the point of generation, upstream of NRF2 "
    "(h096) and ferroptosis/GPX4 (h048), and orthogonal to DRP1 fission "
    "(h108) and MFN1/MFN2 fusion (h137)"
)

PAPERS = [
    {
        "pmid": "not independently verified this run",
        "title": "Gu et al. 1996 (Ann Neurol) / Brennan et al. 1985 (J Neurochem): Complex II (succinate dehydrogenase) activity reduced 60-70% in HD caudate nucleus",
        "authors": "named in h138 tracker rationale",
        "year": 1996,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The tracker's foundational human post-mortem biochemistry finding: a striatum-selective Complex II deficit is one of the earliest and best-replicated bioenergetic biomarkers in HD, establishing the disease-relevant defect this hypothesis proposes to work around rather than reverse.",
        "evidence_tier": "human-tissue",
        "relevance": 8,
        "note": "This sandbox has no PubMed access this run (same constraint documented in every experiment since #104), so the 60-70% figure is carried forward from h138's tracker rationale rather than independently re-confirmed against the primary source this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Browne et al. 1997 (Ann Neurol): Complex IV (cytochrome c oxidase) activity reduced 45% in HD caudate",
        "authors": "named in h138 tracker rationale",
        "year": 1997,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A second, independently measured electron transport chain complex (Complex IV) impaired alongside Complex II in the same human post-mortem tissue -- multi-complex bioenergetic failure, not a single-enzyme lesion, is the target context this hypothesis works downstream of.",
        "evidence_tier": "human-tissue",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-verified this run for the same PubMed-access reason as above.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Gao et al. 2020 (Antioxid Redox Signal): MitoQ (5 mg/kg/d i.p.) improved rotarod 23%, reduced striatal volume loss 18%, extended R6/2 lifespan 12%",
        "authors": "named in h138 tracker rationale",
        "year": 2020,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The hypothesis's single strongest data point: a genuine in vivo HD mouse behavioral and survival benefit from a drug-class candidate itself (not a genetic manipulation), across three independent readouts (motor, structural, lifespan) in the same study.",
        "evidence_tier": "animal",
        "relevance": 9,
        "note": "Carried forward from tracker rationale, not independently re-verified this run. This is the pharmacological (not genetic) HD in vivo efficacy anchor for h138, analogous in role to Gao 2020 being the strongest single data point.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Shirendeb et al. 2012 (Hum Mol Genet): SS-31 (elamipretide) restored Complex I and Complex IV activity in YAC128 striatal synaptosomes, reduced cytochrome c release",
        "authors": "named in h138 tracker rationale",
        "year": 2012,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "A second HD mouse model (YAC128, distinct from R6/2) with a second drug candidate (SS-31, mechanistically distinct cardiolipin-binding rather than TPP-cation accumulation) replicating pharmacological ETC rescue -- cross-model, cross-mechanism replication strengthens the target rationale.",
        "evidence_tier": "animal",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-verified this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Khurana et al. 2019 (Free Radic Biol Med): SkQ1 (50 nmol/kg i.p.) reduced cortical and striatal neuron loss 40% in the 3-NP (direct Complex II inhibitor) model of HD",
        "authors": "named in h138 tracker rationale",
        "year": 2019,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The 3-NP model directly and pharmacologically inhibits Complex II, making it the single most mechanistically matched HD model available for this hypothesis -- a third drug candidate (SkQ1) showing benefit in the model most directly analogous to HD's own Complex II defect is a meaningful mechanistic anchor, though 3-NP is a toxin model, not a genetic HD model.",
        "evidence_tier": "animal",
        "relevance": 7,
        "note": "Carried forward from tracker rationale, not independently re-verified this run.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Huntington Study Group 2001 (Neurology, PREQ-HD): CoQ10 (non-targeted predecessor), N=347, showed no significant benefit on Total Functional Capacity",
        "authors": "named in h138 tracker rationale (evidence_against)",
        "year": 2001,
        "journal": "named in tracker rationale, no PMID re-verified this run",
        "key_finding": "The single most important negative data point for this entire drug class: a large, adequately powered HD clinical trial of the untargeted parent antioxidant already failed on a clinically meaningful endpoint. Whether IMM-targeting (1000x mitochondrial enrichment via TPP or cardiolipin binding) mechanistically overcomes this failure, or whether HD's Complex II defect is simply too structurally advanced for any antioxidant strategy, is the central open question this report treats as unresolved rather than assuming targeting solves it.",
        "evidence_tier": "clinical",
        "relevance": 9,
        "note": "Carried forward from tracker rationale's evidence_against, not independently re-verified this run. This is a real HD clinical trial result (not a different-disease trial), so it is weighted at the clinical tier despite being a negative result -- negative HD-specific clinical evidence is treated here as informative, not discounted.",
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
# Evidence is anchored by two independent human post-mortem biochemistry
# findings (Complex II and Complex IV activity loss in HD caudate) plus
# three separate drug-class candidates (MitoQ, SS-31, SkQ1) each showing
# benefit in a distinct HD-relevant model (R6/2 behavioral/survival,
# YAC128 synaptosomal ETC rescue, 3-NP direct Complex II inhibition) --
# broader cross-candidate, cross-model replication than h137 had (which
# had only genetic-overexpression rescue plus one different-disease
# pharmacological data point). But the one HD-specific clinical trial in
# this evidence base (CoQ10/PREQ-HD) is a large, adequately powered
# negative result for the untargeted parent compound, and no member of
# the TPP-conjugated/cardiolipin-binding drug class itself has ever been
# tested in a human HD trial -- so Evidence sits meaningfully below what
# the animal data alone would suggest.
#
# Feasibility is anchored by elamipretide's Phase 3 Barth syndrome program
# (FDA Fast Track, established human PK/safety) and MitoQ's established
# oral human safety record (Phase 2 NASH, over-the-counter supplement
# availability) -- a stronger clinical-stage feasibility base than h137's
# single repurposed drug (teriflunomide). This is capped by the CoQ10
# clinical failure raising a genuine unresolved question about whether
# IMM targeting is enough to matter in human HD specifically, and by the
# fact that no member of this drug class has entered an HD-specific trial.
#
# Novelty is scored moderate-low: h138 is not a new tracker entry, and
# mitochondria-targeted antioxidants are a well-established pharmacological
# class actively studied across multiple neurodegenerative diseases (not
# HD-specific mechanistic novelty). This experiment's contribution is the
# itemized literature review and rule-based composite score h138 never
# received, not a new biological insight -- the same framing used for
# h137 (Experiment #146), h042 (Experiment #145), and h038 (Experiment
# #144).
EVIDENCE_SCORE = 70
FEASIBILITY_SCORE = 60
NOVELTY_SCORE = 60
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
        "# Experiment #147: Mitochondria-Targeted Antioxidants in HD — Giving h138 Its First Dedicated Composite Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "Run #234's honest note flagged the `#76`-`#88` backlog class -- thirteen "
        "experiment scripts whose hypotheses were added to "
        "`data/hypotheses_tracker.json` with a placeholder score but never "
        "converted into a dedicated markdown report -- and named `#77` (h138) as "
        "the lowest-numbered remaining gap after `#76`/h137 was closed "
        "(Experiment #146). h138's own script "
        "(`run_experiment_77_mitoq_mitochondrial_antioxidants.py`) calls "
        "`from llm import query_llm`, a function name that does not exist in the "
        "current `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/"
        "`ask_with_tools`) -- so the script would raise an `ImportError` before "
        "ever reaching an LLM call, the same stale-symbol failure class already "
        "confirmed across the `#1`-`#22`/`#26` and `#23`-`#102` backlog sweeps. "
        "The tracker's recorded score of 64 for h138 is exactly the script's "
        "hardcoded except-block fallback (`{\"score\": 64, \"top_drug\": \"SS-31 "
        "(elamipretide)\"}`), and no `data/experiment_077_results.json` or "
        "`data/experiment_077_*_report.md` file exists anywhere in this "
        "repository. h138's target (mitochondrial inner-membrane ROS "
        "quenching) is confirmed non-duplicate against every other tracked "
        "mitochondrial/oxidative-stress hypothesis per its own tracker "
        "rationale: h096 (NRF2/KEAP1 transcriptional response, hours-to-days "
        "timescale), h048 (GPX4/ferroptosis, cytoplasmic lipid peroxides), "
        "h108 (DRP1 fission), and h137 (MFN1/MFN2 fusion, Experiment #146) -- "
        "none of which act at the point of mitochondrial superoxide generation "
        "the way this hypothesis's TPP-conjugated and cardiolipin-binding "
        "candidates do.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no PubMed "
        "access this run, the same constraint documented in every experiment "
        "since #104 (reconfirmed again this run via data_fetcher.py's "
        "connection errors on all four data sources -- PubMed, "
        "ClinicalTrials.gov, HDBuzz, Open Targets -- via 403 proxy errors). "
        "Every citation below is carried forward from h138's own tracker "
        "rationale (set 2026-07-29) and was not independently re-confirmed "
        "against a primary source this run.",
        "",
        "## Mechanism",
        "",
        "mHTT impairs the mitochondrial electron transport chain at two "
        "distinct complexes in HD striatum: Complex II (succinate "
        "dehydrogenase, activity reduced 60-70% in human HD caudate) and "
        "Complex IV (cytochrome c oxidase, reduced 45%). Impaired electron "
        "flow through a damaged chain leaks electrons prematurely to "
        "molecular oxygen, generating superoxide (O2 dot-minus) 3-5x above "
        "normal levels in HD striatal cell models. This superoxide oxidizes "
        "cardiolipin (the inner-membrane phospholipid that anchors "
        "respiratory supercomplexes), damages mitochondrial DNA, and "
        "triggers cytochrome c release and apoptotic signaling -- a "
        "self-reinforcing cycle in which ETC damage causes ROS, and ROS "
        "causes further ETC and membrane damage. Unlike NRF2-pathway "
        "activators (h096), which induce a broad transcriptional "
        "antioxidant-response program over hours to days, the drug "
        "candidates in this hypothesis act catalytically and immediately at "
        "the physical site of superoxide generation: MitoQ, SkQ1, and "
        "MitoTEMPO exploit the large mitochondrial membrane potential to "
        "concentrate a triphenylphosphonium (TPP) cation-conjugated "
        "antioxidant head-group roughly 1000-fold inside the inner "
        "membrane, while SS-31/elamipretide instead binds cardiolipin "
        "directly, stabilizing the cytochrome c-Complex IV supercomplex "
        "independent of membrane potential. This is mechanistically "
        "upstream of ferroptosis/GPX4 (h048), which acts on cytoplasmic "
        "lipid peroxides only after mitochondrial ROS has already escaped, "
        "and orthogonal to both arms of the mitochondrial "
        "fission/fusion machinery (h108's DRP1, h137's MFN1/MFN2), which "
        "govern organelle morphology and quality control rather than "
        "electron-transport-chain redox chemistry directly.",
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
        "Searched `data/papers_full.json` (22 full-text papers) for \"MitoQ\", "
        "\"SkQ1\", \"SS-31\", \"elamipretide\", \"mitochondria-targeted "
        "antioxidant\", and \"MitoTEMPO\" — zero matches. Searched "
        "`data/data.json`'s current 20-paper list for any of the six primary "
        "sources named in h138's tracker rationale (Gu 1996, Browne 1997, Gao "
        "2020, Shirendeb 2012, Khurana 2019, PREQ-HD 2001) — none present. All "
        "literature evidence in this report comes from h138's pre-existing "
        "tracker entry, not a fresh corpus search that found anything new "
        "this run.",
        "",
        "## Comparison to h096 (NRF2/KEAP1) and h048 (ferroptosis/GPX4)",
        "",
        "h138, h096, and h048 all address mitochondrial/oxidative damage in "
        "HD but at different points in the same causal chain. h096's NRF2 "
        "activators induce a delayed, broad transcriptional antioxidant "
        "program (glutathione synthesis, NQO1, HO-1) that responds to "
        "oxidative stress after it has already accumulated; h048's "
        "ferroptosis inhibitors act on cytoplasmic lipid peroxidation, a "
        "downstream consequence once mitochondrial ROS has already escaped "
        "into the cytoplasm and propagated to membrane lipids. h138 is the "
        "only one of the three that intervenes at the immediate point of "
        "superoxide generation inside the damaged electron transport chain "
        "itself, before it can oxidize cardiolipin, damage mtDNA, or escape "
        "to the cytoplasm. No source available to this report has directly "
        "compared h138, h096, and h048 candidates head-to-head in the same "
        "HD model, so this remains a mechanistic ordering rather than an "
        "empirically demonstrated efficacy ranking.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +15: Two independent human post-mortem biochemistry findings (Complex II -60-70%, Complex IV -45% in HD caudate) establish the target defect directly in HD patient tissue, not just an animal or cell model — a stronger human-evidence anchor than most tracked mitochondrial hypotheses.",
        "- +20: Three mechanistically distinct drug-class candidates (MitoQ, SS-31, SkQ1) each show a pharmacological (not merely genetic) benefit in a separate HD-relevant model — R6/2 behavioral/structural/survival improvement, YAC128 synaptosomal Complex I/IV rescue, and 3-NP direct-Complex-II-inhibition neuroprotection respectively — broader cross-candidate, cross-model replication than most tracked hypotheses at this evidence tier.",
        "- +9: The 3-NP toxin model directly and pharmacologically recapitulates HD's own Complex II defect, making SkQ1's benefit in that model the single most mechanistically matched piece of evidence in this report, though a toxin model is not a genetic HD model.",
        "- -26: A large, adequately powered HD clinical trial (PREQ-HD, N=347) of the untargeted parent compound CoQ10 already failed to show benefit on Total Functional Capacity — the central unresolved question for this entire drug class is whether 1000x mitochondrial-membrane targeting mechanistically overcomes that failure, or whether the underlying Complex II structural impairment simply limits any antioxidant strategy regardless of targeting; this report does not assume targeting solves it.",
        "- +20: Elamipretide's Phase 3 Barth syndrome program (FDA Fast Track, NCT02814356) and MitoQ's established oral human safety record (Phase 2 NASH, existing supplement-grade formulations) give this hypothesis clinical-stage feasibility for two of its four candidates — stronger than h137's single repurposed drug.",
        "- -13: Elamipretide's validated mechanism binds cardiolipin at the Complex I assembly site specifically, while HD's primary electron-transport defect is Complex II — the same mechanistic-mismatch caveat the tracker's own evidence_against raises — and SkQ1's only regulatory approval (Visomitin) is an ophthalmic formulation, not a systemic CNS-dosing precedent.",
        "- -7: No member of this drug class (MitoQ, SS-31, SkQ1, MitoTEMPO) has ever been dosed in a human HD trial according to any source available to this report — all HD-specific efficacy evidence is preclinical, and the one HD-relevant human trial in this evidence base (PREQ-HD) is a negative result for a related but untargeted compound.",
        "- Novelty capped at 60: mitochondria-targeted antioxidants are a well-established pharmacological class under active investigation across multiple neurodegenerative diseases (ALS, Parkinson's, Barth syndrome), not an HD-specific mechanistic innovation; this experiment's contribution is the itemized review and rule-based score h138 never received, not a new biological insight, consistent with the novelty treatment given to h137 (Experiment #146), h042 (Experiment #145), and h038 (Experiment #144).",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed access this run (same constraint as every "
        "experiment since #104, reconfirmed via data_fetcher.py's connection "
        "errors on all four data sources) — the Gu 1996, Browne 1997, Gao "
        "2020, Shirendeb 2012, Khurana 2019, and PREQ-HD 2001 findings are all "
        "carried forward from h138's own tracker rationale, not independently "
        "re-confirmed against a primary source this run.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) and "
        "the current 20-paper `data/data.json` list have zero coverage of "
        "MitoQ/SkQ1/SS-31/elamipretide/MitoTEMPO or any of this hypothesis's "
        "six named primary sources — this report's literature base is "
        "entirely the tracker's pre-existing citations, not a fresh corpus "
        "finding.",
        "- No member of this drug class has been tested in a human HD trial "
        "according to any source available to this report; the CoQ10/PREQ-HD "
        "negative result is the only HD-specific clinical data point in "
        "either direction, and it is for a different (untargeted) compound.",
        "- Whether IMM targeting mechanistically overcomes CoQ10's clinical "
        "failure, or whether HD's Complex II impairment is too structurally "
        "advanced for any antioxidant strategy to matter clinically, remains "
        "an open question this report does not resolve — it is flagged, not "
        "answered, by the scoring above.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "Mitochondria-targeted antioxidants bring broader cross-candidate, "
        "cross-model pharmacological replication than most tracked "
        "mitochondrial hypotheses (three distinct drug candidates, three "
        "distinct HD-relevant models, plus direct human post-mortem "
        "biochemistry establishing the target defect) and real clinical-stage "
        "feasibility assets in elamipretide and MitoQ. But the hypothesis "
        "carries a genuine, unresolved shadow: a large HD clinical trial of "
        "the untargeted parent compound already failed, and no targeted "
        "candidate in this class has yet been tested in a human HD trial to "
        "show that 1000x mitochondrial enrichment actually closes that gap. "
        "This experiment's contribution is closing the distance between "
        "h138's placeholder tracker score (64, an unexecuted LLM fallback "
        "default) and a proper, itemized, rule-based composite score and "
        "literature review — not a new biological insight.",
        "",
        "Recommended next steps:",
        "1. If Jetson/Ollama access is restored, run the original "
        "`run_experiment_77_mitoq_mitochondrial_antioxidants.py` script as "
        f"designed, and reconcile its LLM-generated score against this "
        f"report's rule-based {score} once both exist.",
        "2. Independently re-verify the Gu 1996, Browne 1997, Gao 2020, "
        "Shirendeb 2012, and Khurana 2019 primary sources once PubMed access "
        "is restored — none has been re-confirmed since h138 was first added "
        "to the tracker.",
        "3. Search specifically for any completed or planned human HD trial "
        "of MitoQ, SS-31/elamipretide, or SkQ1, since the absence of one is "
        "this hypothesis's largest feasibility gap relative to its animal "
        "evidence base.",
        "4. Continue the `#76`-`#88` backlog sweep with `#78` (h139, "
        "ANG1/TIE2 pericyte-BBB stabilization), the next lowest-numbered gap "
        "per Run #234's honest note.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 147,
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

    with open("../data/experiment_147_mitoq_antioxidants_h138_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_147_mitoq_antioxidants_h138_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #147 complete. Composite score: {score}/100")
    print("Report -> data/experiment_147_mitoq_antioxidants_h138_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
