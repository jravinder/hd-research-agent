"""The published component status must survive failed updates."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "src" / "agents"))
import experiment_runner


class ComponentStatusSaveTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / "pipeline_component_status.json"
        self.addCleanup(patch.stopall)
        patch.object(experiment_runner, "STATUS_FILE", self.path).start()

    def test_failed_write_preserves_previous_component_status(self):
        previous = {"hypothesis_refiner": {"state": "blocked"}}
        self.path.write_text(json.dumps(previous), encoding="utf-8")
        with patch("os.replace", side_effect=OSError("simulated replacement failure")):
            with self.assertRaises(OSError):
                experiment_runner.record("experiment_runner", "ready", "LLM available")
        self.assertEqual(json.loads(self.path.read_text()), previous)
        self.assertEqual(list(self.path.parent.glob(".data-*.json")), [])

    def test_corrupt_status_is_not_replaced_with_partial_history(self):
        self.path.write_text("{corrupt", encoding="utf-8")
        with self.assertRaises((ValueError, json.JSONDecodeError)):
            experiment_runner.record("experiment_runner", "ready", "LLM available")
        self.assertEqual(self.path.read_text(), "{corrupt")

    def test_successful_update_retains_other_components(self):
        self.path.write_text(json.dumps({"hypothesis_refiner": {"state": "blocked"}}))
        experiment_runner.record("experiment_runner", "ready", "LLM available")
        status = json.loads(self.path.read_text())
        self.assertEqual(status["hypothesis_refiner"]["state"], "blocked")
        self.assertEqual(status["experiment_runner"]["state"], "ready")


if __name__ == "__main__":
    unittest.main()
