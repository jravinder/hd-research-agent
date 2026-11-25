"""Round 17 regressions. Run: python3 tests/test_round17.py (CI has no pytest)."""
import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from src.agents import digest_writer, wiki_compiler  # noqa: E402
from src import build_site  # noqa: E402


class Round17Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_digest_rerun_preserves_previous_output(self):
        outputs = iter(("First research digest", "Revised research digest"))
        with patch.object(digest_writer, "DIGESTS_DIR", self.tmp), \
                patch.object(digest_writer, "load_json", lambda path: {"hypotheses": [{}]}), \
                patch.object(digest_writer, "get_recent_papers", lambda corpus, days=7: []), \
                patch.object(digest_writer, "write_digest", lambda *args: next(outputs)):
            digest_writer.run()
            digest_writer.run()
        texts = [p.read_text() for p in self.tmp.glob("digest-*.md")]
        self.assertEqual(len(texts), 2)
        self.assertTrue(any("First research digest" in t for t in texts))
        self.assertTrue(any("Revised research digest" in t for t in texts))

    def test_wiki_keeps_distinct_targets_for_same_drug(self):
        data, wiki = self.tmp / "data", self.tmp / "wiki"
        data.mkdir()
        wiki.mkdir()
        (data / "experiment_001_results.json").write_text(json.dumps({
            "synthesis": {"new_hypotheses": [
                {"drug": "Test compound", "target": "HTT", "score": 80, "hypothesis": "HTT mechanism"},
                {"drug": "Test compound", "target": "BDNF", "score": 70, "hypothesis": "BDNF mechanism"},
            ]}
        }))
        with patch.object(wiki_compiler, "DATA_DIR", data), patch.object(wiki_compiler, "WIKI_DIR", wiki):
            rows = wiki_compiler.compile_hypotheses()
        self.assertEqual({(r["drug"], r["target"]) for r in rows},
                         {("Test compound", "HTT"), ("Test compound", "BDNF")})
        page = (wiki / "hypotheses.md").read_text()
        self.assertIn("HTT mechanism", page)
        self.assertIn("BDNF mechanism", page)

    def activity(self, results, statuses):
        data = self.tmp / "data"
        data.mkdir(exist_ok=True)
        (data / "pipeline_log.json").write_text(json.dumps([{
            "timestamp": datetime.now(timezone.utc).isoformat(), "mode": "full", "results": results}]))
        (data / "hypotheses_tracker.json").write_text(json.dumps(
            {"hypotheses": [{"status": s} for s in statuses]}))
        with patch.object(build_site, "ROOT", self.tmp), \
                patch.object(build_site, "published_experiments", lambda: []), \
                patch.object(build_site.subprocess, "run", lambda *a, **k: SimpleNamespace(stdout="")):
            return build_site.build_live_activity({})

    def test_failed_pipeline_and_ended_hypotheses_are_not_active(self):
        html = self.activity({"Paper Scout": "failed", "Paper Analyzer": "failed"},
                             ["exploring", "terminated", "known_tested", "deprioritized"])
        self.assertIn("Edge pipeline · failed", html)
        self.assertIn("Active hypotheses · 1", html)
        html = self.activity({"Paper Scout": "ok", "Paper Analyzer": "failed"}, ["exploring"])
        self.assertIn("Edge pipeline · partial", html)

    def test_statuses_the_refiner_sets_still_count_as_active(self):
        # hypothesis_refiner writes "promising" and "unlikely"; an allowlist dropped them.
        html = self.activity({"Paper Scout": "ok"}, ["promising", "unlikely", "terminated"])
        self.assertIn("Active hypotheses · 2", html)


if __name__ == "__main__":
    unittest.main()
