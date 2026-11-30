"""The chat trial count must describe the full matching cache, not its preview."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import chat_tools  # noqa: E402


class ChatTrialCountTests(unittest.TestCase):
    def test_count_is_not_limited_to_returned_rows(self):
        data = {"trials": [
            {"nct_id": "NCT1", "status": "RECRUITING"},
            {"nct_id": "NCT2", "status": "ACTIVE_NOT_RECRUITING"},
            {"nct_id": "NCT3", "status": "RECRUITING"},
            {"nct_id": "NCT4", "status": "RECRUITING"},
        ], "stats": {"trials_count": 4}}
        with patch.object(chat_tools, "_load", return_value=data):
            all_trials = chat_tools.get_clinical_trials(limit=2)
            recruiting = chat_tools.get_clinical_trials(status="recruiting", limit=1)

        self.assertEqual(all_trials["count"], 4)
        self.assertEqual(len(all_trials["trials"]), 2)
        self.assertEqual(recruiting["count"], 3)
        self.assertEqual(len(recruiting["trials"]), 1)


if __name__ == "__main__":
    unittest.main()
