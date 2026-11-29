"""Only approved root HTML pages may become public."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import prepare_vercel_static as packaging
import generate_seo
from public_assets import PUBLIC_HTML_FILES, is_public_path


class HtmlPublicationTests(unittest.TestCase):
    def test_current_site_pages_are_registered(self):
        self.assertEqual({path.name for path in ROOT.glob("*.html")}, PUBLIC_HTML_FILES)

    def test_unlisted_html_is_not_public_on_either_host(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("public")
            (root / "private-notes.html").write_text("confidential")
            public = root / "public"
            with patch.object(packaging, "ROOT", root), patch.object(
                packaging, "PUBLIC", public
            ), patch.object(packaging, "_validate_workspace"), patch.object(
                packaging, "_regenerate_seo"
            ), patch.object(packaging, "copy_public_data"), patch.object(
                packaging, "check_local", return_value=[]
            ), patch.dict("os.environ", {"VERCEL_GIT_COMMIT_SHA": "a" * 40}):
                packaging.main()

            self.assertTrue((public / "index.html").is_file())
            self.assertFalse((public / "private-notes.html").exists())
            self.assertFalse(is_public_path(root, Path("private-notes.html")))

            with patch.object(generate_seo, "ROOT", root):
                generate_seo.main()
            self.assertNotIn("private-notes.html", (root / "sitemap.xml").read_text())


if __name__ == "__main__":
    unittest.main()
