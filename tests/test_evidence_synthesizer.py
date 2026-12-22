"""Tests for the evidence synthesizer (multi-axis triangulation).

Run: python3 tests/test_evidence_synthesizer.py
"""

import json
import shutil
import sys
import tempfile
from datetime import datetime, timezone, timedelta
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))
import evidence_synthesizer as es  # noqa: E402


def _copy_inputs(target: Path):
    src = ROOT / "data"
    for name in ("hypotheses_tracker.json", "clinical_validation.json", "convergence.json", "funding.json"):
        p = src / name
        if p.exists():
            shutil.copy2(p, target / name)


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_runs_and_writes():
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        _copy_inputs(data)
        with patch.object(es, "DATA", data):
            brief = es.synthesize()
        check("has candidates", isinstance(brief.get("candidates"), list) and brief["candidates"])
        check("axes_available reported", "axes_available" in brief)
        check("json written", (data / "evidence_brief.json").exists())
        check("md written", (data / "evidence_brief.md").exists())


def test_terms_extraction():
    t = es._terms("CYP46A1 activators (efavirenz)")
    check("keeps parenthetical drug", "efavirenz" in t)


def test_every_candidate_has_axes_and_tier():
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        _copy_inputs(data)
        with patch.object(es, "DATA", data):
            brief = es.synthesize()
    for c in brief["candidates"]:
        check(f"{c['id']} has 4 axes", set(c["axes"]) == {"mechanistic", "clinical", "convergence", "funding"})
        check(f"{c['id']} has tier letter", c["tier"][0] in {"A", "B", "C", "D"})


def test_clinical_trial_drug_outranks_speculative():
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        _copy_inputs(data)
        with patch.object(es, "DATA", data):
            brief = es.synthesize()
    tiers = {c["drug"].lower(): c["tier"][0] for c in brief["candidates"]}
    # A drug in a real HD trial should be tier C or better (not D). Old trial
    # data still counts; the brief dates it (r20 review).
    for drug, tier in tiers.items():
        if "metformin" in drug or "nicotinamide riboside" in drug:
            check(f"{drug[:24]} is C-or-better", tier <= "C")


def test_graceful_when_axis_missing():
    # On main, convergence/funding files may be absent; synth must not crash and
    # must report which axes were available.
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        _copy_inputs(data)
        with patch.object(es, "DATA", data):
            brief = es.synthesize()
    aa = brief["axes_available"]
    check("hypothesis axis always available", aa["hypothesis_score"] is True)
    check("axis flags are bools", all(isinstance(v, bool) for v in aa.values()))


def test_other_condition_trial_does_not_create_third_hd_evidence_axis():
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        fixtures = {
            "hypotheses_tracker.json": {"last_run": datetime.now(timezone.utc).isoformat(), "hypotheses": [{"id": "h1", "drug": "Exampledrug", "scores": [90]}]},
            "clinical_validation.json": {"validated_at": datetime.now(timezone.utc).isoformat(), "results": {"h1": {"drug": "Exampledrug", "verdict": "drug_in_other_trials"}}},
            "convergence.json": {"generated_at": datetime.now(timezone.utc).isoformat(), "ranked": [{"id": "h1", "experiment_count": 1}]},
            "funding.json": {"generated_at": datetime.now(timezone.utc).isoformat(), "top_projects": [{"title": "Unrelated biology"}]},
        }
        for name, payload in fixtures.items():
            (data / name).write_text(json.dumps(payload))
        with patch.object(es, "DATA", data):
            candidate = es.synthesize()["candidates"][0]
        check("other-condition trial has zero HD clinical strength", candidate["axes"]["clinical"] == 0)
        check("unsupported experiment mentions do not corroborate", candidate["independent_axes"] == 1)
        check("candidate stays early tier", candidate["tier"].startswith("D"))


def test_stale_clinical_source_is_dated_not_dropped():
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        now = datetime.now(timezone.utc)
        fixtures = {
            "hypotheses_tracker.json": {"last_run": now.isoformat(), "hypotheses": [{"id": "h1", "drug": "Exampledrug", "scores": [90]}]},
            "clinical_validation.json": {"validated_at": (now - timedelta(days=90)).isoformat(), "results": {"h1": {"drug": "Exampledrug", "verdict": "in_hd_trials"}}},
            "convergence.json": {"generated_at": now.isoformat(), "ranked": [{"id": "h1", "experiment_count": 2}]},
            "funding.json": {"generated_at": now.isoformat(), "top_projects": [{"title": "Exampledrug biology"}]},
        }
        for name, payload in fixtures.items():
            (data / name).write_text(json.dumps(payload))
        with patch.object(es, "DATA", data):
            brief = es.synthesize()
            markdown = (data / "evidence_brief.md").read_text()
        candidate = brief["candidates"][0]
        check("a real HD trial still counts when its check is old", candidate["axes"]["clinical"] == 2)
        check("undirected experiment mentions give no corroboration", candidate["axes"]["convergence"] == 0)
        check("stale clinical source disclosed", brief["source_status"]["clinical_trials"]["fresh"] is False)
        check("brief names the old source", "clinical_trials" in markdown and "older than 45 days" in markdown)


if __name__ == "__main__":
    test_runs_and_writes()
    test_terms_extraction()
    test_every_candidate_has_axes_and_tier()
    test_clinical_trial_drug_outranks_speculative()
    test_graceful_when_axis_missing()
    test_other_condition_trial_does_not_create_third_hd_evidence_axis()
    test_stale_clinical_source_is_dated_not_dropped()
    print("\nAll evidence_synthesizer tests passed.")
