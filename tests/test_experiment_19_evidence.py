"""EXP-019 must analyze retrieved abstracts before replacing research artifacts."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]
from src import run_experiment_19_mpc_isr_inhibition as experiment


class Experiment19EvidenceTests(unittest.TestCase):
    def test_fetch_passes_real_title_and_abstract_to_analyzer(self):
        search = Mock()
        search.json.return_value = {"esearchresult": {"idlist": ["12345"]}}
        detail = Mock(text=(
            "<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>12345</PMID>"
            "<Article><ArticleTitle>MPC in <i>HD</i></ArticleTitle>"
            "<Abstract><AbstractText>Measured pyruvate transport.</AbstractText>"
            "</Abstract></Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"
        ))
        with patch.object(experiment.requests, "get", side_effect=[search, detail]), \
                patch.object(experiment.time, "sleep"):
            papers = experiment.fetch_pubmed_papers("MPC")
        self.assertEqual(papers, [{"pmid": "12345", "title": "MPC in HD",
                                   "abstract": "Measured pyruvate transport."}])
        prompt = []
        result = experiment.analyze_paper(
            papers[0], lambda value: prompt.append(value) or
            '{"relevance_score": 70, "key_finding": "MPC changed transport"}'
        )
        self.assertEqual(result["key_finding"], "MPC changed transport")
        self.assertIn("Paper: MPC in HD", prompt[0])
        self.assertIn("Abstract: Measured pyruvate transport.", prompt[0])

    def test_partial_pubmed_response_fails_instead_of_analyzing_partial_evidence(self):
        search = Mock()
        search.json.return_value = {"esearchresult": {"idlist": ["12345", "67890"]}}
        detail = Mock(text=(
            "<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>12345</PMID>"
            "<Article><ArticleTitle>MPC</ArticleTitle><Abstract>"
            "<AbstractText>Evidence</AbstractText></Abstract></Article>"
            "</MedlineCitation></PubmedArticle></PubmedArticleSet>"
        ))
        with patch.object(experiment.requests, "get", side_effect=[search, detail]), \
                patch.object(experiment.time, "sleep"):
            with self.assertRaisesRegex(ValueError, "67890"):
                experiment.fetch_pubmed_papers("MPC")

    def test_failed_pubmed_fetch_is_not_reported_as_empty_evidence(self):
        with patch.object(experiment.requests, "get", side_effect=TimeoutError("PubMed down")):
            with self.assertRaisesRegex(TimeoutError, "PubMed down"):
                experiment.fetch_pubmed_papers("MPC")

    def test_empty_or_unanalyzable_run_preserves_published_artifacts(self):
        for paper_results in ([], [{"pmid": "12345", "title": "MPC", "abstract": "Evidence"}]):
            with self.subTest(paper_results=paper_results), tempfile.TemporaryDirectory() as temp:
                before = os.getcwd()
                try:
                    os.chdir(temp)
                    data = Path("data")
                    data.mkdir()
                    report = data / "experiment_019_mpc_isr_report.md"
                    results = data / "experiment_019_mpc_isr_results.json"
                    report.write_text("previous report")
                    results.write_text("previous results")
                    with patch.object(experiment, "PUBMED_QUERIES", ["MPC"]), \
                            patch.object(experiment, "fetch_pubmed_papers", return_value=paper_results), \
                            patch("llm.get_llm_response", return_value="invalid"):
                        with self.assertRaisesRegex(RuntimeError, "No PubMed abstracts were analyzed"):
                            experiment.run_experiment()
                    self.assertEqual(report.read_text(), "previous report")
                    self.assertEqual(results.read_text(), "previous results")
                finally:
                    os.chdir(before)

    def test_invalid_synthesis_preserves_published_artifacts(self):
        with tempfile.TemporaryDirectory() as temp:
            before = os.getcwd()
            try:
                os.chdir(temp)
                data = Path("data")
                data.mkdir()
                report = data / "experiment_019_mpc_isr_report.md"
                results = data / "experiment_019_mpc_isr_results.json"
                report.write_text("previous report")
                results.write_text("previous results")
                answers = iter(['{"relevance_score": 70, "key_finding": "Measured effect"}', "invalid"])
                with patch.object(experiment, "PUBMED_QUERIES", ["MPC"]), \
                        patch.object(experiment, "fetch_pubmed_papers", return_value=[
                            {"pmid": "12345", "title": "MPC", "abstract": "Evidence"}
                        ]), patch("llm.get_llm_response", side_effect=lambda _: next(answers)):
                    with self.assertRaisesRegex(RuntimeError, "No valid EXP-019 synthesis"):
                        experiment.run_experiment()
                self.assertEqual(report.read_text(), "previous report")
                self.assertEqual(results.read_text(), "previous results")
            finally:
                os.chdir(before)


if __name__ == "__main__":
    unittest.main()
