"""Concurrent preprint scans must not erase each other's discoveries."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import preprint_scout


class PreprintConcurrentSaveTests(unittest.TestCase):
    def test_stale_scan_keeps_newer_discoveries_and_versions(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "preprints.json"
            original = {"preprints": {"existing": {"version": 1, "title": "Old"}},
                        "last_run": "2026-01-01T00:00:00", "total_preprints": 1}
            path.write_text(json.dumps(original))
            with patch.object(preprint_scout, "PREPRINTS_FILE", path):
                first = preprint_scout.load_preprints()
                stale = preprint_scout.load_preprints()
                first["preprints"]["existing"] = {"version": 2, "title": "Updated"}
                first["preprints"]["first"] = {"version": 1, "title": "First scan"}
                first["last_run"] = "2026-01-03T00:00:00"
                preprint_scout.save_preprints(first)

                stale["preprints"]["second"] = {"version": 1, "title": "Second scan"}
                stale["last_run"] = "2026-01-02T00:00:00"
                preprint_scout.save_preprints(stale)

            saved = json.loads(path.read_text())
            self.assertEqual(set(saved["preprints"]), {"existing", "first", "second"})
            self.assertEqual(saved["preprints"]["existing"]["version"], 2)
            self.assertEqual(saved["last_run"], "2026-01-03T00:00:00")
            self.assertEqual(saved["total_preprints"], 3)


if __name__ == "__main__":
    unittest.main()
