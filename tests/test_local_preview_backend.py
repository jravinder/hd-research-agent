"""The local preview must use its selected backend at import time."""

import os
import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


class LocalPreviewBackendTests(unittest.TestCase):
    def test_local_preview_keeps_ollama(self):
        env = dict(os.environ, HD_LLM_BACKEND="ollama")
        result = subprocess.run(
            [sys.executable, "-B", "-c", "import scripts.local_server; import src.llm; "
             "print(src.llm.BACKEND)"],
            cwd=ROOT, env=env, capture_output=True, text=True, check=True,
        )
        self.assertEqual(result.stdout.strip(), "ollama")

    def test_serverless_entrypoint_still_forces_aistudio(self):
        env = dict(os.environ, HD_LLM_BACKEND="ollama")
        env.pop("HD_LOCAL_PREVIEW", None)
        result = subprocess.run(
            [sys.executable, "-B", "-c", "import api.chat; import src.llm; "
             "print(src.llm.BACKEND)"],
            cwd=ROOT, env=env, capture_output=True, text=True, check=True,
        )
        self.assertEqual(result.stdout.strip(), "aistudio")


if __name__ == "__main__":
    unittest.main()
