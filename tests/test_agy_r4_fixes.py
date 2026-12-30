"""agy critique round 4 regressions. Run: python3 tests/test_agy_r4_fixes.py."""
import json
import re
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from src import chat_tools, llm  # noqa: E402


class ImageGuardrailTests(unittest.TestCase):
    def classify(self, reply):
        with patch.object(llm, "ask_vision", return_value=reply):
            return chat_tools.classify_uploaded_image(b"image")

    def test_only_an_exact_research_figure_reply_passes(self):
        for reply in ("RESEARCH_FIGURE", " research_figure. ", "Label: RESEARCH_FIGURE"):
            with self.subTest(reply=reply):
                self.assertEqual(self.classify(reply), "RESEARCH_FIGURE")

    def test_negated_or_mixed_replies_do_not_pass_as_figures(self):
        # agy r4 #2: the first label found anywhere used to win.
        for reply in ("Not a RESEARCH_FIGURE; this is a patient's MRI.",
                      "RESEARCH_FIGURE or PERSONAL_MEDICAL",
                      "It looks like a RESEARCH_FIGURE of a personal scan"):
            with self.subTest(reply=reply):
                self.assertNotEqual(self.classify(reply), "RESEARCH_FIGURE")

    def test_any_personal_medical_mention_fails_closed(self):
        for reply in ("PERSONAL_MEDICAL", "Label: PERSONAL_MEDICAL", "not PERSONAL_MEDICAL, RESEARCH_FIGURE"):
            with self.subTest(reply=reply):
                self.assertEqual(self.classify(reply), "PERSONAL_MEDICAL")


class FramingTests(unittest.TestCase):
    def test_site_refuses_to_be_framed_by_other_origins(self):
        config = json.loads((ROOT / "vercel.json").read_text())
        headers = {h["key"]: h["value"] for rule in config["headers"] if rule["source"] == "/(.*)"
                   for h in rule["headers"]}
        self.assertEqual(headers["Content-Security-Policy"], "frame-ancestors 'self'")
        self.assertEqual(headers["X-Frame-Options"], "SAMEORIGIN")

    def test_shared_js_never_hides_disclaimers_or_footer(self):
        js = (ROOT / "shared.js").read_text()
        frame = js[js.index("window.self !== window.top") - 400:js.index("/* Accessibility: skip-to-content")]
        self.assertNotIn("footer", frame.split("*/", 1)[1])
        self.assertNotIn("not medical advice'", frame)
        self.assertIn("window.top.location.origin === window.location.origin", frame)

    def test_studio_shell_is_retired(self):
        html = (ROOT / "studio.html").read_text()
        # Pointed at the dashboard until 2026-12-28, when the dashboard was
        # retired in turn; both now land on the home page.
        self.assertIn('url=index.html', html)
        for stale in ("Auto-refresh active", "gemma4:26b", "65 papers", "42 candidates"):
            self.assertNotIn(stale, html)
        self.assertIn("not medical advice", html)


if __name__ == "__main__":
    unittest.main()
