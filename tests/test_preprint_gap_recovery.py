"""A missed preprint scan must resume from its last successful window."""

import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import preprint_scout


class PreprintGapRecoveryTests(unittest.TestCase):
    def test_missed_window_is_scanned_after_long_outage(self):
        today = datetime.now().date()
        missed_date = today - timedelta(days=40)
        last_run = today - timedelta(days=45)
        record = {
            "doi": "10.1101/hd-gap-test", "title": "Huntington disease gene therapy",
            "abstract": "Huntington disease research", "date": missed_date.isoformat(),
        }
        calls = []

        def fetch(server, start, end):
            calls.append((server, start, end))
            if server == "biorxiv" and start <= missed_date.isoformat() <= end:
                yield record

        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / "preprints.json"
            cache.write_text(json.dumps({
                "preprints": {}, "last_run": last_run.isoformat(), "total_preprints": 0,
            }))
            with patch.object(preprint_scout, "PREPRINTS_FILE", cache), \
                 patch.object(preprint_scout, "load_corpus_titles", return_value=set()), \
                 patch.object(preprint_scout, "fetch_server_window", side_effect=fetch), \
                 patch.object(preprint_scout.time, "sleep"):
                new_total, _, network_ok = preprint_scout.run(days=30)

            saved = json.loads(cache.read_text())
            self.assertTrue(network_ok)
            self.assertEqual(new_total, 1)
            self.assertIn(record["doi"], saved["preprints"])
            self.assertTrue(all(start <= missed_date.isoformat() for _, start, _ in calls))


if __name__ == "__main__":
    unittest.main()
