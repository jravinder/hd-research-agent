"""A failed EXP-003 rerun must preserve the published research artifacts."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import run_experiment_3_gemma4 as experiment


class Experiment003SaveTests(unittest.TestCase):
    def test_failed_serialization_preserves_both_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            results = data_dir / "experiment_003_gemma4_results.json"
            report = data_dir / "experiment_003_gemma4_report.md"
            results.write_text('{"prior": true}', encoding="utf-8")
            report.write_text("prior report", encoding="utf-8")

            def partial_dump(value, handle, **kwargs):
                handle.write("partial")
                raise OSError("disk full")

            with patch.object(experiment, "DATA_DIR", data_dir), \
                 patch.object(experiment.json, "dump", side_effect=partial_dump):
                with self.assertRaisesRegex(OSError, "disk full"):
                    experiment.save_artifacts({"new": True}, "new report")

            self.assertEqual(json.loads(results.read_text()), {"prior": True})
            self.assertEqual(report.read_text(), "prior report")
            self.assertEqual(sorted(p.name for p in data_dir.iterdir()),
                             [report.name, results.name])

            with patch.object(experiment, "DATA_DIR", data_dir):
                experiment.save_artifacts({"new": True}, "new report")
            self.assertEqual(json.loads(results.read_text()), {"new": True})
            self.assertEqual(report.read_text(), "new report")


if __name__ == "__main__":
    unittest.main()
