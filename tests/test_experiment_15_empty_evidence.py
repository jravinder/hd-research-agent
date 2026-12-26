"""EXP-015 must preserve published research when no papers were analyzed."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import run_experiment_15_sema4d_neuroinflammation as exp15


class Experiment15EmptyEvidenceTests(unittest.TestCase):
    def test_empty_pubmed_results_preserve_previous_publication(self):
        with tempfile.TemporaryDirectory() as directory:
            previous = Path.cwd()
            os.chdir(directory)
            try:
                data = Path("data")
                data.mkdir()
                report = data / "experiment_015_sema4d_neuroinflammation_report.md"
                results = data / "experiment_015_sema4d_neuroinflammation_results.json"
                report.write_text("reviewed report")
                results.write_text('{"reviewed": true}')
                with patch.object(exp15, "QUERIES", ["one query"]), \
                     patch.object(exp15, "fetch_pubmed_papers", return_value=[]), \
                     patch.object(exp15, "chat", return_value="unsupported synthesis") as chat:
                    with self.assertRaisesRegex(RuntimeError, "no papers were analyzed"):
                        exp15.run()
                chat.assert_not_called()
                self.assertEqual(report.read_text(), "reviewed report")
                self.assertEqual(results.read_text(), '{"reviewed": true}')
            finally:
                os.chdir(previous)

    def test_failed_analysis_does_not_synthesize_or_publish(self):
        with tempfile.TemporaryDirectory() as directory:
            previous = Path.cwd()
            os.chdir(directory)
            try:
                with patch.object(exp15, "QUERIES", ["one query"]), \
                     patch.object(exp15, "fetch_pubmed_papers", return_value=[{"pmid": "123"}]), \
                     patch.object(exp15, "analyze_paper_with_llm", side_effect=RuntimeError("model down")), \
                     patch.object(exp15, "chat") as chat:
                    with self.assertRaisesRegex(RuntimeError, "no papers were analyzed"):
                        exp15.run()
                chat.assert_not_called()
                self.assertFalse(Path("data").exists())
            finally:
                os.chdir(previous)


if __name__ == "__main__":
    unittest.main()
