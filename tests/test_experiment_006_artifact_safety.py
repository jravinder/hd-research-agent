import json
from unittest.mock import patch

import pytest

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import run_experiment_6_june2026 as experiment


def _prepare(tmp_path, monkeypatch):
    monkeypatch.setattr(experiment, "DATA_DIR", tmp_path)
    (tmp_path / "data.json").write_text('{"papers": []}')
    monkeypatch.setattr(experiment, "get_pmc_ids", lambda pmids: {})
    monkeypatch.setattr(experiment, "synthesize", lambda analyses: {})
    monkeypatch.setattr(experiment, "generate_report", lambda results: "new report")
    results = tmp_path / "experiment_006_june2026_results.json"
    report = tmp_path / "experiment_006_june2026_report.md"
    results.write_text('{"prior": true}')
    report.write_text("prior report")
    return results, report


def test_failed_serialization_preserves_previous_artifacts(tmp_path, monkeypatch):
    results, report = _prepare(tmp_path, monkeypatch)

    def fail_after_partial_write(value, handle, **kwargs):
        handle.write("partial")
        raise OSError("disk full")

    with patch.object(experiment.json, "dump", side_effect=fail_after_partial_write):
        with pytest.raises(OSError, match="disk full"):
            experiment.run()

    assert results.read_text() == '{"prior": true}'
    assert report.read_text() == "prior report"
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted(
        ["data.json", results.name, report.name]
    )


def test_success_replaces_both_artifacts(tmp_path, monkeypatch):
    results, report = _prepare(tmp_path, monkeypatch)
    experiment.run()
    assert json.loads(results.read_text())["experiment_id"] == experiment.EXP_ID
    assert report.read_text() == "new report"


def test_report_generation_failure_preserves_previous_artifacts(tmp_path, monkeypatch):
    results, report = _prepare(tmp_path, monkeypatch)
    monkeypatch.setattr(experiment, "generate_report", lambda value: 1 / 0)

    with pytest.raises(ZeroDivisionError):
        experiment.run()

    assert results.read_text() == '{"prior": true}'
    assert report.read_text() == "prior report"
