"""EXP-016 reruns must preserve the last published research record on failure."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import run_experiment_16_mitochondrial_membrane as exp


class Experiment016ArtifactSafety(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.output = Path(self.temp.name)
        self.results = self.output / "experiment_016_mitochondrial_membrane_results.json"
        self.report = self.output / "experiment_016_mitochondrial_membrane_report.md"
        self.results.write_text('{"previous": true}')
        self.report.write_text("previous reviewed report")
        self.patch_output = patch.object(exp, "OUTPUT_DIR", self.output)
        self.patch_output.start()
        self.addCleanup(self.patch_output.stop)

    def assert_previous(self):
        self.assertEqual(json.loads(self.results.read_text()), {"previous": True})
        self.assertEqual(self.report.read_text(), "previous reviewed report")
        self.assertEqual(sorted(p.name for p in self.output.iterdir()),
                         sorted((self.results.name, self.report.name)))

    def test_no_papers_does_not_replace_published_artifacts(self):
        with patch.object(exp, "search_pubmed", return_value=[]), \
             patch.object(exp, "ask_llm", return_value='{}') as llm:
            with self.assertRaises(ValueError):
                exp.run_experiment()
        llm.assert_not_called()
        self.assert_previous()

    def test_serialization_failure_preserves_both_artifacts(self):
        paper = {"pmid": "12345678", "title": "Test paper", "abstract": "Research abstract"}
        with patch.object(exp, "search_pubmed", return_value=[paper["pmid"]]), \
             patch.object(exp, "fetch_paper_details", return_value=paper), \
             patch.object(exp.time, "sleep"), \
             patch.object(exp, "ask_llm", return_value='{"relevance": 90}'), \
             patch.object(exp.json, "dumps", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                exp.run_experiment()
        self.assert_previous()

    def test_success_replaces_both_artifacts(self):
        paper = {"pmid": "12345678", "title": "Test paper", "abstract": "Research abstract"}
        with patch.object(exp, "search_pubmed", return_value=[paper["pmid"]]), \
             patch.object(exp, "fetch_paper_details", return_value=paper), \
             patch.object(exp.time, "sleep"), \
             patch.object(exp, "ask_llm", return_value='{"relevance": 90, "elamipretide_score": 50}'):
            exp.run_experiment()
        self.assertEqual(json.loads(self.results.read_text())["n_papers_total"], 1)
        self.assertIn("Experiment #16", self.report.read_text())
        self.assertEqual(sorted(p.name for p in self.output.iterdir()),
                         sorted((self.results.name, self.report.name)))


if __name__ == "__main__":
    unittest.main()
