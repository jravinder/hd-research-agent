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


# A question the router does not recognise, so the model plans for itself.
UNROUTED = "Why does any of this matter for a family like mine?"


TRIALS = {"count": 1, "trials": [{"nct_id": "NCT05243017", "title": "AMT-130"}]}


class ToolTurnTests(unittest.TestCase):
    def test_last_tool_round_does_not_offer_tools_again(self):
        """The follow-up call must compose, not ask for more tools."""
        seen = []

        def fake(prompt, tools, **kwargs):
            seen.append(list(tools))
            if len(seen) == 1:
                return "", [{"name": "get_target_info", "args": {"gene": "MSH3"}}]
            # No [PMID] here: this fixture returns no paper evidence, and a
            # citation the evidence cannot support is replaced by design.
            return "<answer>MSH3 drives somatic expansion.</answer>", []

        with patch.object(chat, "ask_with_tools", side_effect=fake), \
             patch.object(chat, "dispatch", return_value={"matches": []}), \
             patch.object(chat, "ask", side_effect=AssertionError("third call")):
            out = chat.run_agentic(UNROUTED)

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
            chat.run_agentic(UNROUTED)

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
            chat.run_agentic(UNROUTED)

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
            out = chat.run_agentic(UNROUTED)

        self.assertEqual(len(calls), 1, "one call, then the budget is spent")
        self.assertEqual(out["answer_status"], "source_fallback")
        self.assertIn("narrower question", out["response"])
        self.assertIn("not medical advice", out["response"])

    def test_provider_timeout_returns_the_honest_message_not_an_error(self):
        with patch.object(chat, "ask_with_tools", side_effect=requests.Timeout("slow")):
            out = chat.run_agentic(UNROUTED)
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


class RouterTests(unittest.TestCase):
    """Questions that name what they want skip the call where the model plans.

    Two provider calls at about twenty seconds each is what pushed the trials
    and target questions past the limit with nothing to show.
    """

    def test_a_trials_question_goes_straight_to_the_trials_tool(self):
        plan = chat.plan_tools("Which HD trials are recruiting right now?")
        self.assertEqual([name for name, _ in plan], ["get_clinical_trials"])
        self.assertEqual(plan[0][1]["status"], "RECRUITING")

    def test_a_gene_question_looks_up_the_target_and_the_papers(self):
        plan = chat.plan_tools("What is MSH3 and why does it matter in HD?")
        self.assertEqual([name for name, _ in plan], ["get_target_info", "search_papers"])
        self.assertEqual(plan[0][1]["gene"], "MSH3")

    def test_common_capitals_are_not_mistaken_for_genes(self):
        self.assertEqual(chat.plan_tools("What is HD and how is DNA involved?"), [])

    def test_an_open_question_still_lets_the_model_plan(self):
        self.assertEqual(chat.plan_tools("Is there any hope for my family?"), [])

    def test_a_question_pointing_back_at_the_conversation_is_not_routed(self):
        """What to look up depends on what was said, so the model plans it."""
        self.assertEqual(chat.plan_tools("What evidence supports that?"), [])
        self.assertEqual([n for n, _ in chat.plan_tools("Is MSH3 behind that?")],
                         ["get_target_info", "search_papers"])

    def test_a_routed_question_costs_one_provider_call(self):
        calls = []

        def fake_ask(prompt, tools, **kwargs):
            calls.append((prompt, list(tools)))
            return "Three trials are recruiting [NCT05243017].", []

        with patch.object(chat, "ask_with_tools", side_effect=fake_ask), \
             patch.object(chat, "dispatch", return_value=TRIALS) as disp:
            out = chat.run_agentic("Which HD trials are recruiting right now?")

        self.assertEqual(len(calls), 1, "one call, and it writes the answer")
        self.assertEqual(calls[0][1], [], "no tools are offered on that call")
        self.assertEqual(out["answer_status"], "complete")
        self.assertEqual(out["tools_used"], ["get_clinical_trials"])
        disp.assert_called_once()

    def test_an_unusable_answer_falls_back_to_the_model_planning(self):
        answers = [("", []), ("Planned answer.", [])]
        with patch.object(chat, "ask_with_tools", side_effect=lambda *a, **k: answers.pop(0)), \
             patch.object(chat, "dispatch", return_value=TRIALS):
            out = chat.run_agentic("Which HD trials are recruiting right now?")
        self.assertEqual(out["response"], "Planned answer.")


class FastPathCostTests(unittest.TestCase):
    """Generation time rises with what the model reads and writes.

    Live, one call on the routed path still spent most of the budget, so that
    path sends a smaller payload and asks for a shorter answer.
    """

    def test_the_routed_payload_is_smaller_than_the_general_cap(self):
        self.assertLess(chat.FAST_TOOL_RESULT_CHARS, chat.TOOL_RESULT_CHARS)
        block = chat._format_tool_result_for_model(
            "search_papers", {"query": "x"}, {"text": "y" * 50000},
            chat.FAST_TOOL_RESULT_CHARS)
        self.assertLessEqual(len(block), chat.FAST_TOOL_RESULT_CHARS + 200)

    def test_the_routed_answer_is_capped(self):
        seen = {}

        def fake(prompt, tools, **kwargs):
            seen.update(kwargs)
            return "Two trials are recruiting [NCT05243017].", []

        with patch.object(chat, "ask_with_tools", side_effect=fake), \
             patch.object(chat, "dispatch", return_value=TRIALS):
            chat.run_agentic("Which HD trials are recruiting right now?")

        self.assertEqual(seen.get("max_output_tokens"), chat.FAST_ANSWER_TOKENS)


class ToolPayloadTests(unittest.TestCase):
    def test_tool_result_sent_back_to_the_model_is_bounded(self):
        block = chat._format_tool_result_for_model(
            "search_papers", {"query": "x"}, {"text": "y" * 50000})
        self.assertLessEqual(len(block), chat.TOOL_RESULT_CHARS + 200)
        self.assertIn("truncated", block)


class HypothesisRouteTests(unittest.TestCase):
    """The scored drug ideas have their own tool; questions about them used to
    reach for experiment findings and come back empty."""

    def test_a_scoring_question_is_routed_to_the_hypotheses_tool(self):
        plan = chat.plan_tools("Which drug ideas scored highest?")
        self.assertEqual([name for name, _ in plan], ["get_drug_hypotheses"])

    def test_a_question_about_the_method_does_not_filter_the_list_by_its_words(self):
        plan = chat.plan_tools("How does your drug repurposing scoring work?")
        self.assertEqual(plan[0][1]["query"], "")

    def test_a_named_drug_keeps_its_words_as_the_filter(self):
        plan = chat.plan_tools("Is metformin one of your repurposing candidates?")
        self.assertIn("metformin", plan[0][1]["query"])

    def test_the_tool_returns_scored_ideas_newest_score_first(self):
        from src.chat_tools import get_drug_hypotheses
        result = get_drug_hypotheses(n=3)
        self.assertEqual(result["count"], 3)
        scores = [h["score"] for h in result["hypotheses"]]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertIn("scale", result["scoring"])
        for h in result["hypotheses"]:
            self.assertTrue(h["source_url"].startswith("hypotheses.html#"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
