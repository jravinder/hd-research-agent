"""The public pipeline status must not reveal credentials in Ollama URLs."""

import os
import unittest
from unittest.mock import Mock, patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src.agents.llm_gate import llm_blocker


class LlmGatePrivacyTests(unittest.TestCase):
    def test_unreachable_endpoint_does_not_expose_url_credentials(self):
        secret = "private-ollama-token"
        endpoint = f"https://agent:{secret}@ollama.example/api?key={secret}"
        with patch.dict(os.environ, {"HD_LLM_BACKEND": "ollama", "OLLAMA_BASE_URL": endpoint}), \
             patch("src.agents.llm_gate.requests.get", side_effect=OSError("offline")):
            blocker = llm_blocker()
        self.assertNotIn(secret, blocker)
        self.assertNotIn("agent:", blocker)

    def test_missing_model_does_not_expose_url_credentials(self):
        secret = "private-ollama-token"
        response = Mock(ok=True)
        response.json.return_value = {"models": []}
        with patch.dict(os.environ, {"HD_LLM_BACKEND": "ollama",
                                  "OLLAMA_BASE_URL": f"https://agent:{secret}@ollama.example"}), \
             patch("src.agents.llm_gate.requests.get", return_value=response):
            blocker = llm_blocker()
        self.assertNotIn(secret, blocker)
        self.assertNotIn("agent:", blocker)


if __name__ == "__main__":
    unittest.main()
