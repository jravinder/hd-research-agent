"""Cross-experiment convergence analysis.

A single high LLM score is weak evidence — one model, one run, can manufacture
a confident-sounding number. A candidate that independently surfaces across
*multiple* experiments AND has a real clinical trial is a much stronger signal.
This quantifies that.

For each tracked drug hypothesis, it counts how many separate experiment reports
mention it, folds in the hypothesis score and the ClinicalTrials.gov verdict
(from clinical_validation.json), and computes a convergence score:

        convergence = hypothesis_score * 0.30              (mechanistic plausibility)
                + trial_bonus                          (30 real HD trial / 0 otherwise)

Mention counts remain descriptive. A mention can be negative, so it is not
corroboration until experiment findings carry a verified direction.

Writes data/convergence.json with descriptive report mentions and a score from
current mechanistic and clinical signals. Mentions alone do not raise the score.

Pure stdlib. Reads only local files. Run: python3 src/convergence_analyzer.py
"""

import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"

TRIAL_BONUS = {"in_hd_trials": 30, "drug_in_other_trials": 0, "no_trials_found": 0}
MAX_SOURCE_AGE_DAYS = 45


def _current(stamp):
    try:
        parsed = datetime.fromisoformat(stamp)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        age = (datetime.now(timezone.utc) - parsed).total_seconds() / 86400
        return 0 <= age <= MAX_SOURCE_AGE_DAYS
    except (TypeError, ValueError):
        return False


def _search_terms(drug_label: str) -> list[str]:
    """Concrete, matchable terms from a messy hypothesis label."""
    terms = []
    primary = re.split(r"[/(]", drug_label)[0].strip()
    if primary:
        terms.append(primary)
    for m in re.findall(r"\(([^)]*)\)", drug_label):
        for piece in re.split(r"[,;]", m):
            piece = piece.strip()
            if piece and len(piece.split()) <= 3 and not piece.lower().startswith(("e.g", "etc")):
                terms.append(piece)
    generic = {"modulators", "inhibitors", "activators", "agents", "probiotics",
               "regulators", "openers"}
    out = []
    for t in terms:
        if t.lower() in generic or len(t) < 3:
            continue
        if t not in out:
            out.append(t)
    return out


def analyze():
    tracker = json.load(open(DATA / "hypotheses_tracker.json"))
    hypotheses = tracker.get("hypotheses", [])
    tracker_current = _current(tracker.get("last_run"))

    validation = {}
    vpath = DATA / "clinical_validation.json"
    if vpath.exists():
        clinical = json.load(open(vpath)) or {}
        if _current(clinical.get("validated_at")):
            validation = clinical.get("results", {})

    # Load every experiment report once.
    reports = {}
    for md in sorted(DATA.glob("experiment_*_report.md")):
        # Pull the experiment number for citation.
        m = re.search(r"experiment_0*(\d+)", md.stem)
        num = int(m.group(1)) if m else None
        reports[md.name] = {"num": num, "text": md.read_text().lower()}

    results = []
    for h in hypotheses:
        label = h["drug"]
        terms = [t.lower() for t in _search_terms(label)]
        hyp_score = (h.get("scores") or [0])[-1]

        # Which experiments independently mention this candidate?
        mentioned_in = []
        for name, rep in reports.items():
            if any(t in rep["text"] for t in terms):
                mentioned_in.append(rep["num"])
        mentioned_in = sorted(set(n for n in mentioned_in if n))

        # Clinical verdict for this drug.
        verdict = "no_trials_found" if validation else "not_checked"
        for r in validation.values():
            if (r.get("drug", "") or "").lower() == label.lower():
                verdict = r.get("verdict", "no_trials_found")
                break

        convergence = round(
            (hyp_score * 0.30 if tracker_current else 0)
            + TRIAL_BONUS.get(verdict, 0),
            1,
        )

        results.append({
            "id": h["id"],
            "drug": label,
            "hypothesis_score": hyp_score,
            "experiments_mentioning": mentioned_in,
            "experiment_count": len(mentioned_in),
            "corroborating_experiment_count": 0,
            "clinical_verdict": verdict,
            "convergence_score": convergence,
        })

    results.sort(key=lambda r: r["convergence_score"], reverse=True)

    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "method": ("convergence = 0.30*current_hypothesis_score "
                   "+ trial_bonus (HD trial 30 / other-disease 0 / none 0)"),
        "source_status": {"hypothesis_score_current": tracker_current,
                          "clinical_trials_current": bool(validation)},
        "note": ("Experiment mentions are descriptive, not independent replication: "
                 "a report can mention a candidate negatively. No experiment bonus "
                 "is awarded until findings have a verified direction."),
        "ranked": results,
    }
    out = DATA / "convergence.json"
    json.dump(payload, open(out, "w"), indent=2)

    print(f"{'='*70}")
    print("Cross-experiment convergence (top 8):")
    print(f"{'drug':38s} {'conv':>6s} {'exps':>5s} {'trial'}")
    for r in results[:8]:
        drug = r["drug"][:36]
        print(f"{drug:38s} {r['convergence_score']:6.1f} {r['experiment_count']:5d} "
              f"{r['clinical_verdict']}")
    print(f"\nWrote {out}")
    print(f"{'='*70}")
    return payload


if __name__ == "__main__":
    analyze()
