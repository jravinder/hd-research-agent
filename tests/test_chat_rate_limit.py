"""Rate limit before paid model calls (Codex critique r2 #3).
Run: python3 tests/test_chat_rate_limit.py."""
import io
import json
import unittest
from unittest.mock import Mock, patch

from test_chat_security import chat


def post(ip, origin=None):
    handler = chat.handler.__new__(chat.handler)
    body = json.dumps({"message": "What is HTT lowering?"}).encode()
    handler.headers = {"Content-Length": str(len(body)), "x-forwarded-for": f"{ip}, 10.0.0.1"}
    if origin:
        handler.headers["Origin"] = origin
    handler.rfile = io.BytesIO(body)
    handler.wfile = io.BytesIO()
    handler.send_response = Mock()
    handler.send_header = Mock()
    handler.end_headers = Mock()
    handler.do_POST()
    headers = {c.args[0]: c.args[1] for c in handler.send_header.call_args_list}
    return handler.send_response.call_args.args[0], json.loads(handler.wfile.getvalue()), headers


class RateLimitTests(unittest.TestCase):
    def setUp(self):
        chat._local_hits.clear()
        patches = [
            patch.object(chat, "_REDIS_URL", ""),
            patch.object(chat, "USE_SARVAM", False),
            patch.object(chat, "run_agentic", return_value={
                "response": "ok", "answer_status": "complete", "sources": [], "tools_used": []}),
        ]
        self.model = None
        for p in patches:
            m = p.start()
            self.addCleanup(p.stop)
            if p.attribute == "run_agentic":
                self.model = m

    def test_burst_over_limit_gets_429_and_skips_model_call(self):
        burst = chat.RATE_LIMITS[0][1]
        for _ in range(burst):
            self.assertEqual(post("203.0.113.5")[0], 200)
        status, body, headers = post("203.0.113.5")
        self.assertEqual(status, 429)
        self.assertEqual(body["error"], chat.RATE_LIMIT_ERROR)
        self.assertEqual(headers["Retry-After"], "60")
        self.assertEqual(self.model.call_count, burst)

    def test_other_client_is_not_blocked(self):
        for _ in range(chat.RATE_LIMITS[0][1] + 1):
            post("203.0.113.5")
        self.assertEqual(post("198.51.100.7")[0], 200)

    def test_minute_window_resets_but_daily_cap_holds(self):
        (w1, n1), (w2, n2) = chat.RATE_LIMITS
        t = 1_000_000.0
        for i in range(n2):
            self.assertFalse(chat._over_limit("ip", now=t + i * (w1 / n1 + 1)))
        self.assertTrue(chat._over_limit("ip", now=t + n2 * (w1 / n1 + 1)))
        self.assertFalse(chat._over_limit("ip", now=t + w2 + n2 * (w1 / n1 + 1) + 1))

    def test_shared_counter_is_used_when_configured(self):
        resp = Mock()
        resp.json.return_value = [{"result": 9}, {"result": 1}, {"result": 9}, {"result": 1}]
        with patch.object(chat, "_REDIS_URL", "https://redis.example"), \
             patch.object(chat, "_REDIS_TOKEN", "t"), \
             patch.object(chat.requests, "post", return_value=resp) as call:
            self.assertTrue(chat._over_limit("ip"))
        self.assertEqual(call.call_args.args[0], "https://redis.example/pipeline")
        self.assertEqual(chat._local_hits, {})

    def test_shared_counter_failure_blocks_paid_model_call(self):
        with patch.object(chat, "_REDIS_URL", "https://redis.example"), \
             patch.object(chat, "_REDIS_TOKEN", "t"), \
             patch.object(chat.requests, "post", side_effect=OSError("down")), \
             self.assertLogs(level="WARNING"):
            status, body, _ = post("198.51.100.8")
        self.assertEqual(status, 503)
        self.assertIn("temporarily unavailable", body["error"])
        self.model.assert_not_called()
        self.assertEqual(chat._local_hits, {})

    def test_incomplete_shared_counter_configuration_blocks_paid_model_call(self):
        with patch.object(chat, "_REDIS_URL", "https://redis.example"), \
             patch.object(chat, "_REDIS_TOKEN", ""), \
             self.assertLogs(level="WARNING"):
            status, _, _ = post("198.51.100.9")
        self.assertEqual(status, 503)
        self.model.assert_not_called()

    def test_cors_only_for_own_origin(self):
        _, _, own = post("192.0.2.1", origin="https://hdresearch.xyz")
        _, _, other = post("192.0.2.2", origin="https://evil.example")
        self.assertEqual(own["Access-Control-Allow-Origin"], "https://hdresearch.xyz")
        self.assertNotIn("Access-Control-Allow-Origin", other)


if __name__ == "__main__":
    unittest.main()
