"""EXP-016 must preserve reviewed artifacts when a rerun has no evidence."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import run_experiment_16_mitochondrial_membrane as runner


class Experiment16PublicationTests(unittest.TestCase):
    def test_empty_retrieval_preserves_previous_publication(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            results = output / "experiment_016_mitochondrial_membrane_results.json"
            report = output / "experiment_016_mitochondrial_membrane_report.md"
            results.write_text('{"reviewed": true}', encoding="utf-8")
            report.write_text("Reviewed report", encoding="utf-8")

            with (patch.object(runner, "OUTPUT_DIR", output),
                  patch.object(runner, "search_pubmed", return_value=[]),
                  patch.object(runner, "ask_llm", return_value="{}") as model):
                with self.assertRaises(ValueError):
                    runner.run_experiment()

            model.assert_not_called()
            self.assertEqual(results.read_text(encoding="utf-8"), '{"reviewed": true}')
            self.assertEqual(report.read_text(encoding="utf-8"), "Reviewed report")


if __name__ == "__main__":
    unittest.main()
