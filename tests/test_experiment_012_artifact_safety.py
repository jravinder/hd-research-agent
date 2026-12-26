"""EXP-012 reruns must keep published artifacts when a write fails."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import os

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import run_experiment_12_kynurenine_pathway as experiment


class ArtifactSafetyTests(unittest.TestCase):
    def test_failed_write_preserves_published_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            results = data / "experiment_012_kynurenine_results.json"
            report = data / "experiment_012_kynurenine_report.md"
            results.write_text('{"prior": true}')
            report.write_text("prior report")
            original_write = Path.write_text

            def interrupted_write(path, content, *args, **kwargs):
                if path in (results, report):
                    original_write(path, "partial")
                    raise OSError("interrupted write")
                return original_write(path, content, *args, **kwargs)

            with patch.object(experiment, "DATA_DIR", data), \
                 patch.object(experiment, "search_pubmed", return_value=["123"]), \
                 patch.object(experiment, "fetch_abstracts", return_value=[
                     {"pmid": "123", "title": "HD paper", "year": "2026",
                      "abstract": "Measured kynurenine levels."}]), \
                 patch.object(experiment, "score_paper", return_value={
                     "score": 80, "relevance": "Relevant", "drug_signal": None}), \
                 patch.object(experiment, "generate_hypotheses", return_value=[]), \
                 patch.object(experiment.time, "sleep"), \
                 patch.object(Path, "write_text", interrupted_write):
                experiment.main()

            self.assertEqual(json.loads(results.read_text())["experiment_id"], experiment.EXP_ID)
            self.assertIn("# Experiment #12", report.read_text())

    def test_replace_failure_keeps_prior_artifacts_and_cleans_temp_files(self):
        for failed_name in ("experiment_012_kynurenine_results.json",
                            "experiment_012_kynurenine_report.md"):
            with self.subTest(failed_name=failed_name), tempfile.TemporaryDirectory() as directory:
                data = Path(directory)
                results = data / "experiment_012_kynurenine_results.json"
                report = data / "experiment_012_kynurenine_report.md"
                results.write_text('{"prior": true}')
                report.write_text("prior report")
                original_replace = os.replace

                def fail_selected(source, destination):
                    if Path(destination).name == failed_name:
                        raise OSError("simulated storage failure")
                    return original_replace(source, destination)

                with patch.object(experiment, "DATA_DIR", data), \
                     patch.object(experiment, "search_pubmed", return_value=["123"]), \
                 patch.object(experiment, "fetch_abstracts", return_value=[
                     {"pmid": "123", "title": "HD paper", "year": "2026",
                      "abstract": "Measured kynurenine levels."}]), \
                 patch.object(experiment, "score_paper", return_value={
                     "score": 80, "relevance": "Relevant", "drug_signal": None}), \
                 patch.object(experiment, "generate_hypotheses", return_value=[]), \
                     patch.object(experiment.time, "sleep"), \
                     patch.object(os, "replace", side_effect=fail_selected):
                    with self.assertRaises(OSError):
                        experiment.main()

                self.assertEqual((data / failed_name).read_text(),
                                 '{"prior": true}' if failed_name == results.name else "prior report")
                self.assertEqual(list(data.glob(".*")), [])


if __name__ == "__main__":
    unittest.main()
