"""EXP-021 must preserve its published research when retrieval fails."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import run_experiment_21_cgas_sting_innate_immunity as experiment


class Experiment21RunnerTests(unittest.TestCase):
    def test_empty_pubmed_run_preserves_published_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "data"
            data.mkdir()
            results = data / "experiment_021_cgas_sting_innate_immunity_results.json"
            report = data / "experiment_021_cgas_sting_innate_immunity_report.md"
            results.write_text('{"reviewed": true}', encoding="utf-8")
            report.write_text("Reviewed report", encoding="utf-8")
            previous = Path.cwd()
            try:
                os.chdir(directory)
                with patch.object(experiment, "fetch_pubmed_papers", return_value=[]), \
                     patch("llm.get_llm_response") as llm:
                    with self.assertRaisesRegex(RuntimeError, "No papers"):
                        experiment.run_experiment()
                    llm.assert_not_called()
            finally:
                os.chdir(previous)

            self.assertEqual(results.read_text(encoding="utf-8"), '{"reviewed": true}')
            self.assertEqual(report.read_text(encoding="utf-8"), "Reviewed report")


if __name__ == "__main__":
    unittest.main()
