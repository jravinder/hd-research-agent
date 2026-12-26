"""A failed EXP-008 rerun must not damage the published research record."""

import json

import pytest

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import run_experiment_8_epigenetic_tet1 as exp


def _offline_run(monkeypatch, tmp_path):
    monkeypatch.setattr(exp, "DATA_DIR", tmp_path)
    monkeypatch.setattr(exp, "search_pubmed", lambda *args, **kwargs: [])
    monkeypatch.setattr(exp, "fetch_abstracts", lambda *args, **kwargs: [])
    monkeypatch.setattr(exp, "get_pmc_ids", lambda *args, **kwargs: {})
    monkeypatch.setattr(exp, "synthesize_epigenetic", lambda *args: {})
    monkeypatch.setattr(exp.time, "sleep", lambda _: None)


def test_report_failure_preserves_previous_results(monkeypatch, tmp_path):
    _offline_run(monkeypatch, tmp_path)
    previous = tmp_path / "experiment_008_epigenetic_tet1_results.json"
    previous.write_text('{"previous": true}')
    monkeypatch.setattr(exp, "generate_report", lambda _: 1 / 0)

    with pytest.raises(ZeroDivisionError):
        exp.run()

    assert previous.read_text() == '{"previous": true}'


def test_partial_serialization_preserves_both_artifacts(monkeypatch, tmp_path):
    _offline_run(monkeypatch, tmp_path)
    results = tmp_path / "experiment_008_epigenetic_tet1_results.json"
    report = tmp_path / "experiment_008_epigenetic_tet1_report.md"
    results.write_text('{"previous": true}')
    report.write_text("previous report")
    monkeypatch.setattr(exp, "generate_report", lambda _: "new report")

    def fail_after_partial_write(_value, handle, **_kwargs):
        handle.write("partial")
        raise OSError("disk full")

    monkeypatch.setattr(exp.json, "dump", fail_after_partial_write)
    with pytest.raises(OSError, match="disk full"):
        exp.run()

    assert results.read_text() == '{"previous": true}'
    assert report.read_text() == "previous report"
    assert sorted(path.name for path in tmp_path.iterdir()) == sorted([results.name, report.name])


def test_success_replaces_both_artifacts(monkeypatch, tmp_path):
    _offline_run(monkeypatch, tmp_path)
    monkeypatch.setattr(exp, "generate_report", lambda _: "new report")

    exp.run()

    results = json.loads((tmp_path / "experiment_008_epigenetic_tet1_results.json").read_text())
    assert results["experiment_id"] == exp.EXP_ID
    assert (tmp_path / "experiment_008_epigenetic_tet1_report.md").read_text() == "new report"
