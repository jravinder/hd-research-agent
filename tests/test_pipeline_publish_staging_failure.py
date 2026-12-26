"""A failed staging step must stop the autonomous publisher."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.agents import run_all


class PublishStagingFailureTests(unittest.TestCase):
    def test_missing_pipeline_output_aborts_instead_of_reporting_no_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            repo = Path(directory)
            subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "Test"], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.email", "test@example.invalid"], check=True)
            (repo / "data").mkdir()
            corpus = repo / "data/corpus.json"
            corpus.write_text("{}\n")
            subprocess.run(["git", "-C", str(repo), "add", "data/corpus.json"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "baseline"], check=True)
            corpus.write_text('{"papers": {}}\n')

            original_dir = Path.cwd()
            try:
                with patch.object(run_all, "ROOT", repo), patch.object(run_all, "RUN_LOG", repo / "data/pipeline_log.json"):
                    with self.assertRaises(subprocess.CalledProcessError):
                        run_all.publish()
            finally:
                os.chdir(original_dir)


if __name__ == "__main__":
    unittest.main()
