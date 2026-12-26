"""Evidence synthesizer — triangulate every independent signal into one view.

The hub now produces several *independent* evidence axes for each drug candidate:
  1. Hypothesis score        (mechanistic plausibility — one LLM's judgment)
  2. Clinical trial status    (clinical_validation.json — real ClinicalTrials.gov)
  3. Cross-experiment convergence (convergence.json — directional support only)
  4. Funding-theme match      (funding.json — where NIH money is flowing)

Any one axis is weak. This combines dated, corroborating signals into evidence
tiers and writes a ranked brief. Mere experiment mentions carry no positive
weight until their direction is verified.

Degrades gracefully: axes whose source file isn't present yet (e.g. convergence
or funding, if those features haven't merged) are simply skipped, and the brief
notes which axes were available.

Writes data/evidence_brief.json + data/evidence_brief.md.
Pure stdlib, reads local files only. Run: python3 src/evidence_synthesizer.py
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

if __package__:
    from .data_store import replace_json
else:
    from data_store import replace_json

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"
MAX_SOURCE_AGE_DAYS = 45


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


def _source_status(payload, date_field, now):
    stamp = payload.get(date_field)
    try:
        parsed = datetime.fromisoformat(stamp)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        age_days = (now - parsed).total_seconds() / 86400
        fresh = 0 <= age_days <= MAX_SOURCE_AGE_DAYS
    except (TypeError, ValueError):
        age_days, fresh = None, False
    return {"source_date": stamp, "age_days": round(age_days, 1) if age_days is not None else None,
            "fresh": fresh}


def synthesize():
    now = datetime.now(timezone.utc)
    tracker = _load("hypotheses_tracker.json") or {}
    hypotheses = tracker.get("hypotheses", [])

    clinical = _load("clinical_validation.json") or {}
    validation = clinical.get("results", {})
    convergence = _load("convergence.json") or {}
    conv_by_id = {r["id"]: r for r in convergence.get("ranked", [])}
    funding = _load("funding.json") or {}
    source_status = {
        "hypothesis_score": _source_status(tracker, "last_run", now),
        "clinical_trials": _source_status(clinical, "validated_at", now),
        "convergence": _source_status(convergence, "generated_at", now),
        "funding": _source_status(funding, "generated_at", now),
    }
    funding_blob = " ".join(
        (p.get("title", "") or "").lower() for p in funding.get("top_projects", [])
    )

    # Stale inputs stay in the tiers (a June trial registration is still a
    # fact) but the brief states each source's date and flags old ones.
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

        verdict = "not_checked"
        for r in validation.values():
            if (r.get("drug", "") or "").lower() == label.lower():
                verdict = r.get("verdict") or "not_checked"
                break
        axis["clinical"] = TRIAL_PTS.get(verdict, 0)

        conv = conv_by_id.get(hid, {})
        # Historical convergence files counted negative mentions as support.
        exp_count = conv.get("corroborating_experiment_count", 0)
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
        "generated_at": now.isoformat(),
        "axes_available": axes_available,
        "source_status": source_status,
        "method": ("Each candidate is assessed on up to four axes, dated in source_status: mechanistic "
                   "(LLM score), clinical (real HD trials), directional experiment support, "
                   "and funding (NIH themes). Undirected experiment mentions receive no "
                   "corroboration credit."),
        "candidates": rows,
    }
    replace_json(DATA / "evidence_brief.json", brief)

    # Markdown summary
    lines = [
        "# HD Drug Candidate Evidence Brief",
        f"\n_Generated {datetime.now().strftime('%Y-%m-%d')}. "
        f"Axes available: {', '.join(k for k, v in axes_available.items() if v)}._\n",
        "_Source dates: "
        + "; ".join(f"{name} {str(status['source_date'] or 'undated')[:10]}"
                    + ("" if status["fresh"] else f" (older than {MAX_SOURCE_AGE_DAYS} days)")
                    for name, status in source_status.items()) + "._\n",
        "> Tiers use corroborating signals as of the source dates above. "
        "Experiment mentions alone do not establish support.\n",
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
