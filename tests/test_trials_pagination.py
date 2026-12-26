"""ClinicalTrials.gov results are paged; counts must cover every page (critique r2 #1).
Run: python3 tests/test_trials_pagination.py."""
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import data_fetcher


def study(n, status="RECRUITING"):
    return {"protocolSection": {"identificationModule": {"nctId": f"NCT{n:08d}"},
                                "statusModule": {"overallStatus": status}}}


def pages(*bodies):
    out = []
    for b in bodies:
        r = Mock()
        r.json.return_value = b
        out.append(r)
    return out


class TrialPaginationTests(unittest.TestCase):
    def test_follows_next_page_token_until_done(self):
        first = {"studies": [study(i) for i in range(100)], "nextPageToken": "abc", "totalCount": 161}
        second = {"studies": [study(i) for i in range(100, 161)]}
        with patch.object(data_fetcher.requests, "get", side_effect=pages(first, second)) as get:
            trials = data_fetcher.fetch_trials()
        self.assertEqual(len(trials), 161)
        self.assertEqual(get.call_args_list[0].kwargs["params"]["countTotal"], "true")
        self.assertEqual(get.call_args_list[1].kwargs["params"]["pageToken"], "abc")

    def test_missing_next_page_token_cannot_publish_partial_trials(self):
        partial = {"studies": [study(1)], "totalCount": 2}
        with patch.object(data_fetcher.requests, "get", side_effect=pages(partial)):
            self.assertIsNone(data_fetcher.fetch_trials())

    def test_missing_total_count_cannot_verify_completeness(self):
        with patch.object(data_fetcher.requests, "get", side_effect=pages({"studies": [study(1)]})):
            self.assertIsNone(data_fetcher.fetch_trials())

    def test_too_many_pages_is_a_failure_not_a_partial_total(self):
        endless = [{"studies": [study(i)], "nextPageToken": "more", "totalCount": 4} for i in range(3)]
        with patch.object(data_fetcher.requests, "get", side_effect=pages(*endless)):
            self.assertIsNone(data_fetcher.fetch_trials(max_pages=3))

    def test_single_page(self):
        with patch.object(data_fetcher.requests, "get", side_effect=pages({"studies": [study(1)], "totalCount": 1})):
            self.assertEqual(len(data_fetcher.fetch_trials()), 1)


if __name__ == "__main__":
    unittest.main()
