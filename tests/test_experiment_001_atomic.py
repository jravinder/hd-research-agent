"""Failure injection for the published EXP-001 artifacts."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import run_experiment as experiment


class Experiment001AtomicTests(unittest.TestCase):
    def test_failed_result_replacement_preserves_previous_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            (data / "papers_full.json").write_text(json.dumps([{
                "pmid": "123", "title": "HD paper", "abstract": "Abstract",
                "journal": "Journal", "date": "2026",
            }]))
            report = data / "experiment_001_report.md"
            results = data / "experiment_001_results.json"
            report.write_text("prior report")
            results.write_text('{"prior": true}')

            with patch.object(experiment, "ROOT", root), \
                 patch.object(experiment, "DATA_DIR", data), \
                 patch.object(experiment, "analyze_paper", return_value={"finding": "Finding"}), \
                 patch.object(experiment, "generate_hypotheses",
                              return_value=[{"drug": "Example", "rationale": "Example"}]), \
                 patch.object(experiment.time, "sleep"), \
                 patch.object(experiment.json, "dump", side_effect=OSError("disk full")):
                with self.assertRaisesRegex(OSError, "disk full"):
                    experiment.run()

            self.assertEqual(results.read_text(), '{"prior": true}')
            self.assertEqual(report.read_text(), "prior report")


if __name__ == "__main__":
    unittest.main()
