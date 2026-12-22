"""Paper Scout can recover a damaged local corpus from its committed copy."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import paper_scout


class PaperScoutRecoveryTests(unittest.TestCase):
    def test_corrupt_local_corpus_uses_embedded_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            corpus_path = data / "corpus.json"
            corpus_path.write_text("{broken")
            embedded = {"papers": {"123": {"title": "Saved paper"}},
                        "last_run": "2026-11-23T10:00:00", "total_runs": 2}
            (data / "data.json").write_text(json.dumps({"paper_scout_corpus": embedded}))
            with patch.object(paper_scout, "CORPUS_FILE", corpus_path):
                # Keep the embedded backup inside the temporary directory.
                with patch.object(paper_scout, "_data_file", return_value=data / "data.json"):
                    self.assertEqual(paper_scout.load_corpus(), embedded)

    def test_corrupt_local_corpus_without_backup_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            corpus_path = Path(directory) / "corpus.json"
            corpus_path.write_text("{broken")
            with patch.object(paper_scout, "CORPUS_FILE", corpus_path), \
                 patch.object(paper_scout, "_data_file", return_value=Path(directory) / "missing.json"):
                with self.assertRaises(json.JSONDecodeError):
                    paper_scout.load_corpus()


if __name__ == "__main__":
    unittest.main()
