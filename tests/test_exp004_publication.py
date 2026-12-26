"""Failed EXP-004 research must preserve the last reviewed artifacts."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import run_experiment_4_somatic_cag as exp


class Exp004PublicationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.data = self.root / "data"
        self.data.mkdir()
        self.results = self.data / "experiment_004_somatic_cag_results.json"
        self.report = self.data / "experiment_004_somatic_cag_report.md"
        self.results.write_text('{"reviewed": true}')
        self.report.write_text("Reviewed report")
        for name, value in (("ROOT", self.root), ("DATA_DIR", self.data)):
            patcher = patch.object(exp, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        patcher = patch.object(exp.time, "sleep")
        patcher.start()
        self.addCleanup(patcher.stop)

    def assert_prior_artifacts_survive(self):
        self.assertEqual(self.results.read_text(), '{"reviewed": true}')
        self.assertEqual(self.report.read_text(), "Reviewed report")

    def test_empty_source_does_not_replace_reviewed_run(self):
        with patch.object(exp, "search_pubmed", return_value=[]), patch.object(
            exp, "fetch_paper_metadata", return_value={}
        ), patch.object(exp, "get_pmc_ids", return_value={}), patch.object(
            exp, "synthesize_drug_screen", return_value={}
        ) as synthesize:
            with self.assertRaisesRegex(RuntimeError, "no successful paper analyses"):
                exp.run()
        synthesize.assert_not_called()
        self.assert_prior_artifacts_survive()

    def test_failed_paper_analysis_does_not_replace_reviewed_run(self):
        metadata = {"1": {"title": "Somatic CAG repeat", "abstract": "DNA repair"}}
        with patch.object(exp, "search_pubmed", return_value=["1"]), patch.object(
            exp, "fetch_paper_metadata", return_value=metadata
        ), patch.object(exp, "get_pmc_ids", return_value={}), patch.object(
            exp, "analyze_abstract_somatic", return_value={"error": "model unavailable"}
        ), patch.object(exp, "synthesize_drug_screen") as synthesize:
            with self.assertRaisesRegex(RuntimeError, "no successful paper analyses"):
                exp.run()
        synthesize.assert_not_called()
        self.assert_prior_artifacts_survive()

    def test_failed_synthesis_does_not_replace_reviewed_run(self):
        metadata = {"1": {"title": "Somatic CAG repeat", "abstract": "DNA repair"}}
        with patch.object(exp, "search_pubmed", return_value=["1"]), patch.object(
            exp, "fetch_paper_metadata", return_value=metadata
        ), patch.object(exp, "get_pmc_ids", return_value={}), patch.object(
            exp, "analyze_abstract_somatic", return_value={"main_finding": "finding"}
        ), patch.object(exp, "synthesize_drug_screen", return_value={"error": "model unavailable"}):
            with self.assertRaisesRegex(RuntimeError, "synthesis failed"):
                exp.run()
        self.assert_prior_artifacts_survive()


if __name__ == "__main__":
    unittest.main()
