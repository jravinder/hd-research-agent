"""EXP-004 reruns must preserve published artifacts if saving fails."""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import run_experiment_4_somatic_cag as exp4


class Experiment4ArtifactSafetyTests(unittest.TestCase):
    def test_failed_serialization_preserves_previous_results_and_report(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory) / "data"
            data_dir.mkdir()
            results_path = data_dir / "experiment_004_somatic_cag_results.json"
            report_path = data_dir / "experiment_004_somatic_cag_report.md"
            results_path.write_text('{"previous": true}\n')
            report_path.write_text("previous report\n")

            def fail_dump(value, stream, **kwargs):
                stream.write("partial")
                raise OSError("simulated serialization failure")

            with patch.object(exp4, "ROOT", Path(directory)), \
                 patch.object(exp4, "DATA_DIR", data_dir), \
                 patch.object(exp4, "SEARCH_QUERIES", ["somatic CAG expansion"]), \
                 patch.object(exp4, "search_pubmed", return_value=["123"]), \
                 patch.object(exp4, "fetch_paper_metadata",
                              return_value={"123": {"pmid": "123", "title": "HD paper",
                                                    "abstract": "Measured CAG expansion."}}), \
                 patch.object(exp4, "get_pmc_ids", return_value={}), \
                 patch.object(exp4, "analyze_abstract_somatic",
                              return_value={"relevance_score": 8, "main_finding": "Finding"}), \
                 patch.object(exp4, "synthesize_drug_screen",
                              return_value={"top_findings": ["Finding"]}), \
                 patch.object(exp4.time, "sleep"), \
                 patch.object(exp4.json, "dump", side_effect=fail_dump), \
                 contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaises(OSError):
                    exp4.run()

            self.assertEqual(results_path.read_text(), '{"previous": true}\n')
            self.assertEqual(report_path.read_text(), "previous report\n")
            self.assertEqual(sorted(path.name for path in data_dir.iterdir()),
                             sorted([results_path.name, report_path.name]))


if __name__ == "__main__":
    unittest.main()
