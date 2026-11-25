"""Patient-count consistency, Open Targets pagination, and experiment versions."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import build_site
import data_fetcher as df
import hdinhd
import publications
from agents import paper_scout


class EnrollmentConsistencyTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / "data").mkdir()
        self.output = root / "preview.html"
        for name, value in (("ROOT", root), ("INDEX_FILE", self.output)):
            context = patch.object(build_site, name, value)
            context.start()
            self.addCleanup(context.stop)
        for name, value in (("load_hypotheses", []), ("published_experiments", [])):
            context = patch.object(build_site, name, return_value=value)
            context.start()
            self.addCleanup(context.stop)
        context = patch.object(build_site.subprocess, "run", return_value=SimpleNamespace(stdout=""))
        context.start()
        self.addCleanup(context.stop)

    def test_headline_uses_the_rows_not_a_stale_total(self):
        build_site.build_page({
            "stats": {"trials_count": 99, "recruiting_count": 99, "total_enrollment": 1, "papers_count": 0},
            "trials": [
                {"nct_id": "NCT1", "title": "One", "status": "RECRUITING", "phase": "PHASE2",
                 "enrollment": 10, "enrollment_type": "ACTUAL", "url": "https://clinicaltrials.gov/study/NCT1"},
                {"nct_id": "NCT2", "title": "Two", "status": "ACTIVE_NOT_RECRUITING", "phase": "PHASE1",
                 "enrollment": 15, "enrollment_type": "ANTICIPATED", "url": "https://clinicaltrials.gov/study/NCT2"},
            ],
        })
        page = self.output.read_text()
        self.assertIn(
            "2 tracked studies, 10 recorded as actual enrollment, 15 recorded as estimated enrollment, 1 recruiting now",
            page,
        )
        self.assertNotIn("99 trials", page)
        self.assertNotIn("99 HD trials", page)
        self.assertIn("NCT1", page)
        self.assertIn("NCT2", page)
        self.assertIn(">10<", page)
        self.assertIn(">15<", page)


class OpenTargetsQueryTests(unittest.TestCase):
    def test_query_sends_required_page_index(self):
        self.assertIn("index: 0", df.OPEN_TARGETS_QUERY)
        captured = {}

        class Response:
            def raise_for_status(self):
                return None
            def json(self):
                return {"data": {"disease": {"associatedTargets": {"rows": [
                    {"target": {"approvedSymbol": "HTT", "approvedName": "huntingtin"}, "score": 0.5},
                ]}}}}

        def post(url, json=None, timeout=None):
            captured["url"] = url
            captured["json"] = json
            return Response()

        with patch.object(df.requests, "post", post):
            rows = df.fetch_open_targets()
        self.assertEqual(rows[0]["symbol"], "HTT")
        self.assertIn("index: 0", captured["json"]["query"])
        self.assertNotIn("page: {size:", captured["json"]["query"])


class VersionTests(unittest.TestCase):
    def test_live_registry_hides_the_empty_qwen_run(self):
        records = publications.load_publications(ROOT)
        canonical = [row["id"] for row in publications.canonical_publications(records)]
        self.assertNotIn("EXP-003", canonical)
        self.assertIn("EXP-003-V2", canonical)
        self.assertIn("EXP-003-GEMMA", canonical)
        self.assertNotIn("EXP-004", canonical)
        self.assertIn("EXP-004-V2", canonical)
        self.assertEqual(publications.validate_publications(ROOT), [])

    def test_partial_without_successor_is_rejected(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name)
        (root / "data").mkdir()
        report = root / "data/experiment_001_report.md"
        report.write_text("# Report\n\n**Date:** March 27, 2026\n", encoding="utf-8")
        results = root / "data/experiment_001_results.json"
        results.write_text("{}\n", encoding="utf-8")
        page = root / "experiment-1.html"
        page.write_text("<!doctype html>", encoding="utf-8")
        import hashlib
        record = {
            "id": "EXP-001", "number": 1, "status": "published", "title": "Partial",
            "question": "What happened?", "method": "Called a model.", "summary": "It did not finish.",
            "limitations": ["Incomplete."], "run_state": "partial", "published_date": "2026-03-27",
            "model": "test", "report": "data/experiment_001_report.md",
            "results": "data/experiment_001_results.json", "page": "experiment-1.html",
            "reviewed_sources": {
                "data/experiment_001_report.md": hashlib.sha256(report.read_bytes()).hexdigest(),
                "data/experiment_001_results.json": hashlib.sha256(results.read_bytes()).hexdigest(),
            },
        }
        (root / "data/experiments.json").write_text(json.dumps([record]), encoding="utf-8")
        errors = publications.validate_publications(root)
        self.assertTrue(any("superseded" in error for error in errors))


class HDinHDTests(unittest.TestCase):
    def test_access_log_does_not_store_oauth_redirect_secrets(self):
        class Session:
            def get(self, url, **_kwargs):
                return SimpleNamespace(
                    url="https://user:password@auth.example/wp-login.php?code=secret-code&access_token=secret-token&state=secret-state#fragment-secret",
                    status_code=200,
                )

        result = hdinhd.probe_access(session=Session())
        with tempfile.TemporaryDirectory() as directory:
            saved = hdinhd.write_access_log(result, Path(directory) / "access.json").read_text()
        for secret in ("password", "secret-code", "secret-token", "secret-state", "fragment-secret"):
            self.assertNotIn(secret, saved)
        self.assertIn("https://auth.example/wp-login.php", saved)
        self.assertTrue(result["checks"][-1]["blocked"])

    def test_blocker_does_not_invent_rows(self):
        result = hdinhd.ingest_catalog({"blocker": "account required", "source": "live-probe"})
        self.assertEqual(result["rows"], [])
        self.assertIn("account", result["blocker"])

    def test_fixture_covers_every_kind_and_is_marked_synthetic(self):
        ingested = hdinhd.ingest_catalog(hdinhd.load_fixture())
        self.assertEqual({row["kind"] for row in ingested["rows"]}, set(hdinhd.KINDS))
        self.assertTrue(all(row["synthetic"] for row in ingested["rows"]))
        self.assertEqual(ingested["source"], "synthetic-fixture-not-hdinhd")


class PaperScoutWindowTests(unittest.TestCase):
    def test_lookback_covers_the_may_gap(self):
        days = paper_scout._lookback_days({"last_run": "2026-05-05T15:34:46"}, None)
        self.assertGreaterEqual(days, 150)
        self.assertLessEqual(days, 400)
        self.assertEqual(paper_scout._lookback_days({"last_run": "2026-05-05T15:34:46"}, 14), 14)


if __name__ == "__main__":
    unittest.main()
