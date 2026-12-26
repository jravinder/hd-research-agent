"""Keep the last published EXP-018 run when a rerun cannot complete."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import run_experiment_18_glp1r_neurodegeneration as experiment


class Experiment018ArtifactSafetyTests(unittest.TestCase):
    def test_failed_literature_sweep_preserves_published_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            results = output / "experiment_018_glp1r_neurodegeneration_results.json"
            report = output / "experiment_018_glp1r_neurodegeneration_report.md"
            results.write_text('{"previous": true}')
            report.write_text("previous report")
            with (patch.object(experiment, "OUTPUT_DIR", output),
                  patch.object(experiment, "search_pubmed", side_effect=OSError("offline")),
                  patch.object(experiment.time, "sleep"),
                  patch.object(experiment, "ask_llm", return_value="empty synthesis")):
                with self.assertRaises(RuntimeError):
                    experiment.run_experiment()
            self.assertEqual(results.read_text(), '{"previous": true}')
            self.assertEqual(report.read_text(), "previous report")


if __name__ == "__main__":
    unittest.main()
