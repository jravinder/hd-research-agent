"""A failed model response must leave the hypothesis untouched."""

import copy
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import hypothesis_refiner


class HypothesisFailedMutationTests(unittest.TestCase):
    def test_invalid_assessment_does_not_commit_score_or_checkpoint(self):
        hypothesis = {
            "drug": "Example", "target": "HTT", "rationale": "test",
            "scores": [75, 80], "dates": ["day 1", "day 2"],
            "status": "exploring", "evidence_for": [], "evidence_against": [],
        }
        original = copy.deepcopy(hypothesis)
        paper = SimpleNamespace(pmid="12345678", title="A paper", abstract="Relevant")
        with patch.object(hypothesis_refiner, "search_pubmed", return_value=[paper.pmid]), \
             patch.object(hypothesis_refiner, "fetch_papers", return_value=[paper]), \
             patch.object(hypothesis_refiner, "ask_json", return_value={
                 "new_score": 85, "assessment": {"unexpected": "object"},
                 "evidence_for": [{"pmid": paper.pmid, "finding": "Support"}],
             }), \
             patch.object(hypothesis_refiner.time, "sleep"):
            self.assertEqual(hypothesis_refiner.refine_hypothesis(hypothesis), "failed")

        self.assertEqual(hypothesis, original)


if __name__ == "__main__":
    unittest.main()
