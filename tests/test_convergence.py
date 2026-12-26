"""Regression tests for the cross-experiment convergence analyzer.

Run: python3 tests/test_convergence.py
"""

import json
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from unittest.mock import patch
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))
import convergence_analyzer as ca  # noqa: E402


def _copy_data_to(target: Path):
    src = ROOT / "data"
    for name in ("hypotheses_tracker.json", "clinical_validation.json"):
        p = src / name
        if p.exists():
            shutil.copy2(p, target / name)
    for report in src.glob("experiment_*_report.md"):
        shutil.copy2(report, target / report.name)


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_search_terms_extraction():
    terms = ca._search_terms("Rifaximin / gut microbiome modulators (sodium butyrate, probiotics)")
    check("keeps primary drug", "Rifaximin" in terms)
    check("keeps parenthetical agent", "sodium butyrate" in terms)
    check("drops generic word", "modulators" not in terms)


def test_analyze_writes_ranked_output():
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        _copy_data_to(data)
        with patch.object(ca, "DATA", data):
            ca.analyze()
        out = json.load(open(data / "convergence.json"))
    check("has ranked list", isinstance(out.get("ranked"), list) and out["ranked"])
    check("method documented", "convergence" in out.get("method", "").lower())
    top = out["ranked"][0]
    for key in ("drug", "convergence_score", "experiment_count", "clinical_verdict"):
        check(f"entry has {key}", key in top)


def test_sorted_descending():
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        _copy_data_to(data)
        with patch.object(ca, "DATA", data):
            ca.analyze()
        out = json.load(open(data / "convergence.json"))
    scores = [r["convergence_score"] for r in out["ranked"]]
    check("sorted descending", scores == sorted(scores, reverse=True))


def test_trial_bonus_monotonic():
    check("HD-trial bonus > other", ca.TRIAL_BONUS["in_hd_trials"] > ca.TRIAL_BONUS["drug_in_other_trials"])
    check("other-condition registration does not increase HD score",
          ca.TRIAL_BONUS["drug_in_other_trials"] == ca.TRIAL_BONUS["no_trials_found"])


def test_negative_mention_does_not_raise_evidence_score():
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        (data / "hypotheses_tracker.json").write_text(json.dumps({
            "last_run": datetime.now(timezone.utc).isoformat(),
            "hypotheses": [{"id": "h1", "drug": "Exampledrug", "scores": [80]}]}))
        (data / "experiment_001_report.md").write_text(
            "Exampledrug failed to improve HD outcomes in this experiment.")
        with patch.object(ca, "DATA", data):
            row = ca.analyze()["ranked"][0]
        check("negative report is only a mention", row["experiment_count"] == 1)
        check("negative report gives no corroboration", row["corroborating_experiment_count"] == 0)
        check("negative report gives no score bonus", row["convergence_score"] == 24)


def test_failed_save_preserves_published_convergence():
    with tempfile.TemporaryDirectory() as directory:
        data = Path(directory)
        (data / "hypotheses_tracker.json").write_text('{"hypotheses": []}')
        previous = '{"ranked": [{"id": "published"}]}\n'
        output = data / "convergence.json"
        output.write_text(previous)

        def fail_during_serialization(value, handle, **kwargs):
            handle.write('{"ranked":')
            raise OSError("simulated write failure")

        with patch.object(ca, "DATA", data), patch.object(ca.json, "dump", side_effect=fail_during_serialization):
            try:
                ca.analyze()
            except OSError:
                pass
            else:
                raise AssertionError("write failure should propagate")

        check("published convergence survives failed save", output.read_text() == previous)


if __name__ == "__main__":
    test_search_terms_extraction()
    test_analyze_writes_ranked_output()
    test_sorted_descending()
    test_trial_bonus_monotonic()
    test_negative_mention_does_not_raise_evidence_score()
    test_failed_save_preserves_published_convergence()
    print("\nAll convergence tests passed.")
