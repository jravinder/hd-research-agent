"""EXP-022 must not replace research artifacts when PubMed supplies no evidence."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import run_experiment_22_adenosine_a2a_msnprotection as experiment


class EmptyEvidenceTests(unittest.TestCase):
    def test_pubmed_outage_preserves_previous_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "report.md"
            results = Path(directory) / "results.json"
            report.write_text("reviewed report", encoding="utf-8")
            results.write_text('{"reviewed": true}', encoding="utf-8")

            with patch.object(experiment, "OUTPUT_REPORT", report), \
                    patch.object(experiment, "OUTPUT_RESULTS", results), \
                    patch.object(experiment.PubMedFetcher, "fetch_papers", side_effect=OSError("PubMed unavailable")), \
                    patch.object(experiment, "get_llm_client") as client:
                client.return_value.chat.return_value = "Unsupported synthesis"
                with self.assertRaisesRegex(RuntimeError, "no papers"):
                    experiment.run_experiment()
                client.return_value.chat.assert_not_called()

            self.assertEqual(report.read_text(encoding="utf-8"), "reviewed report")
            self.assertEqual(results.read_text(encoding="utf-8"), '{"reviewed": true}')


if __name__ == "__main__":
    unittest.main()
