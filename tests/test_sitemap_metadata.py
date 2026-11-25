"""Sitemap modification dates should reflect real content changes."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import generate_seo


class SitemapMetadataTests(unittest.TestCase):
    def test_unchanged_pages_do_not_claim_a_new_modification_date(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "index.html").write_text("<title>Unchanged</title>")
            with patch.object(generate_seo, "ROOT", root):
                generate_seo.main()
            sitemap = (root / "sitemap.xml").read_text()
            self.assertIn("<loc>https://hd-research-agent.vercel.app/</loc>", sitemap)
            self.assertNotIn("<lastmod>", sitemap)


    def test_error_page_is_not_listed(self):
        # r19 review: the regenerated sitemap listed 404.html as content.
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("index.html", "404.html"):
                (root / name).write_text("<title>x</title>")
            with patch.object(generate_seo, "ROOT", root):
                generate_seo.main()
            self.assertNotIn("404.html</loc>", (root / "sitemap.xml").read_text())

if __name__ == "__main__":
    unittest.main()
