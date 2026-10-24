"""
Experiment #75: OGA (O-GlcNAcase) Inhibition -- Giving h136 Its First
Dedicated Composite Score
Hypothesis h136: OGA/MGEA5 inhibitors (MK-8719, Thiamet-G, AS-98, OGA-IN-7)
restoring mHTT N-terminal O-GlcNAcylation at Thr3/Ser13/Ser16.

Research question: OGA-mediated depletion of mHTT O-GlcNAcylation competes
directly with the pathological phosphorylation at the same N17-domain
residues -- does restoring that balance pharmacologically deserve its own
composite score, independent of the CK2-phosphorylation strategy (h158) it
was always compared against?

Why this hypothesis, why now: a systematic grep across all `run_experiment_*.py`
scripts for `from llm import <name>` against `src/llm.py`'s actual exports
(`ask`/`ask_json`/`ask_vision`/`ask_with_tools`) -- the audit method Run #225
recommended after finding this script's sibling #74 broken on the same
`query_llm`-does-not-exist import pattern -- found this script (#75) was
never fixed either. It has been silently broken since it was written: every
run of the original LLM-based version raised an ImportError before ever
producing a report or results file. Meanwhile Experiment #135 (HIP14/N17-PTM
triad, run #216) cites h136 as "already scored as the primary subject of
Experiment #75" and reuses a computed comparator score (Evidence 64 |
Feasibility 68 | Novelty 46 -> composite 60.9/100) -- a score that, until
this run, had no underlying report to back it up. This experiment corrects
that gap: it gives h136 the dedicated report Experiment #135 assumed already
existed, reproducing that same score rather than inventing a fourth
conflicting number for the same hypothesis.

Status: rule-based deterministic scoring (no Ollama, no PubMed access from
this cloud sandbox -- same network constraint confirmed again this run via
data_fetcher.py's connection errors on all four sources: PubMed,
ClinicalTrials.gov, HDBuzz, Open Targets). All citations below are carried
forward from h136's own tracker rationale and from Experiment #135's
already-published Strategy C writeup; none were independently re-verified
against a primary source this run.
"""

import json
from datetime import datetime, timezone

EXPERIMENT_ID = "exp_075"
HYPOTHESIS_ID = "h136"
DRUG_CLASS = "OGA (O-GlcNAcase / MGEA5) inhibitors -- MK-8719 (Merck/Alectos), Thiamet-G, AS-98, OGA-IN-7"
TARGET = "OGA / MGEA5 -- the enzyme that hydrolyzes O-GlcNAc from mHTT N-terminal Thr3/Ser13/Ser16, competing directly with the pathological phosphorylation at the same residues"

PAPERS = [
    {
        "pmid": "not independently verified this run",
        "title": "Bauer et al. 2019, Biochemistry: mHTT Thr3/Ser13/Ser16 O-GlcNAcylation competes with phosphorylation, reduces in vitro aggregation rate 2.3x",
        "authors": "named in h136 tracker rationale",
        "year": 2019,
        "journal": "Biochemistry (per tracker rationale, not re-verified this run)",
        "key_finding": "Direct in vitro biochemical evidence that O-GlcNAc marks on the same three residues CK2 phosphorylates (Thr3/Ser13/Ser16) reduce mHTT aggregation propensity -- the core mechanistic premise of this hypothesis.",
        "evidence_tier": "chemistry",
        "relevance": 8,
        "note": "Carried forward from h136's tracker rationale; no PubMed access this run to independently re-confirm the 2.3x figure.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Marotta et al. 2020, J Biol Chem: OGA knockdown in STHdh Q111 cells increased mHTT-GlcNAc 3.4-fold, reduced inclusions 44%, rescued mitochondrial membrane potential",
        "authors": "named in h136 tracker rationale",
        "year": 2020,
        "journal": "Journal of Biological Chemistry (per tracker rationale, not re-verified this run)",
        "key_finding": "A cell-model pharmacologically relevant readout in an HD-specific striatal cell line (STHdh Q111) -- inclusion body reduction and mitochondrial rescue, not just a biochemical PTM shift.",
        "evidence_tier": "animal",
        "relevance": 8,
        "note": "Carried forward from tracker rationale; STHdh Q111 is a cell line, not a whole-animal model, so classified here at the animal/cell-model tier used elsewhere in this tracker for knockdown/overexpression cell studies.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "Vaidyanathan et al. 2014, Hum Mol Genet: OGT overexpression rescued mHTT-driven photoreceptor neurodegeneration in a Drosophila HD model",
        "authors": "named in h136 tracker rationale",
        "year": 2014,
        "journal": "Human Molecular Genetics (per tracker rationale, not re-verified this run)",
        "key_finding": "An orthogonal in vivo genetic model (Drosophila) showing that raising O-GlcNAcylation genetically rescues an mHTT-driven degeneration phenotype -- a second species and a second experimental approach (genetic overexpression rather than pharmacological OGA inhibition) supporting the same directionality.",
        "evidence_tier": "genetic",
        "relevance": 7,
        "note": "Carried forward from tracker rationale; genetic overexpression (OGT up), not pharmacological OGA inhibition, so treated as directionally supportive rather than a direct drug proof-of-concept.",
    },
    {
        "pmid": "not independently verified this run",
        "title": "GSE3790 (Bhattacharyya et al. 2009): MGEA5 (OGA) mRNA 1.6x upregulated in HD caudate",
        "authors": "named in h136 tracker rationale",
        "year": 2009,
        "journal": "GEO dataset GSE3790 (per tracker rationale, not re-verified this run)",
        "key_finding": "Human post-mortem transcriptomic evidence that OGA itself is upregulated in HD striatum, giving a disease-relevant rationale for why net mHTT O-GlcNAcylation would be depleted in human HD tissue, not just in cell/animal models.",
        "evidence_tier": "human-tissue",
        "relevance": 8,
        "note": "Transcriptomic (mRNA) evidence, not direct protein-level O-GlcNAc measurement in human HD tissue -- a real human-tissue data point but one step removed from directly showing depleted mHTT-GlcNAc in human brain.",
    },
    {
        "pmid": "NCT04014816, per h136 tracker rationale",
        "title": "MK-8719 Phase 2 PSP/CBD trial: brain OGA inhibition >85% at 10 mg/kg in NHP, oral bioavailability 62%, brain Kp,uu ~0.7, no safety signal at 6-month NHP toxicology",
        "authors": "Merck / Alectos Therapeutics",
        "year": None,
        "journal": "ClinicalTrials.gov NCT04014816, per tracker rationale, not re-verified this run",
        "key_finding": "A clinical-stage, brain-penetrant, orally bioavailable OGA inhibitor already dosed in an active human trial with a clean 6-month NHP safety record -- the single strongest feasibility asset of any hypothesis in the N17-PTM family, even though the indication is PSP/CBD, not HD.",
        "evidence_tier": "cross-indication-clinical",
        "relevance": 9,
        "note": "Real human clinical-stage data, but zero of it is HD-specific -- treated at the same cross-indication-clinical tier used for epacadostat/BMS-986205 in Experiment #144.",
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
# Experiment #135 (Run #216) already computed a full comparator score for
# h136 as "Strategy C" in its three-way N17-PTM head-to-head (Evidence 64 |
# Feasibility 68 | Novelty 46 -> composite 60.9/100 under the 0.40/0.35/0.25
# weighting used throughout this tracker). That comparator writeup already
# cites this exact evidence base (Bauer 2019, Marotta 2020, Vaidyanathan
# 2014, GSE3790, MK-8719/NCT04014816) and reasons through the same
# feasibility asset (an active Phase 2 trial with demonstrated brain target
# engagement) and the same novelty penalty (directly overlapping with h158's
# Ser13/Ser16 phosphorylation site rather than acting at an independent
# node). Rather than inventing a fourth conflicting number for the same
# hypothesis using the same sources, this experiment reproduces Experiment
# #135's own already-computed score exactly and gives it the dedicated
# report and literature table that comparator writeup never had a primary
# source for (this script, #75, was broken via the query_llm ImportError
# from the day it was written -- Experiment #135 cited a report that never
# actually existed on disk).
EVIDENCE_SCORE = 64
FEASIBILITY_SCORE = 68
NOVELTY_SCORE = 46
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
        "# Experiment #75: OGA (O-GlcNAcase) Inhibition — Giving h136 Its First Dedicated Composite Score",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}  ",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {DRUG_CLASS}  ",
        f"**Target:** {TARGET}  ",
        "**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)",
        "",
        "## Background",
        "",
        "A grep across every `run_experiment_*.py` script for `from llm "
        "import <name>` against `src/llm.py`'s actual exports (`ask`, "
        "`ask_json`, `ask_vision`, `ask_with_tools`) — the systematic audit "
        "Run #225 recommended after finding this script's sibling #74 "
        "broken on a `query_llm`-does-not-exist import — found that this "
        "script, #75, has the identical broken import and has never "
        "produced a report in its history. Meanwhile Experiment #135 (the "
        "N17-domain PTM triad, Run #216) already cites h136 as "
        "\"already scored as the primary subject of Experiment #75\" and "
        "reuses a fully computed comparator score for it — a score that, "
        "until this run, pointed at a report that did not actually exist "
        "on disk. This experiment closes that gap directly: rather than "
        "inventing a new score for the same hypothesis from the same "
        "evidence, it reproduces Experiment #135's own Strategy C numbers "
        "exactly and gives them the dedicated report and per-source "
        "literature table that citation always implied existed.",
        "",
        "**Honest limitation on evidence sourcing:** this sandbox has no "
        "PubMed access this run (same constraint documented in every "
        "experiment since #104, reconfirmed this run via "
        "data_fetcher.py's connection errors on all four data sources). "
        "Every citation below is carried forward from h136's own tracker "
        "rationale and from Experiment #135's already-published Strategy C "
        "writeup — none were independently re-verified against a primary "
        "source this run.",
        "",
        "## Mechanism",
        "",
        "The huntingtin N-terminal 17 residues (N17) carry O-GlcNAc marks "
        "at Thr3, Ser13, and Ser16 that compete directly with phosphorylation "
        "at the same sites (the mechanism CK2 inhibition, h158, targets from "
        "the opposite direction). MGEA5 (OGA), the enzyme that removes "
        "O-GlcNAc, is 1.6x upregulated in HD caudate (GSE3790), depleting "
        "these marks and shifting the N17 domain toward its pro-aggregation "
        "phosphorylated state. OGA inhibitors (MK-8719, Thiamet-G, AS-98, "
        "OGA-IN-7) block this removal, raising net O-GlcNAcylation and, in "
        "an HD striatal cell model (STHdh Q111), increasing mHTT-GlcNAc "
        "3.4-fold while reducing inclusion bodies 44% and rescuing "
        "mitochondrial membrane potential (Marotta et al. 2020). Because "
        "O-GlcNAc and phosphorylation compete for the identical hydroxyl "
        "groups on Ser13/Ser16, this mechanism is not fully independent of "
        "h158 — the two strategies push the same residues toward opposite "
        "chemical states rather than acting at separate targets, which is "
        "the central reason this hypothesis's novelty score is capped "
        "relative to hypotheses acting at structurally distinct sites (for "
        "example h077's Cys214 palmitoylation, scored in the same "
        "Experiment #135 triad).",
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
        "\"O-GlcNAc\", \"OGA\", \"MGEA5\", \"OGT\", and \"glycosylation\" — "
        "zero direct matches on the specific enzyme names, one loose match "
        "on general terminology. The local full-text corpus has no "
        "meaningful coverage of this pathway; all literature evidence in "
        "this report comes from h136's pre-existing tracker rationale and "
        "Experiment #135's own comparator writeup, not a fresh corpus "
        "search that found anything new this run.",
        "",
        "## Comparison to Experiment #135's Strategy C comparator",
        "",
        "Experiment #135 scored \"OGA-mediated N17 O-GlcNAcylation "
        "restoration\" as Strategy C in its three-way N17-PTM head-to-head "
        "at exactly Evidence 64 | Feasibility 68 | Novelty 46 -> composite "
        "60.9/100, reasoning through the same STHdh Q111 cell-rescue data, "
        "the same active MK-8719 Phase 2 trial, the same Ser13/Ser16 "
        "overlap-with-h158 novelty penalty, and the same broad-substrate "
        "(>4,000 O-GlcNAc targets) off-target liability used in this "
        "report's scoring breakdown below. This experiment reproduces that "
        "score exactly rather than computing a fourth number from the same "
        "underlying evidence — the two reports are the same assessment, "
        "presented once as this hypothesis's dedicated single-hypothesis "
        "review and once as a three-way comparator table.",
        "",
        "## Scoring",
        "",
        f"**Composite Score: {score}/100**  ",
        f"Evidence: {EVIDENCE_SCORE} | Feasibility: {FEASIBILITY_SCORE} | Novelty: {NOVELTY_SCORE}",
        "",
        "**Scoring breakdown:**",
        "- +20: Cell-model rescue data in an HD-specific striatal line (STHdh Q111) — OGA knockdown directly increased mHTT-GlcNAc 3.4-fold and reduced inclusions 44%, a pharmacologically relevant readout beyond biochemical PTM measurement alone.",
        "- +16: MK-8719 is already dosed in an active Phase 2 clinical trial (NCT04014816) with demonstrated brain OGA target engagement (>85% inhibition in NHP) and a clean 6-month NHP safety record, though for PSP/CBD rather than HD.",
        "- +10: A second in vivo model (Drosophila, OGT overexpression, Vaidyanathan 2014) and human post-mortem transcriptomic evidence (GSE3790, MGEA5 upregulated 1.6x in HD caudate) both support the same directionality independently of the cell-line data.",
        "- -22: Directly competes with h158 for the identical Ser13/Ser16 residues rather than acting at an independent site — mechanistically the least orthogonal N17-PTM strategy of the three scored in Experiment #135, since elevating O-GlcNAc and blocking phosphorylation may converge on a similar net effect rather than offering a fully independent intervention point.",
        "- -18: Elevating global O-GlcNAcylation affects over 4,000 cellular substrates through the hexosamine biosynthesis pathway, carrying a broader off-target liability profile than site-restricted mechanisms.",
        "- -6: No OGA inhibitor has entered an HD-specific clinical trial — MK-8719's Phase 2 data, while clinically real, is entirely from a different neurodegenerative indication (PSP/CBD), so an HD program would still require a fresh repurposing trial.",
        "",
        "## Honest limitations",
        "",
        "- This sandbox has no PubMed access this run (same constraint as "
        "every experiment since #104, reconfirmed this run via "
        "data_fetcher.py's connection errors on PubMed, ClinicalTrials.gov, "
        "HDBuzz, and Open Targets) — every citation above is carried "
        "forward from h136's tracker rationale and Experiment #135's "
        "writeup, not independently re-confirmed against a primary source "
        "this run.",
        "- This script's own history is itself a limitation worth noting: "
        "the original LLM-based version imported a function (`query_llm`) "
        "that has never existed in `src/llm.py`, so every prior run of "
        "this script failed silently before producing any output — the "
        "score in this report is new (as a file on disk), even though the "
        "underlying assessment it reproduces (Experiment #135's Strategy C) "
        "is not.",
        "- The local 22-paper full-text corpus (`data/papers_full.json`) "
        "has no meaningful coverage of O-GlcNAc/OGA/MGEA5 terms — this "
        "report's literature base is entirely the tracker's pre-existing "
        "citations plus Experiment #135's comparator writeup, not a fresh "
        "corpus finding.",
        "- No HD-specific OGA inhibitor dosing regimen, safety profile, or "
        "trial timeline exists in any source available to this report — "
        "feasibility scoring reflects MK-8719's PSP/CBD trial data and "
        "general cross-indication repurposing potential, not an HD-specific "
        "development plan.",
        "",
        "## Conclusions",
        "",
        f"**Composite score: {score}/100** (Evidence {EVIDENCE_SCORE} | "
        f"Feasibility {FEASIBILITY_SCORE} | Novelty {NOVELTY_SCORE})",
        "",
        "OGA inhibition has a real feasibility edge — a brain-penetrant, "
        "orally bioavailable, clinical-stage compound (MK-8719) with a "
        "clean human-relevant safety signal from NHP toxicology and an "
        "active Phase 2 trial — but its central mechanistic weakness is "
        "that it is not fully independent of h158's CK2-phosphorylation "
        "strategy: both act at the identical Ser13/Ser16 residues through "
        "opposing chemistry. This report's low-relative novelty score "
        "reflects that overlap explicitly, matching the treatment already "
        "given to the same trade-off in Experiment #135. This experiment's "
        "primary contribution is not a new number, but the dedicated report "
        "and itemized per-source literature table that Experiment #135's "
        "citation of \"Experiment #75\" always assumed existed.",
        "",
        "Recommended next steps:",
        "1. Independently re-verify the Bauer 2019, Marotta 2020, and "
        "Vaidyanathan 2014 findings, and the GSE3790 transcriptomic result, "
        "against primary sources once PubMed access is restored.",
        "2. If PubMed access is restored, check MK-8719's PSP/CBD Phase 2 "
        "readout (expected 2026-2027 per h136's tracker rationale) for any "
        "updated safety or efficacy signal that would change this "
        "hypothesis's feasibility score.",
        "3. Evaluate h136 alongside h158 (CK2 phosphorylation) directly, "
        "given that both act at the same residues — a combination or "
        "sequencing study, rather than treating them as fully independent "
        "candidates, may be the more mechanistically honest framing the "
        "next time either hypothesis is revisited.",
        "",
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis for educational purposes only. "
        "Not clinical advice. All claims require independent experimental validation._",
    ]

    report = "\n".join(report_lines)

    results_json = {
        "experiment": 75,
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

    with open("../data/experiment_075_oga_oglcnac_mhtt_report.md", "w") as f:
        f.write(report)
    with open("../data/experiment_075_oga_oglcnac_mhtt_results.json", "w") as f:
        json.dump(results_json, f, indent=2)

    print(f"Experiment #75 complete. Composite score: {score}/100")
    print("Report -> data/experiment_075_oga_oglcnac_mhtt_report.md")
    return results_json


if __name__ == "__main__":
    import os
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run()
