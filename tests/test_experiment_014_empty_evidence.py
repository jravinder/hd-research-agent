"""EXP-014 must retain published research when a rerun has no evidence."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import run_experiment_14_cognitive_pharmacotherapy as exp14


class Experiment14EmptyEvidenceTests(unittest.TestCase):
    def test_empty_pubmed_run_preserves_previous_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "data"
            data.mkdir()
            report = data / "experiment_014_cognitive_pharmacotherapy_report.md"
            results = data / "experiment_014_cognitive_pharmacotherapy_results.json"
            report.write_text("reviewed report")
            results.write_text('{"paper_count": 5}')

            with patch.object(exp14, "QUERIES", ["test query"]), \
                 patch.object(exp14, "fetch_pubmed_papers", return_value=[]), \
                 patch.object(exp14, "chat", return_value="unsupported synthesis") as chat:
                previous = Path.cwd()
                try:
                    os.chdir(directory)
                    with self.assertRaisesRegex(RuntimeError, "no papers analyzed"):
                        exp14.run()
                finally:
                    os.chdir(previous)

            chat.assert_not_called()
            self.assertEqual(report.read_text(), "reviewed report")
            self.assertEqual(results.read_text(), '{"paper_count": 5}')


if __name__ == "__main__":
    unittest.main()
