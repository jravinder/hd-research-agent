"""Security and privacy fixes from the agy r1 critique.
Run: python3 tests/test_agy_r1_fixes.py."""
import json
import re
import sys
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_chat_security import chat, request

ROOT = Path(__file__).resolve().parents[1]


class TranslateEndpointRemoved(unittest.TestCase):
    def test_no_public_translate_function(self):
        self.assertFalse((ROOT / "api" / "translate.py").exists())
        config = (ROOT / "vercel.json").read_text()
        self.assertNotIn("translate", config)

    def test_chat_keeps_translation_helpers(self):
        self.assertEqual(chat.detect_language("नमस्ते"), "hi-IN")
        self.assertIn("hi-IN", chat.SUPPORTED_LANGS)


class MessageLengthCap(unittest.TestCase):
    def setUp(self):
        for p in (patch.object(chat, "USE_SARVAM", False),
                  patch.object(chat, "run_agentic", return_value={
                      "response": "ok", "answer_status": "complete", "sources": [], "tools_used": []})):
            self.model = p.start()
            self.addCleanup(p.stop)
        if hasattr(chat, "_over_limit"):
            p = patch.object(chat, "_over_limit", return_value=False)
            p.start()
            self.addCleanup(p.stop)

    def send(self, message):
        return request(json.dumps({"message": message}).encode())

    def test_long_message_rejected_before_model_call(self):
        status, body = self.send("x" * (chat.MAX_MESSAGE_CHARS + 1))
        self.assertEqual(status, 400)
        self.assertIn("too long", body["error"])
        self.model.assert_not_called()

    def test_message_at_limit_accepted(self):
        status, _ = self.send("x" * chat.MAX_MESSAGE_CHARS)
        self.assertEqual(status, 200)
        self.assertEqual(self.model.call_count, 1)


class PrivacyPolicy(unittest.TestCase):
    def test_translate_widget_disclosed_as_loading_on_every_page(self):
        text = (ROOT / "privacy.html").read_text()
        self.assertIn("translate.google.com", (ROOT / "shared.js").read_text())
        self.assertIn("on every page view", text)
        self.assertNotIn("If you use the translation feature", text)
        for name in ("cdn.tailwindcss.com", "fonts.googleapis.com", "Upstash", "Sarvam AI"):
            self.assertIn(name, text)


class GuardrailHypothesisCheck(unittest.TestCase):
    def test_check_five_scans_files(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            (repo / "scripts").mkdir()
            shutil.copy(ROOT / "scripts" / "guardrail-check.sh", repo / "scripts")
            (repo / "bad.md").write_text("We discovered a cure for HD.\n")
            (repo / "prompt.py").write_text('RULE = "NEVER say clinically proven"\n')
            subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
            subprocess.run(["git", "add", "."], cwd=repo, check=True)
            out = subprocess.run(["bash", "scripts/guardrail-check.sh"], cwd=repo,
                                 capture_output=True, text=True).stdout
        section = out.split("Checking hypothesis language...")[1].split("=== Summary")[0]
        self.assertIn("bad.md", section)
        self.assertNotIn("prompt.py", section)


class DockerfileAssets(unittest.TestCase):
    def test_image_copies_every_published_asset(self):
        docker = (ROOT / "Dockerfile").read_text()
        sys.path.insert(0, str(ROOT / "scripts"))
        try:  # #427 moves the list to scripts/public_assets.py.
            from public_assets import PUBLIC_ROOT_ASSETS
            assets = PUBLIC_ROOT_ASSETS - {"version.json"}  # Written at build time.
        except ImportError:
            prepare = (ROOT / "scripts" / "prepare_vercel_static.py").read_text()
            block = re.search(r"for asset_name in \((.*?)\):", prepare, re.S).group(1)
            assets = re.findall(r'"([^"]+)"', block)
        for asset in assets:
            self.assertIn(asset, docker)
        self.assertIn("COPY media ./media", docker)


if __name__ == "__main__":
    unittest.main()
