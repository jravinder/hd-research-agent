"""Cloud Run request logs must not retain URL query values."""

import contextlib
import io
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from cloud_run_server import CombinedHandler


class CloudRunLogPrivacyTests(unittest.TestCase):
    def test_request_log_omits_query_string(self):
        handler = CombinedHandler.__new__(CombinedHandler)
        handler.command = "GET"
        handler.path = "/research.html?question=private-genetic-result"
        handler.requestline = "GET /research.html?question=private-genetic-result HTTP/1.1"
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            handler.log_request(200, 123)
        logged = output.getvalue()
        self.assertIn("GET /research.html", logged)
        self.assertIn("200", logged)
        self.assertNotIn("private-genetic-result", logged)
        self.assertNotIn("question=", logged)

    def test_protocol_error_log_omits_raw_request_line(self):
        handler = CombinedHandler.__new__(CombinedHandler)
        handler.command = "GET"
        handler.path = "/research.html?question=private-genetic-result"
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            handler.log_message("bad request: %s", handler.path)
        self.assertNotIn("private-genetic-result", output.getvalue())


if __name__ == "__main__":
    unittest.main()
