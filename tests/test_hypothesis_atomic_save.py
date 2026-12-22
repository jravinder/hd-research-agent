"""A failed tracker replacement must not truncate the previous hypotheses."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import hypothesis_refiner


class HypothesisAtomicSaveTests(unittest.TestCase):
    def test_failed_replace_keeps_original_tracker(self):
        with tempfile.TemporaryDirectory() as directory:
            tracker = Path(directory) / "hypotheses_tracker.json"
            original = b'{"hypotheses": [{"id": "h001"}]}'
            tracker.write_bytes(original)
            with patch.object(hypothesis_refiner, "HYPOTHESES_FILE", tracker), \
                 patch.object(hypothesis_refiner.os, "replace", side_effect=OSError("disk failed")):
                with self.assertRaises(OSError):
                    hypothesis_refiner.save_hypotheses({"hypotheses": [{"id": "h002"}]})
            self.assertEqual(tracker.read_bytes(), original)

    def test_successful_save_replaces_complete_json(self):
        with tempfile.TemporaryDirectory() as directory:
            tracker = Path(directory) / "hypotheses_tracker.json"
            tracker.write_text("old")
            with patch.object(hypothesis_refiner, "HYPOTHESES_FILE", tracker):
                hypothesis_refiner.save_hypotheses({"hypotheses": [{"id": "h002"}]})
            self.assertEqual(json.loads(tracker.read_text())["hypotheses"][0]["id"], "h002")


if __name__ == "__main__":
    unittest.main()
