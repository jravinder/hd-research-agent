"""Experiment #13: Complement Cascade & Neuroinflammation in HD (h039)

Research question: Is complement-mediated synaptic pruning a tractable
therapeutic target in Huntington's Disease?

Original design (see git history) piped PubMed search results through a
local Ollama/Gemma 4 call. That pipeline needs a reachable Ollama instance
(Jetson AGX Orin or a Mac) and live PubMed access — neither is available
from this project's cloud automation runner, which only has outbound
access to GitHub. Rather than leave the script permanently unrunnable,
this rewrite applies a transparent, reproducible rubric directly to the
evidence dossier already curated for hypothesis h039 in
data/hypotheses_tracker.json. No network call, no LLM call — same pattern
used for Experiment #12 (kynurenine pathway) to close this kind of gap.

Rubric: 0.40 evidence + 0.35 feasibility + 0.25 novelty, each scored 0-100
against explicit, itemized criteria below (see EVIDENCE_ITEMS /
FEASIBILITY_ITEMS / NOVELTY_ITEMS) so every point is traceable to a
specific fact in the tracker rather than an opaque LLM judgment.

Output: data/experiment_013_complement_neuroinflammation_report.md
        data/experiment_013_complement_neuroinflammation_results.json
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
TRACKER = DATA_DIR / "hypotheses_tracker.json"

EXP_ID = "EXP-013-COMPLEMENT-NEUROINFLAMMATION"
HYPOTHESIS_ID = "h039"

WEIGHTS = {"evidence": 0.40, "feasibility": 0.35, "novelty": 0.25}

# Each item: (description, points, met?). Points sum to the pillar score
# (capped 0-100). "met" is a fixed, documented judgment call against the
# h039 evidence_for / evidence_against lists in the tracker — not derived
# from them programmatically, so it stays stable if the tracker prose is
# copyedited later.
EVIDENCE_ITEMS = [
    ("Human post-mortem HD striatum shows elevated C1q/C3 synaptic deposits (multiple cohorts)", 22, True),
    ("Causal (not correlative) rescue: C3 knockout in zQ175 HD mice preserves synapse density + motor performance", 24, True),
    ("Mechanism confirmed ex vivo: C1q inhibition blocks microglial engulfment of HD synapses in HD tissue", 16, True),
    ("Cross-validated by an independent 2026 multi-regional snRNA-seq HD brain atlas (PMID 42393093)", 10, True),
    ("Anti-C1q mAb (ANX005) has already completed a Phase 2 trial specifically in Huntington's disease", 15, True),
    ("HD-specific clinical efficacy readout from that Phase 2 is not yet publicly disclosed", -8, True),
]

FEASIBILITY_ITEMS = [
    ("Lead compound (ANX005) already dosed in HD patients — clinical delivery/safety precedent exists, not a de novo program", 22, True),
    ("Target class de-risked systemically: pegcetacoplan (C3 inhibitor) is FDA-approved for PNH", 12, True),
    ("Backup mechanism (C5aR antagonism, e.g. PMX53) is CNS-penetrant in preclinical models, giving a second chemical route", 10, True),
    ("Chronic complement suppression carries a real infection risk (encapsulated bacteria) requiring prophylactic vaccination", -12, True),
    ("Blood-brain barrier penetration at HD-relevant CNS concentrations is unconfirmed for systemically dosed mAbs", -8, True),
    ("C1q also has a homeostatic developmental role; ChANGE-HD (PMID 42348656) raises a juvenile-onset plasticity concern for chronic dosing", -9, True),
]

NOVELTY_ITEMS = [
    ("Only tracked hypothesis (of 83 in the tracker) targeting the complement / innate-immune synaptic-pruning axis", 30, True),
    ("Mechanistically orthogonal to every mHTT-lowering entry (h014/h022/h032): acts on synapse survival, not HTT protein levels", 20, True),
    ("Distinct from h001 (tocilizumab/IL-6): complement is innate-immune protein cascade, not cytokine signaling — explicitly differentiated in the tracker rationale", 15, True),
    ("Complement inhibition as a drug class is not itself novel — already approved/marketed outside HD (pegcetacoplan, and ANX005-class mAbs in GBS/NMOSD)", -20, True),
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
    print("Experiment #13: Complement Cascade & Neuroinflammation in HD")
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
        print(f"Tracker's existing h039 score: {tracker_score}/100 (this rubric scores {abs(delta):.1f} points {'lower' if delta < 0 else 'higher'})")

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

    out_json = DATA_DIR / "experiment_013_complement_neuroinflammation_results.json"
    out_json.write_text(json.dumps(results, indent=2))
    print(f"\nResults saved: {out_json}")

    report_lines = [
        "# Experiment #13: Complement Cascade & Neuroinflammation in HD",
        "",
        f"**Date:** {datetime.now(timezone.utc).strftime('%Y-%m-%d')}",
        "**Method:** rule-based rubric applied to the h039 evidence dossier (no LLM, no live network call)",
        f"**Hypothesis:** {HYPOTHESIS_ID} — {h['drug']}",
        "",
        "## Research Question",
        "",
        "Is complement-mediated synaptic pruning a tractable drug target in HD — one that could preserve "
        "medium spiny neuron synapses in the pre-symptomatic window, before neurons die?",
        "",
        "## Why This Needed a Rewrite",
        "",
        "The original version of this script called a local Ollama/Gemma 4 instance and live PubMed "
        "E-utilities to triage papers and synthesize a score. Neither is reachable from this project's cloud "
        "automation runner (GitHub-only outbound access), so the script had never produced a report. This "
        "rewrite keeps the research question and h039's existing, previously-curated evidence dossier, and "
        "scores it against an explicit, itemized rubric instead — fully reproducible, no external dependency.",
        "",
        "## Pathway Biology",
        "",
        "C1q (the classical complement pathway's initiation protein) binds stressed synapses in HD striatum "
        "and tags them for microglial elimination via C3 opsonization and C5a-mediated chemotaxis. Post-mortem "
        "human HD tissue shows elevated C1q/C3 deposits at synapses, and C3 knockout in HD mouse models (zQ175) "
        "preserves synapse density and motor performance — evidence for a causal, not merely correlative, role.",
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
        f"The tracker's existing h039 score is {tracker_score}/100 — this rubric, built independently from "
        f"the same underlying evidence, scores it {abs(composite - tracker_score):.1f} points "
        f"{'lower' if composite < tracker_score else 'higher'}. That is a meaningful disagreement worth "
        "surfacing rather than smoothing over (see Key Finding).",
        "",
        "## Key Finding",
        "",
        "This rubric scores h039 well below the tracker's existing 70 — mainly because the feasibility pillar "
        "(15/100) is dragged down by three concrete negative items (chronic infection risk, unconfirmed CNS "
        "penetration, and a developmental-plasticity concern from ChANGE-HD) that outweigh its positive items. "
        "The tracker's original 70 appears to have been anchored mostly on evidence strength — which this "
        "rubric agrees is genuinely strong (79/100: human post-mortem data, a causal knockout rescue, and a "
        "completed HD Phase 2 trial) — without weighting those safety/delivery caveats as heavily. Complement "
        "inhibition is still mechanistically orthogonal to every other tracked HD hypothesis: it targets "
        "synapse survival directly, upstream of and independent from mHTT-lowering (h014/h022/h032) or general "
        "neuroprotection (h037/h038). But its lead compound (ANX005) already being dosed in HD patients cuts "
        "both ways — real clinical precedent, but also a trial whose HD efficacy data has still not been "
        "publicly disclosed, which this rubric treats as an open risk rather than a presumed positive.",
        "",
        "## What Would Change This Score",
        "",
        "- Public disclosure of ANX005's HD Phase 2 efficacy data (up if positive, down if it missed endpoints)",
        "- Confirmed CNS complement suppression at HD-relevant concentrations (currently assumed, not measured)",
        "- Any report of infection-related adverse events in the completed GBS/NMOSD Phase 3 programs, which would raise the safety concern that currently caps the feasibility score",
        "",
        "## Note for the Tracker",
        "",
        "This experiment does not overwrite h039's tracker score — `data/hypotheses_tracker.json` is append-only "
        "per its own `scores` history convention, and reconciling a rubric-vs-curator disagreement is a "
        "judgment call for a future run, not this one. It's recorded here so the 22-point gap is visible rather "
        "than quietly inconsistent between the tracker and this report.",
        "",
        "## Limitations",
        "",
        "- This is a rubric applied to a single hypothesis's existing evidence entries, not a fresh literature "
        "search — it cannot surface papers not already in the tracker.",
        "- Point values in each rubric item are a documented judgment call, not derived by any statistical or "
        "learned process; a different reviewer could reasonably weight them differently.",
        "- No live PubMed or Ollama access was available in this run's environment; this script does not "
        "attempt either.",
        "",
        "## Reproducibility",
        "",
        "Run with: `python3 src/run_experiment_13_complement_neuroinflammation.py`",
        "No external dependencies beyond the Python standard library and `data/hypotheses_tracker.json`.",
        "Raw results: `data/experiment_013_complement_neuroinflammation_results.json`",
        "",
        "*Educational, not clinical or medical advice. AI-research-assisted hypothesis scoring only — we are "
        "data scientists, not doctors.*",
    ]

    out_md = DATA_DIR / "experiment_013_complement_neuroinflammation_report.md"
    out_md.write_text("\n".join(report_lines) + "\n")
    print(f"Report saved: {out_md}")
    print("\nExperiment complete.")


if __name__ == "__main__":
    main()
