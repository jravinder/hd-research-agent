"""Offline regressions for autoresearch evidence and checkpoints."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import autoresearch as ar  # noqa: E402
from agents import wiki_compiler as wiki  # noqa: E402


class AutoresearchRound14Tests(unittest.TestCase):
    def test_unrelated_paper_is_not_supporting_evidence(self):
        hypothesis = {"drug": "Drug A", "hd_target": "HTT"}
        analyses = [
            {"paper": {"title": "Drug B study"}, "analysis": {"key_finding": "Drug B failed to help HTT"}},
            {"paper": {"title": "Drug A study"}, "analysis": {"key_finding": "Drug A changed a marker"}},
        ]
        matched = ar.matching_papers(hypothesis, analyses)
        self.assertEqual(matched, [analyses[1]])
        # A realistic reply carries the breakdown the prompt asks for (#433 uses it).
        reply = {"score": 96, "breakdown": {"mechanism": 25, "evidence": 25, "feasibility": 21, "novelty": 25}}
        with patch.object(ar, "ask_json", return_value=reply) as ask:
            self.assertEqual(ar.score_hypothesis(hypothesis, []), 75)
        self.assertNotIn("Drug B", ask.call_args.args[0])

    def test_scoring_outage_is_unavailable_instead_of_zero(self):
        with patch.object(ar, "ask_json", side_effect=TimeoutError("provider offline")):
            self.assertIsNone(ar.score_hypothesis({"drug": "Drug A"}, []))
        with patch.object(ar, "ask_json", return_value={}):
            self.assertIsNone(ar.score_hypothesis({"drug": "Drug A"}, []))

    def test_cycle_checkpoints_full_state_and_resumes(self):
        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            state = {"cycles_completed": 0, "papers_analyzed": 0, "hypotheses_count": 0,
                     "best_hypotheses": [], "previous_queries": []}
            with patch.object(ar, "generate_research_questions", return_value=["first query"]), \
                    patch.object(ar, "search_pubmed", return_value=[]), \
                    patch.object(ar, "generate_hypotheses", return_value=[{"drug": "Drug A", "score": 80}]), \
                    patch.object(ar, "score_hypothesis", return_value=80):
                ar.run_cycle(1, state, run_dir)
            recovered = ar.load_state(run_dir)
            self.assertEqual(recovered["cycles_completed"], 1)
            self.assertEqual(recovered["previous_queries"], ["first query"])
            self.assertEqual(recovered["best_hypotheses"][0]["drug"], "Drug A")
            self.assertFalse((run_dir / "knowledge_state.json.tmp").exists())

    def test_failed_score_is_retried_after_restart(self):
        with tempfile.TemporaryDirectory() as directory:
            run_dir = Path(directory)
            state = {"cycles_completed": 0, "papers_analyzed": 0, "hypotheses_count": 0,
                     "best_hypotheses": [], "previous_queries": []}
            with patch.object(ar, "generate_research_questions", return_value=[]), \
                    patch.object(ar, "generate_hypotheses", side_effect=[[{"drug": "Drug A"}], []]), \
                    patch.object(ar, "score_hypothesis", side_effect=[None, 80]):
                ar.run_cycle(1, state, run_dir)
                recovered = ar.load_state(run_dir)
                self.assertEqual(len(recovered["pending_scores"]), 1)
                self.assertNotIn("score", recovered["pending_scores"][0]["hypothesis"])
                ar.run_cycle(2, recovered, run_dir)
            finished = ar.load_state(run_dir)
            self.assertEqual(finished["pending_scores"], [])
            self.assertEqual(finished["best_hypotheses"][0]["score"], 80)

    def test_negative_result_counts_as_successful_analysis(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data = root / "data"
            pages = root / "wiki"
            data.mkdir()
            pages.mkdir()
            (data / "experiment_001_results.json").write_text(json.dumps({
                "analyses": [{"analysis": {"main_finding": "Treatment failed to improve symptoms"}}],
                "papers_analyzed": 1,
            }))
            with patch.object(wiki, "DATA_DIR", data), patch.object(wiki, "WIKI_DIR", pages):
                rows = wiki.compile_methods()
            self.assertEqual(rows[0]["successful"], 1)


if __name__ == "__main__":
    unittest.main()
