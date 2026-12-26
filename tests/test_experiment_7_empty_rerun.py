"""Preserve reviewed EXP-007 artifacts when a rerun has no usable evidence."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import run_experiment_7_lipid_proteostasis as exp7


class Experiment7EmptyRerunTests(unittest.TestCase):
    def test_empty_pubmed_response_preserves_prior_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            results = data_dir / "experiment_007_lipid_proteostasis_results.json"
            report = data_dir / "experiment_007_lipid_proteostasis_report.md"
            results.write_text('{"reviewed": true}')
            report.write_text("Reviewed research report")

            with patch.object(exp7, "DATA_DIR", data_dir), \
                 patch.object(exp7, "SEARCH_QUERIES", ["HD lipid"]), \
                 patch.object(exp7, "search_pubmed", return_value=[]), \
                 patch.object(exp7, "get_pmc_ids", return_value={}), \
                 patch.object(exp7.time, "sleep"), \
                 patch.object(exp7, "synthesize_cascade", return_value={}) as synthesize:
                with self.assertRaisesRegex(RuntimeError, "no papers were analyzed"):
                    exp7.run()

            synthesize.assert_not_called()
            self.assertEqual(results.read_text(), '{"reviewed": true}')
            self.assertEqual(report.read_text(), "Reviewed research report")


if __name__ == "__main__":
    unittest.main()
