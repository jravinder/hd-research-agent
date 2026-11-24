"""A paper reused by several experiments is one source, not several."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from agents import wiki_compiler


class WikiTargetCountTests(unittest.TestCase):
    def test_reused_pmid_counts_once_per_target(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            wiki = root / "wiki"
            data.mkdir()
            wiki.mkdir()
            for number in (1, 2):
                (data / f"experiment_{number:03d}_results.json").write_text(json.dumps({
                    # Experiment 1 keeps the PMID on the row, 2 under "paper" (22 real rows do).
                    "analyses": [{"pmid": 12345, "analysis": {"targets": ["HTT"]}} if number == 1 else
                                 {"paper": {"pmid": "12345"}, "analysis": {"targets": ["HTT"]}}],
                }))
            with patch.object(wiki_compiler, "DATA_DIR", data), patch.object(wiki_compiler, "WIKI_DIR", wiki):
                result = wiki_compiler.compile_targets()
            self.assertEqual(result[0]["count"], 1)
            self.assertEqual(len(result[0]["experiments"]), 2)
            self.assertIn("| HTT | 1 |", (wiki / "targets.md").read_text())


if __name__ == "__main__":
    unittest.main()
