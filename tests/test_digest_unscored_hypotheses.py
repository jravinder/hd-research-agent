"""Unscored hypotheses must not stop the weekly research pipeline."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import digest_writer


class DigestUnscoredHypothesisTests(unittest.TestCase):
    def test_pending_hypothesis_is_included_without_a_score(self):
        hypotheses = {"hypotheses": [{"drug": "candidate", "target": "HTT", "scores": []}]}
        with patch.object(digest_writer, "ask", return_value="No new papers this week.") as ask:
            result = digest_writer.write_digest([], hypotheses, {"stats": {}})

        self.assertEqual(result, "No new papers this week.")
        self.assertIn("candidate → HTT: not yet scored", ask.call_args.args[0])


if __name__ == "__main__":
    unittest.main()
