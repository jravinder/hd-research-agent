"""A failed PubMed rerun must not replace reviewed EXP-012 artifacts."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import run_experiment_12_kynurenine_pathway as experiment


class Experiment12EmptyEvidenceTests(unittest.TestCase):
    def test_pubmed_outage_preserves_previous_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            data_dir = Path(directory)
            results = data_dir / "experiment_012_kynurenine_results.json"
            report = data_dir / "experiment_012_kynurenine_report.md"
            results.write_text('{"reviewed": true}')
            report.write_text("Reviewed report")

            with (
                patch.object(experiment, "DATA_DIR", data_dir),
                patch.object(experiment, "SEARCH_QUERIES", ["test query"]),
                patch.object(experiment, "search_pubmed", side_effect=RuntimeError("PubMed unavailable")),
                patch.object(experiment.time, "sleep"),
                patch.object(experiment, "generate_hypotheses") as generate,
            ):
                with self.assertRaisesRegex(RuntimeError, "no papers"):
                    experiment.main()

            self.assertEqual(results.read_text(), '{"reviewed": true}')
            self.assertEqual(report.read_text(), "Reviewed report")
            generate.assert_not_called()


if __name__ == "__main__":
    unittest.main()
