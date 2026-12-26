"""The local preview must select its backend and serve only public files."""

import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


class LocalPreviewBackendTests(unittest.TestCase):
    def test_local_preview_serves_only_public_files(self):
        from scripts import local_server

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "chat.html").write_text("public page")
            (root / ".env").write_text("GEMINI_API_KEY=private")
            (root / "data").mkdir()
            (root / "data" / "private_notes.json").write_text("private research")

            def get(path):
                handler = object.__new__(local_server.CombinedHandler)
                handler.path = path
                handler.wfile = io.BytesIO()
                responses = []
                handler.send_response = lambda status: responses.append(status)
                handler.send_header = lambda *args: None
                handler.end_headers = lambda: None
                handler.log_message = lambda *args: None
                handler.do_GET()
                return responses[0], handler.wfile.getvalue()

            with patch.object(local_server, "REPO", root):
                self.assertEqual(get("/chat.html"), (200, b"public page"))
                self.assertEqual(get("/.env")[0], 404)
                self.assertEqual(get("/data/private_notes.json")[0], 404)

    def test_local_preview_keeps_ollama(self):
        env = dict(os.environ, HD_LLM_BACKEND="ollama")
        result = subprocess.run(
            [sys.executable, "-B", "-c", "import scripts.local_server; import src.llm; "
             "print(src.llm.BACKEND)"],
            cwd=ROOT, env=env, capture_output=True, text=True, check=True,
        )
        self.assertEqual(result.stdout.strip(), "ollama")

    def test_serverless_entrypoint_still_forces_aistudio(self):
        env = dict(os.environ, HD_LLM_BACKEND="ollama")
        env.pop("HD_LOCAL_PREVIEW", None)
        result = subprocess.run(
            [sys.executable, "-B", "-c", "import api.chat; import src.llm; "
             "print(src.llm.BACKEND)"],
            cwd=ROOT, env=env, capture_output=True, text=True, check=True,
        )
        self.assertEqual(result.stdout.strip(), "aistudio")


if __name__ == "__main__":
    unittest.main()
