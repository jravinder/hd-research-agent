"""Offline regressions for Round 13 source checks."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import llm_gate
import clinical_validator as cv
import falsification_scanner as fx


class SourceChecks(unittest.TestCase):
    def test_missing_ollama_model_blocks_job(self):
        with patch.dict(llm_gate.os.environ, {"HD_LLM_BACKEND": "ollama", "HD_AGENT_MODEL": "gemma4:latest"}), \
                patch.object(llm_gate.requests, "get", return_value=Mock(ok=True, json=lambda: {"models": []})):
            self.assertIn("gemma4:latest", llm_gate.llm_blocker())

    def test_installed_ollama_model_clears_blocker(self):
        with patch.dict(llm_gate.os.environ, {"HD_LLM_BACKEND": "ollama", "HD_AGENT_MODEL": "gemma4:latest"}), \
                patch.object(llm_gate.requests, "get", return_value=Mock(ok=True, json=lambda: {"models": [{"name": "gemma4:latest"}]})):
            self.assertIsNone(llm_gate.llm_blocker())

    def test_clinical_trial_on_second_page_is_found(self):
        pages = [
            {"studies": [{"protocolSection": {"identificationModule": {"nctId": "NCT1"}}}], "nextPageToken": "page-2"},
            {"studies": [{"protocolSection": {"identificationModule": {"nctId": "NCT2"}}}]},
        ]
        replies = [Mock(json=lambda value=page: value, raise_for_status=lambda: None) for page in pages]
        with patch.object(cv.requests, "get", side_effect=replies) as get:
            trials = cv.query_ctgov("drug", True)
        self.assertEqual([trial["nct_id"] for trial in trials], ["NCT1", "NCT2"])
        self.assertEqual(get.call_args_list[1].kwargs["params"]["pageToken"], "page-2")

    def test_clinical_pagination_failure_cannot_become_no_trials(self):
        reply = Mock(json=lambda: {"studies": [], "nextPageToken": "still-more"}, raise_for_status=lambda: None)
        with patch.object(cv.requests, "get", return_value=reply):
            with self.assertRaises(RuntimeError):
                cv.query_ctgov("drug", True)

    def test_falsification_searches_each_named_agent(self):
        hypothesis = {"id": "h1", "drug": "TET1 activators / DNMT inhibitors (ascorbate, decitabine)", "scores": [9]}
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "hypotheses_tracker.json").write_text(json.dumps({"hypotheses": [hypothesis]}))
            with patch.object(fx, "DATA", root), patch.object(fx, "OUT_JSON", root / "report.json"), \
                    patch.object(fx, "OUT_MD", root / "report.md"), patch.object(fx, "_llm_available", return_value=False), \
                    patch.object(fx, "esearch", side_effect=[(["1"], 1), (["2"], 1)]) as search, \
                    patch.object(fx, "fetch_abstracts", return_value=[]), patch.object(fx.time, "sleep"):
                fx.run()
            self.assertEqual([call.args[0] for call in search.call_args_list], ["ascorbate", "decitabine"])
            self.assertEqual(json.loads((root / "report.json").read_text())["results"][0]["search_terms"], ["ascorbate", "decitabine"])


if __name__ == "__main__":
    unittest.main()
