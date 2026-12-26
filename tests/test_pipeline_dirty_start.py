"""A pipeline PR must contain only files produced by that run."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.agents import run_all


class DirtyStartTests(unittest.TestCase):
    def test_full_publish_rejects_existing_research_edit_before_running_agents(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "data"
            data.mkdir()
            corpus = data / "corpus.json"
            corpus.write_text(json.dumps({"papers": {"1": {"title": "public"}}}))
            for args in (("init", "-q"), ("config", "user.name", "Test"),
                         ("config", "user.email", "test@example.com"),
                         ("add", "."), ("commit", "-qm", "seed")):
                subprocess.run(("git", *args), cwd=root, check=True, capture_output=True)
            corpus.write_text(json.dumps({"papers": {"1": {"title": "private local edit"}}}))

            with patch.object(run_all, "ROOT", root), \
                 patch.object(run_all, "DATA_DIR", data), \
                 patch.object(run_all, "run_agent") as agent, \
                 patch.object(run_all, "publish") as publish, \
                 patch.object(sys, "argv", ["run_all.py"]):
                with self.assertRaisesRegex(RuntimeError, "existing.*changes"):
                    run_all.main()
                agent.assert_not_called()
                publish.assert_not_called()


if __name__ == "__main__":
    unittest.main()
