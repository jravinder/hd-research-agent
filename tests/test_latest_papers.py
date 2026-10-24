"""Publication recency must not invent date precision or ingestion freshness."""

import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import chat_tools as ct


class FixedClock(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 10, 24, 12, tzinfo=timezone.utc)


class LatestPapersTests(unittest.TestCase):
    def query(self, dates, **kwargs):
        papers = {str(i): {"title": f"Paper {i}", "pub_date": date,
                          "abstract": "Saved abstract"}
                  for i, date in enumerate(dates, 1)}
        with patch.object(ct, "_load", return_value={"papers": papers}), \
                patch.object(ct, "datetime", FixedClock):
            return ct.get_latest_papers(**kwargs)

    def test_iso_day_is_comparable_and_retains_original_precision(self):
        result = self.query(["2026-10-20"])
        self.assertEqual(result["papers"][0]["publication_date"], "2026-10-20")
        self.assertEqual(result["papers"][0]["date_precision"], "day")
        self.assertEqual(result["papers"][0]["recency"], "within_window")

    def test_months_sort_newest_first_not_insertion_order(self):
        result = self.query(["2026 Mar", "2026 Sep", "2026 Oct"], days=90)
        self.assertEqual([p["pmid"] for p in result["papers"]], ["3", "2"])
        self.assertEqual(result["papers"][0]["date_precision"], "month")
        self.assertEqual(result["papers"][0]["recency"], "overlaps_window")
        self.assertEqual(result["papers"][1]["recency"], "within_window")

    def test_partial_date_overlaps_are_explicit_not_confirmed_recent(self):
        result = self.query(["2026 Sep", "2026", "2025"])
        self.assertEqual(result["count"], 2)
        self.assertTrue(all(p["recency"] == "overlaps_window" for p in result["papers"]))
        self.assertIn("publication", result["date_basis"])
        self.assertIn("ingestion", result["note"])

    def test_unknown_malformed_and_future_are_not_backfilled(self):
        result = self.query(["", "not a date", "2026 Feb 30", "2026 Nov", "2027",
                             "2026-10-25", "2026-10-20"])
        self.assertEqual([p["pmid"] for p in result["papers"]], ["7"])
        self.assertEqual(result["unknown_date_count"], 3)
        self.assertEqual(result["future_date_count"], 3)

    def test_utc_offset_and_naive_timestamp_normalization(self):
        result = self.query(["2026-10-24T14:00:00+03:00", "2026-10-24T11:30:00",
                             "2026-10-24T13:00:00Z"])
        self.assertEqual([p["pmid"] for p in result["papers"]], ["2", "1"])
        self.assertEqual(result["future_date_count"], 1)

    def test_boundary_day_is_uncertain_but_exact_cutoff_is_included(self):
        result = self.query(["2026-09-24", "2026-09-24T12:00:00Z",
                             "2026-09-24T11:59:59Z"])
        by_id = {p["pmid"]: p for p in result["papers"]}
        self.assertEqual(set(by_id), {"1", "2"})
        self.assertEqual(by_id["1"]["recency"], "overlaps_window")
        self.assertEqual(by_id["2"]["recency"], "within_window")

    def test_pubmed_named_month_and_numeric_month(self):
        result = self.query(["2026 Oct 20", "2026 October 21", "2026-10", "2026-02-29", "2026 10"])
        self.assertEqual(result["count"], 4)
        self.assertEqual(result["unknown_date_count"], 1)

    def test_limit_and_days_are_bounded(self):
        dates = ["2026 Oct 20"] * 30
        self.assertEqual(self.query(dates, limit=-4)["count"], 1)
        self.assertEqual(self.query(dates, limit=1000)["count"], 20)
        self.assertEqual(self.query(dates, days=-1)["days"], 1)

    def test_empty_corpus_is_explicit(self):
        result = self.query([])
        self.assertEqual(result["papers"], [])
        self.assertEqual(result["unknown_date_count"], 0)

    def test_window_is_visible_before_results_in_model_payload(self):
        result = self.query(["2026 Oct"])
        self.assertEqual(result["as_of"], "2026-10-24T12:00:00+00:00")
        self.assertEqual(result["window_start"], "2026-09-24T12:00:00+00:00")
        self.assertLess(list(result).index("note"), list(result).index("papers"))

    def test_leap_and_year_rollover_intervals(self):
        start, end, precision = ct._publication_interval("2024 Feb")
        self.assertEqual((end.day, precision), (29, "month"))
        self.assertEqual(ct._publication_interval("2026 Dec")[1].isoformat(),
                         "2026-12-31T23:59:59.999999+00:00")
        self.assertEqual(ct._publication_interval("2026")[1].month, 12)
        self.assertIsNone(ct._publication_interval("2026 Spring"))
        self.assertIsNone(ct._publication_interval("2026 Sep-Oct"))

    def test_unpadded_numeric_month_matches_padded_month(self):
        self.assertEqual(ct._publication_interval("2026 3"),
                         ct._publication_interval("2026 03"))

    def test_model_truncation_keeps_recency_before_any_paper_identity(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        from api.chat import _format_tool_result_for_model
        papers = {str(i): {"date": "2026 Oct", "title": "T" * 200,
                          "abstract": "A" * 300} for i in range(20)}
        with patch.object(ct, "_load", return_value={"papers": papers}), \
                patch.object(ct, "datetime", FixedClock):
            result = ct.get_latest_papers(limit=20)
        payload = _format_tool_result_for_model("get_latest_papers", {}, result)
        self.assertIn("truncated", payload)
        self.assertIn("not confirmed recent", payload)
        self.assertGreaterEqual(payload.count('"recency":"overlaps_window"'),
                                payload.count('"pmid":'))


if __name__ == "__main__":
    unittest.main()
