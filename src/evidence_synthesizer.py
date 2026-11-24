"""Evidence synthesizer — triangulate every independent signal into one view.

The hub now produces several *independent* evidence axes for each drug candidate:
  1. Hypothesis score        (mechanistic plausibility — one LLM's judgment)
  2. Clinical trial status    (clinical_validation.json — real ClinicalTrials.gov)
  3. Cross-experiment convergence (convergence.json — independent replication)
  4. Funding-theme match      (funding.json — where NIH money is flowing)

Any one axis is weak. A candidate strong on THREE or FOUR independent axes is a
genuinely high-confidence bet — that's triangulation, not model confidence. This
integrates them into evidence tiers and writes a ranked brief.

Degrades gracefully: axes whose source file isn't present yet (e.g. convergence
or funding, if those features haven't merged) are simply skipped, and the brief
notes which axes were available.

Writes data/evidence_brief.json + data/evidence_brief.md.
Pure stdlib, reads local files only. Run: python3 src/evidence_synthesizer.py
"""

import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"


def _load(name):
    p = DATA / name
    if p.exists():
        try:
            return json.load(open(p))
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

    # Registration for another condition supplies no HD clinical corroboration.
    TRIAL_PTS = {"in_hd_trials": 2, "drug_in_other_trials": 0, "no_trials_found": 0}

    rows = []
    for h in hypotheses:
        hid, label = h["id"], h["drug"]
        score = (h.get("scores") or [0])[-1]
        terms = _terms(label)

        # Axis signals (each normalized to a small integer "strength").
        axis = {}
        axis["mechanistic"] = 2 if score >= 85 else 1 if score >= 70 else 0

        verdict = "no_trials_found"
        for r in validation.values():
            if (r.get("drug", "") or "").lower() == label.lower():
                verdict = r.get("verdict", "no_trials_found")
                break
        axis["clinical"] = TRIAL_PTS.get(verdict, 0)

        conv = conv_by_id.get(hid, {})
        exp_count = conv.get("experiment_count", 0)
        axis["convergence"] = 2 if exp_count >= 2 else 1 if exp_count == 1 else 0

        funded = bool(funding_blob) and any(
            re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", funding_blob)
            for t in terms
        )
        axis["funding"] = 1 if funded else 0

        strong_axes = sum(1 for k, v in axis.items() if v >= 1)
        total = sum(axis.values())

        # Tier by how many independent axes corroborate.
        if axis["clinical"] == 2 and strong_axes >= 3:
            tier = "A — Multi-source strong (real HD trial + corroborating signals)"
        elif strong_axes >= 3:
            tier = "B — Triangulated (three independent axes agree)"
        elif axis["clinical"] == 2:
            tier = "C — Clinically active (in a real HD trial)"
        elif axis["convergence"] == 2:
            tier = "C — AI-converged (multiple experiments)"
        else:
            tier = "D — Early / single-axis"

        rows.append({
            "id": hid, "drug": label, "hypothesis_score": score,
            "trial_verdict": verdict, "experiments": exp_count,
            "funding_theme_match": funded,
            "axes": axis, "independent_axes": strong_axes,
            "evidence_total": total, "tier": tier,
        })

    # Sort: tier letter, then evidence_total, then trial strength.
    def sort_key(r):
        return (r["tier"][0], -r["evidence_total"], -r["axes"]["clinical"])
    rows.sort(key=sort_key)

    brief = {
        "generated_at": datetime.now().isoformat(),
        "axes_available": axes_available,
        "method": ("Each candidate scored on up to 4 INDEPENDENT axes — mechanistic "
                   "(LLM score), clinical (real trials), convergence (multi-experiment), "
                   "funding (NIH themes). Tiers reward agreement across axes, not any "
                   "single high number."),
        "candidates": rows,
    }
    json.dump(brief, open(DATA / "evidence_brief.json", "w"), indent=2)

    # Markdown summary
    lines = [
        "# HD Drug Candidate Evidence Brief",
        f"\n_Generated {datetime.now().strftime('%Y-%m-%d')}. "
        f"Axes available: {', '.join(k for k, v in axes_available.items() if v)}._\n",
        "> Triangulation over confidence: tiers reward candidates corroborated by "
        "multiple *independent* evidence axes, not a single high model score.\n",
        "| Tier | Drug | Score | Trial | Exps | Funded | Axes |",
        "|------|------|-------|-------|------|--------|------|",
    ]
    for r in rows:
        lines.append(
            f"| {r['tier'][0]} | {r['drug'][:40]} | {r['hypothesis_score']} | "
            f"{r['trial_verdict'].replace('_',' ')} | {r['experiments']} | "
            f"{'yes' if r['funding_theme_match'] else '—'} | {r['independent_axes']}/4 |"
        )
    lines.append("\n*AI-assisted synthesis for education. Not medical advice.*")
    (DATA / "evidence_brief.md").write_text("\n".join(lines))

    print("=" * 72)
    print("Evidence brief — candidates by tier (triangulated):")
    print(f"Axes available: {', '.join(k for k,v in axes_available.items() if v)}")
    for r in rows[:8]:
        print(f"  [{r['tier'][0]}] {r['drug'][:38]:38s} axes={r['independent_axes']}/4 "
              f"trial={r['trial_verdict']}")
    print(f"\nWrote data/evidence_brief.json + .md")
    print("=" * 72)
    return brief


if __name__ == "__main__":
    synthesize()
