"""The chat loop answers inside its time budget, or says so and keeps the sources.

A live target question used to make three sequential provider calls, pass the
60 second serverless limit and show a bare service error with nothing attached.

Run with: python3 tests/test_chat_budget.py
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

import api.chat as chat


TRIALS = {"count": 1, "trials": [{"nct_id": "NCT05243017", "title": "AMT-130"}]}


class ToolTurnTests(unittest.TestCase):
    def test_last_tool_round_does_not_offer_tools_again(self):
        """The follow-up call must compose, not ask for more tools."""
        seen = []

        def fake(prompt, tools, **kwargs):
            seen.append(list(tools))
            if len(seen) == 1:
                return "", [{"name": "get_target_info", "args": {"gene": "MSH3"}}]
            return "<answer>MSH3 drives somatic expansion [42436050].</answer>", []

        with patch.object(chat, "ask_with_tools", side_effect=fake), \
             patch.object(chat, "dispatch", return_value={"matches": []}), \
             patch.object(chat, "ask", side_effect=AssertionError("third call")):
            out = chat.run_agentic("Why is MSH3 a drug target?")

        self.assertEqual(len(seen), 2, "the answer should take two provider calls")
        self.assertTrue(seen[0], "the first call offers the tools")
        self.assertEqual(seen[1], [], "the last call offers none")
        self.assertEqual(out["answer_status"], "complete")
        self.assertIn("MSH3", out["response"])

    def test_the_answering_turn_keeps_its_reserve(self):
        """A planning call may not spend the time the answer needs.

        On the live site every question came back with the honest "I ran out
        of time" message: the first call plus the tools ate the whole budget,
        so the turn that writes the answer never ran.
        """
        budgets = []

        def fake(prompt, tools, **kwargs):
            budgets.append(kwargs.get("timeout"))
            if len(budgets) == 1:
                return "", [{"name": "get_clinical_trials", "args": {}}]
            return "<answer>Done.</answer>", []

        with patch.object(chat, "ask_with_tools", side_effect=fake), \
             patch.object(chat, "dispatch", return_value=TRIALS):
            chat.run_agentic("Which HD trials are recruiting?")

        self.assertLessEqual(
            budgets[0], chat.CHAT_BUDGET_SECONDS - chat.COMPOSE_RESERVE_SECONDS + 0.5,
            "the planning call is capped so the answer keeps its reserve")
        self.assertGreater(budgets[1], budgets[0],
                           "the answering call may use everything that is left")

    def test_each_call_is_given_the_time_that_is_left(self):
        budgets = []

        def fake(prompt, tools, **kwargs):
            budgets.append(kwargs.get("timeout"))
            if len(budgets) == 1:
                return "", [{"name": "get_clinical_trials", "args": {}}]
            return "<answer>Done.</answer>", []

        with patch.object(chat, "ask_with_tools", side_effect=fake), \
             patch.object(chat, "dispatch", return_value=TRIALS):
            chat.run_agentic("Which HD trials are recruiting?")

        self.assertEqual(len(budgets), 2)
        for value in budgets:
            self.assertIsNotNone(value, "every provider call carries a deadline")
            self.assertLessEqual(value, chat.CHAT_BUDGET_SECONDS)
        self.assertGreater(budgets[1], 0, "the answering call still has time")


class OutOfTimeTests(unittest.TestCase):
    def test_no_second_call_when_too_little_time_is_left(self):
        calls = []

        def fake(prompt, tools, **kwargs):
            calls.append(prompt)
            return "", [{"name": "get_clinical_trials", "args": {}}]

        with patch.object(chat, "ask_with_tools", side_effect=fake), \
             patch.object(chat, "dispatch", return_value=TRIALS), \
             patch.object(chat, "CHAT_BUDGET_SECONDS", 0.0), \
             patch.object(chat, "ask", side_effect=AssertionError("must not compose")):
            out = chat.run_agentic("Which HD trials are recruiting?")

        self.assertEqual(len(calls), 1, "one call, then the budget is spent")
        self.assertEqual(out["answer_status"], "source_fallback")
        self.assertIn("narrower question", out["response"])
        self.assertIn("not medical advice", out["response"])

    def test_provider_timeout_returns_the_honest_message_not_an_error(self):
        with patch.object(chat, "ask_with_tools", side_effect=requests.Timeout("slow")):
            out = chat.run_agentic("Why is MSH3 a drug target?")
        self.assertEqual(out["answer_status"], "source_fallback")
        self.assertIn("longer than the time I have", out["response"])

    def test_retrieved_sources_survive_a_timeout(self):
        papers = {"results": [{"pmid": "42436050", "title": "Somatic expansion",
                               "section": "results", "source_kind": "abstract",
                               "text": "MSH3 drives expansion."}]}
        state = {"n": 0}

        def fake(prompt, tools, **kwargs):
            state["n"] += 1
            if state["n"] == 1:
                return "", [{"name": "search_papers", "args": {"query": "MSH3"}}]
            raise requests.Timeout("slow")

        with patch.object(chat, "ask_with_tools", side_effect=fake), \
             patch.object(chat, "dispatch", return_value=papers):
            out = chat.run_agentic("What do papers say about MSH3?")

        self.assertEqual(out["answer_status"], "source_fallback")
        self.assertEqual([s["pmid"] for s in out["sources"]], ["42436050"])


class ToolPayloadTests(unittest.TestCase):
    def test_tool_result_sent_back_to_the_model_is_bounded(self):
        block = chat._format_tool_result_for_model(
            "search_papers", {"query": "x"}, {"text": "y" * 50000})
        self.assertLessEqual(len(block), chat.TOOL_RESULT_CHARS + 200)
        self.assertIn("truncated", block)


if __name__ == "__main__":
    unittest.main(verbosity=2)
