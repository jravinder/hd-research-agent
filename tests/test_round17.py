import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from src.agents import wiki_compiler
from src import build_site


def test_wiki_keeps_distinct_targets_for_same_drug(tmp_path, monkeypatch):
    data = tmp_path / "data"
    wiki = tmp_path / "wiki"
    data.mkdir()
    wiki.mkdir()
    (data / "experiment_001_results.json").write_text(json.dumps({
        "synthesis": {"new_hypotheses": [
            {"drug": "Test compound", "target": "HTT", "score": 80,
             "hypothesis": "HTT mechanism"},
            {"drug": "Test compound", "target": "BDNF", "score": 70,
             "hypothesis": "BDNF mechanism"},
        ]}
    }))
    monkeypatch.setattr(wiki_compiler, "DATA_DIR", data)
    monkeypatch.setattr(wiki_compiler, "WIKI_DIR", wiki)

    rows = wiki_compiler.compile_hypotheses()

    assert {(row["drug"], row["target"]) for row in rows} == {
        ("Test compound", "HTT"), ("Test compound", "BDNF")}
    page = (wiki / "hypotheses.md").read_text()
    assert "HTT mechanism" in page and "BDNF mechanism" in page


def test_failed_pipeline_and_terminated_hypotheses_are_not_active(tmp_path, monkeypatch):
    data = tmp_path / "data"
    data.mkdir()
    (data / "pipeline_log.json").write_text(json.dumps([{
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mode": "full", "results": {"Paper Scout": "failed", "Paper Analyzer": "failed"},
    }]))
    (data / "hypotheses_tracker.json").write_text(json.dumps({"hypotheses": [
        {"status": "exploring"}, {"status": "terminated"},
        {"status": "known_tested"}, {"status": "deprioritized"},
    ]}))
    monkeypatch.setattr(build_site, "ROOT", tmp_path)
    monkeypatch.setattr(build_site, "published_experiments", lambda: [])
    monkeypatch.setattr(build_site.subprocess, "run",
                        lambda *args, **kwargs: SimpleNamespace(stdout=""))

    html = build_site.build_live_activity({})

    assert "Edge pipeline · failed" in html
    assert "Active hypotheses · 1" in html

    (data / "pipeline_log.json").write_text(json.dumps([{
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mode": "full", "results": {"Paper Scout": "ok", "Paper Analyzer": "failed"},
    }]))
    assert "Edge pipeline · partial" in build_site.build_live_activity({})
