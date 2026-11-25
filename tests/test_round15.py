"""Offline regressions for Round 15 research integrity fixes."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import data_fetcher as df  # noqa: E402
from agents import hypothesis_refiner as refiner  # noqa: E402
from agents import paper_scout as scout  # noqa: E402
from agents import target_tracker as tracker  # noqa: E402


class Round15Tests(unittest.TestCase):
    def test_fetcher_does_not_erase_scout_checkpoint_written_during_fetch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_file = root / "data.json"
            data_file.write_text(json.dumps({"paper_scout_corpus": {"papers": {}}}))
            new_corpus = {"papers": {"123": {"analysis": {"finding": "new"}}},
                          "last_run": "2026-11-24T03:00:00"}

            def scout_runs_during_fetch():
                scout.save_corpus(new_corpus)
                return []

            with patch.object(df, "DATA_DIR", root), patch.object(df, "DATA_FILE", data_file), \
                    patch.object(scout, "CORPUS_FILE", root / "corpus.json"), \
                    patch.object(scout, "_data_file", return_value=data_file), \
                    patch.object(df, "fetch_pubmed", side_effect=scout_runs_during_fetch), \
                    patch.object(df, "fetch_trials", return_value=[]), \
                    patch.object(df, "fetch_hdbuzz", return_value=[]), \
                    patch.object(df, "fetch_open_targets", return_value=[]), \
                    contextlib.redirect_stdout(io.StringIO()):
                df.run()

            self.assertEqual(json.loads(data_file.read_text())["paper_scout_corpus"], new_corpus)

    def test_scout_retries_null_analysis_on_next_analyze_run(self):
        corpus = {"papers": {"123": {"pmid": "123", "analysis": None}},
                  "last_run": None, "total_runs": 0}
        paper = SimpleNamespace(pmid="123", title="HD paper", abstract="HD finding")
        with patch.object(scout, "load_corpus", return_value=corpus), \
                patch.object(scout, "QUERIES", []), \
                patch.object(scout, "fetch_papers", return_value=[paper]) as fetch, \
                patch.object(scout, "analyze_paper_safe", side_effect=[None, {"finding": "validated"}]), \
                patch.object(scout, "save_corpus"), patch.object(scout, "append_pipeline_log"), \
                patch.object(scout.time, "sleep"), contextlib.redirect_stdout(io.StringIO()):
            scout.run()
            self.assertIsNone(corpus["papers"]["123"]["analysis"])
            scout.run()
        self.assertEqual(fetch.call_count, 2)
        self.assertEqual(corpus["papers"]["123"]["analysis"]["finding"], "validated")
        self.assertEqual(len(corpus["papers"]), 1)

    def test_scout_retry_does_not_advance_failed_discovery_checkpoint(self):
        corpus = {"papers": {"123": {"pmid": "123", "analysis": None}},
                  "last_run": "2026-01-01T00:00:00", "total_runs": 2}
        paper = SimpleNamespace(pmid="123", title="HD paper", abstract="HD finding")
        with patch.object(scout, "load_corpus", return_value=corpus), \
                patch.object(scout, "QUERIES", ["query"]), \
                patch.object(scout, "fetch_papers", return_value=[paper]), \
                patch.object(scout, "analyze_paper_safe", return_value={"finding": "validated"}), \
                patch.object(scout, "search_pubmed", side_effect=TimeoutError("PubMed offline")), \
                patch.object(scout, "save_corpus") as save, \
                patch.object(scout.time, "sleep"), contextlib.redirect_stdout(io.StringIO()):
            result = scout.run()
        self.assertEqual(result, 1)
        self.assertEqual(corpus["last_run"], "2026-01-01T00:00:00")
        self.assertEqual(corpus["papers"]["123"]["analysis"]["finding"], "validated")
        save.assert_called_once_with(corpus)

    def test_scout_retries_at_most_ten_unanalyzed_papers_per_run(self):
        corpus = {"papers": {str(i): {"pmid": str(i), "analysis": None} for i in range(25)}}
        with patch.object(scout, "fetch_papers", return_value=[]) as fetch, \
                patch.object(scout, "save_corpus") as save, contextlib.redirect_stdout(io.StringIO()):
            scout.retry_missing_analyses(corpus)
        self.assertEqual(fetch.call_args.args[0], [str(i) for i in range(10)])
        save.assert_not_called()  # Nothing recovered, nothing to write.

    def test_refiner_no_new_papers_is_no_change(self):
        # #422's early exits return the hypothesis itself; that is not a success.
        data = {"hypotheses": [{"id": "h1", "drug": "d", "target": "t", "scores": [50], "status": "x"}]}
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(refiner, "HYPOTHESES_FILE", Path(directory) / "h.json"), \
                patch.object(refiner, "load_hypotheses", return_value=data), \
                patch.object(refiner, "refine_hypothesis", side_effect=lambda h: h), \
                patch.object(refiner.time, "sleep"), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(refiner.run(), (0, 0))
            self.assertFalse((Path(directory) / "h.json").exists())
        self.assertEqual(refiner.refinement_state(0, 0), "no_change")
        self.assertNotIn("last_run", data)

    def test_refiner_outage_does_not_advance_successful_timestamp(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hypotheses.json"
            initial = {"last_run": "2026-01-01T00:00:00", "total_refinements": 3,
                       "hypotheses": [{"id": "h1", "drug": "Drug A", "target": "HTT",
                                       "rationale": "test", "scores": [50], "dates": ["2026-01-01"],
                                       "status": "exploring", "evidence_for": [], "evidence_against": []}]}
            path.write_text(json.dumps(initial))
            paper = SimpleNamespace(pmid="123", title="HD", abstract="finding")
            with patch.object(refiner, "HYPOTHESES_FILE", path), \
                    patch.object(refiner, "search_pubmed", return_value=["123"]), \
                    patch.object(refiner, "fetch_papers", return_value=[paper]), \
                    patch.object(refiner, "ask_json", side_effect=TimeoutError("model offline")), \
                    patch.object(refiner.time, "sleep"), contextlib.redirect_stdout(io.StringIO()):
                updated, failed = refiner.run()
            self.assertEqual((updated, failed), (0, 1))
            self.assertEqual(json.loads(path.read_text()), initial)
            self.assertEqual(refiner.refinement_state(updated, failed), "failed")

    def test_pubmed_relevance_uses_full_abstract_before_excerpt(self):
        xml = ("<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID>"
               "<Article><ArticleTitle>A study of cell function</ArticleTitle><Abstract><AbstractText>"
               + "Background context. " * 30 + "Huntington disease was the primary outcome."
               + "</AbstractText></Abstract></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>")
        search = Mock()
        search.json.return_value = {"esearchresult": {"idlist": ["123"]}}
        details = Mock(text=xml)
        with patch.object(df.requests, "get", side_effect=[search, details]), \
                contextlib.redirect_stdout(io.StringIO()):
            papers = df.fetch_pubmed(max_results=1)
        self.assertEqual(len(papers), 1)
        self.assertEqual(papers[0]["pmid"], "123")
        self.assertEqual(len(papers[0]["abstract"]), 500)

    def test_low_relevance_analysis_cannot_raise_target_rank(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "analysis_log.json"
            output = root / "rankings.json"
            source.write_text(json.dumps({"analyzed": {
                "low": {"analysis": {"targets": ["FAN1"], "compounds": [],
                                      "clinical_readiness": "clinical", "relevance_score": 3}},
                "high": {"analysis": {"targets": ["MSH3"], "compounds": [],
                                       "clinical_readiness": "concept", "relevance_score": 9}},
            }}))
            with patch.object(tracker, "ANALYSIS_LOG", source), \
                    patch.object(tracker, "RANKINGS_FILE", output), \
                    contextlib.redirect_stdout(io.StringIO()):
                tracker.run()
            symbols = [row["symbol"] for row in json.loads(output.read_text())["targets"]]
            self.assertEqual(symbols, ["MSH3"])


if __name__ == "__main__":
    unittest.main()
