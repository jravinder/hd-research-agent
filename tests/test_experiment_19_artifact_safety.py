"""A failed EXP-019 rerun must leave the published research intact."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "src/run_experiment_19_mpc_isr_inhibition.py"
spec = importlib.util.spec_from_file_location("experiment_19_artifact_safety", SCRIPT)
experiment = importlib.util.module_from_spec(spec)
spec.loader.exec_module(experiment)


class ArtifactSafetyTests(unittest.TestCase):
    def test_successful_publish_updates_both_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            experiment.publish_artifacts(data, {"new": True}, "New report\n")
            self.assertEqual(json.loads((data / "experiment_019_mpc_isr_results.json").read_text()), {"new": True})
            self.assertEqual((data / "experiment_019_mpc_isr_report.md").read_text(), "New report\n")

    def test_failed_serialization_preserves_both_published_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "data"
            data.mkdir()
            results = data / "experiment_019_mpc_isr_results.json"
            report = data / "experiment_019_mpc_isr_report.md"
            results.write_text('{"reviewed": true}\n')
            report.write_text("Reviewed report\n")

            def fail_after_partial_write(_value, handle, **_kwargs):
                handle.write('{"partial":')
                raise OSError("disk full")

            with patch.object(experiment.json, "dump", side_effect=fail_after_partial_write):
                with self.assertRaises(OSError):
                    experiment.publish_artifacts(data, {"new": True}, "New report\n")

            self.assertEqual(json.loads(results.read_text()), {"reviewed": True})
            self.assertEqual(report.read_text(), "Reviewed report\n")
            self.assertEqual({p.name for p in data.iterdir()}, {results.name, report.name})

    def test_failed_replace_preserves_both_published_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            results = data / "experiment_019_mpc_isr_results.json"
            report = data / "experiment_019_mpc_isr_report.md"
            results.write_text('{"reviewed": true}\n')
            report.write_text("Reviewed report\n")
            with patch.object(experiment.os, "replace", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    experiment.publish_artifacts(data, {"new": True}, "New report\n")
            self.assertEqual(json.loads(results.read_text()), {"reviewed": True})
            self.assertEqual(report.read_text(), "Reviewed report\n")
            self.assertEqual({p.name for p in data.iterdir()}, {results.name, report.name})


if __name__ == "__main__":
    unittest.main()
