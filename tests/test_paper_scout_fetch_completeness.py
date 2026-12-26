"""Paper Scout must retry a scan when PubMed returns fewer papers than requested."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import paper_scout


class PaperScoutFetchCompletenessTests(unittest.TestCase):
    @staticmethod
    def _paper(pmid):
        return SimpleNamespace(pmid=pmid, title="Huntington disease therapy",
                               abstract="Huntington disease research", journal="Journal",
                               pub_date="2026-08-01", authors=[])

    def test_partial_fetch_keeps_checkpoint_for_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            corpus_path = Path(directory) / "corpus.json"
            initial = {"papers": {}, "last_run": "2026-09-01T00:00:00", "total_runs": 1}
            corpus_path.write_text(json.dumps(initial))
            paper = self._paper("1")
            with patch.object(paper_scout, "CORPUS_FILE", corpus_path), \
                 patch.object(paper_scout, "_data_file", return_value=Path(directory) / "missing.json"), \
                 patch.object(paper_scout, "QUERIES", ["HD treatment"]), \
                 patch.object(paper_scout, "search_pubmed", return_value=(["1", "2"], 2)), \
                 patch.object(paper_scout, "fetch_papers", return_value=[paper]), \
                 patch.object(paper_scout, "is_hd_paper", return_value=True), \
                 patch.object(paper_scout.time, "sleep"), \
                 patch.object(paper_scout, "append_pipeline_log"):
                result = paper_scout.run(discover_only=True)

            saved = json.loads(corpus_path.read_text())
            self.assertEqual(result, 1)
            self.assertEqual(saved["last_run"], initial["last_run"])
            self.assertIn("1", saved["papers"])
            self.assertNotIn("2", saved["papers"])

    def test_complete_fetch_advances_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            corpus_path = Path(directory) / "corpus.json"
            corpus_path.write_text(json.dumps({"papers": {}, "last_run": None, "total_runs": 0}))
            with patch.object(paper_scout, "CORPUS_FILE", corpus_path), \
                 patch.object(paper_scout, "_data_file", return_value=Path(directory) / "missing.json"), \
                 patch.object(paper_scout, "QUERIES", ["HD treatment"]), \
                 patch.object(paper_scout, "search_pubmed", return_value=(["1", "2"], 2)), \
                 patch.object(paper_scout, "fetch_papers", return_value=[self._paper("1"), self._paper("2")]), \
                 patch.object(paper_scout, "is_hd_paper", return_value=True), \
                 patch.object(paper_scout.time, "sleep"), \
                 patch.object(paper_scout, "append_pipeline_log"):
                result = paper_scout.run(discover_only=True)

            saved = json.loads(corpus_path.read_text())
            self.assertIsNone(result)
            self.assertIsNotNone(saved["last_run"])
            self.assertEqual(set(saved["papers"]), {"1", "2"})


if __name__ == "__main__":
    unittest.main()
