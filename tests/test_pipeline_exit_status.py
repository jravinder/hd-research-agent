"""A failed pipeline step must make the CLI fail for its scheduler."""

import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import run_all


class PipelineExitStatusTests(unittest.TestCase):
    def test_failed_single_agent_returns_failure(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(run_all, "DATA_DIR", Path(directory)), \
             patch.object(run_all, "run_agent", return_value=False), \
             patch.object(run_all, "check_new_papers", return_value=0), \
             patch.object(run_all, "save_run_log"), \
             patch.object(sys, "argv", ["run_all.py", "--scout"]):
            self.assertEqual(run_all.main(), 1)

    def test_successful_single_agent_returns_success(self):
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(run_all, "DATA_DIR", Path(directory)), \
             patch.object(run_all, "run_agent", return_value=True), \
             patch.object(run_all, "check_new_papers", return_value=0), \
             patch.object(run_all, "save_run_log"), \
             patch.object(sys, "argv", ["run_all.py", "--scout"]):
            self.assertEqual(run_all.main(), 0)


if __name__ == "__main__":
    unittest.main()
