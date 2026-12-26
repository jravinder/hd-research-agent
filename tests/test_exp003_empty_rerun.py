"""A source outage must not erase the reviewed EXP-003 artifacts."""

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("exp003_original", ROOT / "src" / "run_experiment_3.py")
exp003 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exp003)


class Exp003EmptyRerunTests(unittest.TestCase):
    def test_no_full_text_preserves_previous_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            data.mkdir()
            (data / "corpus.json").write_text(json.dumps({"papers": {"123": {"title": "Paper"}}}))
            results = data / "experiment_003_results.json"
            report = data / "experiment_003_report.md"
            results.write_text('{"reviewed": true}\n')
            report.write_text("Previous reviewed report\n")

            with patch.object(exp003, "ROOT", root), \
                 patch.object(exp003, "DATA_DIR", data), \
                 patch.object(exp003, "get_pmc_ids", return_value={}), \
                 patch.object(exp003, "synthesize_across_papers", return_value={}):
                with self.assertRaisesRegex(RuntimeError, "No full-text papers"):
                    exp003.run()

            self.assertEqual(results.read_text(), '{"reviewed": true}\n')
            self.assertEqual(report.read_text(), "Previous reviewed report\n")


if __name__ == "__main__":
    unittest.main()
