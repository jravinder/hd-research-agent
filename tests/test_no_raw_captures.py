"""Raw social captures must never be tracked (they were public until #423).
Run: python3 tests/test_no_raw_captures.py"""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


class NoRawCapturesTest(unittest.TestCase):
    def test_no_raw_capture_is_tracked(self):
        tracked = git("ls-files", "--", "data/social_raw").stdout.split()
        self.assertEqual(tracked, [], f"Raw social captures are tracked: {tracked}")

    def test_new_raw_capture_is_ignored(self):
        self.assertEqual(git("check-ignore", "-q", "data/social_raw/new-scan-raw.md").returncode, 0)


if __name__ == "__main__":
    unittest.main()
