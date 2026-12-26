"""Publishing generated research must start from the current main branch."""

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


def git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True,
                          capture_output=True, text=True).stdout.strip()


class PublishBaseTests(unittest.TestCase):
    def test_publish_rejects_feature_branch_before_creating_branch(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            git(repo, "init", "-b", "main")
            git(repo, "config", "user.name", "Test")
            git(repo, "config", "user.email", "test@example.com")
            (repo / "seed.txt").write_text("base\n")
            git(repo, "add", "seed.txt")
            git(repo, "commit", "-m", "seed")
            git(repo, "remote", "add", "origin", str(repo / "remote.git"))
            git(repo, "update-ref", "refs/remotes/origin/main", git(repo, "rev-parse", "HEAD"))
            git(repo, "checkout", "-b", "feature")
            (repo / "seed.txt").write_text("generated change\n")
            before = set(git(repo, "branch", "--format=%(refname:short)").splitlines())
            original_cwd = Path.cwd()
            try:
                with patch.object(run_all, "ROOT", repo):
                    with self.assertRaisesRegex(RuntimeError, "main"):
                        run_all.publish()
            finally:
                os.chdir(original_cwd)
            self.assertEqual(git(repo, "branch", "--show-current"), "feature")
            self.assertEqual(set(git(repo, "branch", "--format=%(refname:short)").splitlines()), before)


if __name__ == "__main__":
    unittest.main()
