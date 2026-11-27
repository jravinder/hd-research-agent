"""Regression checks for preserving overnight run artifacts on failed writes."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import autoresearch


class AutoresearchArtifactTests(unittest.TestCase):
    def test_failed_cycle_replacement_preserves_previous_analysis(self):
        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            artifact = run_dir / "cycle_001.json"
            previous = b'{"analyses": ["irreplaceable finding"]}'
            artifact.write_bytes(previous)

            with patch.object(autoresearch.os, "replace", side_effect=OSError("disk full")):
                with self.assertRaisesRegex(OSError, "disk full"):
                    autoresearch.log_cycle(run_dir, 1, {"analyses": ["new finding"]})

            self.assertEqual(artifact.read_bytes(), previous)
            self.assertEqual(list(run_dir.iterdir()), [artifact])

    def test_failed_final_state_write_preserves_previous_summary(self):
        with tempfile.TemporaryDirectory() as directory:
            artifact = Path(directory) / "final_state.json"
            previous = b'{"cycles_completed": 7}'
            artifact.write_bytes(previous)

            def partial_dump(data, handle, **kwargs):
                handle.write('{"cycles_completed":')
                raise OSError("disk full")

            with patch.object(autoresearch.json, "dump", side_effect=partial_dump):
                with self.assertRaisesRegex(OSError, "disk full"):
                    autoresearch.write_json_atomically(artifact, {"cycles_completed": 8})

            self.assertEqual(artifact.read_bytes(), previous)
            self.assertEqual(list(Path(directory).iterdir()), [artifact])

    def test_successful_cycle_write_is_valid_json(self):
        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            autoresearch.log_cycle(run_dir, 1, {"analyses": ["finding"]})
            self.assertEqual(json.loads((run_dir / "cycle_001.json").read_text()),
                             {"analyses": ["finding"]})


if __name__ == "__main__":
    unittest.main()
