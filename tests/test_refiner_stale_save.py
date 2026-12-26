"""A long refinement run must not erase a newer tracker revision."""

import contextlib
import io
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
from src.agents import hypothesis_refiner as refiner


class RefinerStaleSaveTests(unittest.TestCase):
    def test_new_hypothesis_added_during_refinement_survives(self):
        with tempfile.TemporaryDirectory() as directory:
            tracker = Path(directory) / "hypotheses_tracker.json"
            original = {"hypotheses": [{"id": "h001", "drug": "A", "target": "T",
                                        "scores": [50], "status": "exploring"}],
                        "last_run": None, "total_refinements": 0}
            tracker.write_text(json.dumps(original))

            def concurrent_update(hypothesis):
                latest = json.loads(tracker.read_text())
                latest["hypotheses"].append({"id": "h002", "drug": "B", "scores": [60]})
                tracker.write_text(json.dumps(latest))
                hypothesis["scores"].append(70)
                return "updated"

            with patch.object(refiner, "HYPOTHESES_FILE", tracker), \
                 patch.object(refiner, "refine_hypothesis", side_effect=concurrent_update), \
                 patch.object(refiner.time, "sleep"), contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(RuntimeError, "changed during refinement"):
                    refiner.run()

            self.assertEqual([h["id"] for h in json.loads(tracker.read_text())["hypotheses"]],
                             ["h001", "h002"])


if __name__ == "__main__":
    unittest.main()
