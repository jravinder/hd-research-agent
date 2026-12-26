"""A partial ClinicalTrials.gov search must not publish a false negative verdict."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import clinical_validator as cv


class ClinicalResultCompletenessTests(unittest.TestCase):
    def test_missing_page_token_does_not_replace_prior_trial_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            tracker = Path(tmp) / "hypotheses.json"
            output = Path(tmp) / "clinical_validation.json"
            tracker.write_text(json.dumps({"hypotheses": [{"id": "h1", "drug": "Test drug"}]}))
            old = '{"results":{"h1":{"verdict":"in_hd_trials"}}}'
            output.write_text(old)
            response = Mock(ok=True)
            response.json.return_value = {"totalCount": 2, "studies": [{
                "protocolSection": {"armsInterventionsModule": {"interventions": []}}
            }]}
            with patch.object(cv, "TRACKER", tracker), patch.object(cv, "OUT", output), \
                    patch.object(cv.requests, "get", return_value=response), \
                    patch.object(cv.time, "sleep"):
                with self.assertRaisesRegex(RuntimeError, "ClinicalTrials.gov lookup failed"):
                    cv.validate()
            self.assertEqual(output.read_text(), old)


if __name__ == "__main__":
    unittest.main()
