"""Integrity of the recorded execution sample, not scientific validation."""
import hashlib
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "docs/evidence/reproduction-360"


class ReproductionEvidenceTests(unittest.TestCase):
    def test_receipt_matches_saved_outputs_and_scope(self):
        receipt = json.loads((EVIDENCE / "receipt.json").read_text())
        self.assertEqual(receipt["kind"], "execution_acceptance_not_scientific_validation")
        self.assertEqual(receipt["exit_code"], 0)
        self.assertTrue(receipt["results_semantically_equal"])
        self.assertEqual(receipt["input"]["abstract_characters_sent"], 800)
        for name, digest in receipt["artifacts"].items():
            self.assertEqual(Path(name).name, name)
            self.assertEqual(hashlib.sha256((EVIDENCE / name).read_bytes()).hexdigest(), digest)
        results = json.loads((EVIDENCE / "clean-run-results.json").read_text())
        self.assertEqual(results["model"], receipt["model"]["tag"])
        self.assertEqual(results["run_status"], "completed")
        self.assertEqual(results["papers_count"], receipt["input"]["paper_limit"])
        self.assertEqual(len(results["analyses"]), receipt["outcome"]["analyses"])
        self.assertEqual(len(results["hypotheses"]), receipt["outcome"]["hypotheses"])
        self.assertEqual(results["stats"]["analysis_failures"], 0)
        self.assertIn("unverified model claims", (EVIDENCE / "README.md").read_text())


if __name__ == "__main__":
    unittest.main()
