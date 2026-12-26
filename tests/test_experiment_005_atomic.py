"""A failed EXP-005 rerun must keep the last published results."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import run_experiment_5_expanded as experiment


class Experiment005SaveTests(unittest.TestCase):
    def test_failed_save_preserves_previous_results(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            (data / "corpus.json").write_text('{"papers": {}}')
            destination = data / "experiment_005_expanded_results.json"
            previous = '{"experiment_id": "prior-completed-run"}\n'
            destination.write_text(previous)

            def interrupted_dump(value, handle, **kwargs):
                handle.write("partial")
                raise OSError("disk full")

            with patch.object(experiment, "ROOT", root), \
                 patch.object(experiment, "DATA_DIR", data), \
                 patch.object(experiment, "get_pmc_ids", return_value={}), \
                 patch.object(experiment, "synthesize", return_value={}), \
                 patch.object(json, "dump", side_effect=interrupted_dump):
                with self.assertRaisesRegex(OSError, "disk full"):
                    experiment.run()

            self.assertEqual(destination.read_text(), previous)
            self.assertEqual(sorted(p.name for p in data.iterdir()),
                             ["corpus.json", "experiment_005_expanded_results.json"])

            with patch.object(experiment, "ROOT", root), \
                 patch.object(experiment, "DATA_DIR", data), \
                 patch.object(experiment, "get_pmc_ids", return_value={}), \
                 patch.object(experiment, "synthesize", return_value={}):
                experiment.run()
            self.assertEqual(json.loads(destination.read_text())["experiment_id"],
                             "EXP-005-EXPANDED")


if __name__ == "__main__":
    unittest.main()
