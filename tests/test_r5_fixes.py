"""Focused regressions for the round-five review."""

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "api"))

from api import chat
from src import chat_tools, llm
from src.agents import paper_analyzer, paper_scout


def post_chat(body):
    raw = json.dumps(body).encode()
    handler = chat.handler.__new__(chat.handler)
    handler.headers = {"Content-Length": str(len(raw))}
    handler.rfile = io.BytesIO(raw)
    handler.wfile = io.BytesIO()
    handler.send_response = Mock()
    handler.send_header = Mock()
    handler.end_headers = Mock()
    handler.do_POST()
    return handler.send_response.call_args.args[0], json.loads(handler.wfile.getvalue())


class RoundFiveRegressions(unittest.TestCase):
    def test_aistudio_keeps_safety_prompt_with_assistant_first_history(self):
        contents = [
            {"role": "model", "parts": [{"text": "Old assistant claim"}]},
            {"role": "user", "parts": [{"text": "Current question"}]},
        ]
        response = Mock()
        response.json.return_value = {"candidates": []}
        with patch.object(llm, "AISTUDIO_KEY", "test-only"), \
                patch.object(llm.requests, "post", return_value=response) as send:
            llm._aistudio_generate(contents, system="Safety rules")
        sent = send.call_args.kwargs["json"]["contents"]
        self.assertIn("Safety rules", sent[0]["parts"][0]["text"])
        self.assertIn("Current question", sent[-1]["parts"][0]["text"])
        self.assertEqual(contents[-1]["parts"][0]["text"], "Current question")

    def test_analyzer_does_not_save_raw_provider_error(self):
        with patch.object(paper_analyzer, "ask_json", side_effect=RuntimeError("Bearer private-token")):
            result = paper_analyzer.analyze_paper("Study", "Abstract", is_abstract=True)
        self.assertNotIn("private-token", json.dumps(result))
        self.assertFalse(paper_analyzer.is_successful_analysis(result))

    def test_corpus_save_failure_preserves_previous_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "corpus.json"
            path.write_text('{"papers":{"old":{}}}')

            def fail_dump(value, stream, **kwargs):
                stream.write("partial")
                raise OSError("write failed")

            with patch.object(paper_scout, "CORPUS_FILE", path), \
                    patch.object(paper_scout.json, "dump", side_effect=fail_dump), \
                    patch.object(paper_scout, "_data_file", return_value=Path(temp) / "missing.json"):
                with self.assertRaises(OSError):
                    paper_scout.save_corpus({"papers": {"new": {}}})
            self.assertEqual(path.read_text(), '{"papers":{"old":{}}}')

    def test_analysis_log_save_failure_preserves_previous_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "analysis_log.json"
            path.write_text('{"analyzed":{"old":{}}}')

            def fail_dump(value, stream, **kwargs):
                stream.write("partial")
                raise OSError("write failed")

            with patch.object(paper_analyzer, "ANALYSIS_LOG", path), \
                    patch.object(paper_analyzer.json, "dump", side_effect=fail_dump):
                with self.assertRaises(OSError):
                    paper_analyzer.save_analysis_log({"analyzed": {"new": {}}})
            self.assertEqual(path.read_text(), '{"analyzed":{"old":{}}}')

    def test_combination_query_does_not_inherit_single_drug_trial(self):
        validation = {"results": {"h1": {
            "drug": "Metformin", "search_terms": ["Metformin"],
            "verdict": "in_hd_trials", "hd_trial_count": 1, "trials": [],
        }}}
        with patch.object(chat_tools, "_load", return_value=validation):
            result = chat_tools.check_drug_trials("metformin plus aspirin")
            exact = chat_tools.check_drug_trials("metformin")
        self.assertEqual(result["matches"], [])
        self.assertEqual(len(exact["matches"]), 1)

    def test_alias_inside_label_still_matches(self):
        validation = {"results": {"h021": {
            "drug": "Nicotinamide Riboside (NR) / NMN", "search_terms": ["Nicotinamide Riboside", "NR"],
            "verdict": "in_hd_trials"}}}
        with patch.object(chat_tools, "_load", return_value=validation):
            for q in ("NMN", "nr", "nicotinamide riboside"):
                self.assertEqual(len(chat_tools.check_drug_trials(q)["matches"]), 1, q)
            self.assertEqual(chat_tools.check_drug_trials("NMN plus metformin")["matches"], [])

    def test_general_cure_question_reaches_research_model(self):
        bundle = {"response": "Research is ongoing. *Not medical advice.*",
                  "answer_status": "complete", "sources": [], "tools_used": []}
        with patch.object(chat, "run_agentic", return_value=bundle) as model:
            status, response = post_chat({"message": "Is there a cure for Huntington's disease?"})
        self.assertEqual(status, 200)
        model.assert_called_once()
        self.assertNotEqual(response.get("guardrail"), "medical_advice_redirect")


if __name__ == "__main__":
    unittest.main()
