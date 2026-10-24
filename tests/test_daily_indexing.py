"""Offline contracts for bounded discovery-to-index daily orchestration."""

import contextlib
import io
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import build_site as site
import data_fetcher
import knowledge_base as kb


class DailyIndexingTests(unittest.TestCase):
    def test_clean_runners_rotate_equal_priority_batches_without_publishing_failures(self):
        """Failed attempt metadata need not be published to escape a poisoned batch."""
        papers = {str(i): {"title": f"Paper {i}", "abstract": f"Abstract {i}"}
                  for i in range(1, 22)}
        for retry in (False, True):
            selected_by_day = []
            for offset in (0, 0, 1):
                day = datetime(2026, 10, 24, 8, tzinfo=timezone.utc) + timedelta(days=offset)

                class Clock(datetime):
                    @classmethod
                    def now(cls, tz=None):
                        return day.astimezone(tz) if tz else day.replace(tzinfo=None)

                with self.subTest(retry=retry, day=offset), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    data = root / "data"
                    data.mkdir()
                    (data / "corpus.json").write_text(json.dumps({"papers": papers}))
                    baseline = {"papers": {}, "chunks": [], "built": "old"}
                    if retry:
                        baseline["indexing_attempts"] = {p: {
                            "attempted_at": "2026-10-01T00:00:00+00:00", "status": "fetch_error"
                        } for p in papers}
                    # Every run starts from identical committed state, not yesterday's failed output.
                    (data / "knowledge_base.json").write_text(json.dumps(baseline))
                    selected = []

                    def conversion(pmids, **kwargs):
                        selected.extend(pmids)
                        return {}, set(pmids)

                    def run(command, **kwargs):
                        if Path(command[1]).name == "knowledge_base.py":
                            summary = kb.build_kb(data_dir=data, max_papers=20)
                            self.assertEqual(summary["status"], "error")
                            return subprocess.CompletedProcess(command, 1)
                        return subprocess.CompletedProcess(command, 0)

                    with patch.object(site, "ROOT", root), \
                            patch.object(site.subprocess, "run", side_effect=run), \
                            patch.object(kb, "datetime", Clock), \
                            patch.object(kb, "get_pmc_ids", side_effect=conversion), \
                            patch.object(kb.requests.sessions.Session, "request", side_effect=AssertionError("Network forbidden")), \
                            patch.object(data_fetcher, "run") as fetch, \
                            patch.object(site, "write_workspace") as workspace, \
                            patch.object(site, "build_page") as home, \
                            patch.object(site, "deploy") as deploy, \
                            contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(site.main(["--refresh-data"]), 1)
                    for operation in (fetch, workspace, home, deploy):
                        operation.assert_not_called()
                    self.assertEqual(len(selected), 20)
                    self.assertEqual(len(set(selected)), 20)
                    selected_by_day.append(selected)
            with self.subTest(retry=retry):
                self.assertEqual(selected_by_day[0], selected_by_day[1], "Same-day reruns are deterministic")
                self.assertEqual(set(selected_by_day[0]) | set(selected_by_day[2]), set(papers),
                                 "A fresh runner on the next day must reach the deferred paper")

    def test_discovery_then_bounded_indexing_precede_workspace_and_home(self):
        """Exit zero permits generation, including KB-reported partial success."""
        events = []

        def run(command, **kwargs):
            events.append(Path(command[1]).name if command[0] == sys.executable else command[0])
            if events[-1] == "knowledge_base.py":
                self.assertEqual(command[2:], ["--max-papers", "20"])
                self.assertEqual(kwargs["timeout"], 900)
                self.assertEqual(kwargs["cwd"], str(site.ROOT))
            return subprocess.CompletedProcess(command, 0)

        with patch.object(site.subprocess, "run", side_effect=run), \
                patch.object(data_fetcher, "run", side_effect=lambda: events.append("fetch") or {}), \
                patch.object(site, "write_workspace", side_effect=lambda root: events.append("workspace")), \
                patch.object(site, "build_page", side_effect=lambda data: events.append("home")), \
                patch.object(site, "deploy") as deploy:
            self.assertEqual(site.main(["--refresh-data", "--no-deploy"]), 0)
        self.assertEqual(events[:2], ["paper_scout.py", "knowledge_base.py"])
        self.assertLess(events.index("knowledge_base.py"), events.index("workspace"))
        self.assertEqual(events[-3:], ["fetch", "workspace", "home"])
        deploy.assert_not_called()

    def test_nonzero_or_timed_out_indexing_does_not_publish_or_claim_freshness(self):
        for failure, expected in ((7, 7), (subprocess.TimeoutExpired("index", 900), 124)):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "data").mkdir()
                cache = root / "data/knowledge_base.json"
                original = b'{"built":"old","chunks":[]}'
                cache.write_bytes(original)

                def run(command, **kwargs):
                    if Path(command[1]).name == "knowledge_base.py":
                        if isinstance(failure, Exception):
                            raise failure
                        return subprocess.CompletedProcess(command, failure)
                    return subprocess.CompletedProcess(command, 0)

                with patch.object(site, "ROOT", root), \
                        patch.object(site.subprocess, "run", side_effect=run), \
                        patch.object(data_fetcher, "run") as fetch, \
                        patch.object(site, "write_workspace") as workspace, \
                        patch.object(site, "build_page") as home, \
                        patch.object(site, "deploy") as deploy, \
                        contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(site.main(["--refresh-data"]), expected)
                for operation in (fetch, workspace, home, deploy):
                    operation.assert_not_called()
                self.assertEqual(cache.read_bytes(), original)

    def test_discovery_failure_is_propagated_without_indexing(self):
        with patch.object(site.subprocess, "run", return_value=Mock(returncode=3)) as run, \
                patch.object(data_fetcher, "run") as fetch, \
                patch.object(site, "write_workspace") as workspace, \
                patch.object(site, "build_page") as home, \
                patch.object(site, "deploy") as deploy:
            self.assertEqual(site.main(["--refresh-data"]), 3)
        self.assertEqual(run.call_count, 1)
        self.assertIn("--discover-only", run.call_args.args[0])
        for operation in (fetch, workspace, home, deploy):
            operation.assert_not_called()

    def test_cached_build_does_not_run_discovery_or_indexing(self):
        with patch.object(site.subprocess, "run") as run, \
                patch.object(site, "load_data", return_value={}), \
                patch.object(site, "write_workspace") as workspace, \
                patch.object(site, "build_page") as home:
            self.assertEqual(site.main(["--no-deploy"]), 0)
        run.assert_not_called()
        workspace.assert_called_once()
        home.assert_called_once_with({})

    def test_legacy_deploy_stages_only_explicit_daily_artifacts(self):
        with patch.object(site.os, "chdir"), \
                patch.object(site.subprocess, "run", return_value=Mock(returncode=0)) as run:
            site.deploy()
        self.assertEqual(run.call_args_list[0].args[0], ["git", "add",
            "data/data.json", "data/corpus.json", "data/knowledge_base.json",
            "data/preprints.json", "data/research_workspace.json", "index.html"])
        self.assertEqual(run.call_count, 2, "No commit or push when staged tree has no changes")


if __name__ == "__main__":
    unittest.main()
