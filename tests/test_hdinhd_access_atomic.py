"""A failed access probe save must preserve the last recorded result."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import hdinhd


class AccessLogSaveTests(unittest.TestCase):
    def test_interrupted_write_preserves_previous_log(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hdinhd_access.json"
            path.write_text('{"blocker":"approval required"}\n', encoding="utf-8")

            def partial_write(_result, handle, **_kwargs):
                handle.write("{partial")
                raise OSError("simulated interrupted write")

            with patch.object(hdinhd.json, "dump", side_effect=partial_write):
                with self.assertRaises(OSError):
                    hdinhd.write_access_log({"authenticated_api": True}, path)
            self.assertEqual(path.read_text(encoding="utf-8"), '{"blocker":"approval required"}\n')
            self.assertEqual(list(Path(directory).glob(".hdinhd_access.json.*")), [])

    def test_failed_replace_preserves_previous_log(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hdinhd_access.json"
            previous = {"authenticated_api": False, "blocker": "approval required"}
            path.write_text(json.dumps(previous) + "\n", encoding="utf-8")
            with patch("os.replace", side_effect=OSError("simulated storage failure")):
                with self.assertRaises(OSError):
                    hdinhd.write_access_log({"authenticated_api": True}, path)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), previous)
            self.assertEqual(list(Path(directory).glob(".hdinhd_access.json.*")), [])

    def test_successful_replace_writes_complete_log(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "hdinhd_access.json"
            path.write_text("old\n", encoding="utf-8")
            result = {"authenticated_api": False, "checks": [{"status": 403}]}
            self.assertEqual(hdinhd.write_access_log(result, path), path)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), result)
            self.assertTrue(path.read_bytes().endswith(b"\n"))
            self.assertEqual(list(Path(directory).glob(".hdinhd_access.json.*")), [])


if __name__ == "__main__":
    unittest.main()
