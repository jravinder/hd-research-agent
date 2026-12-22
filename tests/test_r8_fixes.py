"""Round 8 regressions for research evidence and source failures."""

import json
import sys
import tempfile
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from agents import preprint_scout
import convergence_analyzer
import evidence_synthesizer
import falsification_scanner
import funding_scout


@contextmanager
def _raises(exc_type):
    try:
        yield
    except exc_type:
        return
    raise AssertionError(f"Expected {exc_type.__name__} to be raised")


def test_falsification_lookup_failure_is_not_no_counter_evidence(monkeypatch=None):
    def fail(*args, **kwargs):
        raise OSError("PubMed unavailable")

    with patch.object(falsification_scanner.urllib.request, "urlopen", fail):
        with _raises(Exception):
            falsification_scanner.esearch("Drug A")
        with _raises(Exception):
            falsification_scanner.fetch_abstracts(["123"])


def test_preprint_outage_preserves_last_successful_run(monkeypatch=None):
    state = {"preprints": {}, "last_run": "2026-01-01T00:00:00", "total_preprints": 0}
    saved = []
    with patch.object(preprint_scout, "load_preprints", lambda: state), \
         patch.object(preprint_scout, "load_corpus_titles", lambda: set()), \
         patch.object(preprint_scout, "save_preprints", saved.append), \
         patch.object(preprint_scout.time, "sleep", lambda _: None), \
         patch.object(preprint_scout.requests, "get", Mock(side_effect=OSError("down"))):
        with _raises(Exception):
            preprint_scout.run(days=1)
    assert state["last_run"] == "2026-01-01T00:00:00"
    assert saved == []


def test_convergence_does_not_match_substrings(monkeypatch=None, tmp_path=None):
    with tempfile.TemporaryDirectory() as d:
        base = tmp_path or Path(d)
        (base / "hypotheses_tracker.json").write_text(json.dumps({
            "hypotheses": [{"id": "h1", "drug": "Drug A", "scores": [80]}]
        }))
        (base / "experiment_001_report.md").write_text("Drug AB showed an effect")
        (base / "experiment_002_report.md").write_text("Drug AB was discussed")
        (base / "experiment_003_blocked_report.md").write_text("Drug A was proposed but never run")
        with patch.object(convergence_analyzer, "DATA", base):
            result = convergence_analyzer.analyze()
            if result is None:
                result = json.loads((base / "convergence.json").read_text())
        assert result["ranked"][0]["experiment_count"] == 0


def test_missing_trial_check_is_unknown_not_negative(monkeypatch=None, tmp_path=None):
    with tempfile.TemporaryDirectory() as d:
        base = tmp_path or Path(d)
        (base / "hypotheses_tracker.json").write_text(json.dumps({
            "hypotheses": [{"id": "h1", "drug": "Drug A", "scores": [80]}]
        }))
        (base / "clinical_validation.json").write_text(json.dumps({
            "results": {"other": {"drug": "Drug B", "verdict": "no_trials_found"}}
        }))
        with patch.object(evidence_synthesizer, "DATA", base):
            row = evidence_synthesizer.synthesize()["candidates"][0]
        assert row["trial_verdict"] == "not_checked"


def test_convergence_missing_trial_check_is_not_checked(monkeypatch=None, tmp_path=None):
    with tempfile.TemporaryDirectory() as d:
        base = tmp_path or Path(d)
        (base / "hypotheses_tracker.json").write_text(json.dumps({
            "hypotheses": [{"id": "h1", "drug": "Drug A", "scores": [80]}]
        }))
        (base / "clinical_validation.json").write_text(json.dumps({
            "results": {"other": {"drug": "Drug B", "verdict": "no_trials_found"}}
        }))
        with patch.object(convergence_analyzer, "DATA", base):
            convergence_analyzer.analyze()
            row = json.loads((base / "convergence.json").read_text())["ranked"][0]
        assert row["clinical_verdict"] == "not_checked"


def test_funding_scout_paginates_and_uses_current_year(monkeypatch=None):
    calls = []

    def query(offset=0, limit=100):
        calls.append(offset)
        count = 100 if offset == 0 else 1
        return {"results": [{"project_title": f"Huntington project {offset+i}",
                             "award_amount": 1} for i in range(count)]}

    with patch.object(funding_scout, "_query", query):
        result = funding_scout.scout()
    assert calls == [0, 100]
    assert result["total_projects"] == 101
    assert result["total_award_amount"] == 101
    now = datetime.now()
    assert funding_scout.FISCAL_YEARS == [now.year + (now.month >= 10),
                                         now.year + (now.month >= 10) - 1]


if __name__ == "__main__":
    test_falsification_lookup_failure_is_not_no_counter_evidence()
    test_preprint_outage_preserves_last_successful_run()
    test_convergence_does_not_match_substrings()
    test_missing_trial_check_is_unknown_not_negative()
    test_convergence_missing_trial_check_is_not_checked()
    test_funding_scout_paginates_and_uses_current_year()
    print("All r8 tests passed.")
