"""Only registered pages and media files may reach the live site.

An unlisted file left under the repository root (private notes, a scan, a draft
page) must not publish, on Vercel or on the Cloud Run server, and must not
appear in the sitemap.
"""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(1, str(ROOT / "scripts"))

import prepare_vercel_static as packaging  # noqa: E402
import generate_seo  # noqa: E402
from public_assets import (PUBLIC_HTML_FILES, PUBLIC_MEDIA_FILES,  # noqa: E402
                           is_public_path)


class PublicationAllowlistTests(unittest.TestCase):
    def test_every_current_page_is_registered(self):
        self.assertEqual({path.name for path in ROOT.glob("*.html")}, set(PUBLIC_HTML_FILES))

    def test_every_current_media_file_is_registered(self):
        on_disk = {path.relative_to(ROOT).as_posix()
                   for path in (ROOT / "media").rglob("*")
                   if path.is_file() and path.name != "VIDEO_SCRIPT.md"}
        self.assertEqual(on_disk, set(PUBLIC_MEDIA_FILES))

    def test_unlisted_page_and_media_are_not_public(self):
        self.assertFalse(is_public_path(ROOT, Path("private-notes.html")))
        self.assertFalse(is_public_path(ROOT, Path("media/private-scan.png")))
        self.assertTrue(is_public_path(ROOT, Path("index.html")))
        self.assertTrue(is_public_path(ROOT, Path("media/demo_figure.png")))

    def test_packager_copies_only_registered_media(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            media = root / "media"
            media.mkdir()
            (media / "demo_figure.png").write_bytes(b"public")
            (media / "private-scan.png").write_bytes(b"private")
            with patch.object(packaging, "ROOT", root):
                packaging.copy_public_media(root / "public")
            self.assertEqual((root / "public/media/demo_figure.png").read_bytes(), b"public")
            self.assertFalse((root / "public/media/private-scan.png").exists())

    def test_sitemap_leaves_out_an_unlisted_page(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("public")
            (root / "private-notes.html").write_text("confidential")
            with patch.object(generate_seo, "ROOT", root):
                generate_seo.main()
            self.assertNotIn("private-notes.html", (root / "sitemap.xml").read_text())


if __name__ == "__main__":
    unittest.main()
