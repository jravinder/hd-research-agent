"""A successful HTTP response must contain complete funding results."""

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
from src import funding_scout


class FundingIncompleteResponseTests(unittest.TestCase):
    def test_empty_first_page_preserves_previous_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "funding.json"
            previous = {"total_projects": 14, "top_projects": [{"title": "Huntington research"}]}
            output.write_text(json.dumps(previous))
            with patch.object(funding_scout, "OUT", output), patch.object(
                funding_scout, "_query", return_value={"results": []}
            ):
                with self.assertRaises(ValueError):
                    funding_scout.main()
            self.assertEqual(json.loads(output.read_text()), previous)

    def test_missing_later_page_does_not_publish_partial_total(self):
        first = {"results": [{"project_title": "Huntington research", "award_amount": 1}] * 100}
        with patch.object(funding_scout, "_query", side_effect=[first, {}]):
            with self.assertRaises(ValueError):
                funding_scout.scout()


if __name__ == "__main__":
    unittest.main()
