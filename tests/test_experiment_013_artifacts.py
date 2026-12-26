"""EXP-013 must preserve published artifacts when a rerun cannot finish."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import run_experiment_13_complement_neuroinflammation as experiment


class Experiment013ArtifactsTests(unittest.TestCase):
    def test_failed_json_write_preserves_previous_report_and_results(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            report = data_dir / "experiment_013_complement_report.md"
            results = data_dir / "experiment_013_complement_results.json"
            report.write_bytes(b"previous reviewed report\n")
            results.write_bytes(b'{"previous": true}\n')

            def interrupted_dump(value, handle, **kwargs):
                handle.write('{"incomplete":')
                raise OSError("simulated interrupted write")

            with patch.object(experiment, "DATA_DIR", data_dir), \
                    patch.object(experiment, "fetch_pubmed_papers", return_value=[]), \
                    patch.object(experiment, "chat", return_value="new synthesis"), \
                    patch.object(experiment.json, "dump", side_effect=interrupted_dump), \
                    self.assertRaises(OSError):
                experiment.run()

            self.assertEqual(report.read_bytes(), b"previous reviewed report\n")
            self.assertEqual(results.read_bytes(), b'{"previous": true}\n')

    def test_successful_rerun_replaces_both_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            with patch.object(experiment, "DATA_DIR", data_dir), \
                    patch.object(experiment, "fetch_pubmed_papers", return_value=[]), \
                    patch.object(experiment, "chat", return_value="new synthesis"):
                report = experiment.run()

            self.assertIn("new synthesis", report.read_text())
            results = json.loads((data_dir / "experiment_013_complement_results.json").read_text())
            self.assertEqual(results["experiment"], 13)


if __name__ == "__main__":
    unittest.main()
