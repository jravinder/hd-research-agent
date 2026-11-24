"""Tests for the evidence synthesizer (multi-axis triangulation).

Run: python3 tests/test_evidence_synthesizer.py
"""

import json
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))
import evidence_synthesizer as es  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_runs_and_writes():
    brief = es.synthesize()
    check("has candidates", isinstance(brief.get("candidates"), list) and brief["candidates"])
    check("axes_available reported", "axes_available" in brief)
    check("json written", (ROOT / "data" / "evidence_brief.json").exists())
    check("md written", (ROOT / "data" / "evidence_brief.md").exists())


def test_terms_extraction():
    t = es._terms("CYP46A1 activators (efavirenz)")
    check("keeps parenthetical drug", "efavirenz" in t)


def test_every_candidate_has_axes_and_tier():
    brief = es.synthesize()
    for c in brief["candidates"]:
        check(f"{c['id']} has 4 axes", set(c["axes"]) == {"mechanistic", "clinical", "convergence", "funding"})
        check(f"{c['id']} has tier letter", c["tier"][0] in {"A", "B", "C", "D"})


def test_clinical_trial_drug_outranks_speculative():
    brief = es.synthesize()
    tiers = {c["drug"].lower(): c["tier"][0] for c in brief["candidates"]}
    # A drug in a real HD trial should be tier C or better (not D).
    for drug, tier in tiers.items():
        if "metformin" in drug or "nicotinamide riboside" in drug:
            check(f"{drug[:24]} is C-or-better", tier <= "C")


def test_graceful_when_axis_missing():
    # On main, convergence/funding files may be absent; synth must not crash and
    # must report which axes were available.
    brief = es.synthesize()
    aa = brief["axes_available"]
    check("hypothesis axis always available", aa["hypothesis_score"] is True)
    check("axis flags are bools", all(isinstance(v, bool) for v in aa.values()))


def test_other_condition_trial_does_not_create_third_hd_evidence_axis():
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        fixtures = {
            "hypotheses_tracker.json": {"hypotheses": [{"id": "h1", "drug": "Exampledrug", "scores": [90]}]},
            "clinical_validation.json": {"results": {"h1": {"drug": "Exampledrug", "verdict": "drug_in_other_trials"}}},
            "convergence.json": {"ranked": [{"id": "h1", "experiment_count": 1}]},
            "funding.json": {"top_projects": [{"title": "Unrelated biology"}]},
        }
        for name, payload in fixtures.items():
            (data / name).write_text(json.dumps(payload))
        with patch.object(es, "DATA", data):
            candidate = es.synthesize()["candidates"][0]
        check("other-condition trial has zero HD clinical strength", candidate["axes"]["clinical"] == 0)
        check("only two HD axes corroborate", candidate["independent_axes"] == 2)
        check("candidate stays early tier", candidate["tier"].startswith("D"))


if __name__ == "__main__":
    test_runs_and_writes()
    test_terms_extraction()
    test_every_candidate_has_axes_and_tier()
    test_clinical_trial_drug_outranks_speculative()
    test_graceful_when_axis_missing()
    print("\nAll evidence_synthesizer tests passed.")
