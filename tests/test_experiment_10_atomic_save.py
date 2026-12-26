"""A failed rerun must not destroy the published EXP-010 artifacts."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


import sys

SCRIPT = Path(__file__).resolve().parents[1] / "src" / "run_experiment_10_nad_metabolic.py"
# The runner imports knowledge_base from src/.
sys.path.insert(0, str(SCRIPT.parent))
spec = importlib.util.spec_from_file_location("experiment_10", SCRIPT)
experiment = importlib.util.module_from_spec(spec)
spec.loader.exec_module(experiment)


class Experiment10SaveTest(unittest.TestCase):
    def test_failed_serialization_preserves_both_published_files(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            results = data_dir / "experiment_010_results.json"
            report = data_dir / "experiment_010_nad_metabolic_report.md"
            results.write_text('{"previous": true}', encoding="utf-8")
            report.write_text("previous report", encoding="utf-8")

            def fail_after_partial_write(value, handle, **kwargs):
                handle.write("partial")
                raise OSError("disk full")

            with patch.object(experiment, "DATA_DIR", data_dir), patch.object(
                experiment.json, "dump", side_effect=fail_after_partial_write
            ):
                with self.assertRaises(OSError):
                    experiment.save_artifacts({"new": True}, "new report")

            self.assertEqual(results.read_text(encoding="utf-8"), '{"previous": true}')
            self.assertEqual(report.read_text(encoding="utf-8"), "previous report")
            self.assertEqual(sorted(p.name for p in data_dir.iterdir()), sorted([results.name, report.name]))

    def test_success_replaces_both_files(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            with patch.object(experiment, "DATA_DIR", data_dir):
                experiment.save_artifacts({"new": True}, "new report")
            self.assertEqual(json.loads((data_dir / "experiment_010_results.json").read_text()), {"new": True})
            self.assertEqual((data_dir / "experiment_010_nad_metabolic_report.md").read_text(), "new report")


if __name__ == "__main__":
    unittest.main()
