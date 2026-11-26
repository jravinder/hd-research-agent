"""Completed paper analyses survive interruption of a later model call."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import paper_analyzer


class PaperAnalyzerCheckpointTests(unittest.TestCase):
    def test_completed_paper_survives_later_interruption(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            corpus = data / "corpus.json"
            log = data / "analysis_log.json"
            corpus.write_text(json.dumps({"papers": {
                "1": {"title": "First", "abstract": "First abstract"},
                "2": {"title": "Second", "abstract": "Second abstract"},
            }}))

            def analyze(title, text, is_abstract=False):
                if title == "Second":
                    raise KeyboardInterrupt("model call interrupted")
                return {"main_finding": "A completed finding", "targets": [], "compounds": []}

            with patch.object(paper_analyzer, "CORPUS_FILE", corpus), \
                 patch.object(paper_analyzer, "ANALYSIS_LOG", log), \
                 patch.object(paper_analyzer, "get_pmc_ids", return_value={}), \
                 patch.object(paper_analyzer, "analyze_paper", side_effect=analyze), \
                 patch.object(paper_analyzer.time, "sleep"):
                with self.assertRaises(KeyboardInterrupt):
                    paper_analyzer.run()

            saved = json.loads(log.read_text())
            self.assertEqual(saved["analyzed"]["1"]["analysis"]["main_finding"], "A completed finding")
            self.assertNotIn("2", saved["analyzed"])
            self.assertEqual(saved["total_analyzed"], 1)


if __name__ == "__main__":
    unittest.main()
