"""A failed EXP-001 rerun must not replace the last published research."""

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
from src import run_experiment


class FailedRerunTests(unittest.TestCase):
    def test_successful_rerun_still_publishes(self):
        paper = {"pmid": "12345678", "title": "New paper", "abstract": "Evidence",
                 "journal": "Journal", "date": "2026"}
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "data"
            data.mkdir()
            (data / "papers_full.json").write_text(json.dumps([paper]))
            with patch.object(run_experiment, "ROOT", root), \
                 patch.object(run_experiment, "DATA_DIR", data), \
                 patch.object(run_experiment, "analyze_paper", return_value={"finding": "New finding"}), \
                 patch.object(run_experiment, "generate_hypotheses", return_value=[{"drug": "Example"}]), \
                 patch.object(run_experiment.time, "sleep"):
                run_experiment.run()
            # Each run writes into its own directory under data/runs, so a
            # published copy is never replaced in place.
            runs = sorted((data / "runs").iterdir())
            self.assertEqual(len(runs), 1)
            self.assertIn("New finding", (runs[0] / "experiment_001_report.md").read_text())
            self.assertEqual(json.loads((runs[0] / "experiment_001_results.json").read_text())["papers_count"], 1)

    def test_empty_corpus_preserves_published_artifacts(self):
        self._assert_failed_rerun_preserves_artifacts([])

    def test_all_analysis_calls_fail_preserves_published_artifacts(self):
        paper = {"pmid": "12345678", "title": "Prior paper", "abstract": "Evidence",
                 "journal": "Journal", "date": "2026"}
        self._assert_failed_rerun_preserves_artifacts([paper])

    def test_failed_hypothesis_generation_preserves_published_artifacts(self):
        paper = {"pmid": "12345678", "title": "Prior paper", "abstract": "Evidence",
                 "journal": "Journal", "date": "2026"}
        self._assert_failed_rerun_preserves_artifacts(
            [paper], analysis={"finding": "Supported finding"},
            hypotheses=[{"error": "model offline"}])

    def _assert_failed_rerun_preserves_artifacts(self, papers, analysis=None, hypotheses=None):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "data"
            data.mkdir()
            (data / "papers_full.json").write_text(json.dumps(papers))
            report = data / "experiment_001_report.md"
            results = data / "experiment_001_results.json"
            report.write_text("Reviewed report")
            results.write_text('{"reviewed": true}')

            with patch.object(run_experiment, "ROOT", root), \
                 patch.object(run_experiment, "DATA_DIR", data), \
                 patch.object(run_experiment, "analyze_paper", return_value=analysis or {"error": "model offline", "finding": "Analysis failed"}), \
                 patch.object(run_experiment, "generate_hypotheses", return_value=hypotheses), \
                 patch.object(run_experiment.time, "sleep"):
                # A run now writes into its own new directory under data/runs,
                # so a failed rerun records the failure instead of raising and
                # can never overwrite the published copy.
                try:
                    status = run_experiment.run()
                except (RuntimeError, ValueError):
                    status = 1
                self.assertEqual(status, 1)

            self.assertEqual(report.read_text(), "Reviewed report")
            self.assertEqual(results.read_text(), '{"reviewed": true}')


if __name__ == "__main__":
    unittest.main()
