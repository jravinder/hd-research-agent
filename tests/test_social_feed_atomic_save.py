"""A failed social feed save must retain prior scans and alerts."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.agents import social_watcher


class SocialFeedSaveTests(unittest.TestCase):
    def test_failed_serialization_preserves_previous_feed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "social_feed.json"
            old_feed = {"scans": [{"timestamp": "prior"}], "alerts": [{"type": "prior"}]}
            path.write_text(json.dumps(old_feed))

            def fail_after_partial_write(value, handle, **kwargs):
                handle.write('{"scans": [')
                raise OSError("disk full")

            with patch.object(social_watcher, "FEED_FILE", path), \
                    patch.object(social_watcher.json, "dump", side_effect=fail_after_partial_write):
                with self.assertRaises(OSError):
                    social_watcher.save_feed({"scans": [], "alerts": []})

            self.assertEqual(json.loads(path.read_text()), old_feed)
            self.assertEqual(list(path.parent.iterdir()), [path])


if __name__ == "__main__":
    unittest.main()
