"""The daily preprint scan fetches only since its last run (CI minutes)."""
import sys
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
from agents import preprint_scout  # noqa: E402

TODAY = date(2026, 12, 7)


class IncrementalWindowTests(unittest.TestCase):
    def test_full_window_without_flag(self):
        self.assertEqual(preprint_scout.window_start(TODAY, 30, "2026-12-06T08:10:00"), date(2026, 11, 7))

    def test_daily_run_overlaps_two_days(self):
        self.assertEqual(preprint_scout.window_start(TODAY, 30, "2026-12-06T08:10:00", True), date(2026, 12, 4))

    def test_missed_runs_are_covered_up_to_the_cap(self):
        self.assertEqual(preprint_scout.window_start(TODAY, 30, "2026-12-01T08:00:00", True), date(2026, 11, 29))
        self.assertEqual(preprint_scout.window_start(TODAY, 30, "2026-09-01T08:00:00", True), date(2026, 11, 7))

    def test_no_or_bad_last_run_uses_full_window(self):
        for last in (None, "", "not a date"):
            self.assertEqual(preprint_scout.window_start(TODAY, 30, last, True), date(2026, 11, 7))

    def test_run_queries_the_incremental_window_and_keeps_old_preprints(self):
        old = {"doi": "10.1/old", "title": "Old huntingtin preprint", "version": 1}
        state = {"preprints": {"10.1/old": old}, "last_run": "2026-12-06T08:10:00"}
        urls, saved = [], []

        class Resp:
            status_code = 200
            def json(self): return {"messages": [{"status": "ok", "total": 0, "count": 0}], "collection": []}

        def fake_get(url, timeout):
            urls.append(url)
            return Resp()

        class FixedDate(preprint_scout.datetime):
            @classmethod
            def now(cls, tz=None): return cls(2026, 12, 7, 8, 0)

        with patch.object(preprint_scout, "load_preprints", return_value=state), \
             patch.object(preprint_scout, "load_corpus_titles", return_value=set()), \
             patch.object(preprint_scout, "save_preprints", saved.append), \
             patch.object(preprint_scout.time, "sleep", lambda _: None), \
             patch.object(preprint_scout, "datetime", FixedDate), \
             patch.object(preprint_scout.requests, "get", fake_get):
            preprint_scout.run(days=30, incremental=True)
        self.assertTrue(urls)
        self.assertTrue(all("/2026-12-04/2026-12-07/" in u for u in urls), urls)
        self.assertIn("10.1/old", saved[-1]["preprints"])


if __name__ == "__main__":
    unittest.main()
