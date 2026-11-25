"""Cloud Run must serve only files deliberately published by the site."""

import io
import sys
import threading
import unittest
from email.message import Message
from http.server import ThreadingHTTPServer
from pathlib import Path
from http.client import HTTPConnection

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from cloud_run_server import CombinedHandler, _DelegatingChatHandler  # noqa: E402


class CloudRunPublicFilesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), CombinedHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def status(self, path):
        # http.client sends the path as written, with any ".." segments.
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        try:
            connection.request("GET", path)
            response = connection.getresponse()
            response.read()
            return response.status
        finally:
            connection.close()

    def test_private_data_and_source_are_not_served(self):
        for path in (
            "/data/social_raw/huntingtons-disease-treatment-raw.md",
            "/data/analysis_log.json",
            "/src/llm.py",
            "/scripts/cloud_run_server.py",
            "/data/experiment_999_unpublished_report.md",
            # Moved from #421: config, dotfiles, and ".." inside a public folder.
            "/vercel.json", "/Dockerfile", "/.gitignore", "/media/VIDEO_SCRIPT.md",
            "/data/../src/llm.py", "/media/../src/llm.py", "/media/../data/analysis_log.json",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.status(path), 404)

    def test_published_files_remain_available(self):
        for path in (
            "/", "/chat.html", "/shared.css", "/data/data.json",
            "/data/experiment_001_report.md", "/media/demo_figure.png",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.status(path), 200)

class CloudRunChatRateLimitTests(unittest.TestCase):
    def test_chat_rate_limit_ignores_spoofed_forwarded_prefix(self):
        from unittest.mock import patch
        from api import chat

        for spoofed in ("spoofed-client", "another-client"):
            with self.subTest(spoofed=spoofed):
                headers = Message()
                headers["X-Forwarded-For"] = f"{spoofed}, 203.0.113.7, 198.51.100.9"
                handler = _DelegatingChatHandler(
                    io.BytesIO(), io.BytesIO(), headers,
                    "/api/chat", "POST", ("127.0.0.1", 12345),
                )
                with patch.object(chat, "_over_limit", return_value=True) as limited, \
                        patch.object(handler, "_respond") as respond:
                    handler.do_POST()
                respond.assert_called_once()
                self.assertEqual(respond.call_args.args[0], 429)
                self.assertEqual(limited.call_args.args[0], "203.0.113.7")

    def test_chat_rate_limit_uses_peer_without_verified_proxy_chain(self):
        headers = Message()
        headers["X-Forwarded-For"] = "spoofed-client"
        handler = _DelegatingChatHandler(
            io.BytesIO(), io.BytesIO(), headers,
            "/api/chat", "POST", ("127.0.0.1", 12345),
        )
        self.assertEqual(handler._rate_limit_ip(), "127.0.0.1")


if __name__ == "__main__":
    unittest.main()
