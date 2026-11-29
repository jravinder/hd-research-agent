"""Offline regression for static packaging failures."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import prepare_vercel_static as prepare


class StaticOutputPreservationTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "public").mkdir()
        (self.root / "public/sentinel.txt").write_text("prior output")
        (self.root / "index.html").write_text("new output")
        patches = (
            mock.patch.object(prepare, "ROOT", self.root),
            mock.patch.object(prepare, "PUBLIC", self.root / "public"),
            mock.patch.object(prepare, "_validate_workspace"),
            mock.patch.object(prepare, "_regenerate_seo"),
            mock.patch.object(prepare, "copy_public_data"),
            mock.patch.dict(os.environ, {"VERCEL_GIT_COMMIT_SHA": "a" * 40}),
        )
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)

    def assert_previous_output(self):
        self.assertEqual((self.root / "public/sentinel.txt").read_text(), "prior output")
        self.assertEqual(list(self.root.glob(".public-build-*")), [])

    def test_copy_failure_keeps_previous_output(self):
        with mock.patch.object(prepare, "copy_file", side_effect=OSError("copy failed")):
            with self.assertRaisesRegex(OSError, "copy failed"):
                prepare.main()
        self.assert_previous_output()

    def test_validation_failure_keeps_previous_output(self):
        with mock.patch.object(prepare, "check_local", return_value=["broken link"]):
            with self.assertRaisesRegex(SystemExit, "Static output validation failed"):
                prepare.main()
        self.assert_previous_output()

    def test_success_replaces_previous_output(self):
        with mock.patch.object(prepare, "check_local", return_value=[]):
            prepare.main()
        self.assertFalse((self.root / "public/sentinel.txt").exists())
        self.assertEqual((self.root / "public/index.html").read_text(), "new output")
        self.assertEqual(list(self.root.glob(".public-build-*")), [])


if __name__ == "__main__":
    unittest.main()
