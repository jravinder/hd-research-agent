"""agy critique round 2 regressions. Run: python3 tests/test_agy_r2_fixes.py."""
import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from test_chat_security import ROOT, chat, request

sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import build_site  # noqa: E402
import cloud_run_server as server  # noqa: E402


class FeedLinkTests(unittest.TestCase):
    def test_feed_link_with_script_url_is_not_written_to_homepage(self):
        html = build_site.build_live_activity({"hdbuzz": [{
            "title": "Crafted news item", "link": "javascript:alert(1)",
            "pub_date": "Mon, 23 Nov 2026 08:00:00 GMT"}]})
        self.assertIn("Crafted news item", html)
        self.assertNotIn("javascript:", html)
        self.assertIn('href="#"', html)


class GuardrailTests(unittest.TestCase):
    def setUp(self):
        patch.object(chat, "USE_SARVAM", False).start()
        self.model = patch.object(chat, "run_agentic").start()
        self.addCleanup(patch.stopall)

    def test_one_non_latin_character_does_not_skip_medical_check(self):
        message = "Should I stop taking my HD medication? ह"
        self.assertNotEqual(chat.detect_language(message), "en-IN")
        status, body = request(json.dumps({"message": message}).encode())
        self.assertEqual(status, 200)
        self.assertEqual(body.get("guardrail"), "medical_advice_redirect")
        self.model.assert_not_called()


class CloudRunStaticTests(unittest.TestCase):
    def get(self, path):
        handler = server.CombinedHandler.__new__(server.CombinedHandler)
        handler.path = path
        handler.wfile = io.BytesIO()
        handler.send_response = Mock()
        handler.send_header = Mock()
        handler.end_headers = Mock()
        handler.do_GET()
        return handler.send_response.call_args.args[0]

    def test_serves_only_what_the_static_site_publishes(self):
        for path in ("/", "/chat.html", "/shared.js", "/data/data.json"):
            self.assertEqual(self.get(path), 200, path)
        for path in ("/src/llm.py", "/api/translate.py", "/scripts/cloud_run_server.py",
                     "/vercel.json", "/requirements.txt", "/Dockerfile",
                     "/.gitignore", "/data/../src/llm.py", "/media/VIDEO_SCRIPT.md"):
            self.assertEqual(self.get(path), 404, path)

    def test_container_does_not_run_as_root(self):
        dockerfile = (ROOT / "Dockerfile").read_text()
        self.assertIn("USER app", dockerfile)
        self.assertLess(dockerfile.index("USER app"), dockerfile.index("CMD"))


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
