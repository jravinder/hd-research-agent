"""A failed wiki update must leave the last published page readable."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from agents import wiki_compiler


class WikiAtomicSaveTests(unittest.TestCase):
    def test_failed_replacement_preserves_each_page(self):
        for name, compile_page in (
            ("targets.md", wiki_compiler.compile_targets),
            ("hypotheses.md", wiki_compiler.compile_hypotheses),
            ("methods.md", wiki_compiler.compile_methods),
        ):
            with self.subTest(page=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                data, wiki = root / "data", root / "wiki"
                data.mkdir()
                wiki.mkdir()
                page = wiki / name
                page.write_text("previous complete page\n")
                with patch.object(wiki_compiler, "DATA_DIR", data), \
                     patch.object(wiki_compiler, "WIKI_DIR", wiki), \
                     patch("os.replace", side_effect=OSError("replacement failed")):
                    with self.assertRaises(OSError):
                        compile_page()
                self.assertEqual(page.read_text(), "previous complete page\n")
                self.assertEqual(list(wiki.iterdir()), [page])


if __name__ == "__main__":
    unittest.main()
