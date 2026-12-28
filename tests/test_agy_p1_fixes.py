"""Regression tests for P1 chat, security, Cloud Run, relevance, and scoring fixes."""

import math
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import api.chat as chat
import autoresearch
import chat_tools
import cloud_run_server
import data_fetcher


class AgyP1FixTests(unittest.TestCase):
    def test_extract_pmids_matches_pmid_prefix_and_plain_brackets(self):
        text = "Findings [PMID 41850723], [PMID: 40522761], and [40650880]."
        self.assertEqual(chat.extract_pmids(text), ["41850723", "40522761", "40650880"])

    def test_final_tool_turn_omits_tool_declarations(self):
        seen_tools = []

        def fake_ask_with_tools(prompt, tools, **kwargs):
            seen_tools.append(list(tools))
            if len(seen_tools) == 1:
                return "", [{"name": "get_clinical_trials", "args": {"limit": 1}}]
            return "<answer>Grounded final answer.</answer>", []

        # plan_tools short-circuits recognizable questions into a single
        # compose call, so switch it off to exercise the model-planned loop.
        with patch.object(chat, "ask_with_tools", side_effect=fake_ask_with_tools), \
             patch.object(chat, "plan_tools", return_value=[]), \
             patch.object(chat, "dispatch", return_value={"count": 1, "trials": []}):
            out = chat.run_agentic("What trials are active?")
        self.assertEqual(len(seen_tools), 2)
        self.assertTrue(len(seen_tools[0]) > 0)
        self.assertEqual(seen_tools[1], [])
        self.assertIn("Grounded final answer", out["response"])

    def test_rate_limit_429_burst_does_not_burn_daily_quota(self):
        chat._local_hits.clear()
        (w1, n1), (_, n2) = chat.RATE_LIMITS
        t = 2_000_000.0
        with patch.object(chat, "_REDIS_URL", ""):
            for _ in range(n1):
                self.assertFalse(chat._over_limit("burst-ip", now=t))
            # Repeated 429 retries inside the same minute must not count toward 24h cap.
            for _ in range(n2 + 10):
                self.assertTrue(chat._over_limit("burst-ip", now=t + 1))
            # Once the minute window passes, the IP must still be allowed.
            self.assertFalse(chat._over_limit("burst-ip", now=t + w1 + 2))

    def test_chat_tools_dispatch_ignores_local_var_names_and_clamps_limits(self):
        # 'trials' and 'out' are local vars inside get_clinical_trials, not parameters.
        res = chat_tools.dispatch("get_clinical_trials", {"status": "recruiting", "limit": -1, "trials": ["bad"], "out": []})
        self.assertNotIn("error", res)
        self.assertLessEqual(len(res.get("trials", [])), 1)
        papers = chat_tools.search_papers("huntingtin", top_k=-1)
        self.assertLessEqual(len(papers.get("results", [])), 1)

    def test_cloud_run_handler_sets_socket_timeout_and_framing_headers(self):
        self.assertIsNotNone(cloud_run_server.CombinedHandler.timeout)
        self.assertGreater(cloud_run_server.CombinedHandler.timeout, 0)
        src = (ROOT / "scripts/cloud_run_server.py").read_text()
        self.assertIn("frame-ancestors 'self'", src)
        self.assertIn("X-Frame-Options", src)

    def test_data_fetcher_rejects_non_hd_substring_false_positives(self):
        for title, abstract in (
            ("5-HTT transporter polymorphism in depression", "Read more at http://example.org in a PhD cage study."),
            ("Spinocerebellar ataxia CAG polyglutamine treatment", "Polyglutamine CAG repeat treatment without HD."),
        ):
            score, reasons = data_fetcher._score_hd_relevance(title, abstract, "Journal", [])
            self.assertEqual(score, 0, f"Expected 0 for off-topic paper: {title}")
            self.assertIn("-not_hd_paper", reasons)
        hd_score, _ = data_fetcher._score_hd_relevance(
            "Huntington's disease striatal HTT lowering trial",
            "Mutant huntingtin reduction in Huntington disease.",
            "Neurology",
            [],
        )
        self.assertGreaterEqual(hd_score, 10)

    def test_autoresearch_nan_and_bool_guardrails(self):
        hyp = {"drug": "DrugX", "hd_target": "HTT", "approval_status": "unverified"}
        with patch.object(autoresearch, "ask_json", return_value={
            "score": 80, "breakdown": {"mechanism": float("nan"), "evidence": 10, "novelty": 10}
        }):
            self.assertIsNone(autoresearch.score_hypothesis(hyp, [{"analysis": {"key_finding": "x"}}]))
        with patch.object(autoresearch, "ask_json", return_value={
            "score": 80, "breakdown": {"mechanism": True, "evidence": 10, "novelty": 10}
        }):
            self.assertIsNone(autoresearch.score_hypothesis(hyp, [{"analysis": {"key_finding": "x"}}]))

    def test_chat_html_landmark_status_model_and_mobile_width(self):
        html = (ROOT / "chat.html").read_text()
        self.assertIn('<main id="main-content"', html)
        self.assertIn('id="status"', html.split("</header>", 1)[1])
        # The live chatbot answers with Gemini Flash-Lite (PRs #584, #585).
        self.assertIn("gemini-3.5-flash-lite", html)
        # Nothing may force a width that a narrow phone cannot fit.
        self.assertNotRegex(html, r'(?<!sm:)(?<!md:)(?<!lg:)\bmin-w-\[\d+px\]')


if __name__ == "__main__":
    unittest.main()
