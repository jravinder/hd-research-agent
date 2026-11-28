"""Only deliberately registered media can reach a public site."""

import tempfile
import unittest
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import prepare_vercel_static  # noqa: E402
from public_assets import is_public_path  # noqa: E402


class MediaPublicationTests(unittest.TestCase):
    def test_private_media_file_is_not_public(self):
        self.assertFalse(is_public_path(Path("/site"), Path("media/private-notes.md")))
        self.assertFalse(is_public_path(Path("/site"), Path("media/private-scan.png")))
        self.assertTrue(is_public_path(Path("/site"), Path("media/demo_figure.png")))

    def test_packager_copies_only_registered_media(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            media = root / "media"
            media.mkdir()
            (media / "demo_figure.png").write_bytes(b"public")
            (media / "private-scan.png").write_bytes(b"private")
            (media / "private-notes.md").write_text("private", encoding="utf-8")
            with patch.object(prepare_vercel_static, "ROOT", root), \
                 patch.object(prepare_vercel_static, "PUBLIC", root / "public"):
                prepare_vercel_static.copy_public_media()
            self.assertEqual((root / "public/media/demo_figure.png").read_bytes(), b"public")
            self.assertFalse((root / "public/media/private-scan.png").exists())
            self.assertFalse((root / "public/media/private-notes.md").exists())


if __name__ == "__main__":
    unittest.main()
