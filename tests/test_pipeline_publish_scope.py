"""The autonomous publisher must not include unrelated local wiki notes."""

import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src.agents import run_all


class PipelinePublishScopeTests(unittest.TestCase):
    def test_publish_stages_only_generated_wiki_pages(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            subprocess.run(["git", "init", "-q", "-b", "main"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=root, check=True)
            (root / "data").mkdir()
            (root / "wiki").mkdir()
            for name in ("corpus.json", "analysis_log.json", "target_rankings.json",
                         "hypotheses_tracker.json", "data.json", "pipeline_log.json"):
                (root / "data" / name).write_text("{}\n")
            for name in ("targets.md", "hypotheses.md", "methods.md"):
                (root / "wiki" / name).write_text("original\n")
            (root / "index.html").write_text("<html></html>\n")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "baseline"], cwd=root, check=True)
            # publish() refuses to run unless main matches origin/main.
            subprocess.run(["git", "update-ref", "refs/remotes/origin/main", "HEAD"],
                           cwd=root, check=True)

            (root / "wiki" / "targets.md").write_text("generated\n")
            (root / "wiki" / "private-notes.md").write_text("private research notes\n")
            original_run = subprocess.run

            def local_only(command, *args, **kwargs):
                if command[:2] in (["git", "push"], ["gh", "pr"]):
                    return subprocess.CompletedProcess(command, 0)
                return original_run(command, *args, **kwargs)

            prior_cwd = Path.cwd()
            try:
                with patch.object(run_all, "ROOT", root), patch.object(run_all, "RUN_LOG", root / "data" / "pipeline_log.json"), patch.object(run_all.subprocess, "run", side_effect=local_only):
                    run_all.publish()
            finally:
                os.chdir(prior_cwd)

            branch = original_run(["git", "branch", "--list", "auto/pipeline-*", "--format=%(refname:short)"], cwd=root, capture_output=True, text=True, check=True).stdout.strip()
            changed = original_run(["git", "diff-tree", "--no-commit-id", "--name-only", "-r", branch], cwd=root, capture_output=True, text=True, check=True).stdout.splitlines()
            self.assertEqual(changed, ["wiki/targets.md"])
            self.assertTrue((root / "wiki" / "private-notes.md").exists())


if __name__ == "__main__":
    unittest.main()
