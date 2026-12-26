"""EXP-007 must preserve prior published artifacts when a rerun fails."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import run_experiment_7_lipid_proteostasis as exp


class ArtifactSafetyTest(unittest.TestCase):
    def _run_with_existing_artifacts(self, report_effect="new report", dump_effect=None):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            results = data_dir / "experiment_007_lipid_proteostasis_results.json"
            report = data_dir / "experiment_007_lipid_proteostasis_report.md"
            results.write_bytes(b'{"previous": true}\n')
            report.write_bytes(b"previous report\n")

            with patch.object(exp, "DATA_DIR", data_dir), \
                 patch.object(exp, "SEARCH_QUERIES", ["lipid proteostasis"]), \
                 patch.object(exp, "search_pubmed", return_value=["123"]), \
                 patch.object(exp, "fetch_abstracts",
                              return_value=[{"pmid": "123", "title": "HD paper",
                                             "abstract": "Measured lipid clearance."}]), \
                 patch.object(exp, "get_pmc_ids", return_value={}), \
                 patch.object(exp, "analyze_paper_lipid_proteostasis",
                              return_value={"relevance_score": 8, "main_finding": "Finding"}), \
                 patch.object(exp, "synthesize_cascade",
                              return_value={"cascade_verdict": "supported"}), \
                 patch.object(exp.time, "sleep"), \
                 contextlib.redirect_stdout(io.StringIO()):
                error = None
                try:
                    with patch.object(exp, "generate_report", return_value=report_effect) as report_mock:
                        if isinstance(report_effect, Exception):
                            report_mock.side_effect = report_effect
                        if dump_effect is None:
                            exp.run()
                        else:
                            with patch.object(exp.json, "dump", side_effect=dump_effect):
                                exp.run()
                except (OSError, RuntimeError) as exc:
                    error = exc

            return (results.read_bytes(), report.read_bytes(),
                    list(data_dir.glob(".exp007-*")), error)

    def test_report_failure_preserves_previous_results_and_report(self):
        results, report, staged, error = self._run_with_existing_artifacts(RuntimeError("report failed"))
        self.assertIsInstance(error, RuntimeError)
        self.assertEqual(results, b'{"previous": true}\n')
        self.assertEqual(report, b"previous report\n")
        self.assertEqual(staged, [])

    def test_partial_json_write_preserves_previous_artifacts(self):
        def partial_dump(value, handle, **kwargs):
            handle.write("partial")
            raise OSError("disk full")

        results, report, staged, error = self._run_with_existing_artifacts(dump_effect=partial_dump)
        self.assertIsInstance(error, OSError)
        self.assertEqual(results, b'{"previous": true}\n')
        self.assertEqual(report, b"previous report\n")
        self.assertEqual(staged, [])

    def test_success_replaces_both_artifacts(self):
        results, report, staged, error = self._run_with_existing_artifacts()
        self.assertIsNone(error)
        self.assertIn(b'"experiment_id": "EXP-007-LIPID-PROTEOSTASIS"', results)
        self.assertEqual(report, b"new report")
        self.assertEqual(staged, [])


if __name__ == "__main__":
    unittest.main()
