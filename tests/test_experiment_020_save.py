"""A failed EXP-020 rerun must retain the last published research artifacts."""

import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import run_experiment_20_ferroptosis_iron_chelation as exp20


class Experiment20SaveTests(unittest.TestCase):
    def test_failed_results_serialization_preserves_both_prior_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            results = data / "experiment_020_ferroptosis_iron_chelation_results.json"
            report = data / "experiment_020_ferroptosis_iron_chelation_report.md"
            results.write_text('{"published": true}', encoding="utf-8")
            report.write_text("prior report", encoding="utf-8")
            previous_cwd = Path.cwd()
            os.chdir(root)
            try:
                def interrupted_dump(value, handle, **kwargs):
                    handle.write("partial")
                    raise OSError("disk full")

                with patch.dict(sys.modules, {"llm": types.SimpleNamespace(get_llm_response=lambda _: "{}")}), \
                     patch.object(exp20, "fetch_pubmed_papers", return_value=[{"pmid": "1234"}]), \
                     patch.object(exp20, "analyze_paper", return_value={"relevance_score": 75}), \
                     patch.object(exp20, "synthesize_results", return_value={"updated_score": 65}), \
                     patch.object(exp20.json, "dump", side_effect=interrupted_dump):
                    with self.assertRaisesRegex(OSError, "disk full"):
                        exp20.run_experiment()
            finally:
                os.chdir(previous_cwd)

            self.assertEqual(results.read_text(encoding="utf-8"), '{"published": true}')
            self.assertEqual(report.read_text(encoding="utf-8"), "prior report")


if __name__ == "__main__":
    unittest.main()
