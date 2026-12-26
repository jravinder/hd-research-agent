"""A failed EXP-009 rerun must retain the last reviewed artifacts."""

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


class FailedRerunTests(unittest.TestCase):
    def test_empty_pubmed_response_preserves_published_research(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            results = output / "experiment_009_gut_brain_axis_results.json"
            report = output / "experiment_009_gut_brain_axis_report.md"
            results.write_text('{"reviewed": true}')
            report.write_text("Reviewed report")

            with (patch.object(exp, "DATA_DIR", output),
                  patch.object(exp, "search_pubmed", return_value=[]),
                  patch.object(exp, "fetch_abstracts", return_value=[]),
                  patch.object(exp, "get_pmc_ids", return_value={}),
                  patch.object(exp, "synthesize_gut_brain", return_value={}) as synthesize,
                  patch.object(exp.time, "sleep")):
                with self.assertRaises(RuntimeError):
                    exp.run()

            synthesize.assert_not_called()
            self.assertEqual(results.read_text(), '{"reviewed": true}')
            self.assertEqual(report.read_text(), "Reviewed report")

    def test_failed_synthesis_preserves_published_research(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            results = output / "experiment_009_gut_brain_axis_results.json"
            report = output / "experiment_009_gut_brain_axis_report.md"
            results.write_text('{"reviewed": true}')
            report.write_text("Reviewed report")
            paper = {"pmid": "12345678", "title": "Test paper", "abstract": "Evidence"}

            with (patch.object(exp, "DATA_DIR", output),
                  patch.object(exp, "search_pubmed", return_value=[]),
                  patch.object(exp, "fetch_abstracts", return_value=[paper]),
                  patch.object(exp, "get_pmc_ids", return_value={}),
                  patch.object(exp, "analyze_paper_gut_brain", return_value={"main_finding": "Finding"}),
                  patch.object(exp, "synthesize_gut_brain", return_value={"error": "model unavailable"}),
                  patch.object(exp.time, "sleep")):
                with self.assertRaises(RuntimeError):
                    exp.run()

            self.assertEqual(results.read_text(), '{"reviewed": true}')
            self.assertEqual(report.read_text(), "Reviewed report")


if __name__ == "__main__":
    unittest.main()
