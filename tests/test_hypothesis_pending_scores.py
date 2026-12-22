"""Pending hypotheses must not stop the scheduled refiner."""

import copy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import hypothesis_refiner as refiner


class PendingHypothesisTests(unittest.TestCase):
    def test_empty_score_history_does_not_call_model(self):
        pending = {"id": "h-pending", "drug": "Candidate", "target": "HTT",
                   "rationale": "Awaiting first assessment", "scores": [], "dates": [],
                   "status": "exploring", "evidence_for": [], "evidence_against": []}
        original = copy.deepcopy(pending)
        with patch.object(refiner, "search_pubmed") as search:
            self.assertEqual(refiner.refine_hypothesis(pending), "no_change")
        self.assertEqual(pending, original)
        search.assert_not_called()

    def test_pending_entry_does_not_block_later_scored_entry(self):
        pending = {"id": "h-pending", "drug": "Candidate", "target": "HTT",
                   "rationale": "Awaiting first assessment", "scores": [], "dates": [],
                   "status": "exploring", "evidence_for": [], "evidence_against": []}
        ready = {**pending, "id": "h-ready", "drug": "Known", "scores": [60]}
        state = {"hypotheses": [pending, ready], "total_refinements": 0}
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(refiner, "HYPOTHESES_FILE", Path(directory) / "tracker.json"), \
             patch.object(refiner, "load_hypotheses", return_value=state), \
             patch.object(refiner, "search_pubmed", return_value=[]) as search, \
             patch.object(refiner.time, "sleep"):
            self.assertEqual(refiner.run(), (0, 0))
        search.assert_called_once()
        self.assertEqual(pending["scores"], [])
        self.assertEqual(ready["scores"], [60])


if __name__ == "__main__":
    unittest.main()
