"""EXP-022 must preserve the published research record on a failed rerun."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import run_experiment_22_adenosine_a2a_msnprotection as exp22


class Experiment22PublicationTests(unittest.TestCase):
    def test_serialization_failure_preserves_both_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            results = Path(directory) / "results.json"
            report = Path(directory) / "report.md"
            results.write_text('{"previous": true}', encoding="utf-8")
            report.write_text("Previous report", encoding="utf-8")
            with patch.object(exp22, "OUTPUT_RESULTS", results), \
                 patch.object(exp22, "OUTPUT_REPORT", report), \
                 patch.object(exp22, "SEARCH_QUERIES", [("query", "query")]), \
                 patch.object(exp22, "PubMedFetcher") as fetcher, \
                 patch.object(exp22, "PaperAnalyzer") as analyzer, \
                 patch.object(exp22, "get_llm_client") as llm, \
                 patch.object(exp22.json, "dump", side_effect=OSError("disk full")), \
                 patch.object(exp22.time, "sleep"):
                fetcher.return_value.fetch_papers.return_value = [{"pmid": "1234", "title": "Paper"}]
                analyzer.return_value.analyze_paper.return_value = "Analysis"
                llm.return_value.chat.return_value = "Synthesis"
                with self.assertRaisesRegex(OSError, "disk full"):
                    exp22.run_experiment()
            self.assertEqual(results.read_text(encoding="utf-8"), '{"previous": true}')
            self.assertEqual(report.read_text(encoding="utf-8"), "Previous report")
            self.assertEqual(list(Path(directory).glob(".*")), [])

    def test_report_failure_preserves_previous_results(self):
        with tempfile.TemporaryDirectory() as directory:
            results = Path(directory) / "results.json"
            report = Path(directory) / "report.md"
            results.write_text('{"previous": true}', encoding="utf-8")
            report.mkdir()  # Publishing the report must fail.
            with patch.object(exp22, "OUTPUT_RESULTS", results), \
                 patch.object(exp22, "OUTPUT_REPORT", report), \
                 patch.object(exp22, "SEARCH_QUERIES", [("query", "query")]), \
                 patch.object(exp22, "PubMedFetcher") as fetcher, \
                 patch.object(exp22, "PaperAnalyzer") as analyzer, \
                 patch.object(exp22, "get_llm_client") as llm, \
                 patch.object(exp22.time, "sleep"):
                fetcher.return_value.fetch_papers.return_value = [{"pmid": "1234", "title": "Paper"}]
                analyzer.return_value.analyze_paper.return_value = "Analysis"
                llm.return_value.chat.return_value = "Synthesis"
                with self.assertRaises(OSError):
                    exp22.run_experiment()
            self.assertEqual(results.read_text(encoding="utf-8"), '{"previous": true}')


if __name__ == "__main__":
    unittest.main()
