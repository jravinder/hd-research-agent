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


def _split_top_level_groups(drug_label: str) -> list[str]:
    """Split a label into its top-level 'Name (details)' groups.

    Many labels chain several distinct candidates as "Name1 (details1) /
    Name2 (details2) / Name3 (details3) — trailing rationale text" (e.g. h150:
    "ML-SA1 (...) / MK6-83 (...) / SF22 (...) — TRPML1/MCOLN1 ..."). A naive
    split on every '/' would also cut synonyms and units written *inside* a
    single group's parens (e.g. "HDAC4 ~75 nM / HDAC5 ~73 nM"), so '/' and the
    trailing-rationale '—' only count as separators at paren depth 0.
    """
    groups = []
    depth = 0
    current = []
    for ch in drug_label:
        if ch == "(":
            depth += 1
            current.append(ch)
        elif ch == ")":
            depth = max(0, depth - 1)
            current.append(ch)
        elif ch == "/" and depth == 0:
            groups.append("".join(current))
            current = []
        elif ch == "—" and depth == 0:
            break  # everything after a top-level em-dash is rationale, not a candidate name
        else:
            current.append(ch)
    groups.append("".join(current))
    return groups


def _search_terms(drug_label: str) -> list[str]:
    """Concrete, matchable terms from a messy hypothesis label."""
    terms = []
    # Each top-level "Name (details)" group's own name (before its own paren),
    # restricted to before any top-level em-dash so trailing rationale prose
    # never gets mistaken for a candidate name (see _split_top_level_groups).
    # The label's own first group keeps the label's full lead-in text (matches
    # the pre-fix behavior for the dominant single-candidate case, e.g. "Lithium
    # carbonate"); a later chained group is only kept as a term when it's a
    # single token, since real compound codes are always one token (MK6-83,
    # Tasquinimod, GNE-3511) while a bare continuation phrase after a '/' with
    # no real name of its own reads as multiple words (e.g. h014's "RNA
    # therapy", h095's "STAT3 inhibitors") and would manufacture fake matches
    # against any report that happens to use the same generic phrase.
    for i, group in enumerate(_split_top_level_groups(drug_label)):
        primary = re.split(r"[(]", group)[0].strip()
        if primary and (i == 0 or len(primary.split()) == 1):
            terms.append(primary)
    # Parenthetical fragments from the *whole* label, including any inside the
    # trailing rationale text (e.g. h167's "... encoding engineered microRNA
    # (amiRNA) to knockdown MSH3 (MutS Homolog 3, ...)" after its own em-dash)
    # — restricting this to the pre-dash groups would silently drop those.
    for m in re.findall(r"\(([^)]*)\)", drug_label):
        for piece in re.split(r"[,;/]", m):
            piece = piece.strip()
            if piece and len(piece.split()) <= 3 and not piece.lower().startswith(("e.g", "etc")):
                terms.append(piece)
    generic = {"modulators", "inhibitors", "activators", "agents", "probiotics",
               "regulators", "openers"}
    out = []
    for t in terms:
        # A bare citation year (e.g. h162's "... PMID 42527584, 2026") isn't
        # a drug name and would only ever match other papers' citation years.
        if t.lower() in generic or len(t) < 3 or re.fullmatch(r"(19|20)\d{2}", t):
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
