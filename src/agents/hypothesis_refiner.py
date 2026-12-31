"""Hypothesis Refiner Agent — takes existing hypotheses, finds evidence, re-scores.

Runs daily. For each hypothesis in the corpus:
1. Searches PubMed for supporting/contradicting evidence
2. Re-scores based on new evidence
3. Tracks score trajectory over time (is confidence growing or shrinking?)
4. Flags hypotheses that consistently score high across multiple runs
"""

import json
import math
import sys
import time
import os  # Kept off #415's import line so the two merge cleanly.
import tempfile
import re  # Kept apart from #415's import line so the two merge cleanly.
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from literature_agent import search_pubmed, fetch_papers
from llm import ask_json
from data_store import data_file_lock
from evidence_quality import describe, supports_a_rise

ROOT = Path(__file__).parent.parent.parent
HYPOTHESES_FILE = ROOT / "data" / "hypotheses_tracker.json"
CORPUS_FILE = ROOT / "data" / "corpus.json"
_NO_BASELINE = object()


def load_hypotheses():
    if HYPOTHESES_FILE.exists():
        with open(HYPOTHESES_FILE) as f:
            return json.load(f)
    # Seed with our initial hypotheses from experiment 1
    return {
        "hypotheses": [
            {
                "id": "h001",
                "drug": "Tocilizumab",
                "target": "IL-6 / neuroinflammation",
                "rationale": "IL-6 receptor blockade may reduce inflammation from mutant huntingtin aggregation",
                "scores": [80],
                "dates": [datetime.now().isoformat()],
                "status": "exploring",
                "evidence_for": [],
                "evidence_against": [],
            },
            {
                "id": "h002",
                "drug": "Lithium",
                "target": "TDP-43 / GSK-3β",
                "rationale": "May reduce TDP-43 phosphorylation and aggregation via GSK-3β inhibition, relevant to newly discovered HD-TDP-43 connection",
                "scores": [55],
                "dates": [datetime.now().isoformat()],
                "status": "exploring",
                "evidence_for": [],
                "evidence_against": [],
            },
            {
                "id": "h003",
                "drug": "Metformin",
                "target": "mTOR / AMPK / autophagy",
                "rationale": "Promotes autophagy which may help clear mutant HTT aggregates",
                "scores": [72],
                "dates": [datetime.now().isoformat()],
                "status": "exploring",
                "evidence_for": [],
                "evidence_against": [],
            },
            {
                "id": "h004",
                "drug": "Rapamycin",
                "target": "mTOR",
                "rationale": "mTOR inhibitor demonstrated clearance of mutant HTT in preclinical models",
                "scores": [68],
                "dates": [datetime.now().isoformat()],
                "status": "exploring",
                "evidence_for": [],
                "evidence_against": [],
            },
            {
                "id": "h005",
                "drug": "Riluzole",
                "target": "Glutamate excitotoxicity",
                "rationale": "Glutamate release inhibitor, may reduce excitotoxicity in HD",
                "scores": [60],
                "dates": [datetime.now().isoformat()],
                "status": "known_tested",
                "evidence_for": [],
                "evidence_against": ["Already tested in HD clinical trials with modest results"],
            },
        ],
        "last_run": None,
        "total_refinements": 0,
    }


def _tracker_bytes():
    return HYPOTHESES_FILE.read_bytes() if HYPOTHESES_FILE.exists() else None


def save_hypotheses(data, *, expected_bytes=_NO_BASELINE):
    """Atomically save, rejecting a stale snapshot from a long-running refiner.

    Return the saved bytes, the baseline for this run's next save."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=HYPOTHESES_FILE.parent,
                                         prefix=".hypotheses-", suffix=".json",
                                         delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(data, handle, indent=2, default=str)
            handle.flush()
            os.fsync(handle.fileno())
        saved = temporary.read_bytes()
        # Other refiner runs use this lock. The byte comparison also catches
        # newer writes from agents that do not share the lock.
        with data_file_lock(HYPOTHESES_FILE):
            if expected_bytes is not _NO_BASELINE and _tracker_bytes() != expected_bytes:
                raise RuntimeError("Hypothesis tracker changed during refinement; rerun on the newer data")
            os.replace(temporary, HYPOTHESES_FILE)
        return saved
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


# A score may only jump far when the new evidence is actually about Huntington's
# disease. A pass on 2026-12-26 raised Rapamycin 68 to 90 on a paper that called
# it promising for neurodegenerative disorders in general, and Metformin 72 to 88
# on a caloric restriction paper that never named the drug. Both crossed into the
# band the site presents as strongest. A fall is never capped: evidence against a
# hypothesis should be able to move it down freely.
HD_TERMS = re.compile(
    r"huntington|huntingtin|\bmHTT\b|\bHTT\b|polyglutamine|poly-?Q|CAG repeat|"
    r"\bR6/2\b|\bzQ175\b|\bYAC128\b|\bBACHD\b|striatal medium spiny",
    re.I)
MAX_RISE_WITHOUT_HD_EVIDENCE = 5


def hd_specific(papers) -> bool:
    """True when at least one new paper is about HD itself, not neurodegeneration
    in general."""
    for paper in papers:
        text = f"{getattr(paper, 'title', '')} {getattr(paper, 'abstract', '')}"
        if HD_TERMS.search(text):
            return True
    return False


def paper_text(paper) -> str:
    return f"{getattr(paper, 'title', '')} {getattr(paper, 'abstract', '')}"


def rise_worthy(papers) -> tuple[bool, str]:
    """Whether any new paper is the kind of evidence that may raise a score.

    A toxin-model study, a review, a trial that missed its endpoint and a trial
    where patients did worse all read as positive to a model summarising
    direction of effect. At least one paper has to be better than that.
    """
    reasons = []
    for paper in papers:
        allowed, why = supports_a_rise(paper_text(paper))
        if allowed:
            return True, ""
        reasons.append(f"{getattr(paper, 'pmid', '?')}: {why}")
    return False, "; ".join(reasons)


def capped_score(previous: float, proposed: float, papers) -> tuple[float, str]:
    """The score to record, and why it was held back when it was.

    Two separate reasons hold a rise back: the new papers are not about HD
    itself, or they are not the kind of evidence a score may rise on at all.
    When both apply the reason says both, because a reader needs to know.
    """
    if proposed <= previous:
        return proposed, ""
    rise_allowed, weak_reason = rise_worthy(papers)
    about_hd = hd_specific(papers)
    if rise_allowed and about_hd:
        return proposed, ""
    ceiling = previous + MAX_RISE_WITHOUT_HD_EVIDENCE
    if proposed <= ceiling:
        return proposed, ""
    causes = []
    if not about_hd:
        pmids = ", ".join(str(getattr(p, "pmid", "")) for p in papers)
        causes.append(f"no new paper mentions Huntington's disease ({pmids})")
    if not rise_allowed:
        causes.append(f"no new paper is evidence a score may rise on ({weak_reason})")
    return ceiling, (f"model proposed {proposed:g}, held to {ceiling:g}: "
                     + "; ".join(causes))


def refine_hypothesis(hypothesis):
    """Search for new evidence and re-score a hypothesis."""
    if not hypothesis.get("scores"):
        return "no_change"  # A pending hypothesis has no score to compare against.
    drug = hypothesis["drug"]
    target = hypothesis["target"]

    # Search for evidence
    query = f"{drug} huntington disease {target}"
    print(f"    Searching PubMed: {query}")

    pmids = search_pubmed(query, days=90, max_results=5)
    evaluated = {str(p) for p in hypothesis.get("evaluated_pmids", [])}
    new_pmids = [p for p in (pmids or []) if str(p) not in evaluated][:3]
    if not new_pmids:
        print("    No new papers to evaluate")
        return hypothesis

    papers = fetch_papers(new_pmids)
    if not papers:
        print("    No new abstracts retrieved")
        return hypothesis
    time.sleep(1)

    evidence_texts = []
    for p in papers:
        evidence_texts.append(f"[{p.pmid}] {p.title}: {p.abstract[:200]}")

    # Ask LLM to re-evaluate
    prompt = f"""Re-evaluate this drug repurposing hypothesis for Huntington's disease based on new evidence.

Hypothesis: {drug} targeting {target}
Original rationale: {hypothesis['rationale']}
Previous score: {hypothesis['scores'][-1]}/100

New evidence from PubMed:
{chr(10).join(evidence_texts)}

Return JSON:
{{
  "new_score": 0-100,
  "evidence_for": [{{"pmid": "PMID from the evidence above", "finding": "supporting finding"}}],
  "evidence_against": [{{"pmid": "PMID from the evidence above", "finding": "contradicting finding"}}],
  "assessment": "one paragraph: is this hypothesis getting stronger or weaker?",
  "still_novel": true/false
}}"""

    try:
        result = ask_json(prompt, system="You are a pharmacology expert evaluating drug repurposing hypotheses for HD.",
                          tier="synthesis", label="hypothesis scoring")

        score = result.get("new_score")
        if (isinstance(score, bool) or not isinstance(score, (int, float))
                or not math.isfinite(score) or not 0 <= score <= 100):
            raise ValueError("Invalid model score")
        assessment = result.get("assessment", "")
        if not isinstance(assessment, str):
            raise ValueError("Invalid model assessment")
        score, cap_reason = capped_score(hypothesis["scores"][-1], score, papers)
        if cap_reason:
            print(f"    Held back: {cap_reason}")
            hypothesis["score_cap_reason"] = cap_reason
        else:
            hypothesis.pop("score_cap_reason", None)
        hypothesis["scores"].append(score)
        hypothesis["dates"].append(datetime.now().isoformat())
        hypothesis["evaluated_pmids"] = sorted(evaluated | {str(p.pmid) for p in papers})

        supplied_pmids = {str(p.pmid) for p in papers}
        labels = {str(p.pmid): describe(paper_text(p)) for p in papers}
        for key in ("evidence_for", "evidence_against"):
            entries = result.get(key, [])
            if not isinstance(entries, list):
                continue
            for entry in entries:
                if not isinstance(entry, dict):
                    continue
                pmid = str(entry.get("pmid", ""))
                finding = entry.get("finding")
                if (pmid not in supplied_pmids or not re.fullmatch(r"\d{4,9}", pmid)
                        or not isinstance(finding, str) or not finding.strip()):
                    continue
                evidence = {"pmid": pmid, "finding": finding.strip()[:500]}
                label = labels.get(pmid)
                if label:
                    # What kind of study this came from, and whether a trial met
                    # its endpoint. The site shows these next to the finding.
                    evidence["model_type"] = label["model_type"]
                    evidence["endpoint_status"] = label["endpoint_status"]
                    if label["one_sided_p"]:
                        evidence["one_sided_p"] = True
                if evidence not in hypothesis[key]:
                    hypothesis[key].append(evidence)

        # Score buckets only apply to hypotheses still being explored. A model
        # score must not reverse a clinical or manually closed status.
        scores = hypothesis["scores"]
        if hypothesis.get("status") in {"exploring", "promising", "unlikely"}:
            if len(scores) >= 3 and all(s >= 70 for s in scores[-3:]):
                hypothesis["status"] = "promising"
            elif len(scores) >= 3 and all(s < 40 for s in scores[-3:]):
                hypothesis["status"] = "unlikely"

        print(f"    Score: {scores[-2]} -> {scores[-1]}")
        print(f"    {assessment[:100]}")
        return "updated"

    except Exception as e:
        print(f"    LLM evaluation failed: {e}")
        return "failed"


def run():
    baseline = _tracker_bytes()
    data = load_hypotheses()

    print(f"\n{'='*50}")
    print(f"Hypothesis Refiner — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"Hypotheses to refine: {len(data['hypotheses'])}")
    print(f"{'='*50}\n")

    outcomes = []
    refinement_counted = False
    for h in data["hypotheses"]:
        if not h.get("scores"):
            print(f"  [{h['id']}] {h['drug']} -> {h['target']} (not yet scored)")
            continue
        print(f"  [{h['id']}] {h['drug']} -> {h['target']} (current: {h['scores'][-1]})")
        outcome = refine_hypothesis(h)
        outcomes.append(outcome)
        if outcome == "updated":
            if not refinement_counted:
                data["total_refinements"] = data.get("total_refinements", 0) + 1
                refinement_counted = True
            data["last_run"] = datetime.now().isoformat()
            baseline = save_hypotheses(data, expected_bytes=baseline)
        time.sleep(2)
        print()

    updated = outcomes.count("updated")
    failed = outcomes.count("failed")
    # Summary
    promising = [h for h in data["hypotheses"] if h["status"] == "promising"]
    print(f"\n{'='*50}")
    print(f"  Updated: {updated}; failed: {failed}")
    print(f"  Promising hypotheses: {len(promising)}")
    for h in data["hypotheses"]:
        trend = "↑" if len(h["scores"]) > 1 and h["scores"][-1] > h["scores"][-2] else "↓" if len(h["scores"]) > 1 and h["scores"][-1] < h["scores"][-2] else "→"
        history = " → ".join(str(s) for s in h["scores"]) or "not yet scored"
        print(f"    {trend} {h['drug']}: {history}")
    print(f"{'='*50}\n")
    return updated, failed


def refinement_state(updated, failed):
    if failed:
        return "partial" if updated else "failed"
    return "ok" if updated else "no_change"


if __name__ == "__main__":
    import argparse
    import sys
    from pathlib import Path as _Path
    sys.path.insert(0, str(_Path(__file__).parent))
    from llm_gate import llm_blocker
    from experiment_runner import record

    parser = argparse.ArgumentParser(description="Rescore hypotheses when an LLM is available")
    parser.add_argument("--if-llm", action="store_true",
                        help="Exit cleanly when no LLM is configured instead of failing the refresh")
    args = parser.parse_args()
    blocker = llm_blocker()
    if blocker:
        record("hypothesis_refiner", "blocked", blocker)
        print(blocker)
        raise SystemExit(0 if args.if_llm else 1)
    record("hypothesis_refiner", "running", "LLM backend reachable; rescoring hypotheses.")
    updated, failed = run()
    record("hypothesis_refiner", refinement_state(updated, failed),
           f"Updated {updated} hypotheses; {failed} failed.")
    if failed:
        raise SystemExit(1)
