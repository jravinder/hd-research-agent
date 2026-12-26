"""The autonomous pipeline must carry its run history into the review PR."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "agents"))
import run_all


class PipelinePublishLogTests(unittest.TestCase):
    def test_publish_commits_run_log_without_private_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in (
                "data/corpus.json", "data/analysis_log.json",
                "data/target_rankings.json", "data/hypotheses_tracker.json",
                "data/data.json", "data/pipeline_log.json",
                "wiki/targets.md", "wiki/hypotheses.md", "wiki/methods.md",
                "index.html",
            ):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("[]\n" if name.endswith("pipeline_log.json") else "fixture\n")
            subprocess.run(["git", "init", "-b", "main", str(root)], check=True, capture_output=True)
            for key, value in (("user.name", "Test"), ("user.email", "test@example.com")):
                subprocess.run(["git", "config", key, value], cwd=root, check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "baseline"], cwd=root, check=True)
            # publish() refuses to run unless main matches origin/main.
            subprocess.run(["git", "update-ref", "refs/remotes/origin/main", "HEAD"],
                           cwd=root, check=True)

            (root / "data/pipeline_log.json").write_text('[{"run": "latest"}]\n')
            (root / "private_notes.txt").write_text("keep local\n")
            real_run = subprocess.run

            def no_remote_write(args, **kwargs):
                if args[:2] in (["git", "push"], ["gh", "pr"]):
                    return subprocess.CompletedProcess(args, 0)
                return real_run(args, **kwargs)

            original_cwd = Path.cwd()
            try:
                with patch.object(run_all, "ROOT", root), \
                     patch.object(run_all, "RUN_LOG", root / "data/pipeline_log.json"), \
                     patch.object(run_all.subprocess, "run", side_effect=no_remote_write):
                    run_all.publish()
            finally:
                os.chdir(original_cwd)

            branches = real_run(["git", "branch", "--list", "auto/pipeline-*"],
                                cwd=root, capture_output=True, text=True, check=True).stdout.split()
            self.assertEqual(len(branches), 1)
            branch = branches[0]
            committed = real_run(["git", "show", f"{branch}:data/pipeline_log.json"],
                                 cwd=root, capture_output=True, text=True, check=True).stdout
            self.assertIn('"latest"', committed)
            files = real_run(["git", "diff-tree", "--no-commit-id", "--name-only", "-r", branch],
                             cwd=root, capture_output=True, text=True, check=True).stdout.splitlines()
            self.assertEqual(files, ["data/pipeline_log.json"])


if __name__ == "__main__":
    unittest.main()
