"""A failed EXP-001 rerun must preserve the previously published research."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import run_experiment


class EmptyRerunTests(unittest.TestCase):
    def test_empty_or_failed_analysis_preserves_prior_artifacts(self):
        paper = {"title": "Paper", "abstract": "Abstract", "pmid": "12345",
                 "journal": "Journal", "date": "2026-01-01"}
        for papers in ([], [paper]):
            with self.subTest(papers=papers), tempfile.TemporaryDirectory() as tmp:
                data = Path(tmp) / "data"
                data.mkdir()
                (data / "papers_full.json").write_text(json.dumps(papers))
                report = data / "experiment_001_report.md"
                results = data / "experiment_001_results.json"
                report.write_text("reviewed report")
                results.write_text('{"reviewed": true}')
                with patch.object(run_experiment, "ROOT", Path(tmp)), \
                     patch.object(run_experiment, "DATA_DIR", data), \
                     patch.object(run_experiment, "analyze_paper", return_value={"error": "model down", "finding": "Analysis failed"}), \
                     patch.object(run_experiment, "generate_hypotheses") as synthesize, \
                     patch.object(run_experiment.time, "sleep"):
                    with self.assertRaises(RuntimeError):
                        run_experiment.run()
                synthesize.assert_not_called()
                self.assertEqual(report.read_text(), "reviewed report")
                self.assertEqual(results.read_text(), '{"reviewed": true}')

    def test_failed_hypothesis_generation_preserves_prior_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            data.mkdir()
            (data / "papers_full.json").write_text(json.dumps([{
                "title": "Paper", "abstract": "Abstract", "pmid": "12345",
                "journal": "Journal", "date": "2026-01-01"}]))
            report = data / "experiment_001_report.md"
            results = data / "experiment_001_results.json"
            report.write_text("reviewed report")
            results.write_text('{"reviewed": true}')
            with patch.object(run_experiment, "ROOT", Path(tmp)), \
                 patch.object(run_experiment, "DATA_DIR", data), \
                 patch.object(run_experiment, "analyze_paper", return_value={"finding": "Result"}), \
                 patch.object(run_experiment, "generate_hypotheses", return_value=[{"error": "model down"}]), \
                 patch.object(run_experiment.time, "sleep"):
                with self.assertRaises(RuntimeError):
                    run_experiment.run()
            self.assertEqual(report.read_text(), "reviewed report")
            self.assertEqual(results.read_text(), '{"reviewed": true}')

    def test_successful_analysis_still_publishes_results(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp) / "data"
            data.mkdir()
            (data / "papers_full.json").write_text(json.dumps([{
                "title": "Paper", "abstract": "Abstract", "pmid": "12345",
                "journal": "Journal", "date": "2026-01-01"}]))
            with patch.object(run_experiment, "ROOT", Path(tmp)), \
                 patch.object(run_experiment, "DATA_DIR", data), \
                 patch.object(run_experiment, "analyze_paper", return_value={"finding": "Result"}), \
                 patch.object(run_experiment, "generate_hypotheses", return_value=[{"drug": "Candidate"}]), \
                 patch.object(run_experiment.time, "sleep"):
                run_experiment.run()
            self.assertIn("Candidate", (data / "experiment_001_report.md").read_text())
            self.assertEqual(json.loads((data / "experiment_001_results.json").read_text())["papers_count"], 1)


if __name__ == "__main__":
    unittest.main()
