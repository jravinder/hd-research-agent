"""Experiment #15: AMT-130 Gene Therapy — Evidence, Feasibility, Novelty (h033)

Research question: Is AMT-130 (uniQure's AAV5-delivered miHTT gene therapy) —
the most clinically advanced candidate in this tracker, already filed for
FDA approval — as strong a bet as its regulatory progress alone suggests?

Same pattern as Experiment #12 (kynurenine pathway) and Experiment #13
(complement cascade): this project's cloud automation runner only has
outbound access to GitHub, so a local Ollama/Gemma 4 call and live PubMed
search are both unreachable from here. Rather than leave a new experiment
script unrunnable, this applies a transparent, reproducible rubric directly
to the evidence dossier already curated for hypothesis h033 in
data/hypotheses_tracker.json. No network call, no LLM call.

Rubric: 0.40 evidence + 0.35 feasibility + 0.25 novelty, each scored 0-100
against explicit, itemized criteria below (see EVIDENCE_ITEMS /
FEASIBILITY_ITEMS / NOVELTY_ITEMS) so every point is traceable to a
specific fact in the tracker rather than an opaque LLM judgment.

Output: data/experiment_015_amt130_genetherapy_report.md
        data/experiment_015_amt130_genetherapy_results.json
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
TRACKER = DATA_DIR / "hypotheses_tracker.json"

EXP_ID = "EXP-015-AMT130-GENE-THERAPY"
HYPOTHESIS_ID = "h033"

WEIGHTS = {"evidence": 0.40, "feasibility": 0.35, "novelty": 0.25}

# Each item: (description, points, met?). Points sum to the pillar score
# (capped 0-100). "met" is a fixed, documented judgment call against the
# h033 evidence_for / evidence_against lists in the tracker — not derived
# from them programmatically, so it stays stable if the tracker prose is
# copyedited later.
EVIDENCE_ITEMS = [
    ("NCT05243017 human Phase 1/2 trial (14 patients) generated 18-month in-human safety and HTT-lowering biomarker data — direct clinical proof-of-mechanism, not just preclinical", 28, True),
    ("FDA agreed the existing Phase 1/2 data package can serve as the basis for a Biologics License Application — the only hypothesis in this tracker with this level of independent regulatory validation", 20, True),
    ("AAV5 CNS delivery mechanism separately de-risked by prior human gene therapy programs in Parkinson's (AAV2-AADC), Batten disease (AAV9-CLN6), and SMA (AAV9-SMN1)", 14, True),
    ("Catalytic RISC-mediated miRNA silencing achieves sustained target knockdown from a single dose, mechanistically deeper than stoichiometric ASO binding", 10, True),
    ("Disclosed data emphasizes an HTT-lowering biomarker and safety readout, not yet a published motor or cognitive clinical-efficacy endpoint — a biomarker change is not the same as proven clinical benefit", -14, True),
    ("Single Phase 1/2 cohort of 14 patients with no confirmatory Phase 3 trial yet; BLA acceptance for review does not by itself guarantee approval", -8, True),
]

FEASIBILITY_ITEMS = [
    ("One-time administration removes the lifelong adherence burden of repeat intrathecal ASO dosing that competing programs (tominersen/h032) require", 24, True),
    ("18 months of in-human safety follow-up already generated for this exact delivery route and dose regimen now under FDA review, not just a theoretical delivery plan", 18, True),
    ("FDA's willingness to review a BLA on the current data package is itself a feasibility signal, not only a scientific one", 14, True),
    ("Non-allele-selective silencing suppresses wild-type HTT alongside mutant HTT; wild-type HTT has essential roles in vesicle transport, BDNF signaling, and neuronal survival", -10, True),
    ("Effect is not reversible or re-dosable if a delayed adverse effect emerges, unlike ASOs that clear from the body within months", -9, True),
    ("Delivery requires bilateral stereotactic neurosurgery into the striatum, a materially more invasive procedure than a lumbar intrathecal injection", -8, True),
    ("Pre-existing AAV5 immunity in some patients reduces transduction efficiency and narrows the eligible patient population", -5, True),
]

NOVELTY_ITEMS = [
    ("Only tracked hypothesis that is a one-time, durable AAV-delivered gene therapy already filed for regulatory approval — the most clinically advanced status of any of the 83 tracker entries", 25, True),
    ("Catalytic RNAi/miRNA silencing is mechanistically distinct from the ASO-based HTT-lowering programs already tracked (h014, h026, h032, h056)", 14, True),
    ("Persists independent of ongoing patient adherence, unlike every pharmacological or repeat-dosed entry in the tracker", 8, True),
    ("Non-allele-selective total-HTT lowering is not itself a new strategy — h032 (tominersen) and h056 (ALN-HTT02) already pursue total-HTT lowering via different modalities", -15, True),
    ("AAV-mediated CNS gene therapy as a delivery platform is not novel outside HD — already used in Parkinson's, Batten disease, and SMA", -10, True),
]


def score_pillar(items):
    raw = sum(points for _desc, points, met in items if met)
    return max(0, min(100, raw)), items


def load_hypothesis():
    tracker = json.loads(TRACKER.read_text())
    for h in tracker["hypotheses"]:
        if h["id"] == HYPOTHESIS_ID:
            return h
    raise SystemExit(f"{HYPOTHESIS_ID} not found in {TRACKER}")


def render_items(items):
    lines = []
    for desc, points, met in items:
        sign = "+" if points >= 0 else ""
        mark = "x" if met else " "
        lines.append(f"- [{mark}] {sign}{points}: {desc}")
    return lines


def main():
    print(f"\n{'='*60}")
    print("Experiment #15: AMT-130 Gene Therapy — Evidence, Feasibility, Novelty")
    print(f"Started: {datetime.now(timezone.utc).isoformat()}")
    print(f"{'='*60}\n")

    h = load_hypothesis()
    tracker_score = h["scores"][-1] if h.get("scores") else None

    evidence_score, evidence_items = score_pillar(EVIDENCE_ITEMS)
    feasibility_score, feasibility_items = score_pillar(FEASIBILITY_ITEMS)
    novelty_score, novelty_items = score_pillar(NOVELTY_ITEMS)

    composite = round(
        WEIGHTS["evidence"] * evidence_score
        + WEIGHTS["feasibility"] * feasibility_score
        + WEIGHTS["novelty"] * novelty_score,
        1,
    )

    print(f"Evidence:    {evidence_score}/100 (weight {WEIGHTS['evidence']})")
    print(f"Feasibility: {feasibility_score}/100 (weight {WEIGHTS['feasibility']})")
    print(f"Novelty:     {novelty_score}/100 (weight {WEIGHTS['novelty']})")
    print(f"Composite:   {composite}/100")
    if tracker_score is not None:
        delta = composite - tracker_score
        print(f"Tracker's existing h033 score: {tracker_score}/100 (this rubric scores {abs(delta):.1f} points {'lower' if delta < 0 else 'higher'})")

    results = {
        "experiment_id": EXP_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "method": "rule-based rubric (no LLM, no network call)",
        "drug": h["drug"],
        "target": h["target"],
        "pillars": {
            "evidence": {"score": evidence_score, "weight": WEIGHTS["evidence"], "items": [
                {"description": d, "points": p, "met": m} for d, p, m in evidence_items]},
            "feasibility": {"score": feasibility_score, "weight": WEIGHTS["feasibility"], "items": [
                {"description": d, "points": p, "met": m} for d, p, m in feasibility_items]},
            "novelty": {"score": novelty_score, "weight": WEIGHTS["novelty"], "items": [
                {"description": d, "points": p, "met": m} for d, p, m in novelty_items]},
        },
        "composite_score": composite,
        "tracker_score": tracker_score,
    }

    out_json = DATA_DIR / "experiment_015_amt130_genetherapy_results.json"
    out_json.write_text(json.dumps(results, indent=2))
    print(f"\nResults saved: {out_json}")

    report_lines = [
        "# Experiment #15: AMT-130 Gene Therapy — Evidence, Feasibility, Novelty",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}",
        "**Method:** rule-based rubric applied to the h033 evidence dossier (no LLM, no live network call)",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {h['drug']}",
        "",
        "## Research Question",
        "",
        "AMT-130 is the furthest along of any candidate in this tracker — uniQure has filed a Biologics "
        "License Application with the FDA, making it the first potential gene therapy approval for "
        "Huntington's disease. Does that regulatory progress hold up as evenly strong across evidence, "
        "feasibility, and novelty individually, or is it carried mainly by one dimension?",
        "",
        "## Why This Uses a Rubric, Not an LLM Call",
        "",
        "This project's cloud automation runner only has outbound access to GitHub — a local Ollama/Gemma 4 "
        "instance and live PubMed E-utilities are both unreachable from here. Following the same fix used for "
        "Experiment #12 (kynurenine pathway) and Experiment #13 (complement cascade), this experiment scores "
        "h033's existing, previously-curated evidence dossier against an explicit, itemized rubric instead — "
        "fully reproducible, no external dependency.",
        "",
        "## Pathway Biology",
        "",
        "AMT-130 is an AAV5 vector carrying an engineered microRNA (miHTT) that is injected directly into "
        "striatal and cortical tissue, where it is taken up by post-mitotic neurons and expressed indefinitely. "
        "The miHTT is processed by the cell's own RNAi machinery (RISC) to silence total HTT mRNA — both mutant "
        "and wild-type — catalytically, so a single molecule of miHTT can direct degradation of many HTT "
        "transcripts over time. Because AAV5 does not integrate into a rapidly-dividing cell population in the "
        "adult CNS, the effect is expected to persist for the life of the transduced neuron from one injection.",
        "",
        "## Rubric Scoring",
        "",
        f"### Evidence — {evidence_score}/100 (weight {WEIGHTS['evidence']})",
        "",
        *render_items(evidence_items),
        "",
        f"### Feasibility — {feasibility_score}/100 (weight {WEIGHTS['feasibility']})",
        "",
        *render_items(feasibility_items),
        "",
        f"### Novelty — {novelty_score}/100 (weight {WEIGHTS['novelty']})",
        "",
        *render_items(novelty_items),
        "",
        f"### Composite: {composite}/100",
        "",
        f"The tracker's existing h033 score is {tracker_score}/100 — this rubric, built independently from "
        f"the same underlying evidence, scores it {abs(composite - tracker_score):.1f} points "
        f"{'lower' if composite < tracker_score else 'higher'}. That gap is the finding, not an error to "
        "paper over (see Key Finding).",
        "",
        "## Key Finding",
        "",
        f"AMT-130's evidence pillar ({evidence_score}/100) is the strongest basis any hypothesis in this "
        "tracker can currently claim: real human safety and biomarker data, and an FDA regulatory review "
        "already underway. But the feasibility pillar collapses once the same dossier's own evidence_against "
        f"items are itemized ({feasibility_score}/100) — non-allele-selective knockdown of essential "
        "wild-type HTT, no ability to re-dose or reverse the intervention if a delayed problem emerges, and "
        "invasive bilateral neurosurgery all land as real, weighty costs rather than footnotes. The tracker's "
        "score of 80 reads as anchored on regulatory and clinical-stage progress; this rubric agrees that "
        "progress is genuinely the best in the tracker, but treats the irreversibility and non-selectivity of "
        "a one-time AAV gene therapy as a materially larger feasibility discount than the tracker score alone "
        "conveys. Being the most clinically advanced candidate and being the least forgiving of a mistake are "
        "both true here at once.",
        "",
        "## What Would Change This Score",
        "",
        "- Publication of a motor or cognitive clinical-efficacy endpoint from the European Phase 1/2 cohort, "
        "not just the HTT-lowering biomarker and safety data available today",
        "- Any published long-term (multi-year) follow-up showing wild-type HTT loss-of-function is well "
        "tolerated in this specific dosing regimen",
        "- FDA's actual approval decision on the BLA, which would be a stronger feasibility signal than FDA "
        "merely agreeing to review it",
        "",
        "## Note for the Tracker",
        "",
        "This experiment does not overwrite h033's tracker score — `data/hypotheses_tracker.json` is append-only "
        "per its own `scores` history convention, and reconciling a rubric-vs-curator disagreement is a "
        "judgment call for a future run, not this one. It's recorded here so the gap is visible rather than "
        "quietly inconsistent between the tracker and this report.",
        "",
        "## Limitations",
        "",
        "- This is a rubric applied to a single hypothesis's existing evidence entries, not a fresh literature "
        "search — it cannot surface papers or trial updates not already in the tracker.",
        "- Point values in each rubric item are a documented judgment call, not derived by any statistical or "
        "learned process; a different reviewer could reasonably weight them differently.",
        "- No live PubMed, ClinicalTrials.gov, or Ollama access was available in this run's environment; this "
        "script does not attempt either.",
        "- We are data scientists, not doctors or regulatory reviewers — this rubric is an educational triage "
        "exercise, not an assessment of whether AMT-130 should be approved.",
        "",
        "## Reproducibility",
        "",
        "Run with: `python3 src/run_experiment_15_amt130_genetherapy.py`",
        "No external dependencies beyond the Python standard library and `data/hypotheses_tracker.json`.",
        "Raw results: `data/experiment_015_amt130_genetherapy_results.json`",
        "",
        "*Educational, not clinical or medical advice. AI-research-assisted hypothesis scoring only — we are "
        "data scientists, not doctors.*",
    ]

    out_md = DATA_DIR / "experiment_015_amt130_genetherapy_report.md"
    out_md.write_text("\n".join(report_lines) + "\n")
    print(f"Report saved: {out_md}")
    print("\nExperiment complete.")


if __name__ == "__main__":
    main()
