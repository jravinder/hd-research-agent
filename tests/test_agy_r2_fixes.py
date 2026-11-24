"""agy critique round 2 regressions. Run: python3 tests/test_agy_r2_fixes.py."""
import sys
import unittest
from pathlib import Path

from test_chat_security import ROOT

sys.path.insert(0, str(ROOT / "src"))
import build_site  # noqa: E402


class FeedLinkTests(unittest.TestCase):
    def test_feed_link_with_script_url_is_not_written_to_homepage(self):
        html = build_site.build_live_activity({"hdbuzz": [{
            "title": "Crafted news item", "link": "javascript:alert(1)",
            "pub_date": "Mon, 23 Nov 2026 08:00:00 GMT"}]})
        self.assertIn("Crafted news item", html)
        self.assertNotIn("javascript:", html)
        self.assertIn('href="#"', html)


# agy r2 #2 (one non-Latin character skipped the medical check) is fixed in
# #425 with every script; its test moved there.


# agy r2 #3 (Cloud Run served source and private files) is fixed in #427,
# which shares one allowlist with the Vercel build; its test moved there.



class PageScriptTests(unittest.TestCase):
    def test_alphafold_viewer_does_not_use_retired_v4_files(self):
        page = (ROOT / "targets.html").read_text()
        self.assertNotIn("model_v4", page)
        self.assertIn("alphafold.ebi.ac.uk/api/prediction/", page)

    def test_chat_link_from_another_site_only_prefills(self):
        page = (ROOT / "chat.html").read_text()
        self.assertIn("if (cameFromThisSite()) setTimeout(function() { sendMessage(q); }", page)
        self.assertEqual(page.count("sendMessage(q)"), 1)


if __name__ == "__main__":
    unittest.main()
