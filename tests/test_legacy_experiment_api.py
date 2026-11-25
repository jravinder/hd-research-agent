"""Published experiment runners retain working research API entry points."""

import importlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import literature_agent
import llm


class LegacyExperimentApiTests(unittest.TestCase):
    def test_published_runner_modules_import(self):
        for number, suffix in (
            (13, "complement_neuroinflammation"), (14, "cognitive_pharmacotherapy"),
            (15, "sema4d_neuroinflammation"), (16, "mitochondrial_membrane"),
            (17, "pde10a_striatal_rescue"), (18, "glp1r_neurodegeneration"),
            (19, "mpc_isr_inhibition"), (20, "ferroptosis_iron_chelation"),
            (21, "cgas_sting_innate_immunity"), (22, "adenosine_a2a_msnprotection"),
        ):
            with self.subTest(number=number):
                importlib.import_module(f"run_experiment_{number}_{suffix}")

    def test_legacy_paper_fetchers_preserve_expected_shapes(self):
        paper = literature_agent.Paper("123", "Title", "Abstract", "Author", "Journal", "2026", [])
        with patch.object(literature_agent, "search_pubmed", return_value=["123"]) as search, \
             patch.object(literature_agent, "fetch_papers", return_value=[paper]) as fetch:
            rows = literature_agent.fetch_pubmed_papers("query", days_back=10, max_results=2)
            single = literature_agent.fetch_paper_details("123")
            many = literature_agent.fetch_paper_details(["123"])
        self.assertEqual(rows[0]["pmid"], "123")
        self.assertEqual(single["abstract"], "Abstract")
        self.assertEqual(many[0]["title"], "Title")
        search.assert_called_once_with("query", days=10, max_results=2)
        self.assertEqual(fetch.call_count, 3)

    def test_legacy_llm_names_delegate_to_current_ask(self):
        with patch.object(llm, "ask", return_value="analysis") as ask:
            self.assertEqual(llm.chat("one"), "analysis")
            self.assertEqual(llm.ask_llm("two", temperature=0.1), "analysis")
            self.assertEqual(llm.get_llm_response("three"), "analysis")
            self.assertEqual(llm.get_llm_client().chat("four", system="research"), "analysis")
        self.assertEqual(ask.call_count, 4)

    def test_legacy_analyzers_accept_paper_dicts(self):
        with patch.object(literature_agent, "analyze_paper", return_value={"key_finding": "Grounded"}) as analyze, \
             patch.object(literature_agent, "ask", return_value="Text analysis") as ask:
            structured = literature_agent.analyze_paper_with_llm({"pmid": "123", "title": "HD study"})
            text = literature_agent.PaperAnalyzer(system_prompt="HD evidence").analyze_paper(
                {"title": "HD study", "abstract": "Methods"})
        self.assertEqual(structured["key_finding"], "Grounded")
        self.assertEqual(analyze.call_args.args[0].pmid, "123")
        self.assertEqual(text, "Text analysis")
        self.assertIn("Methods", ask.call_args.args[0])

    def test_experiment_13_writes_to_its_configured_data_directory(self):
        runner = importlib.import_module("run_experiment_13_complement_neuroinflammation")
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(runner, "DATA_DIR", Path(directory), create=True), \
             patch.object(runner, "QUERIES", ["query"]), \
             patch.object(runner, "fetch_pubmed_papers", return_value=[]), \
             patch.object(runner, "chat", return_value="Synthesis"):
            runner.run()
            self.assertTrue((Path(directory) / "experiment_013_complement_report.md").is_file())


if __name__ == "__main__":
    unittest.main()
