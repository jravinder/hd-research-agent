"""Regression tests for the cross-experiment convergence analyzer.

Run: python3 tests/test_convergence.py
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))
import convergence_analyzer as ca  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_search_terms_extraction():
    terms = ca._search_terms("Rifaximin / gut microbiome modulators (sodium butyrate, probiotics)")
    check("keeps primary drug", "Rifaximin" in terms)
    check("keeps parenthetical agent", "sodium butyrate" in terms)
    check("drops generic word", "modulators" not in terms)


def test_analyze_writes_ranked_output():
    ca.analyze()
    out = json.load(open(ROOT / "data" / "convergence.json"))
    check("has ranked list", isinstance(out.get("ranked"), list) and out["ranked"])
    check("method documented", "convergence" in out.get("method", "").lower())
    top = out["ranked"][0]
    for key in ("drug", "convergence_score", "experiment_count", "clinical_verdict"):
        check(f"entry has {key}", key in top)


def test_sorted_descending():
    out = json.load(open(ROOT / "data" / "convergence.json"))
    scores = [r["convergence_score"] for r in out["ranked"]]
    check("sorted descending", scores == sorted(scores, reverse=True))


def test_trial_bonus_monotonic():
    check("HD-trial bonus > other", ca.TRIAL_BONUS["in_hd_trials"] > ca.TRIAL_BONUS["drug_in_other_trials"])
    check("other-condition registration does not increase HD score",
          ca.TRIAL_BONUS["drug_in_other_trials"] == ca.TRIAL_BONUS["no_trials_found"])


if __name__ == "__main__":
    test_search_terms_extraction()
    test_analyze_writes_ranked_output()
    test_sorted_descending()
    test_trial_bonus_monotonic()
    print("\nAll convergence tests passed.")
