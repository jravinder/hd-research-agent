"""EXP-020 must not publish a replacement report without paper evidence."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import run_experiment_20_ferroptosis_iron_chelation as experiment


class EmptyEvidenceTests(unittest.TestCase):
    def test_failed_pubmed_fetch_preserves_prior_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "data"
            data.mkdir()
            results = data / "experiment_020_ferroptosis_iron_chelation_results.json"
            report = data / "experiment_020_ferroptosis_iron_chelation_report.md"
            results.write_text('{"previous": true}')
            report.write_text("Previously reviewed report")

            fake_llm = type(sys)("llm")
            fake_llm.get_llm_response = lambda prompt: self.fail("LLM must not run without papers")
            old_cwd = os.getcwd()
            try:
                os.chdir(directory)
                with patch.dict(sys.modules, {"llm": fake_llm}), patch.object(
                    experiment, "fetch_pubmed_papers", return_value=[]
                ):
                    with self.assertRaisesRegex(RuntimeError, "no papers"):
                        experiment.run_experiment()
            finally:
                os.chdir(old_cwd)

            self.assertEqual(results.read_text(), '{"previous": true}')
            self.assertEqual(report.read_text(), "Previously reviewed report")


if __name__ == "__main__":
    unittest.main()
