"""Regression checks for the thiamine/biotin experiment runner."""

import sys
import tempfile
import unittest
import json
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import llm
import run_experiment_23_thiamine_biotin_tca_rescue as exp23
import requests


class Experiment23RunnerTests(unittest.TestCase):
    def test_pubmed_outage_preserves_existing_research(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "report.md"
            results = Path(directory) / "results.json"
            report.write_text("previous report")
            results.write_text('{"previous": true}')
            with patch.object(exp23, "PUBMED_QUERIES", ["thiamine"]), \
                 patch.object(exp23, "REPORT_FILE", str(report)), \
                 patch.object(exp23, "RESULTS_FILE", str(results)), \
                 patch.object(requests, "get", side_effect=requests.ConnectionError("offline")), \
                 patch.object(llm, "ask", return_value="KEY_FINDING: no evidence") as ask:
                with self.assertRaisesRegex(RuntimeError, "PubMed fetch failed"):
                    exp23.run()
            self.assertEqual(report.read_text(), "previous report")
            self.assertEqual(results.read_text(), '{"previous": true}')
            ask.assert_not_called()

    def test_analysis_uses_current_llm_interface(self):
        with patch.object(llm, "ask", return_value="KEY_FINDING: supported") as ask:
            result = exp23.analyze_papers([], "thiamine")
        self.assertIn("KEY_FINDING: supported", result["analysis"])
        ask.assert_called_once()

    def test_llm_failure_does_not_publish_report(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "report.md"
            results = Path(directory) / "results.json"
            with patch.object(exp23, "PUBMED_QUERIES", ["thiamine"]), \
                 patch.object(exp23, "REPORT_FILE", str(report)), \
                 patch.object(exp23, "RESULTS_FILE", str(results)), \
                 patch.object(exp23, "fetch_pubmed_papers", return_value=[]), \
                 patch.object(llm, "ask", side_effect=RuntimeError("model unavailable")):
                with self.assertRaisesRegex(RuntimeError, "model unavailable"):
                    exp23.run()
            self.assertFalse(report.exists())
            self.assertFalse(results.exists())

    def test_results_write_failure_preserves_prior_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "report.md"
            results = Path(directory) / "results.json"
            report.write_text("reviewed report", encoding="utf-8")
            results.write_text('{"reviewed": true}', encoding="utf-8")

            def fail_after_partial_write(value, handle, **kwargs):
                handle.write('{"incomplete":')
                raise OSError("disk full")

            with patch.object(exp23, "PUBMED_QUERIES", ["thiamine"]), \
                 patch.object(exp23, "REPORT_FILE", str(report)), \
                 patch.object(exp23, "RESULTS_FILE", str(results)), \
                 patch.object(exp23, "fetch_pubmed_papers", return_value=[]), \
                 patch.object(exp23, "analyze_papers", return_value={"query": "thiamine", "papers": 0, "analysis": "finding"}), \
                 patch("time.sleep"), \
                 patch.object(exp23.json, "dump", side_effect=fail_after_partial_write):
                with self.assertRaisesRegex(OSError, "disk full"):
                    exp23.run()

            self.assertEqual(report.read_text(encoding="utf-8"), "reviewed report")
            self.assertEqual(json.loads(results.read_text(encoding="utf-8")), {"reviewed": True})


if __name__ == "__main__":
    unittest.main()
