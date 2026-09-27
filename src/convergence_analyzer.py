"""Cross-experiment convergence analysis.

A single high LLM score is weak evidence — one model, one run, can manufacture
a confident-sounding number. A candidate that independently surfaces across
*multiple* experiments AND has a real clinical trial is a much stronger signal.
This quantifies that.

For each tracked drug hypothesis, it counts how many separate experiment reports
mention it, folds in the hypothesis score and the ClinicalTrials.gov verdict
(from clinical_validation.json), and computes a convergence score:

    convergence = experiments_mentioning * 12          (independent replication)
                + hypothesis_score * 0.30              (mechanistic plausibility)
                + trial_bonus                          (30 real HD trial / 12 other / 0)

Writes data/convergence.json — a ranked, source-cited view that lets readers
distinguish "surfaced once, scored high by the model" from "converged across
the whole research program and is already being tested in patients."

Pure stdlib. Reads only local files. Run: python3 src/convergence_analyzer.py
"""

import json
import re
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"

TRIAL_BONUS = {"in_hd_trials": 30, "drug_in_other_trials": 12, "no_trials_found": 0}

# A term that shows up in a large slice of ALL experiment reports (boilerplate
# pharmacology language like "oral", "CNS-penetrant", "FDA-approved", or a
# citation year like "2026") isn't a distinguishing identifier for one specific
# candidate — matching on it manufactures fake convergence for whatever
# hypothesis happens to generate that term. Terms this common are dropped
# before matching. Threshold is corpus-relative so it stays sane as more
# experiment reports are added.
MAX_TERM_DOC_FRACTION = 0.08
MIN_TERM_DOC_COUNT = 8


def _search_terms(drug_label: str) -> list[str]:
    """Concrete, matchable terms from a messy hypothesis label."""
    terms = []
    primary = re.split(r"[/(]", drug_label)[0].strip()
    if primary:
        terms.append(primary)
    for m in re.findall(r"\(([^)]*)\)", drug_label):
        for piece in re.split(r"[,;/]", m):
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

    validation = {}
    vpath = DATA / "clinical_validation.json"
    if vpath.exists():
        validation = (json.load(open(vpath)) or {}).get("results", {})

    # Load every experiment report once.
    reports = {}
    for md in sorted(DATA.glob("experiment_*_report.md")):
        # Pull the experiment number for citation.
        m = re.search(r"experiment_0*(\d+)", md.stem)
        num = int(m.group(1)) if m else None
        reports[md.name] = {"num": num, "text": md.read_text().lower()}

    report_texts = [rep["text"] for rep in reports.values()]
    doc_freq_cap = max(MIN_TERM_DOC_COUNT, round(MAX_TERM_DOC_FRACTION * len(report_texts)))
    term_doc_freq = {}

    def _is_distinguishing(term: str) -> bool:
        """False for a term so common across reports it can't identify one candidate."""
        if term not in term_doc_freq:
            term_doc_freq[term] = sum(1 for text in report_texts if term in text)
        return term_doc_freq[term] <= doc_freq_cap

    results = []
    for h in hypotheses:
        label = h["drug"]
        raw_terms = [t.lower() for t in _search_terms(label)]
        terms = [t for t in raw_terms if _is_distinguishing(t)]
        hyp_score = h.get("score", (h.get("scores") or [0])[-1])

        # Which experiments independently mention this candidate?
        mentioned_in = []
        for name, rep in reports.items():
            if any(t in rep["text"] for t in terms):
                mentioned_in.append(rep["num"])
        mentioned_in = sorted(set(n for n in mentioned_in if n))

        # Clinical verdict for this drug.
        verdict = "no_trials_found"
        for r in validation.values():
            if (r.get("drug", "") or "").lower() == label.lower():
                verdict = r.get("verdict", "no_trials_found")
                break

        convergence = round(
            len(mentioned_in) * 12
            + hyp_score * 0.30
            + TRIAL_BONUS.get(verdict, 0),
            1,
        )

        results.append({
            "id": h["id"],
            "drug": label,
            "hypothesis_score": hyp_score,
            "experiments_mentioning": mentioned_in,
            "experiment_count": len(mentioned_in),
            "clinical_verdict": verdict,
            "convergence_score": convergence,
        })

    results.sort(key=lambda r: r["convergence_score"], reverse=True)

    payload = {
        "generated_at": datetime.now().isoformat(),
        "method": ("convergence = 12*experiments_mentioning + 0.30*hypothesis_score "
                   "+ trial_bonus (HD trial 30 / other-disease 12 / none 0)"),
        "note": ("Convergence measures independent replication across the research "
                 "program, not model confidence. A high convergence score means "
                 "multiple experiments surfaced the candidate and/or a real trial "
                 "exists — stronger evidence than a single high LLM score."),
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


if __name__ == "__main__":
    analyze()
