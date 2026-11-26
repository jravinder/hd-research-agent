"""Completed hypothesis refinements survive an interrupted batch."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import hypothesis_refiner


class HypothesisCheckpointTests(unittest.TestCase):
    def test_completed_refinement_survives_later_interrupt(self):
        with tempfile.TemporaryDirectory() as directory:
            tracker = Path(directory) / "hypotheses_tracker.json"
            original = {
                "hypotheses": [
                    {"id": "h001", "drug": "First", "target": "HTT", "scores": [50], "status": "exploring"},
                    {"id": "h002", "drug": "Second", "target": "MSH3", "scores": [60], "status": "exploring"},
                ],
                "last_run": "prior",
                "total_refinements": 3,
            }
            tracker.write_text(json.dumps(original), encoding="utf-8")

            def refine(hypothesis):
                if hypothesis["id"] == "h002":
                    raise KeyboardInterrupt("simulated process stop")
                hypothesis["scores"].append(75)
                return "updated"

            with patch.object(hypothesis_refiner, "HYPOTHESES_FILE", tracker), \
                 patch.object(hypothesis_refiner, "refine_hypothesis", side_effect=refine), \
                 patch.object(hypothesis_refiner.time, "sleep"), \
                 contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(KeyboardInterrupt):
                    hypothesis_refiner.run()

            saved = json.loads(tracker.read_text(encoding="utf-8"))
            self.assertEqual(saved["hypotheses"][0]["scores"], [50, 75])
            self.assertEqual(saved["hypotheses"][1]["scores"], [60])
            self.assertEqual(saved["total_refinements"], 4)
            self.assertNotEqual(saved["last_run"], "prior")

    def test_multiple_updates_count_as_one_run(self):
        with tempfile.TemporaryDirectory() as directory:
            tracker = Path(directory) / "hypotheses_tracker.json"
            original = {
                "hypotheses": [
                    {"id": "h001", "drug": "First", "target": "HTT", "scores": [50], "status": "exploring"},
                    {"id": "h002", "drug": "Second", "target": "MSH3", "scores": [60], "status": "exploring"},
                ],
                "last_run": "prior",
                "total_refinements": 3,
            }
            tracker.write_text(json.dumps(original), encoding="utf-8")

            def refine(hypothesis):
                hypothesis["scores"].append(75)
                return "updated"

            with patch.object(hypothesis_refiner, "HYPOTHESES_FILE", tracker), \
                 patch.object(hypothesis_refiner, "refine_hypothesis", side_effect=refine), \
                 patch.object(hypothesis_refiner.time, "sleep"), \
                 contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(hypothesis_refiner.run(), (2, 0))

            saved = json.loads(tracker.read_text(encoding="utf-8"))
            self.assertEqual(saved["total_refinements"], 4)
            self.assertEqual([h["scores"] for h in saved["hypotheses"]], [[50, 75], [60, 75]])


if __name__ == "__main__":
    unittest.main()
