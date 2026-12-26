"""A failed clinical validation save must preserve the last published verdicts."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import clinical_validator


class ClinicalValidationAtomicSaveTests(unittest.TestCase):
    def test_interrupted_serialization_preserves_prior_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tracker = root / "hypotheses_tracker.json"
            output = root / "clinical_validation.json"
            tracker.write_text(json.dumps({"hypotheses": []}))
            original = b'{"validated_at":"old","results":{"h001":{"verdict":"in_hd_trials"}}}'
            output.write_bytes(original)

            def interrupted_dump(value, handle, **kwargs):
                handle.write('{"validated_at":')
                raise OSError("disk full")

            with patch.object(clinical_validator, "TRACKER", tracker), \
                    patch.object(clinical_validator, "OUT", output), \
                    patch("json.dump", side_effect=interrupted_dump):
                with self.assertRaises(OSError):
                    clinical_validator.validate()

            self.assertEqual(output.read_bytes(), original)
            self.assertEqual(sorted(root.iterdir()), [output, tracker])

    def test_failed_replace_preserves_prior_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            tracker = root / "hypotheses_tracker.json"
            output = root / "clinical_validation.json"
            tracker.write_text(json.dumps({"hypotheses": []}))
            original = b'{"validated_at":"old","results":{"h001":{"verdict":"in_hd_trials"}}}'
            output.write_bytes(original)

            with patch.object(clinical_validator, "TRACKER", tracker), \
                    patch.object(clinical_validator, "OUT", output), \
                    patch("os.replace", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    clinical_validator.validate()

            self.assertEqual(output.read_bytes(), original)
            self.assertEqual(sorted(root.iterdir()), [output, tracker])


if __name__ == "__main__":
    unittest.main()
