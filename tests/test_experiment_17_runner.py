"""Regression checks for preserving published EXP-017 outputs on failed reruns."""

import importlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
experiment = importlib.import_module("run_experiment_17_pde10a_striatal_rescue")


class Experiment17RerunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.output = Path(self.tmp.name)
        self.report = self.output / "experiment_017_pde10a_striatal_rescue_report.md"
        self.results = self.output / "experiment_017_pde10a_striatal_rescue_results.json"
        self.report.write_text("reviewed report")
        self.results.write_text('{"reviewed": true}')
        self.patches = [
            patch.object(experiment, "OUTPUT_DIR", self.output),
            patch.object(experiment, "SEARCH_QUERIES", [("PDE10A", 1)]),
            patch.object(experiment.time, "sleep"),
        ]
        for context in self.patches:
            context.start()
            self.addCleanup(context.stop)

    def assert_preserved(self):
        self.assertEqual(self.report.read_text(), "reviewed report")
        self.assertEqual(self.results.read_text(), '{"reviewed": true}')

    def test_empty_pubmed_response_preserves_previous_artifacts(self):
        with patch.object(experiment, "search_pubmed", return_value=[]), \
                patch.object(experiment, "fetch_paper_details", return_value=[]), \
                patch.object(experiment, "ask_llm") as ask:
            with self.assertRaises(RuntimeError):
                experiment.run_experiment()
        ask.assert_not_called()
        self.assert_preserved()

    def test_failed_synthesis_preserves_previous_artifacts(self):
        paper = {"pmid": "12345678", "title": "PDE10A", "abstract": "HD study"}
        with patch.object(experiment, "search_pubmed", return_value=["12345678"]), \
                patch.object(experiment, "fetch_paper_details", return_value=[paper]), \
                patch.object(experiment, "ask_llm", side_effect=[
                    json.dumps({"relevance": 80, "mechanism": "signal"}),
                    RuntimeError("provider outage"),
                ]):
            with self.assertRaises(RuntimeError):
                experiment.run_experiment()
        self.assert_preserved()

    def test_failed_results_staging_preserves_previous_artifacts(self):
        paper = {"pmid": "12345678", "title": "PDE10A", "abstract": "HD study"}
        with patch.object(experiment, "search_pubmed", return_value=["12345678"]), \
                patch.object(experiment, "fetch_paper_details", return_value=[paper]), \
                patch.object(experiment, "ask_llm", side_effect=[
                    json.dumps({"relevance": 80, "mechanism": "signal"}), "synthesis",
                ]), patch.object(experiment.json, "dump", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                experiment.run_experiment()
        self.assert_preserved()
        self.assertEqual(set(self.output.iterdir()), {self.report, self.results})

    def test_successful_rerun_publishes_both_artifacts(self):
        paper = {"pmid": "12345678", "title": "PDE10A", "abstract": "HD study"}
        with patch.object(experiment, "search_pubmed", return_value=["12345678"]), \
                patch.object(experiment, "fetch_paper_details", return_value=[paper]), \
                patch.object(experiment, "ask_llm", side_effect=[
                    json.dumps({"relevance": 80, "mechanism": "signal"}), "supported synthesis",
                ]):
            experiment.run_experiment()
        self.assertIn("supported synthesis", self.report.read_text())
        saved = json.loads(self.results.read_text())
        self.assertEqual(saved["n_papers"], 1)
        self.assertEqual(saved["results"][0]["pmid"], "12345678")
        self.assertEqual(set(self.output.iterdir()), {self.report, self.results})


if __name__ == "__main__":
    unittest.main()
