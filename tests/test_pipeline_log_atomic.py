"""Pipeline history survives failed writes from either producer."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from agents import paper_scout, run_all


class PipelineLogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "pipeline_log.json"
        self.original = [{"timestamp": "2026-01-01", "results": {"Paper Scout": "ok"}}]
        self.path.write_text(json.dumps(self.original))

    def append_from_scout(self):
        with patch.object(paper_scout, "PIPELINE_LOG", self.path):
            paper_scout.append_pipeline_log({"last_run": "2026-01-02"}, 1, 0, True)

    def append_from_runner(self):
        with patch.object(run_all, "RUN_LOG", self.path):
            run_all.save_run_log({"Paper Scout": True}, 1, 0, 0)

    def test_failed_replace_preserves_history_for_both_writers(self):
        for append in (self.append_from_scout, self.append_from_runner):
            with self.subTest(append=append.__name__):
                before = self.path.read_bytes()
                with patch("data_store.os.replace", side_effect=OSError("simulated write failure")):
                    with self.assertRaises(OSError):
                        append()
                self.assertEqual(self.path.read_bytes(), before)
                self.assertEqual(list(self.path.parent.glob(".data-*.json")), [])

    def test_both_writers_append_to_same_history(self):
        self.append_from_scout()
        self.append_from_runner()
        log = json.loads(self.path.read_text())
        self.assertEqual(len(log), 3)
        self.assertEqual(log[0], self.original[0])
        self.assertEqual(log[1]["mode"], "discover_only")
        self.assertEqual(log[2]["new_papers_found"], 1)

    def test_corrupt_history_is_not_silently_reset(self):
        self.path.write_text("not-json")
        for append in (self.append_from_scout, self.append_from_runner):
            with self.subTest(append=append.__name__):
                with self.assertRaises((ValueError, json.JSONDecodeError)):
                    append()
                self.assertEqual(self.path.read_text(), "not-json")


if __name__ == "__main__":
    unittest.main()
