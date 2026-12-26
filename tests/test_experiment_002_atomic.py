"""EXP-002 must preserve published artifacts if a rerun cannot be saved."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("experiment_002", ROOT / "src/run_experiment_2.py")
experiment = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(experiment)


class Experiment002SaveTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.data = Path(directory.name)
        self.results = self.data / "experiment_002_results.json"
        self.report = self.data / "experiment_002_report.md"
        self.results.write_text('{"published": true}\n')
        self.report.write_text("# Published report\n")

    def test_serialization_failure_preserves_both_artifacts(self):
        with patch.object(experiment, "DATA_DIR", self.data), \
             patch.object(experiment.json, "dump", side_effect=OSError("disk full")):
            with self.assertRaises(OSError):
                experiment.save_artifacts({"new": True}, "# New report\n")
        self.assertEqual(self.results.read_text(), '{"published": true}\n')
        self.assertEqual(self.report.read_text(), "# Published report\n")
        self.assertEqual(sorted(p.name for p in self.data.iterdir()),
                         ["experiment_002_report.md", "experiment_002_results.json"])

    def test_success_replaces_both_artifacts(self):
        with patch.object(experiment, "DATA_DIR", self.data):
            experiment.save_artifacts({"new": True}, "# New report\n")
        self.assertEqual(json.loads(self.results.read_text()), {"new": True})
        self.assertEqual(self.report.read_text(), "# New report\n")


if __name__ == "__main__":
    unittest.main()
