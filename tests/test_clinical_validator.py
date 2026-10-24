"""Offline trial-lookup freshness and failure contracts; no clinical validation."""

import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import clinical_validator as cv


def response(payload, status=200):
    result = requests.Response()
    result.status_code = status
    result._content = json.dumps(payload).encode()
    return result


def study(number=1):
    return {"protocolSection": {
        "identificationModule": {"nctId": f"NCT{number:08d}", "briefTitle": "Saved search match"},
        "statusModule": {"overallStatus": "COMPLETED"},
        "designModule": {"phases": ["PHASE2"]},
    }}


class ClinicalValidatorTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.enterContext(patch.object(cv, "TRACKER", root / "tracker.json"))
        self.enterContext(patch.object(cv, "OUT", root / "validation.json"))
        self.enterContext(patch.object(cv.time, "sleep"))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.routes = {}
        self.calls = []
        self.enterContext(patch("requests.sessions.Session.request", side_effect=self.transport))
        cv.TRACKER.write_text(json.dumps({"hypotheses": [{"id": "h001", "drug": "Agent (Alias)"}]}))

    def transport(self, method, url, **kwargs):
        self.assertEqual(method.upper(), "GET")
        self.assertEqual(url, cv.CTGOV)
        params = kwargs["params"]
        key = (params["query.intr"], "query.cond" in params)
        self.calls.append(key)
        value = self.routes.get(key, response({"studies": [], "totalCount": 0}))
        if isinstance(value, Exception):
            raise value
        return value

    def cached(self):
        old = {"validated_at": "2026-01-02T03:04:05", "source": "ClinicalTrials.gov API v2",
               "results": {"h001": {"drug": "Agent (Alias)", "search_terms": ["Agent", "Alias"],
                   "trials": [{"nct_id": "NCT00000099", "title": "Historical match",
                               "phase": "PHASE2", "status": "COMPLETED"}],
                   "other_trials": [], "hd_trial_count": 1, "verdict": "in_hd_trials"}}}
        cv.OUT.write_text(json.dumps(old))
        return old

    def run_validation(self):
        cv.validate()
        return json.loads(cv.OUT.read_text())

    def test_successful_empty_is_distinct_from_failure(self):
        empty = cv.query_ctgov("Agent", True)
        self.assertEqual(empty["status"], "ok")
        self.assertEqual(empty["trials"], [])
        self.routes[("Agent", True)] = requests.ConnectionError("private endpoint detail")
        failed = cv.query_ctgov("Agent", True)
        self.assertEqual(failed["status"], "error")
        self.assertNotIn("private endpoint", json.dumps(failed))

    def test_http_and_malformed_responses_are_errors_not_empty_evidence(self):
        invalid_json = response({})
        invalid_json._content = b"{invalid"
        payloads = [response({}, 503), response({}), response([]), response({"studies": None}),
                    response({"studies": [{}]}), response({"studies": [study(), {}]}),
                    response({"studies": [], "totalCount": "unknown"}), invalid_json]
        for payload in payloads:
            with self.subTest(payload=payload.text, status=payload.status_code):
                self.routes[("Agent", True)] = payload
                self.assertEqual(cv.query_ctgov("Agent", True)["status"], "error")

    def test_confirmed_empty_can_replace_cached_match(self):
        self.cached()
        result = self.run_validation()
        row = result["results"]["h001"]
        self.assertEqual(row["status"], "ok")
        self.assertEqual(row["verdict"], "no_trials_found")
        self.assertEqual(row["trials"], [])
        self.assertEqual(row["evidence_status"], "current")

    def test_total_outage_retains_matches_but_not_legacy_success_claim(self):
        old = self.cached()
        for term in ("Agent", "Alias"):
            self.routes[(term, True)] = requests.Timeout("timeout")
        result = self.run_validation()
        row = result["results"]["h001"]
        self.assertEqual(result["status"], "error")
        self.assertIsNone(result["validated_at"])
        self.assertEqual(result["legacy_snapshot_at"], old["validated_at"])
        self.assertEqual(row["status"], "error")
        self.assertEqual(row["evidence_status"], "retained")
        self.assertEqual(row["trials"], old["results"]["h001"]["trials"])
        self.assertEqual(row["verdict"], "in_hd_trials")
        self.assertIsNone(row["last_successful_at"])
        self.assertEqual(row["legacy_snapshot_at"], old["validated_at"])
        self.assertEqual(self.calls, [("Agent", True), ("Alias", True)])
        self.assertFalse(row["trials_truncated"])
        self.assertTrue(row["hd_trial_count_is_lower_bound"])
        repeated = self.run_validation()
        self.assertEqual(repeated["results"]["h001"]["trials"], row["trials"])
        self.assertIsNone(repeated["results"]["h001"]["last_successful_at"])
        self.assertEqual(repeated["results"]["h001"]["legacy_snapshot_at"], old["validated_at"])
        self.assertIsNone(repeated["validated_at"])

    def test_uncached_outage_is_unknown_not_no_trials(self):
        for term in ("Agent", "Alias"):
            self.routes[(term, True)] = requests.Timeout()
        result = self.run_validation()
        row = result["results"]["h001"]
        self.assertEqual(row["verdict"], "unknown")
        self.assertEqual(row["evidence_status"], "unavailable")
        self.assertIsNone(result["validated_at"])

    def test_partial_term_failure_merges_matches_and_marks_cached_evidence(self):
        self.cached()
        self.routes[("Agent", True)] = response({"studies": [study()]})
        self.routes[("Alias", True)] = requests.ConnectionError()
        result = self.run_validation()
        row = result["results"]["h001"]
        self.assertEqual(row["status"], "partial")
        self.assertEqual(row["evidence_status"], "mixed")
        self.assertEqual({r["nct_id"] for r in row["trials"]}, {"NCT00000001", "NCT00000099"})
        self.assertEqual([q["status"] for q in row["query_results"]], ["ok", "error"])
        self.assertEqual(result["status"], "partial")

    def test_fallback_failure_does_not_become_no_trials(self):
        self.routes[("Agent", False)] = response({}, 429)
        result = self.run_validation()
        self.assertEqual(result["results"]["h001"]["status"], "partial")
        self.assertEqual(result["results"]["h001"]["verdict"], "unknown")

    def test_counts_dedupe_before_storage_cap_and_expose_server_truncation(self):
        hits = [study(i) for i in range(1, 9)]
        for term in ("Agent", "Alias"):
            self.routes[(term, True)] = response({"studies": hits, "totalCount": 40, "nextPageToken": "next"})
        row = self.run_validation()["results"]["h001"]
        self.assertEqual(row["hd_trial_count"], 8)
        self.assertEqual(len(row["trials"]), 5)
        self.assertTrue(row["hd_trial_count_is_lower_bound"])
        self.assertTrue(row["trials_truncated"])
        self.assertEqual(row["query_results"][0]["total_count"], 40)
        self.assertEqual(row["query_results"][0]["returned_count"], 8)

    def test_cached_absence_does_not_survive_outage_as_current_absence(self):
        self.run_validation()
        self.routes[("Agent", True)] = requests.Timeout()
        self.routes[("Alias", True)] = requests.Timeout()
        self.assertEqual(self.run_validation()["results"]["h001"]["verdict"], "unknown")

    def test_corrupt_cache_is_not_overwritten(self):
        cv.OUT.write_text("{broken")
        with self.assertRaises(ValueError):
            cv.validate()
        self.assertEqual(cv.OUT.read_text(), "{broken")

    def test_explicit_zero_total_is_a_successful_empty_response(self):
        self.routes[("Agent", True)] = response({"totalCount": 0})
        result = cv.query_ctgov("Agent", True)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["returned_count"], 0)

    def test_other_trial_counts_are_deduped_before_three_row_cap(self):
        self.routes[("Agent", False)] = response({"studies": [study(i) for i in range(1, 7)]})
        self.routes[("Alias", False)] = response({"studies": [study(i) for i in range(3, 8)]})
        row = self.run_validation()["results"]["h001"]
        self.assertEqual(row["other_trial_count"], 7)
        self.assertEqual(len(row["other_trials"]), 3)
        self.assertTrue(row["other_trials_truncated"])
        self.assertEqual(row["verdict"], "drug_in_other_trials")

    def test_coverage_and_per_row_success_do_not_refresh_failed_rows(self):
        old = self.cached()
        cv.TRACKER.write_text(json.dumps({"hypotheses": [
            {"id": "h001", "drug": "Agent (Alias)"}, {"id": "h002", "drug": "Fresh"}]}))
        for term in ("Agent", "Alias"):
            self.routes[(term, True)] = requests.Timeout()
        result = self.run_validation()
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["validated_at"])
        self.assertEqual(result["coverage"], {"tracked_hypotheses": 2, "checked_hypotheses": 2,
                         "successful_hypotheses": 1, "partial_hypotheses": 0, "failed_hypotheses": 1})
        self.assertEqual(result["results"]["h002"]["last_successful_at"], result["checked_at"])
        self.assertIsNone(result["results"]["h001"]["last_successful_at"])
        self.assertEqual(result["results"]["h001"]["legacy_snapshot_at"], old["validated_at"])

    def test_failed_atomic_replace_keeps_previous_evidence(self):
        self.cached()
        before = cv.OUT.read_bytes()
        with patch.object(cv.os, "replace", side_effect=OSError("disk failure")):
            with self.assertRaises(OSError):
                cv.validate()
        self.assertEqual(cv.OUT.read_bytes(), before)

    def test_reused_id_with_changed_label_cannot_inherit_cached_matches(self):
        self.cached()
        cv.TRACKER.write_text(json.dumps({"hypotheses": [{"id": "h001", "drug": "ReplacementDrug"}]}))
        self.routes[("ReplacementDrug", True)] = requests.Timeout()
        row = self.run_validation()["results"]["h001"]
        self.assertEqual(row["verdict"], "unknown")
        self.assertEqual(row["trials"], [])
        self.assertEqual(row["hd_trial_count"], 0)
        self.assertEqual(row["evidence_status"], "unavailable")
        self.assertIsNone(row["last_successful_at"])

    def test_changed_search_terms_cannot_inherit_cached_matches(self):
        old = self.cached()
        old["results"]["h001"]["search_terms"] = ["UnrelatedAlias"]
        cv.OUT.write_text(json.dumps(old))
        for term in ("Agent", "Alias"):
            self.routes[(term, True)] = requests.Timeout()
        row = self.run_validation()["results"]["h001"]
        self.assertEqual(row["trials"], [])
        self.assertEqual(row["verdict"], "unknown")
        self.assertIsNone(row["last_successful_at"])

    def test_truncated_success_retains_positive_cache_without_refreshing_success(self):
        old = self.cached()
        self.routes[("Agent", True)] = response({"studies": [study()], "totalCount": 40,
                                                "nextPageToken": "next"})
        result = self.run_validation()
        row = result["results"]["h001"]
        self.assertEqual(result["status"], "partial")
        self.assertIsNone(result["validated_at"])
        self.assertEqual(row["status"], "partial")
        self.assertIsNone(row["last_successful_at"])
        self.assertEqual(row["legacy_snapshot_at"], old["validated_at"])
        self.assertEqual(row["evidence_status"], "mixed")
        self.assertEqual({r["nct_id"] for r in row["trials"]}, {"NCT00000001", "NCT00000099"})
        self.assertTrue(row["trials_truncated"])
        self.assertTrue(row["hd_trial_count_is_lower_bound"])

    def test_uncached_truncated_success_is_partial_with_no_complete_success_time(self):
        self.routes[("Agent", True)] = response({"studies": [study()], "nextPageToken": "next"})
        result = self.run_validation()
        row = result["results"]["h001"]
        self.assertEqual(row["status"], "partial")
        self.assertIsNone(row["last_successful_at"])
        self.assertIsNone(result["validated_at"])
        self.assertEqual(row["verdict"], "in_hd_trials")

    def test_incomplete_search_preserves_cached_rows_under_both_display_caps(self):
        for hd_only, field, count_field, cap in (
            (True, "trials", "hd_trial_count", 5),
            (False, "other_trials", "other_trial_count", 3),
        ):
            with self.subTest(scope=field):
                self.routes.clear()
                old = self.cached()
                if not hd_only:
                    cached = old["results"]["h001"]
                    cached["other_trials"] = cached.pop("trials")
                    cached["trials"] = []
                    cached["hd_trial_count"] = 0
                    cached["other_trial_count"] = 1
                    cv.OUT.write_text(json.dumps(old))
                self.routes[("Agent", hd_only)] = response({
                    "studies": [study(i) for i in range(1, cap + 1)],
                    "totalCount": 40, "nextPageToken": "next"})
                row = self.run_validation()["results"]["h001"]
                self.assertEqual(row["status"], "partial")
                self.assertEqual(row["evidence_status"], "mixed")
                self.assertEqual(len(row[field]), cap)
                self.assertEqual(row[field][0]["nct_id"], "NCT00000099")
                self.assertEqual(row[count_field], cap + 1)
                repeated = self.run_validation()["results"]["h001"]
                self.assertEqual(repeated[field], row[field])

    def test_retained_id_uses_fresh_metadata_without_losing_display_priority(self):
        self.cached()
        self.routes[("Agent", True)] = response({
            "studies": [study(i) for i in range(1, 6)] + [study(99)],
            "nextPageToken": "next"})
        row = self.run_validation()["results"]["h001"]
        self.assertEqual(row["trials"][0]["nct_id"], "NCT00000099")
        self.assertEqual(row["trials"][0]["title"], "Saved search match")
        self.assertEqual(row["hd_trial_count"], 6)

    def test_proven_success_timestamp_survives_outage_and_truncation(self):
        self.routes[("Agent", True)] = response({"studies": [study(99)], "totalCount": 1})
        old = self.run_validation()
        for attempt in (requests.Timeout(), response({"studies": [study()], "nextPageToken": "next"})):
            with self.subTest(attempt=type(attempt).__name__):
                self.routes[("Agent", True)] = attempt
                self.routes[("Alias", True)] = requests.Timeout()
                result = self.run_validation()
                self.assertEqual(result["validated_at"], old["validated_at"])
                self.assertEqual(result["results"]["h001"]["last_successful_at"], old["checked_at"])


if __name__ == "__main__":
    unittest.main()
