"""Malformed hypothesis scores must not become executable homepage markup."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src.build_site import build_hypotheses_html


class HypothesisScoreHtmlTests(unittest.TestCase):
    def test_malformed_score_cannot_inject_html_or_break_sorting(self):
        bad = {
            "drug": "Candidate", "target": "HTT", "rationale": "Research only",
            "scores": ['<img src=x onerror=alert(1)>'],
        }
        good = {"drug": "Control", "target": "HTT", "rationale": "Research only", "scores": [0]}
        self.assertNotIn("<img", build_hypotheses_html([bad]))
        markup = build_hypotheses_html([bad, good])
        self.assertNotIn("<img", markup)
        self.assertIn("Latest score: Not scored", markup)
        self.assertIn("Latest score: 0/100", markup)


if __name__ == "__main__":
    unittest.main()
