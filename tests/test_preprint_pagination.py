"""A partial preprint scan must not be recorded as a completed scan."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "agents"))
import preprint_scout  # noqa: E402


class Response:
    status_code = 200

    def __init__(self, payload):
        self.payload = payload

    def json(self):
        return self.payload


class PreprintPaginationTests(unittest.TestCase):
    def test_empty_page_before_reported_total_is_incomplete(self):
        pages = [
            Response({"collection": [{"doi": "10.1/one"}],
                      "messages": [{"count": 1, "total": 3}]}),
            Response({"collection": [], "messages": [{"count": 0, "total": 3}]}),
        ]
        with patch.object(preprint_scout.requests, "get", side_effect=pages), \
             patch.object(preprint_scout.time, "sleep"):
            with self.assertRaisesRegex(RuntimeError, "incomplete"):
                list(preprint_scout.fetch_server_window("biorxiv", "2026-11-01", "2026-11-25"))

    def test_missing_collection_is_not_a_valid_empty_result(self):
        with patch.object(preprint_scout.requests, "get", return_value=Response({"messages": [{"total": 4}]})):
            with self.assertRaisesRegex(RuntimeError, "collection"):
                list(preprint_scout.fetch_server_window("biorxiv", "2026-11-01", "2026-11-25"))

    def test_page_limit_does_not_mark_scan_complete(self):
        page = Response({"collection": [{"doi": "10.1/one"}],
                         "messages": [{"count": 1, "total": 3}]})
        with patch.object(preprint_scout, "MAX_PAGES_PER_SERVER", 1), \
             patch.object(preprint_scout.requests, "get", return_value=page), \
             patch.object(preprint_scout.time, "sleep"):
            with self.assertRaisesRegex(RuntimeError, "page limit"):
                list(preprint_scout.fetch_server_window("biorxiv", "2026-11-01", "2026-11-25"))


if __name__ == "__main__":
    unittest.main()
