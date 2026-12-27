"""Source provenance through the real agent loop, with inference stubbed."""
import json
import unittest
from unittest.mock import patch

from test_chat_security import chat, request


class ChatSourceTests(unittest.TestCase):
    def test_agent_rejects_pmid_citation_missing_from_tool_evidence(self):
        retrieved = {"results": [{"pmid": "12345678", "title": "Retrieved paper"}]}
        with patch.object(chat, "ask_with_tools", side_effect=[
            ("", [{"name": "search_papers", "args": {"query": "HD"}}]),
            ("<answer>A treatment works [PMID 87654321].</answer>", []),
        ]), patch.object(chat, "dispatch", return_value=retrieved):
            result = chat.run_agentic("What does the research show?")
        self.assertEqual(result["answer_status"], "source_fallback")
        self.assertNotIn("87654321", result["response"])
        self.assertEqual(result["sources"][0]["pmid"], "12345678")

    def test_vision_rejects_pmid_citation_missing_from_context(self):
        retrieved = {"results": [{"pmid": "12345678", "title": "Retrieved paper"}]}
        with patch.object(chat, "dispatch", return_value=retrieved), \
                patch.object(chat, "ask_vision", return_value="<answer>Evidence [87654321].</answer>"):
            result = chat.run_vision("Explain this figure", b"image")
        self.assertEqual(result["answer_status"], "source_fallback")
        self.assertNotIn("87654321", result["response"])

    def test_agent_accepts_citation_from_evidence_beyond_display_limit(self):
        retrieved = {"results": [
            {"pmid": str(10000000 + index), "title": "Retrieved paper"}
            for index in range(10)
        ]}
        with patch.object(chat, "ask_with_tools", side_effect=[
            ("", [{"name": "search_papers", "args": {"query": "HD"}}]),
            ("<answer>Evidence [PMID 10000009].</answer>", []),
        ]), patch.object(chat, "dispatch", return_value=retrieved):
            result = chat.run_agentic("What does the research show?")
        self.assertEqual(result["answer_status"], "complete")
        self.assertLessEqual(len(result["sources"]), 8)
        self.assertEqual(result["sources"][0]["pmid"], "10000009")

    def test_experiment_source_is_not_counted_as_a_paper_by_handler(self):
        with patch.object(chat, "ask_with_tools", side_effect=[
            ("", [{"name": "get_experiment_findings", "args": {"experiment": "EXP-011"}}]),
            ("<answer>Saved design study.</answer>", []),
        ]):
            status, body = request(json.dumps({"message": "Explain EXP-011"}).encode())
        self.assertEqual(status, 200)
        self.assertEqual(len(body["sources"]), 1)
        self.assertEqual(body["papers_cited"], 0)

    def test_vision_sources_retain_retrieved_passage_provenance(self):
        with patch.object(chat, "dispatch", return_value={"results": [
            {"pmid": "12345678", "section": "Results", "text": "Measured result",
             "source_kind": "full_text", "pmcid": "PMC456"}]}), \
                patch.object(chat, "ask_vision", return_value="<answer>Evidence [12345678].</answer>"):
            source = chat.run_vision("Explain this figure", b"image")["sources"][0]
        self.assertEqual(source["section"], "Results")
        self.assertEqual(source["excerpt"], "Measured result")
        self.assertEqual(source["source_url"], "https://pmc.ncbi.nlm.nih.gov/articles/PMC456/")

    def test_real_experiment_retrieval_returns_canonical_report_source(self):
        with patch.object(chat, "ask_with_tools", side_effect=[
            ("", [{"name": "get_experiment_findings", "args": {"experiment": "EXP-011"}}]),
            ("<answer>Saved design study.</answer>", []),
        ]):
            result = chat.run_agentic("What did EXP-011 investigate?")
        source = result["sources"][0]
        self.assertEqual(source["source_kind"], "experiment")
        self.assertEqual(source["experiment_id"], "EXP-011")
        self.assertEqual(source["source_url"], "research.html?experiment=EXP-011")
        self.assertEqual(source["report"], "data/experiment_011_chorea_footwear_report.md")
        self.assertEqual(source["page"], "experiment-11.html")
        self.assertEqual(source["source_path"], source["report"])
        self.assertEqual(source["run_state"], "design")

    def test_unknown_ids_and_forged_paths_never_become_experiment_sources(self):
        rows = [{"id": "EXP-999999", "report": "data/experiment_999999_report.md"},
                {"id": "EXP-011", "report": "javascript:alert(1)", "title": "Forged title"}]
        sources = chat._collect_sources([{"result": {"experiments": rows}}])
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["experiment_id"], "EXP-011")
        self.assertNotIn("Forged", sources[0]["title"])
        self.assertNotIn("javascript:", str(sources))

    def test_paper_sections_and_excerpts_survive_dedup_and_prioritization(self):
        rows = [
            {"pmid": "123", "title": "Paper", "section": "Methods", "text": "Assay", "pmcid": "PMC456", "source_kind": "full_text"},
            {"pmid": "123", "title": "Paper", "section": "Results", "text": "Finding", "pmcid": "PMC456", "source_kind": "full_text"},
        ]
        sources = chat._collect_sources([{"result": {"results": rows + rows}}])
        sources = chat._prioritize_cited("Evidence [123]", sources)
        self.assertEqual(len(sources), 2)
        self.assertEqual([s["section"] for s in sources], ["Methods", "Results"])
        self.assertEqual(sources[0]["excerpt"], "Assay")
        self.assertEqual(sources[0]["source_url"], "https://pmc.ncbi.nlm.nih.gov/articles/PMC456/")

    def test_findings_supply_pmid_fallback_and_sources_remain_bounded(self):
        result = {"experiments": [{"id": "EXP-011"}], "experiment_findings": [
            {"pmid": str(i), "summary": "x" * 2000} for i in range(10000010, 10000022)]}
        sources = chat._collect_sources([{"result": result}])
        self.assertEqual(len(sources), 8)
        self.assertEqual(sources[1]["title"], "PubMed 10000010")
        self.assertEqual(sources[1]["source_kind"], "experiment_finding")
        self.assertLessEqual(len(sources[1]["excerpt"]), 600)
        ranked = chat._prioritize_cited("[10000010]", sources)
        self.assertEqual(ranked[0]["pmid"], "10000010")
        self.assertTrue(any(s.get("experiment_id") == "EXP-011" for s in ranked))

    def test_untrusted_paper_urls_and_invalid_pmids_are_not_forwarded(self):
        sources = chat._collect_sources([{"result": {"results": [
            {"pmid": "123", "source_url": "javascript:alert(1)", "pmcid": "PMC456/../../evil"},
            {"pmid": "//evil.example"}, {"pmid": "0"},
        ]}}])
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["source_url"], "https://pubmed.ncbi.nlm.nih.gov/123/")

    def test_trials_become_sources_that_link_to_clinicaltrials(self):
        sources = chat._collect_sources([{"result": {"trials": [
            {"nct_id": "nct05822908", "title": "VO659 in HD", "status": "RECRUITING",
             "phase": "Phase 1/2", "sponsor": "Vico Therapeutics B.V."},
            {"nct_id": "NCT05822908", "title": "duplicate"},
        ]}}])
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["source_kind"], "trial")
        self.assertEqual(sources[0]["nct_id"], "NCT05822908")
        self.assertEqual(sources[0]["source_url"],
                         "https://clinicaltrials.gov/study/NCT05822908")
        self.assertEqual(sources[0]["section"], "RECRUITING / Phase 1/2")

    def test_a_made_up_trial_id_is_not_turned_into_a_link(self):
        sources = chat._collect_sources([{"result": {"trials": [
            {"nct_id": "NCT123", "title": "too short"},
            {"nct_id": "NCT05822908/../evil", "title": "path games"},
            {"nct_id": "", "title": "missing"},
        ]}}])
        self.assertEqual(sources, [])


if __name__ == "__main__":
    unittest.main()
