"""Offline regressions for incomplete hosted responses found during #278 QA."""

import base64
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "api"))
import chat
from src import llm
from test_chat_security import PNG, request


def candidate(parts, reason="STOP"):
    return {"candidates": [{"finishReason": reason, "content": {"parts": parts}}]}


DRAFT = (
    "` tags.\n    * Use the specific format: **Summary**, **What the evidence here says**.\n"
    "    * End with the mandatory disclaimer.\n\n**Summary**\nThe design concept was"
)
STUDY_RESULT = {"experiments": [{"id": "EXP-011"}]}


class ChatCompletionTests(unittest.TestCase):
    def test_research_answer_without_tool_evidence_is_not_published(self):
        invented = "<answer>AMT-130 cures HD [12345678].</answer>"
        # plan_tools would look the question up itself, which is grounding of
        # its own; this test is about a model that skips tools altogether.
        with patch.object(chat, "ask_with_tools", return_value=(invented, [])), \
                patch.object(chat, "plan_tools", return_value=[]):
            out = chat.run_agentic("What does research say about AMT-130?")
        self.assertEqual(out["answer_status"], "source_fallback")
        self.assertNotIn("cures HD", out["response"])
        self.assertEqual(out["sources"], [])
        self.assertEqual(out["tools_used"], [])

    def test_model_tool_fanout_is_bounded(self):
        calls = [{"name": "search_papers", "args": {"query": str(i)}} for i in range(20)]
        with patch.object(chat, "ask_with_tools", side_effect=[("", calls), ("Final answer.", [])]), \
                patch.object(chat, "dispatch", return_value={"results": []}) as dispatch:
            # A question the router does not recognise, so the model plans.
            chat.run_agentic("Help me understand all of this")
        self.assertEqual(dispatch.call_count, 3)

    def test_thought_parts_are_not_answer_text(self):
        data = candidate([{"text": "private drafting", "thought": True}, {"text": "Final answer."}])
        self.assertEqual(llm._aistudio_text_from_response(data), "Final answer.")

    def test_incomplete_and_blocked_candidates_are_not_answers(self):
        for reason in ("MAX_TOKENS", "SAFETY", "RECITATION", "OTHER"):
            with self.subTest(reason=reason):
                with self.assertRaises(llm.IncompleteResponseError):
                    llm._aistudio_text_from_response(candidate([{"text": "A partial sentence"}], reason))

    def test_default_output_budget_and_explicit_override(self):
        response = Mock()
        response.json.return_value = candidate([{"text": "Done."}])
        with patch.object(llm, "AISTUDIO_KEY", "synthetic-test-key"), \
                patch.object(llm.requests, "post", return_value=response) as post, \
                patch.dict(os.environ, {}, clear=True):
            llm._aistudio_generate([{"role": "user", "parts": [{"text": "question"}]}])
            self.assertEqual(post.call_args.kwargs["json"]["generationConfig"]["maxOutputTokens"], 2048)
            os.environ["HD_MAX_OUTPUT_TOKENS"] = "1024"
            llm._aistudio_generate([{"role": "user", "parts": [{"text": "question"}]}])
            self.assertEqual(post.call_args.kwargs["json"]["generationConfig"]["maxOutputTokens"], 1024)

    def test_drafting_instructions_are_rejected_even_with_answer_headings(self):
        self.assertTrue(chat.looks_like_leaked_reasoning(DRAFT))

    def test_literal_tag_mention_does_not_become_an_answer(self):
        raw = "I should use `<answer>` tags.\n" + DRAFT
        cleaned = chat.strip_reasoning(raw)
        self.assertTrue(not cleaned or chat.looks_like_leaked_reasoning(cleaned))

    def test_real_answer_block_survives_literal_tag_mention(self):
        raw = "Use `<answer>` tags.\n<answer>EXP-011 was not tested in people.</answer>"
        self.assertEqual(chat.strip_reasoning(raw), "EXP-011 was not tested in people.")

    def test_incomplete_synthesis_uses_registry_evidence(self):
        calls = [{"name": "get_experiment_findings", "args": {"experiment": "EXP-011"}}]
        with patch.object(chat, "ask_with_tools", side_effect=[("", calls), llm.IncompleteResponseError()]), \
                patch.object(chat, "dispatch", return_value=STUDY_RESULT):
            out = chat.run_agentic("Was EXP-011 tested in people?")
        self.assertEqual(out["answer_status"], "source_fallback")
        self.assertIn("EXP-011", out["response"])
        self.assertIn("not medical advice", out["response"])
        self.assertIn("not", out["response"].lower())
        self.assertIn("Limitations", out["response"])
        self.assertIn("could not complete", out["response"])
        self.assertEqual(out["sources"][0]["experiment_id"], "EXP-011")

    def test_draft_synthesis_uses_registry_evidence_not_model_prose(self):
        calls = [{"name": "get_experiment_findings", "args": {"experiment": "EXP-011"}}]
        with patch.object(chat, "ask_with_tools", side_effect=[("", calls), (DRAFT, [])]), \
                patch.object(chat, "dispatch", return_value=STUDY_RESULT):
            out = chat.run_agentic("Explain that to me")
        self.assertEqual(out["answer_status"], "source_fallback")
        self.assertNotIn("specific format", out["response"])
        self.assertIn("EXP-011", out["response"])

    def test_incomplete_forced_composition_and_initial_turn_do_not_leak(self):
        calls = [{"name": "get_experiment_findings", "args": {"experiment": "EXP-011"}}]
        with patch.object(chat, "ask_with_tools", side_effect=[("", calls), ("", calls)]), \
                patch.object(chat, "ask", side_effect=llm.IncompleteResponseError()), \
                patch.object(chat, "dispatch", return_value=STUDY_RESULT):
            out = chat.run_agentic("Explain that to me")
        self.assertEqual(out["answer_status"], "source_fallback")
        with patch.object(chat, "ask_with_tools", side_effect=llm.IncompleteResponseError()):
            out = chat.run_agentic("Explain that to me")
        self.assertEqual(out["answer_status"], "source_fallback")
        self.assertIn("not medical advice", out["response"])

    def test_incomplete_vision_does_not_publish_partial_interpretation(self):
        with patch.object(chat, "dispatch", return_value={"results": []}), \
                patch.object(chat, "ask_vision", side_effect=llm.IncompleteResponseError()):
            out = chat.run_vision("Explain this figure", b"synthetic-image")
        self.assertEqual(out["answer_status"], "source_fallback")
        self.assertIn("not medical advice", out["response"])

    def test_incomplete_personal_image_classification_fails_closed_at_http_boundary(self):
        response = Mock()
        response.json.return_value = candidate([{"text": "PERSONAL_MEDICAL"}], "MAX_TOKENS")
        with patch.object(llm, "BACKEND", "aistudio"), \
                patch.object(llm, "AISTUDIO_KEY", "synthetic-test-key"), \
                patch.object(llm.requests, "post", return_value=response) as post, \
                patch.object(chat, "run_vision") as interpret, self.assertLogs(level="ERROR"):
            status, body = request(json.dumps({"image_b64": base64.b64encode(PNG).decode()}).encode())
        self.assertEqual(status, 500)
        self.assertEqual(post.call_count, 1)
        interpret.assert_not_called()
        self.assertNotIn("PERSONAL_MEDICAL", json.dumps(body))

    def test_same_line_thought_and_answer_blocks_are_safe_at_http_boundary(self):
        response = Mock()
        response.json.return_value = candidate([{
            "text": "<think>Private drafting text.</think><answer>**Summary**\nAn unbuilt concept.</answer>"
        }])
        with patch.object(llm, "BACKEND", "aistudio"), \
                patch.object(llm, "AISTUDIO_KEY", "synthetic-test-key"), \
                patch.object(llm.requests, "post", return_value=response), \
                patch.object(chat, "dispatch", return_value={"results": [{"pmid": "12345678", "text": "Evidence"}]}), \
                patch.object(chat, "ask_with_tools", side_effect=[
                    ("", [{"name": "search_papers", "args": {"query": "EXP-011"}}]),
                    ("<answer>**Summary**\nAn unbuilt concept.</answer>", []),
                ]):
            status, body = request(b'{"message":"Explain EXP-011"}')
        self.assertEqual(status, 200)
        self.assertEqual(body["answer_status"], "complete")
        self.assertEqual(body["response"], "**Summary**\nAn unbuilt concept.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
