"""Tests for clinical_validator --from-cache mode.

CI runs each file as `python tests/<file>.py` without pytest installed, so this
file is stdlib-only (unittest + tempfile) and has a __main__ runner. It still
works under pytest.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import clinical_validator as cv
from clinical_validator import match_cached_trials, merge_snapshots


TRIALS = [
    {"nct_id": "NCT07537075", "title": "Open-label extension", "intervention": "SKY-0515", "status": "RECRUITING", "phase": "PHASE2"},
    {"nct_id": "NCT00000001", "title": "Natural history of NRF2 signalling", "intervention": "", "status": "RECRUITING"},
    {"nct_id": "NCT00000002", "title": "SKY-05150 unrelated", "intervention": "", "status": "RECRUITING"},
]


class ClinicalValidatorCacheTests(unittest.TestCase):
    def test_matches_named_agent_in_intervention(self):
        hyps = [{"id": "h023", "drug": "SKY-0515 (oral RNA splicing modifier)"}]
        out = match_cached_trials(hyps, TRIALS)
        self.assertEqual([t["nct_id"] for t in out["h023"][1]], ["NCT07537075"])

    def test_short_terms_and_partial_words_do_not_match(self):
        hyps = [{"id": "h021", "drug": "NR / NMN"}]
        self.assertEqual(match_cached_trials(hyps, TRIALS), {})

    def test_validate_from_cache_reads_alternate_snapshot(self):
        with tempfile.TemporaryDirectory() as temp:
            tmp = Path(temp)
            tracker = tmp / "tracker.json"
            tracker.write_text(json.dumps({"hypotheses": [{"id": "h029", "drug": "Valbenazine (INGREZZA)"}]}))
            snap = tmp / "snapshot.json"
            snap.write_text(json.dumps({"last_updated": "2026-11-21T16:16:00", "trials": [
                {"nct_id": "NCT06312189", "title": "Valbenazine for chorea", "intervention": "Valbenazine", "status": "COMPLETED"}]}))
            out = tmp / "out.json"
            with patch.object(cv, "TRACKER", tracker), patch.object(cv, "OUT", out):
                cv.validate_from_cache(snap)
            res = json.loads(out.read_text())["results"]["h029"]
            self.assertEqual(res["trials"][0]["nct_id"], "NCT06312189")
            self.assertEqual(res["cache_snapshot"], "2026-11-21T16:16:00")

    def test_merge_snapshots_unions_trials_and_newest_wins(self):
        old = {"last_updated": "2026-11-10T10:00:00", "trials": [
            {"nct_id": "NCT1", "title": "A", "status": "RECRUITING"},
            {"nct_id": "NCT2", "title": "B", "status": "RECRUITING"}]}
        new = {"last_updated": "2026-11-21T10:00:00", "trials": [
            {"nct_id": "NCT2", "title": "B", "status": "COMPLETED"},
            {"nct_id": "NCT3", "title": "C", "status": "RECRUITING"}]}
        trials, newest = merge_snapshots([new, old])  # input order must not matter
        by_id = {t["nct_id"]: t for t in trials}
        self.assertEqual(sorted(by_id), ["NCT1", "NCT2", "NCT3"])
        self.assertEqual(by_id["NCT2"]["status"], "COMPLETED")
        self.assertEqual(newest, "2026-11-21T10:00:00")


if __name__ == "__main__":
    unittest.main()
