"""A failed evidence brief serialization must preserve the published brief."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import evidence_synthesizer


class EvidenceBriefAtomicTest(unittest.TestCase):
    def test_failed_serialization_preserves_previous_brief(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            (data / "hypotheses_tracker.json").write_text(json.dumps({
                "hypotheses": [{"id": "h1", "drug": "Exampledrug", "scores": [90]}],
            }))
            brief = data / "evidence_brief.json"
            previous = '{"candidates": [{"id": "prior"}]}\n'
            brief.write_text(previous)

            def interrupted_dump(value, handle, **kwargs):
                handle.write('{"candidates": [')
                raise OSError("disk full during serialization")

            with patch.object(evidence_synthesizer, "DATA", data), \
                    patch.object(evidence_synthesizer.json, "dump", side_effect=interrupted_dump):
                with self.assertRaisesRegex(OSError, "disk full"):
                    evidence_synthesizer.synthesize()

            self.assertEqual(brief.read_text(), previous)
            self.assertEqual(list(data.glob(".data-*.json")), [])


if __name__ == "__main__":
    unittest.main()
