"""Malformed ClinicalTrials.gov responses must not become negative trial verdicts."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import clinical_validator


class ClinicalValidatorResponseTests(unittest.TestCase):
    def test_missing_studies_is_not_an_empty_trial_result(self):
        response = Mock(ok=True)
        response.json.return_value = {"error": "upstream unavailable"}
        with patch.object(clinical_validator.requests, "get", return_value=response):
            with self.assertRaisesRegex(RuntimeError, "ClinicalTrials.gov lookup failed"):
                clinical_validator.query_ctgov("metformin", hd_only=True)

    def test_explicit_empty_studies_is_a_valid_negative_result(self):
        response = Mock(ok=True)
        response.json.return_value = {"studies": [], "totalCount": 0}
        with patch.object(clinical_validator.requests, "get", return_value=response):
            self.assertEqual(clinical_validator.query_ctgov("metformin", hd_only=True), [])

    def test_malformed_response_preserves_prior_verdicts(self):
        with tempfile.TemporaryDirectory() as directory:
            tracker = Path(directory) / "hypotheses.json"
            output = Path(directory) / "clinical_validation.json"
            tracker.write_text(json.dumps({"hypotheses": [{"id": "h001", "drug": "metformin"}]}))
            prior = '{"results":{"h001":{"verdict":"in_hd_trials"}}}'
            output.write_text(prior)
            response = Mock(ok=True)
            response.json.return_value = {"error": "upstream unavailable"}
            with patch.object(clinical_validator, "TRACKER", tracker), \
                    patch.object(clinical_validator, "OUT", output), \
                    patch.object(clinical_validator.requests, "get", return_value=response):
                with self.assertRaisesRegex(RuntimeError, "ClinicalTrials.gov lookup failed"):
                    clinical_validator.validate()
            self.assertEqual(output.read_text(), prior)


if __name__ == "__main__":
    unittest.main()
