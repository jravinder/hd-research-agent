"""A failed preprint save must not destroy the last usable cache."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from agents import preprint_scout


class PreprintCacheAtomicTests(unittest.TestCase):
    def test_serialization_failure_preserves_previous_cache(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = Path(directory) / "preprints.json"
            previous = {"preprints": {"10.1/old": {"title": "Prior evidence"}}}
            cache.write_text(json.dumps(previous), encoding="utf-8")

            def fail_after_partial_write(state, handle, **kwargs):
                handle.write('{"preprints":')
                raise OSError("disk full")

            with patch.object(preprint_scout, "PREPRINTS_FILE", cache), \
                 patch.object(preprint_scout.json, "dump", side_effect=fail_after_partial_write):
                with self.assertRaises(OSError):
                    preprint_scout.save_preprints({"preprints": {}})

            self.assertEqual(json.loads(cache.read_text(encoding="utf-8")), previous)
            # The save holds a lock file beside the cache; it is gitignored.
            self.assertEqual([p for p in cache.parent.iterdir() if p.suffix != ".lock"], [cache])


if __name__ == "__main__":
    unittest.main()
