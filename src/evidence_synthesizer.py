"""Summarize saved research signals using heuristic categories, not validation.

Inputs are model scores, saved registry-search verdicts, experiment mention
counts, and substring matches in funding project titles. These may share papers,
models and upstream data; their independence is not established. Tiers are an
uncalibrated sorting heuristic, not evidence grades or replication results.
Missing inputs contribute no points, not evidence of absence.

Writes data/evidence_brief.json + data/evidence_brief.md.
Pure stdlib, reads local files only. Run: python3 src/evidence_synthesizer.py
"""

import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"

METHOD = (
    "Heuristic tiers combine up to four signal categories: uncalibrated model scores, "
    "saved registry-search matches, experiment mention counts, and funding-title "
    "substring matches. These are not independent evidence: shared papers, models "
    "and upstream data can contribute to multiple categories. Repeated mentions "
    "are not experimental replication; funding-title matches do not establish "
    "funding for a candidate. Registry matches may be stale or unrelated to the "
    "proposed intervention; this summary does not recheck query success or current "
    "trial activity. Tiers and totals are not clinical validation, efficacy estimates, "
    "or calibrated confidence. Missing inputs are unknown, not negative evidence."
)

TRIAL_LABELS = {
    "in_hd_trials": "Saved HD-filtered matches (activity unverified)",
    "drug_in_other_trials": "Saved broader-search matches (relevance unverified)",
    "no_trials_found": "Saved no-match verdict (query success unverified)",
}


def _load(name):
    p = DATA / name
    if p.exists():
        try:
            return json.loads(p.read_text())
        except Exception:
            return None
    return None


def _terms(label):
    out = []
    primary = re.split(r"[/(]", label)[0].strip()
    if primary:
        out.append(primary.lower())
    for m in re.findall(r"\(([^)]*)\)", label):
        for piece in re.split(r"[,;]", m):
            piece = piece.strip().lower()
            if piece and len(piece) >= 3 and len(piece.split()) <= 3:
                out.append(piece)
    return out


def synthesize():
    tracker = _load("hypotheses_tracker.json") or {}
    hypotheses = tracker.get("hypotheses", [])

    validation = (_load("clinical_validation.json") or {}).get("results", {})
    convergence = _load("convergence.json") or {}
    conv_by_id = {r["id"]: r for r in convergence.get("ranked", [])}
    funding = _load("funding.json") or {}
    funding_blob = " ".join(
        (p.get("title", "") or "").lower() for p in funding.get("top_projects", [])
    )

    axes_available = {
        "hypothesis_score": bool(hypotheses),
        "clinical_trials": bool(validation),
        "convergence": bool(conv_by_id),
        "funding": bool(funding_blob),
    }

    TRIAL_PTS = {"in_hd_trials": 2, "drug_in_other_trials": 1, "no_trials_found": 0}

    rows = []
    for h in hypotheses:
        hid, label = h["id"], h["drug"]
        score = (h.get("scores") or [0])[-1]
        terms = _terms(label)

        # Legacy axis keys retain heuristic points, not evidence strengths.
        axis = {}
        axis["mechanistic"] = 2 if score >= 85 else 1 if score >= 70 else 0

        verdict = "unknown"
        for r in validation.values():
            if (r.get("drug", "") or "").lower() == label.lower():
                verdict = r.get("verdict", "unknown")
                break
        axis["clinical"] = TRIAL_PTS.get(verdict, 0)

        conv = conv_by_id.get(hid, {})
        exp_count = conv.get("experiment_count", 0)
        axis["convergence"] = 2 if exp_count >= 2 else 1 if exp_count == 1 else 0

        funded = bool(funding_blob) and any(t in funding_blob for t in terms)
        axis["funding"] = 1 if funded else 0

        strong_axes = sum(1 for k, v in axis.items() if v >= 1)
        total = sum(axis.values())

        # Keep the existing sorting rule without implying independent support.
        if axis["clinical"] == 2 and strong_axes >= 3:
            tier = "A - Three or more signal categories, including saved HD-filtered matches"
        elif strong_axes >= 3:
            tier = "B - Three or more signal categories"
        elif axis["clinical"] == 2:
            tier = "C - Saved HD-filtered registry matches"
        elif axis["convergence"] == 2:
            tier = "C - Mentions across multiple experiments"
        else:
            tier = "D - Other signal combinations or missing inputs"

        rows.append({
            "id": hid, "drug": label, "hypothesis_score": score,
            "trial_verdict": verdict, "experiments": exp_count,
            "funding_theme_match": funded,
            "axes": axis, "signal_categories": strong_axes,
            "independent_axes": strong_axes,
            "evidence_total": total, "tier": tier,
        })

    # Sort: tier letter, then heuristic total, then registry-match points.
    def sort_key(r):
        return (r["tier"][0], -r["evidence_total"], -r["axes"]["clinical"])
    rows.sort(key=sort_key)

    brief = {
        "generated_at": datetime.now().isoformat(),
        "axes_available": axes_available,
        "method": METHOD,
        "deprecated_fields": {
            "independent_axes": "Deprecated alias of signal_categories; categories are not independent evidence.",
        },
        "candidates": rows,
    }
    (DATA / "evidence_brief.json").write_text(json.dumps(brief, indent=2))

    # Markdown summary
    lines = [
        "# HD Research Signal Brief",
        f"\n_Generated {datetime.now().strftime('%Y-%m-%d')}. "
        f"Source categories available: {', '.join(k for k, v in axes_available.items() if v)}._\n",
        "> " + METHOD + "\n",
        "| Heuristic tier | Drug | Model score | Saved registry search | Experiment mentions | Funding-title match | Signal categories |",
        "|------|------|-------|-------|------|--------|------|",
    ]
    for r in rows:
        lines.append(
            f"| {r['tier'][0]} | {r['drug'][:40]} | {r['hypothesis_score']} | "
            f"{TRIAL_LABELS.get(r['trial_verdict'], 'Search outcome unknown')} | {r['experiments']} | "
            f"{'yes' if r['funding_theme_match'] else 'no title match'} | {r['signal_categories']}/4 |"
        )
    lines.append("\n*AI-assisted synthesis for education. Not medical advice.*")
    (DATA / "evidence_brief.md").write_text("\n".join(lines))

    print("=" * 72)
    print("Research signal brief - candidates by heuristic tier:")
    print(METHOD)
    print(f"Source categories available: {', '.join(k for k,v in axes_available.items() if v)}")
    for r in rows[:8]:
        print(f"  [{r['tier'][0]}] {r['drug'][:38]:38s} categories={r['signal_categories']}/4 "
              f"registry={TRIAL_LABELS.get(r['trial_verdict'], 'Search outcome unknown')}")
    print(f"\nWrote data/evidence_brief.json + .md")
    print("=" * 72)
    return brief


if __name__ == "__main__":
    synthesize()
