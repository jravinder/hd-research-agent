"""Regressions for the round-four security and publication review."""

import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import cloud_run_server
from src import chat_tools
from src.agents import run_all


class RoundFourRegressions(unittest.TestCase):
    def test_cloud_run_blocks_sibling_directory_with_matching_prefix(self):
        with tempfile.TemporaryDirectory() as temp:
            root = (Path(temp) / "repo").resolve()
            sibling = root.parent / "repo-secret"
            root.mkdir()
            sibling.mkdir()
            (sibling / "secret.txt").write_text("private")
            server = cloud_run_server.CombinedHandler.__new__(cloud_run_server.CombinedHandler)
            server.path = "/../repo-secret/secret.txt"
            server.wfile = io.BytesIO()
            server.send_response = Mock()
            server.send_header = Mock()
            server.end_headers = Mock()
            with patch.object(cloud_run_server, "REPO", root):
                server.do_GET()
            self.assertEqual(server.send_response.call_args.args[0], 403)
            self.assertNotIn(b"private", server.wfile.getvalue())

    def test_pipeline_does_not_publish_when_any_step_failed(self):
        with tempfile.TemporaryDirectory() as temp, \
                patch.object(run_all, "DATA_DIR", Path(temp)), \
                patch.object(run_all, "run_agent", return_value=False), \
                patch.object(run_all, "check_new_papers", return_value=0), \
                patch.object(run_all, "refresh_data", return_value=True), \
                patch.object(run_all, "build_site", return_value=True), \
                patch.object(run_all, "save_run_log"), \
                patch.object(run_all, "publish") as publish, \
                patch.object(sys, "argv", ["run_all.py"]):
            run_all.main()
        publish.assert_not_called()

    def test_pipeline_rejects_pre_staged_changes(self):
        def stub(args, **kwargs):
            if args[:3] == ["git", "status", "--porcelain"]:
                return subprocess.CompletedProcess(args, 0, stdout="M  private.txt\n")
            if args[:4] == ["git", "diff", "--cached", "--quiet"]:
                return subprocess.CompletedProcess(args, 1)
            self.fail(f"Unexpected command after dirty index: {args}")

        with tempfile.TemporaryDirectory() as temp, \
                patch.object(run_all, "RUN_LOG", Path(temp) / "missing.json"), \
                patch("os.chdir"), \
                patch.object(run_all.subprocess, "run", side_effect=stub):
            with self.assertRaises(RuntimeError):
                run_all.publish()

    def test_pipeline_creates_review_pr_without_deleting_or_merging(self):
        calls = []
        diffs = iter((0, 1))

        def stub(args, **kwargs):
            calls.append(args)
            if args == ["git", "branch", "--show-current"]:
                return subprocess.CompletedProcess(args, 0, stdout="main\n")
            if args[:2] == ["git", "rev-parse"]:
                return subprocess.CompletedProcess(args, 0, stdout="same-head\n")
            if args[:3] == ["git", "status", "--porcelain"]:
                return subprocess.CompletedProcess(args, 0, stdout=" M data/data.json\n")
            if args[:4] == ["git", "diff", "--cached", "--quiet"]:
                return subprocess.CompletedProcess(args, next(diffs))
            return subprocess.CompletedProcess(args, 0)

        with tempfile.TemporaryDirectory() as temp, \
                patch.object(run_all, "RUN_LOG", Path(temp) / "missing.json"), \
                patch("os.chdir"), \
                patch.object(run_all.subprocess, "run", side_effect=stub):
            run_all.publish()
        self.assertTrue(any(c[:3] == ["gh", "pr", "create"] for c in calls))
        self.assertFalse(any(c[:3] == ["gh", "pr", "merge"] for c in calls))
        self.assertFalse(any(c[:3] == ["git", "branch", "-D"] for c in calls))

    def test_tool_failure_does_not_return_exception_text(self):
        def fail(**kwargs):
            raise RuntimeError("Bearer private-token")

        with patch.dict(chat_tools._DISPATCH, {"search_papers": fail}):
            result = chat_tools.dispatch("search_papers", {"query": "test"})
        self.assertNotIn("private-token", str(result))
        self.assertIn("error", result)


if __name__ == "__main__":
    unittest.main()
