"""Round-seven regressions for evidence integrity and research summaries."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from src import evidence_synthesizer, knowledge_base
from src.agents import digest_writer, social_watcher


class RoundSevenRegressions(unittest.TestCase):
    def test_nested_pmc_section_does_not_claim_child_paragraph(self):
        outer = "Methods paragraph " * 5
        inner = "Results paragraph " * 5
        xml = ("<article><body><sec><title>Methods</title><boxed-text><p>" + outer
               + "</p></boxed-text><sec><title>Results</title><p>" + inner
               + "</p></sec></sec></body></article>")
        sections = knowledge_base.parse_pmc_xml(xml)
        by_name = {item["section"]: item["text"] for item in sections}
        self.assertIn(outer.strip(), by_name["Methods"])
        self.assertNotIn(inner.strip(), by_name["Methods"])
        self.assertIn(inner.strip(), by_name["Results"])

    def test_one_long_paragraph_is_split_within_chunk_budget(self):
        paragraph = "alpha beta gamma delta epsilon " * 8
        chunks = knowledge_base.chunk_sections(
            [{"section": "Results", "text": paragraph}], max_chunk=40)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(item["text"]) <= 40 for item in chunks))
        self.assertEqual(" ".join(" ".join(c["text"] for c in chunks).split()),
                         " ".join(paragraph.split()))

    def test_funding_axis_requires_a_whole_drug_name(self):
        tracker = {"hypotheses": [{"id": "h1", "drug": "Drug A", "scores": [75]}]}
        funding = {"top_projects": [{"title": "Drug AB exploratory grant"}]}
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(evidence_synthesizer, "DATA", Path(temp)), \
                patch.object(evidence_synthesizer, "_load", side_effect=lambda name: {
                    "hypotheses_tracker.json": tracker, "funding.json": funding,
                }.get(name)):
            brief = evidence_synthesizer.synthesize()
        self.assertFalse(brief["candidates"][0]["funding_theme_match"])

    def test_failed_social_scans_do_not_replace_successful_feed(self):
        with tempfile.TemporaryDirectory() as temp:
            feed_path = Path(temp) / "social_feed.json"
            original = {"scans": [{"timestamp": "old", "results": []}],
                        "last_run": "old", "total_runs": 1, "alerts": []}
            feed_path.write_text(json.dumps(original))
            with patch.object(social_watcher, "FEED_FILE", feed_path), \
                    patch.object(social_watcher, "run_last30days", return_value=None), \
                    patch.object(social_watcher.time, "sleep"):
                social_watcher.run()
            self.assertEqual(json.loads(feed_path.read_text()), original)

    def test_nonzero_social_script_exit_is_failure(self):
        with tempfile.TemporaryDirectory() as temp:
            script = Path(temp) / "scripts" / "last30days.py"
            script.parent.mkdir()
            script.write_text("")
            result = Mock(returncode=1, stdout="X: 0 posts")
            with patch.object(social_watcher, "SKILL_ROOT", Path(temp)), \
                    patch.object(social_watcher.subprocess, "run", return_value=result):
                self.assertIsNone(social_watcher.run_last30days("HD"))

    def test_unparseable_successful_scan_preserves_previous_feed(self):
        with tempfile.TemporaryDirectory() as temp:
            feed_path = Path(temp) / "social_feed.json"
            original = {"scans": [{"timestamp": "old", "results": []}],
                        "last_run": "old", "total_runs": 1, "alerts": []}
            feed_path.write_text(json.dumps(original))
            outputs = iter(["X: 0 posts\nReddit: 0 threads", "rate limit exceeded"])
            with patch.object(social_watcher, "FEED_FILE", feed_path), \
                    patch.object(social_watcher, "WATCHLIST", [
                        {"id": "one", "query": "one", "why": "test"},
                        {"id": "two", "query": "two", "why": "test"}]), \
                    patch.object(social_watcher, "run_last30days",
                                 side_effect=lambda *args, **kwargs: next(outputs)), \
                    patch.object(social_watcher.time, "sleep"):
                self.assertFalse(social_watcher.run())
            self.assertEqual(json.loads(feed_path.read_text()), original)

    def test_valid_zero_result_summary_is_not_a_failure(self):
        stats = social_watcher.parse_results("X: 0 posts\nReddit: 0 threads")
        self.assertEqual(stats["x_posts"], 0)
        self.assertEqual(stats["reddit_threads"], 0)

    def test_digest_mentions_new_paper_without_model_analysis(self):
        for analysis in (None, {"status": "not_analyzed"}):
            with self.subTest(analysis=analysis):
                paper = {"pmid": "12345678", "title": "New HD discovery", "journal": "Journal",
                         "abstract": "A new finding", "analysis": analysis}
                # A realistic digest cites the paper it was given (#438 requires one).
                with patch.object(digest_writer, "ask", return_value="digest [12345678]") as ask:
                    digest_writer.write_digest([paper], {"hypotheses": []}, {"stats": {}})
                prompt = ask.call_args.args[0]
                self.assertIn("New HD discovery", prompt)
                self.assertIn("Not yet analyzed", prompt)
                self.assertNotIn("No new papers this week", prompt)


if __name__ == "__main__":
    unittest.main()
