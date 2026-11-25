"""A model score must not rewrite a manually established lifecycle status."""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import hypothesis_refiner


class HypothesisStatusTests(unittest.TestCase):
    def test_lifecycle_statuses_survive_high_model_scores(self):
        for status in ("terminated", "known_tested", "preclinical", "in_trials",
                       "clinical_stage", "regulatory_submission", "deprioritized"):
            with self.subTest(status=status):
                hypothesis = {"drug": "Example", "target": "HTT", "rationale": "test",
                              "scores": [75, 80], "dates": [], "status": status,
                              "evidence_for": [], "evidence_against": []}
                with patch.object(hypothesis_refiner, "search_pubmed", return_value=["123"]), \
                     patch.object(hypothesis_refiner, "fetch_papers", return_value=[
                         SimpleNamespace(pmid="123", title="A paper", abstract="Relevant")]), \
                     patch.object(hypothesis_refiner, "ask_json", return_value={"new_score": 85}), \
                     patch.object(hypothesis_refiner.time, "sleep"):
                    hypothesis_refiner.refine_hypothesis(hypothesis)
                # Check the hypothesis itself: #428 makes the function return a status string.
                self.assertEqual(hypothesis["status"], status)
                self.assertEqual(hypothesis["scores"], [75, 80, 85])

    def test_exploring_status_can_still_become_promising(self):
        hypothesis = {"drug": "Example", "target": "HTT", "rationale": "test",
                      "scores": [75, 80], "dates": [], "status": "exploring",
                      "evidence_for": [], "evidence_against": []}
        with patch.object(hypothesis_refiner, "search_pubmed", return_value=["123"]), \
             patch.object(hypothesis_refiner, "fetch_papers", return_value=[
                 SimpleNamespace(pmid="123", title="A paper", abstract="Relevant")]), \
             patch.object(hypothesis_refiner, "ask_json", return_value={"new_score": 85}), \
             patch.object(hypothesis_refiner.time, "sleep"):
            hypothesis_refiner.refine_hypothesis(hypothesis)
        self.assertEqual(hypothesis["status"], "promising")


if __name__ == "__main__":
    unittest.main()
