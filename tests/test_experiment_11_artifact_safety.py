"""EXP-011 must preserve its published artifacts when a rerun fails."""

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
from src import run_experiment_11_protac_clinical_pipeline as exp


class ArtifactSafetyTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.data = Path(self.tmp.name)
        self.results = self.data / "experiment_011_protac_pipeline_results.json"
        self.report = self.data / "experiment_011_protac_pipeline_report.md"
        self.results.write_text('{"old": true}')
        self.report.write_text("Old report")
        patches = (
            patch.object(exp, "DATA_DIR", self.data),
            patch.object(exp, "SEARCH_QUERIES", []),
            patch.object(exp, "ANCHOR_PMIDS", []),
            patch.object(exp, "fetch_abstracts", return_value=[]),
            patch.object(exp, "synthesize_hypotheses", return_value={}),
        )
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def assert_old_artifacts(self):
        self.assertEqual(self.results.read_text(), '{"old": true}')
        self.assertEqual(self.report.read_text(), "Old report")

    def test_report_generation_failure_preserves_both_artifacts(self):
        with patch.object(exp, "_write_report", side_effect=RuntimeError("report failed")):
            with self.assertRaisesRegex(RuntimeError, "report failed"):
                exp.run_experiment()
        self.assert_old_artifacts()

    def test_partial_json_serialization_preserves_both_artifacts(self):
        def fail_after_partial_write(value, handle, **kwargs):
            handle.write("partial")
            raise OSError("disk full")

        with patch.object(exp, "_write_report", return_value="New report"), \
             patch.object(exp.json, "dump", side_effect=fail_after_partial_write):
            with self.assertRaisesRegex(OSError, "disk full"):
                exp.run_experiment()
        self.assert_old_artifacts()
        self.assertEqual(sorted(p.name for p in self.data.iterdir()),
                         sorted((self.results.name, self.report.name)))

    def test_success_replaces_both_artifacts(self):
        with patch.object(exp, "_write_report", return_value="New report"):
            exp.run_experiment()
        self.assertEqual(json.loads(self.results.read_text())["experiment_id"], exp.EXP_ID)
        self.assertEqual(self.report.read_text(), "New report")


if __name__ == "__main__":
    unittest.main()
