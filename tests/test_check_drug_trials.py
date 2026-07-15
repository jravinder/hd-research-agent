"""Regression tests for the chatbot's check_drug_trials tool.

Guards the tool that lets the chatbot answer "is <drug> in an HD trial?" from
data/clinical_validation.json. Run: python3 tests/test_check_drug_trials.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import chat_tools as ct  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_registered():
    check("in TOOLS", "check_drug_trials" in [t["name"] for t in ct.TOOLS])
    check("in dispatch", "check_drug_trials" in ct._DISPATCH)


def test_known_hd_trial_drug():
    r = ct.dispatch("check_drug_trials", {"drug": "metformin"})
    check("metformin matched", bool(r.get("matches")))
    m = r["matches"][0]
    check("metformin verdict in_hd_trials", m["verdict"] == "in_hd_trials")
    check("metformin has NCT link", bool(m["hd_trials"]) and m["hd_trials"][0]["nct_id"].startswith("NCT"))


def test_plain_language_verdict_present():
    r = ct.dispatch("check_drug_trials", {"drug": "nicotinamide riboside"})
    check("NR matched", bool(r.get("matches")))
    check("plain verdict text present", bool(r["matches"][0]["verdict_plain"]))


def test_unknown_drug_is_honest():
    r = ct.dispatch("check_drug_trials", {"drug": "aspirin-xyz-not-real"})
    check("unknown drug -> no matches", r.get("matches") == [])
    check("note points to ClinicalTrials.gov", "ClinicalTrials.gov" in r.get("note", ""))


def test_empty_input():
    r = ct.dispatch("check_drug_trials", {"drug": ""})
    check("empty drug -> error", "error" in r)


if __name__ == "__main__":
    test_registered()
    test_known_hd_trial_drug()
    test_plain_language_verdict_present()
    test_unknown_drug_is_honest()
    test_empty_input()
    print("\nAll check_drug_trials tests passed.")
