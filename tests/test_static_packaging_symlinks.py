"""Static packaging must not publish files reached through symlinks."""

import tempfile
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import prepare_vercel_static


class StaticPackagingSymlinkTests(unittest.TestCase):
    def test_media_symlink_cannot_copy_private_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            media = root / "media"
            media.mkdir()
            private = root / "private.txt"
            private.write_text("private token")
            (media / "image.txt").symlink_to(private)

            with self.assertRaises(ValueError):
                prepare_vercel_static.copy_tree(media, root / "public" / "media")
            self.assertFalse((root / "public" / "media" / "image.txt").exists())

    def test_root_asset_symlink_cannot_copy_private_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            private = root / "private.txt"
            private.write_text("private token")
            asset = root / "shared.js"
            asset.symlink_to(private)

            with self.assertRaises(ValueError):
                prepare_vercel_static.copy_file(asset, root / "public" / "shared.js")
            self.assertFalse((root / "public" / "shared.js").exists())


if __name__ == "__main__":
    unittest.main()
