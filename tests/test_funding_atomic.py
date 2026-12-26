"""Funding snapshots survive a failed refresh."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import funding_scout


class FundingAtomicTests(unittest.TestCase):
    def test_serialization_failure_preserves_previous_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "funding.json"
            previous = b'{"top_projects": [{"title": "verified grant"}]}\n'
            output.write_bytes(previous)
            bad_snapshot = {"top_projects": []}
            bad_snapshot["top_projects"].append(bad_snapshot)
            with patch.object(funding_scout, "OUT", output), patch.object(
                funding_scout, "scout", return_value=bad_snapshot
            ):
                with self.assertRaises(ValueError):
                    funding_scout.main()
            self.assertEqual(output.read_bytes(), previous)
            self.assertEqual(json.loads(output.read_text())["top_projects"][0]["title"], "verified grant")


if __name__ == "__main__":
    unittest.main()
