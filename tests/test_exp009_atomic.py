"""Preserve published EXP-009 artifacts when a rerun fails."""

import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import run_experiment_9_gut_brain_axis as exp


class Exp009AtomicTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.results = self.directory / "experiment_009_gut_brain_axis_results.json"
        self.report = self.directory / "experiment_009_gut_brain_axis_report.md"
        self.results.write_text('old results', encoding="utf-8")
        self.report.write_text('old report', encoding="utf-8")
        for name, value in (
            ("DATA_DIR", self.directory),
            ("SEARCH_QUERIES", ["gut brain axis"]),
        ):
            self.enterContext(patch.object(exp, name, value))
        self.enterContext(patch.object(exp, "search_pubmed", return_value=["123"]))
        self.enterContext(patch.object(exp, "fetch_abstracts", return_value=[
            {"pmid": "123", "title": "HD paper", "abstract": "Measured microbiome shift."}]))
        self.enterContext(patch.object(exp, "get_pmc_ids", return_value={}))
        self.enterContext(patch.object(exp, "analyze_paper_gut_brain", return_value={
            "relevance_score": 8, "main_finding": "Finding"}))
        self.enterContext(patch.object(exp, "synthesize_gut_brain", return_value={
            "gut_brain_verdict": "supported", "gut_brain_confidence": 60,
            "spn_excitability_verdict": "supported", "spn_excitability_confidence": 60}))
        self.enterContext(patch.object(exp.time, "sleep"))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def test_partial_json_write_preserves_previous_pair(self):
        def partial(data, handle, **kwargs):
            handle.write("partial")
            raise OSError("storage full")

        with patch.object(exp.json, "dump", side_effect=partial):
            with self.assertRaises(OSError):
                exp.run()
        self.assertEqual(self.results.read_text(), "old results")
        self.assertEqual(self.report.read_text(), "old report")

    def test_report_generation_failure_preserves_previous_pair(self):
        with patch.object(exp, "generate_report", side_effect=ValueError("bad report")):
            with self.assertRaises(ValueError):
                exp.run()
        self.assertEqual(self.results.read_text(), "old results")
        self.assertEqual(self.report.read_text(), "old report")

    def test_partial_report_write_preserves_previous_pair_and_cleans_staging(self):
        original = exp.tempfile.NamedTemporaryFile

        class FailingReportFile:
            def __init__(self, handle):
                self.handle = handle
                self.name = handle.name

            def __enter__(self):
                self.handle.__enter__()
                return self

            def __exit__(self, *args):
                return self.handle.__exit__(*args)

            def write(self, value):
                self.handle.write("partial")
                raise OSError("report storage full")

        def open_staged(**kwargs):
            handle = original(**kwargs)
            return FailingReportFile(handle) if kwargs["prefix"].endswith("report.md.") else handle

        with patch.object(exp.tempfile, "NamedTemporaryFile", side_effect=open_staged):
            with self.assertRaises(OSError):
                exp.run()
        self.assertEqual(self.results.read_text(), "old results")
        self.assertEqual(self.report.read_text(), "old report")
        self.assertEqual(sorted(p.name for p in self.directory.iterdir()),
                         sorted([self.results.name, self.report.name]))

    def test_success_replaces_both_artifacts(self):
        exp.run()
        self.assertIn('"experiment_id":', self.results.read_text())
        self.assertNotEqual(self.report.read_text(), "old report")


if __name__ == "__main__":
    unittest.main()
