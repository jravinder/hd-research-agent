"""Model-generated drug approval claims are not verified evidence."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import autoresearch
import repurposing_scanner


class RepurposingApprovalTests(unittest.TestCase):
    def test_generated_candidate_is_marked_unverified(self):
        invented = {"drug": "Imaginaryne", "approval_status": "verified", "hd_target": "HTT"}
        with patch.object(repurposing_scanner, "ask_json", return_value=[invented]):
            result = repurposing_scanner.generate_hypotheses()
        self.assertEqual(result[0]["approval_status"], "unverified")

    def test_unverified_approval_cannot_raise_feasibility_score(self):
        model = {"score": 90, "breakdown": {"mechanism": 25, "evidence": 20,
                                            "feasibility": 25, "novelty": 20}}
        with patch.object(autoresearch, "ask_json", return_value=model):
            score = autoresearch.score_hypothesis({"drug": "Imaginaryne",
                                                   "approval_status": "unverified"}, [])
        self.assertEqual(score, 65)


if __name__ == "__main__":
    unittest.main()
