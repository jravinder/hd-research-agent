"""Round 9 regressions for source and analysis integrity."""

import io
import json
import sys
from pathlib import Path

from rich.console import Console

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import citation_validator
import trial_tracker
from agents import paper_analyzer, paper_scout, target_tracker


def test_citation_outage_is_not_perfect_integrity(monkeypatch, tmp_path):
    monkeypatch.setattr(citation_validator, "collect_cited", lambda: ({"1234567"}, ["report.md"]))
    monkeypatch.setattr(citation_validator, "validate_pmids", lambda ids: {ids[0]: None})
    monkeypatch.setattr(citation_validator, "OUT", tmp_path / "citations.json")
    citation_validator.main()
    report = json.loads((tmp_path / "citations.json").read_text())
    assert report["network_unknown"] == 1
    assert report["integrity_pct"] is None


def test_malformed_analysis_is_not_completed_or_ranked(monkeypatch, tmp_path):
    malformed = {"main_finding": "Promising", "targets": 42}
    assert not paper_analyzer.is_successful_analysis(malformed)
    malformed_string = {"main_finding": "Promising", "targets": "MSH3"}
    assert not paper_analyzer.is_successful_analysis(malformed_string)
    log = {"analyzed": {"123": {"analysis": malformed},
                        "456": {"analysis": malformed_string}}}
    source = tmp_path / "analysis.json"
    source.write_text(json.dumps(log))
    monkeypatch.setattr(target_tracker, "ANALYSIS_LOG", source)
    monkeypatch.setattr(target_tracker, "RANKINGS_FILE", tmp_path / "rankings.json")
    target_tracker.run()
    assert json.loads((tmp_path / "rankings.json").read_text())["targets"] == []


def test_partial_paper_scout_failure_preserves_checkpoint(monkeypatch):
    corpus = {"papers": {}, "last_run": "2026-01-01T00:00:00", "total_runs": 1}
    saved = []
    monkeypatch.setattr(paper_scout, "load_corpus", lambda: corpus)
    monkeypatch.setattr(paper_scout, "QUERIES", ["ok", "fails"])
    monkeypatch.setattr(paper_scout, "save_corpus", saved.append)
    monkeypatch.setattr(paper_scout, "append_pipeline_log", lambda *args: None)
    monkeypatch.setattr(paper_scout.time, "sleep", lambda _: None)

    def search(query, **kwargs):
        if query == "fails":
            raise OSError("PubMed unavailable")
        return []

    monkeypatch.setattr(paper_scout, "search_pubmed", search)
    assert paper_scout.run(discover_only=True, lookback_days=1) == 1
    assert corpus["last_run"] == "2026-01-01T00:00:00"
    assert saved == []


def test_partial_paper_scout_failure_keeps_found_papers(monkeypatch):
    corpus = {"papers": {}, "last_run": "2026-01-01T00:00:00", "total_runs": 1}
    saved = []
    # Names Huntington so #408's relevance filter keeps it.
    paper = type("Paper", (), {"pmid": "123", "title": "Huntington disease study", "abstract": "Text",
                               "journal": "J", "pub_date": "2026", "authors": []})()
    monkeypatch.setattr(paper_scout, "load_corpus", lambda: corpus)
    monkeypatch.setattr(paper_scout, "QUERIES", ["ok", "fails"])
    monkeypatch.setattr(paper_scout, "save_corpus", lambda c: saved.append(dict(c["papers"])))
    monkeypatch.setattr(paper_scout, "append_pipeline_log", lambda *args: None)
    monkeypatch.setattr(paper_scout, "fetch_papers", lambda pmids: [paper])
    monkeypatch.setattr(paper_scout.time, "sleep", lambda _: None)

    def search(query, **kwargs):
        if query == "fails":
            raise OSError("PubMed unavailable")
        # #422 asks for (ids, count) with include_count=True.
        return (["123"], 1) if kwargs.get("include_count") else ["123"]

    monkeypatch.setattr(paper_scout, "search_pubmed", search)
    assert paper_scout.run(discover_only=True, lookback_days=1) == 1
    assert corpus["last_run"] == "2026-01-01T00:00:00"
    assert list(saved[-1]) == ["123"]


def test_trial_tracker_separates_estimated_enrollment(monkeypatch):
    study = {"protocolSection": {
        "identificationModule": {"nctId": "NCT1", "briefTitle": "Test trial"},
        "statusModule": {"overallStatus": "RECRUITING"},
        "designModule": {"enrollmentInfo": {"count": 100, "type": "ESTIMATED"}},
    }}

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"studies": [study]}

    monkeypatch.setattr(trial_tracker.requests, "get", lambda *args, **kwargs: Response())
    trials = trial_tracker.search_trials()
    assert trials[0].enrollment_type == "ESTIMATED"
    output = io.StringIO()
    monkeypatch.setattr(trial_tracker, "console", Console(file=output, width=120))
    trial_tracker.run()
    assert "estimated enrollment: 100" in output.getvalue().lower()
    assert "total patients enrolled" not in output.getvalue().lower()


def test_failed_full_text_retries_abstract(monkeypatch, tmp_path):
    corpus = {"papers": {"123": {"title": "A paper", "abstract": "Abstract evidence"}}}
    corpus_file = tmp_path / "corpus.json"
    corpus_file.write_text(json.dumps(corpus))
    monkeypatch.setattr(paper_analyzer, "CORPUS_FILE", corpus_file)
    monkeypatch.setattr(paper_analyzer, "ANALYSIS_LOG", tmp_path / "analysis.json")
    monkeypatch.setattr(paper_analyzer, "get_pmc_ids", lambda pmids: {"123": "PMC1"})
    monkeypatch.setattr(paper_analyzer, "fetch_full_text", lambda pmcid: [{"section": "Results", "text": "Full text"}])
    monkeypatch.setattr(paper_analyzer.time, "sleep", lambda _: None)
    calls = []

    def analyze(title, text, is_abstract):
        calls.append(is_abstract)
        return {"main_finding": "Valid abstract result"} if is_abstract else {"error": "Full text failed"}

    monkeypatch.setattr(paper_analyzer, "analyze_paper", analyze)
    paper_analyzer.run()
    log = json.loads((tmp_path / "analysis.json").read_text())
    assert calls == [False, True]
    assert log["total_analyzed"] == 1


class _SimpleMonkeyPatch:
    def __init__(self):
        self._undo = []

    def setattr(self, target, name, value):
        sentinel = object()
        old = getattr(target, name, sentinel)
        setattr(target, name, value)
        self._undo.append((target, name, old, sentinel))

    def undo(self):
        for target, name, old, sentinel in reversed(self._undo):
            if old is sentinel:
                delattr(target, name)
            else:
                setattr(target, name, old)
        self._undo.clear()


if __name__ == "__main__":
    import tempfile

    for fn in (
        test_citation_outage_is_not_perfect_integrity,
        test_malformed_analysis_is_not_completed_or_ranked,
        test_partial_paper_scout_failure_preserves_checkpoint,
        test_partial_paper_scout_failure_keeps_found_papers,
        test_trial_tracker_separates_estimated_enrollment,
        test_failed_full_text_retries_abstract,
    ):
        mp = _SimpleMonkeyPatch()
        try:
            if "tmp_path" in fn.__code__.co_varnames[:fn.__code__.co_argcount]:
                with tempfile.TemporaryDirectory() as d:
                    fn(mp, Path(d))
            else:
                fn(mp)
        finally:
            mp.undo()
    print("All r9 tests passed.")
