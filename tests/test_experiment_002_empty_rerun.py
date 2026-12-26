"""An unavailable PMC lookup must not erase published EXP-002 research."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("experiment_002", ROOT / "src/run_experiment_2.py")
experiment = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(experiment)


class Experiment002EmptyRerunTests(unittest.TestCase):
    def test_empty_pmc_lookup_preserves_published_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            (data / "corpus.json").write_text(json.dumps({"papers": {"12345": {"title": "HD paper"}}}))
            results = data / "experiment_002_results.json"
            report = data / "experiment_002_report.md"
            results.write_text('{"published": true}\n')
            report.write_text("# Published report\n")

            with patch.object(experiment, "ROOT", root), \
                 patch.object(experiment, "DATA_DIR", data), \
                 patch.object(experiment, "get_pmc_ids", return_value={}), \
                 patch.object(experiment, "synthesize_across_papers", return_value={"error": "no papers"}):
                with self.assertRaisesRegex(RuntimeError, "No full-text papers"):
                    experiment.run()

            self.assertEqual(results.read_text(), '{"published": true}\n')
            self.assertEqual(report.read_text(), "# Published report\n")


if __name__ == "__main__":
    unittest.main()
