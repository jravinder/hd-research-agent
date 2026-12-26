"""The standalone trial tracker must not present one page as the full set."""

import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import trial_tracker


def study(nct_id):
    return {"protocolSection": {
        "identificationModule": {"nctId": nct_id, "briefTitle": nct_id},
        "statusModule": {"overallStatus": "RECRUITING"},
    }}


def response(studies, token=None):
    payload = {"studies": studies}
    if token:
        payload["nextPageToken"] = token
    result = Mock()
    result.json.return_value = payload
    return result


class TrialTrackerPaginationTests(unittest.TestCase):
    def test_fetches_every_page_before_reporting_count(self):
        with patch.object(trial_tracker.requests, "get", side_effect=[
            response([study("NCT1")], "page-2"), response([study("NCT2")])
        ]) as get:
            trials = trial_tracker.search_trials(max_results=1)
        self.assertEqual([t.nct_id for t in trials], ["NCT1", "NCT2"])
        self.assertEqual(get.call_args_list[1].kwargs["params"]["pageToken"], "page-2")

    def test_never_returns_a_partial_count_at_page_limit(self):
        with patch.object(trial_tracker.requests, "get", return_value=response([study("NCT1")], "more")):
            with self.assertRaises(ValueError):
                trial_tracker.search_trials(max_results=1)


if __name__ == "__main__":
    unittest.main()
