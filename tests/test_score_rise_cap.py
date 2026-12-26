"""A score may not jump far on evidence that is not about Huntington's disease.

A rescoring pass on 2026-12-26 raised Rapamycin 68 to 90 on a paper calling it
promising for neurodegenerative disorders in general, and Metformin 72 to 88 on a
caloric restriction paper that never named the drug. Both crossed into the band
the site shows as strongest.
"""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import hypothesis_refiner


GENERAL = SimpleNamespace(
    pmid="11111111",
    title="Rapamycin, a promising agent for various neurodegenerative disorders",
    abstract="mTOR inhibition promotes autophagy in several models.")
HD_PAPER = SimpleNamespace(
    pmid="22222222",
    title="Rapamycin in R6/2 mice",
    abstract="Reduced mutant huntingtin aggregates in striatal neurons.")


class ScoreRiseCapTests(unittest.TestCase):
    def test_a_big_rise_needs_a_huntington_result(self):
        score, reason = hypothesis_refiner.capped_score(68, 90, [GENERAL])
        self.assertEqual(score, 73)
        self.assertIn("Huntington", reason)
        self.assertIn("11111111", reason)

    def test_a_big_rise_stands_when_a_paper_is_about_hd(self):
        self.assertEqual(hypothesis_refiner.capped_score(68, 90, [GENERAL, HD_PAPER]),
                         (90, ""))

    def test_a_small_rise_is_left_alone(self):
        self.assertEqual(hypothesis_refiner.capped_score(68, 71, [GENERAL]), (71, ""))

    def test_a_fall_is_never_capped(self):
        self.assertEqual(hypothesis_refiner.capped_score(68, 20, [GENERAL]), (20, ""))

    def test_the_cap_is_recorded_on_the_hypothesis_and_cleared_later(self):
        hypothesis = {
            "drug": "Rapamycin", "target": "mTOR", "rationale": "autophagy",
            "scores": [68], "dates": ["day 1"], "status": "exploring",
            "evidence_for": [], "evidence_against": [],
        }
        reply = {"new_score": 90, "assessment": "stronger", "evidence_for": [],
                 "evidence_against": []}
        with patch.object(hypothesis_refiner, "search_pubmed", return_value=["11111111"]), \
                patch.object(hypothesis_refiner, "fetch_papers", return_value=[GENERAL]), \
                patch.object(hypothesis_refiner, "ask_json", return_value=reply), \
                patch.object(hypothesis_refiner.time, "sleep", lambda *_: None):
            self.assertEqual(hypothesis_refiner.refine_hypothesis(hypothesis), "updated")
        self.assertEqual(hypothesis["scores"], [68, 73])
        self.assertIn("score_cap_reason", hypothesis)

        # An HD paper next time: the score stands and the note goes away.
        hypothesis["evaluated_pmids"] = []
        reply["new_score"] = 88
        with patch.object(hypothesis_refiner, "search_pubmed", return_value=["22222222"]), \
                patch.object(hypothesis_refiner, "fetch_papers", return_value=[HD_PAPER]), \
                patch.object(hypothesis_refiner, "ask_json", return_value=reply), \
                patch.object(hypothesis_refiner.time, "sleep", lambda *_: None):
            hypothesis_refiner.refine_hypothesis(hypothesis)
        self.assertEqual(hypothesis["scores"], [68, 73, 88])
        self.assertNotIn("score_cap_reason", hypothesis)


if __name__ == "__main__":
    unittest.main()
