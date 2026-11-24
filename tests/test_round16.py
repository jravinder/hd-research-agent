"""Round 16 regressions for evidence labels and research run accounting."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "api"))
import chat
from src import autoresearch, build_site, chat_tools
from src.agents import hypothesis_refiner, run_all
from test_chat_security import request


class Round16Tests(unittest.TestCase):
    def test_pmid_prefixed_citation_is_extracted_prioritized_and_reported(self):
        self.assertEqual(chat.extract_pmids("Evidence [PMID 12345678] and [87654321]."),
                         ["12345678", "87654321"])
        sources = [{"pmid": "87654321"}, {"pmid": "12345678"}]
        self.assertEqual(chat._prioritize_cited("See [PMID 12345678]", sources)[0]["pmid"], "12345678")
        bundle = {"response": "Evidence [PMID 12345678]", "answer_status": "complete",
                  "sources": [{"pmid": "12345678"}], "tools_used": []}
        with patch.object(chat, "run_agentic", return_value=bundle):
            status, body = request(b'{"message":"Explain this paper"}')
        self.assertEqual(status, 200)
        self.assertTrue(body["has_inline_citations"])

    def test_malformed_question_list_cannot_start_pubmed_searches(self):
        with patch.object(autoresearch, "ask_json", return_value={"questions": "HD trial?"}), \
                patch.object(autoresearch, "search_pubmed") as search:
            with self.assertRaises(ValueError):
                autoresearch.run_cycle(1, {}, Path("/unused"))
            search.assert_not_called()
        with patch.object(autoresearch, "ask_json", return_value={"questions": ["  HD trial?  "]}):
            self.assertEqual(autoresearch.generate_research_questions({}), ["HD trial?"])

    def test_pipeline_logs_only_new_analysis_not_historical_total(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp)
            log_path = data_dir / "analysis_log.json"
            log_path.write_text(json.dumps({"analyzed": {
                "1111": {"analysis": {"main_finding": "Old finding"}},
            }}))

            def run_agent(name, _script, timeout=600):
                if name == "Paper Analyzer":
                    log_path.write_text(json.dumps({"analyzed": {
                        "1111": {"analysis": {"main_finding": "Old finding"}},
                        "2222": {"analysis": {"main_finding": "New finding"}},
                    }}))
                return True

            with patch.object(run_all, "DATA_DIR", data_dir), \
                    patch.object(run_all, "check_new_papers", return_value=1), \
                    patch.object(run_all, "run_agent", side_effect=run_agent), \
                    patch.object(run_all, "refresh_data", return_value=True), \
                    patch.object(run_all, "build_site", return_value=True), \
                    patch.object(run_all, "save_run_log") as save, \
                    patch.object(sys, "argv", ["run_all.py", "--no-publish"]):
                run_all.main()
            self.assertEqual(save.call_args.args[2], 1)

    def test_only_evidence_from_fetched_pmids_is_saved_and_counted(self):
        hypothesis = {"drug": "Drug", "target": "Target", "rationale": "Why",
                      "scores": [50], "dates": [], "status": "exploring",
                      "evidence_for": ["Legacy claim without citation"], "evidence_against": []}
        paper = SimpleNamespace(pmid="12345678", title="Paper", abstract="Abstract")
        model = {"new_score": 60, "assessment": "Review", "evidence_for": [
            {"pmid": "12345678", "finding": "Measured effect"},
            {"pmid": "99999999", "finding": "Invented support"},
            "Uncited assertion"], "evidence_against": []}
        with patch.object(hypothesis_refiner, "search_pubmed", return_value=["12345678"]), \
                patch.object(hypothesis_refiner, "fetch_papers", return_value=[paper]), \
                patch.object(hypothesis_refiner, "ask_json", return_value=model), \
                patch.object(hypothesis_refiner.time, "sleep"):
            hypothesis_refiner.refine_hypothesis(hypothesis)
        self.assertEqual(hypothesis["evidence_for"], ["Legacy claim without citation",
                         {"pmid": "12345678", "finding": "Measured effect"}])
        markup = build_site.build_hypotheses_html([hypothesis])
        self.assertIn("Cited support: 1", markup)
        self.assertIn("Unverified notes: 1", markup)
        compact = chat_tools._compact_saved_row(hypothesis)
        self.assertEqual(compact["evidence_for"][1]["pmid"], "12345678")


if __name__ == "__main__":
    unittest.main(verbosity=2)
