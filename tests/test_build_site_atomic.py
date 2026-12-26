"""The published homepage must survive a failed rebuild."""

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import build_site


class HomepageSaveTests(unittest.TestCase):
    def test_failed_replace_preserves_previous_homepage(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "data").mkdir()
            page = root / "index.html"
            page.write_text("previous complete homepage", encoding="utf-8")
            with patch.object(build_site, "ROOT", root), \
                    patch.object(build_site, "INDEX_FILE", page), \
                    patch.object(build_site, "load_hypotheses", return_value=[]), \
                    patch.object(build_site, "published_experiments", return_value=[]), \
                    patch.object(build_site.subprocess, "run", return_value=SimpleNamespace(stdout="")), \
                    patch("os.replace", side_effect=OSError("disk failure")):
                with self.assertRaises(OSError):
                    build_site.build_page({})
            self.assertEqual(page.read_text(encoding="utf-8"), "previous complete homepage")
            self.assertEqual(list(root.glob(".index-*")), [])


if __name__ == "__main__":
    unittest.main()
