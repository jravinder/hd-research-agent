"""A stale Scout run must not erase another run's discovered papers."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import paper_scout


class ConcurrentScoutSaveTests(unittest.TestCase):
    def test_stale_saves_preserve_both_papers_and_completed_analysis(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            corpus_path = root / "corpus.json"
            data_path = root / "data.json"
            data_path.write_text(json.dumps({"paper_scout_corpus": {"papers": {}}}))
            first = {"papers": {"1": {"analysis": {"finding": "completed"}}},
                     "last_run": "2026-12-02T10:00:00", "total_runs": 1}
            stale = {"papers": {"1": {"analysis": None}, "2": {"analysis": None}},
                     "last_run": "2026-12-02T09:00:00", "total_runs": 1}
            with patch.object(paper_scout, "CORPUS_FILE", corpus_path), \
                 patch.object(paper_scout, "_data_file", return_value=data_path):
                paper_scout.save_corpus(first)
                paper_scout.save_corpus(stale)
            saved = json.loads(corpus_path.read_text())
            embedded = json.loads(data_path.read_text())["paper_scout_corpus"]
            self.assertEqual(set(saved["papers"]), {"1", "2"})
            self.assertEqual(saved["papers"]["1"]["analysis"]["finding"], "completed")
            self.assertEqual(saved["last_run"], first["last_run"])
            self.assertEqual(embedded, saved)


if __name__ == "__main__":
    unittest.main()
