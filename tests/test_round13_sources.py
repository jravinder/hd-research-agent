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
        # Each study names the drug as an intervention, as #420's name check requires.
        def study(nct):
            return {"protocolSection": {"identificationModule": {"nctId": nct},
                                        "armsInterventionsModule": {"interventions": [{"name": "drug"}]}}}
        pages = [
            {"studies": [study("NCT1")], "totalCount": 2, "nextPageToken": "page-2"},
            {"studies": [study("NCT2")]},
        ]
        replies = [Mock(json=lambda value=page: value, raise_for_status=lambda: None) for page in pages]
        with patch.object(cv.requests, "get", side_effect=replies) as get:
            trials = cv.query_ctgov("drug", True)
        self.assertEqual([trial["nct_id"] for trial in trials], ["NCT1", "NCT2"])
        self.assertEqual(get.call_args_list[1].kwargs["params"]["pageToken"], "page-2")

    def test_clinical_pagination_past_the_bound_is_an_error(self):
        # query_ctgov turns errors into "no trials" on main; #415 makes them raise.
        reply = Mock(json=lambda: {"studies": [], "nextPageToken": "still-more"}, raise_for_status=lambda: None)
        with patch.object(cv.requests, "get", return_value=reply):
            with self.assertRaises(RuntimeError):
                list(cv._with_later_pages([], {"nextPageToken": "page-2"}, {}))

    def test_untagged_ollama_model_name_is_latest(self):
        with patch.dict(llm_gate.os.environ, {"HD_LLM_BACKEND": "ollama", "HD_AGENT_MODEL": "gemma4"}), \
                patch.object(llm_gate.requests, "get", return_value=Mock(ok=True, json=lambda: {"models": [{"name": "gemma4:latest"}]})):
            self.assertIsNone(llm_gate.llm_blocker())

    def test_pmc_ids_match_when_the_api_returns_numbers(self):
        # Live idconv response shape (pmc.ncbi.nlm.nih.gov, 24 Nov 2026): pmid is a number.
        from agents import paper_analyzer
        import knowledge_base
        body = {"records": [{"pmid": 33456789, "pmcid": "PMC7807845"},
                            {"pmid": 20301482, "status": "error"}]}
        reply = Mock(ok=True, json=lambda: body, raise_for_status=lambda: None)
        for module in (paper_analyzer, knowledge_base):
            with self.subTest(module=module.__name__), patch.object(module.requests, "get", return_value=reply), \
                    patch.object(module.time, "sleep"):
                self.assertEqual(module.get_pmc_ids(["33456789", "20301482"]), {"33456789": "PMC7807845"})

    def test_falsification_terms_name_each_drug_not_the_class_or_sponsor(self):
        cases = {
            "GLP-1R agonists (semaglutide / liraglutide / lixisenatide)": ["semaglutide", "liraglutide", "lixisenatide"],
            "Memantine / amantadine (NMDA receptor antagonists)": ["Memantine", "amantadine"],
            "BDNF-TrkB pathway activators (7,8-DHF, LM22A-4)": ["7,8-DHF", "LM22A-4"],
            "Votoplam (Novartis)": ["Votoplam"],
            "Tcid (UCHL3 inhibitor)": ["Tcid"],
            "Pepinemab (VX15/2503) \u2014 anti-SEMA4D monoclonal antibody": ["Pepinemab", "VX15"],
        }
        for label, terms in cases.items():
            with self.subTest(label=label):
                self.assertEqual(fx._search_terms(label), terms)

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
