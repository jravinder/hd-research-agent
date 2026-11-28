"""Regression for preserving the publication registry on a failed re-pin."""

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import pin_reviewed_sources


class PinReviewedSourcesAtomicTests(unittest.TestCase):
    def test_failed_replace_preserves_registry(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            page = root / "experiment.html"
            page.write_text("updated")
            registry = root / "data" / "experiments.json"
            original = json.dumps([{"reviewed_sources": {"experiment.html": "a" * 64}}], indent=2)
            registry.write_text(original)

            with patch.object(pin_reviewed_sources.os, "replace", side_effect=OSError("interrupted")):
                with self.assertRaises(OSError):
                    pin_reviewed_sources.pin(["experiment.html"], root=root)

            self.assertEqual(registry.read_text(), original)
            self.assertEqual(list((root / "data").iterdir()), [registry])

    def test_success_replaces_only_reviewed_hash(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            (root / "experiment.html").write_text("updated")
            registry = root / "data" / "experiments.json"
            registry.write_text('[ {"reviewed_sources": {"experiment.html": "' + "a" * 64 + '"} } ]\n')

            self.assertEqual(pin_reviewed_sources.pin(["experiment.html"], root=root), ["experiment.html"])
            digest = hashlib.sha256(b"updated").hexdigest()
            self.assertEqual(registry.read_text(), '[ {"reviewed_sources": {"experiment.html": "' + digest + '"} } ]\n')


if __name__ == "__main__":
    unittest.main()
