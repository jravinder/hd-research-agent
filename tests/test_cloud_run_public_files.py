"""Cloud Run must serve only files deliberately published by the site."""

import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path
from http.client import HTTPConnection

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from cloud_run_server import CombinedHandler  # noqa: E402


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


if __name__ == "__main__":
    unittest.main()
