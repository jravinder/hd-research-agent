"""Offline evidence contracts: real local files, with only vector I/O stubbed."""

import json
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import chat_tools as ct


def model_result(result):
    # Exercise the production cap, not a copy of its serialization logic.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from api.chat import _format_tool_result_for_model
    return _format_tool_result_for_model("get_experiment_findings", {}, result)


class EvidenceRetrievalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "data").mkdir()
        for name, value in (("REPO_ROOT", self.root), ("DATA_DIR", self.root / "data"),
                            ("_CACHE", {}), ("UPSTASH_URL", "")):
            p = patch.object(ct, name, value)
            p.start()
            self.addCleanup(p.stop)

    def save(self, name, value):
        (self.root / "data" / name).write_text(json.dumps(value))

    def test_exact_pmid_uses_only_matching_saved_evidence(self):
        self.save("knowledge_base.json", {"chunks": [
            {"pmid": "00123", "section": "Methods", "text": "Assay procedure"},
            {"pmid": 123, "section": "Results", "text": "Observed signal"},
            {"pmid": 456, "section": "Results", "text": "Mentions PMID 123"}]})
        self.save("corpus.json", {"papers": {
            "123": {"title": "Study", "abstract": "Saved abstract"},
            "456": {"title": "123", "abstract": "Unrelated abstract"}}})
        for query in ("123", " 00123 ", "PMID 123", "pmid: 00123", "PMID:123"):
            with self.subTest(query=query), patch.object(ct, "_upstash_search") as remote:
                rows = ct.search_papers(query)["results"]
                remote.assert_not_called()
                self.assertEqual(len(rows), 3)
                self.assertEqual({r["pmid"] for r in rows}, {"123"})
                self.assertEqual({r["section"] for r in rows}, {"Methods", "Results", "abstract"})
                self.assertTrue(all(r["score_kind"] == "exact_pmid" for r in rows))
                self.assertEqual(len(ct.search_papers(query, top_k=1)["results"]), 1)
        with patch.object(ct, "_upstash_search") as remote:
            self.assertEqual(ct.search_papers("PMID 789")["results"], [])
            remote.assert_not_called()

    def test_mixed_and_invalid_pmid_queries_keep_normal_retrieval(self):
        self.save("knowledge_base.json", {"chunks": [
            {"pmid": 456, "section": "Methods", "text": "Assay procedure"}]})
        for query in ("PMID 123 assay", "123 assay", "PMID 123 OR 456", "PMID 0",
                      "123.4", "PMID 123<script>", "1234567890"):
            with self.subTest(query=query), patch.object(ct, "_upstash_search", return_value=[]) as remote:
                rows = ct.search_papers(query)["results"]
                remote.assert_called_once()
                if "assay" in query:
                    self.assertEqual([r["pmid"] for r in rows], ["456"])

    def test_section_only_match_recovers_title_and_fulltext_provenance(self):
        self.save("corpus.json", {"papers": {"123": {"title": "Recovered title", "abstract": "Other topic"}}})
        self.save("knowledge_base.json", {"papers": {}, "chunks": [
            {"pmid": 123, "pmcid": "PMC456", "section": "Methods", "text": "Unique assay signal"}]})
        r = ct.search_papers("assay")["results"]
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]["pmid"], "123")
        self.assertEqual(r[0]["title"], "Recovered title")
        self.assertEqual(r[0]["section"], "Methods")
        self.assertEqual(r[0]["pmcid"], "PMC456")
        self.assertEqual(r[0]["source_kind"], "full_text")
        self.assertEqual(r[0]["source_url"], "https://pmc.ncbi.nlm.nih.gov/articles/PMC456/")
        self.assertEqual(r[0]["score_kind"], "keyword_overlap")
        self.assertNotIn("confidence", r[0])

    def test_dedup_normalizes_pmid_and_whitespace_but_keeps_distinct_passages(self):
        self.save("knowledge_base.json", {"chunks": [
            {"pmid": 123, "section": "Results", "text": "assay signal"},
            {"pmid": " 123 ", "section": "Results", "text": " assay  signal\n"},
            {"pmid": "123", "section": "Discussion", "text": "assay limitation"},
            {"pmid": 124, "section": "Results", "text": "assay signal"}]})
        rows = ct.search_papers("assay")["results"]
        self.assertEqual([(r["pmid"], r["text"]) for r in rows],
                         [("123", "assay signal"), ("123", "assay limitation"), ("124", "assay signal")])

    def test_missing_kb_uses_corpus_abstract_without_fulltext_claim(self):
        self.save("corpus.json", {"papers": {"12": {"title": "Assay", "abstract": "Assay abstract", "pmcid": "PMC12"}}})
        row = ct.search_papers("assay")["results"][0]
        self.assertEqual(row["source_kind"], "abstract")
        self.assertEqual(row["source_url"], "https://pubmed.ncbi.nlm.nih.gov/12/")
        self.assertEqual(row["section"], "abstract")

    def test_corpus_papers_not_in_kb_remain_searchable(self):
        self.save("knowledge_base.json", {"chunks": [{"pmid": 1, "text": "Other", "section": "Results"}]})
        self.save("corpus.json", {"papers": {"2": {"title": "Assay", "abstract": "Assay abstract"}}})
        self.assertEqual(ct.search_papers("assay")["results"][0]["pmid"], "2")

    def test_zero_padded_pmid_deduplicates_and_recovers_corpus_title(self):
        self.save("corpus.json", {"papers": {"123": {"title": "Recovered", "abstract": "Other"}}})
        self.save("knowledge_base.json", {"chunks": [
            {"pmid": "00123", "section": "Results", "text": "Assay signal"},
            {"pmid": 123, "section": "Results", "text": "Assay signal"}]})
        rows = ct.search_papers("assay")["results"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["pmid"], "123")
        self.assertEqual(rows[0]["title"], "Recovered")

    def test_missing_section_does_not_claim_fulltext(self):
        self.save("knowledge_base.json", {"chunks": [{"pmid": 123, "text": "Assay signal"}]})
        self.assertEqual(ct.search_papers("assay")["results"][0]["source_kind"], "unknown")

    def test_semantic_only_match_remains_available(self):
        with patch.object(ct, "_upstash_search", return_value=[{"pmid": "9", "text": "Vector hit", "score": .8}]):
            self.assertEqual(ct.search_papers("assay")["results"][0]["text"], "Vector hit")

    def test_weak_vector_result_does_not_hide_exact_local_title(self):
        self.save("corpus.json", {"papers": {"123": {
            "title": "Somatic CAG expansion", "abstract": "Measured expansion in striatal cells"}}})
        vector = [{"pmid": "9", "text": "Unrelated passage", "score": .01,
                   "score_kind": "semantic_similarity"}]
        with patch.object(ct, "_upstash_search", return_value=vector):
            rows = ct.search_papers("Somatic CAG expansion", top_k=2)["results"]
            one = ct.search_papers("Somatic CAG expansion", top_k=1)["results"]
        self.assertEqual([r["pmid"] for r in rows], ["123", "9"])
        self.assertEqual(one[0]["pmid"], "123")
        self.assertEqual(rows[0]["score_kind"], "keyword_overlap")
        self.assertEqual(rows[1]["score_kind"], "semantic_similarity")

    def test_shared_passage_fuses_ranks_and_preserves_local_provenance(self):
        self.save("knowledge_base.json", {"chunks": [
            {"pmid": "123", "pmcid": "PMC123", "section": "Results", "text": "Assay signal"}]})
        vector = [{"pmid": "00123", "text": " Assay  signal\n", "score": .81}]
        with patch.object(ct, "_upstash_search", return_value=vector):
            rows = ct.search_papers("assay")["results"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["section"], "Results")
        self.assertEqual(rows[0]["source_url"], "https://pmc.ncbi.nlm.nih.gov/articles/PMC123/")
        self.assertEqual(rows[0]["retrieval_methods"], ["keyword", "semantic"])
        self.assertEqual(rows[0]["rank_method"], "reciprocal_rank_fusion")
        self.assertNotIn("confidence", rows[0])

    def test_duplicate_semantic_rows_do_not_consume_result_slots(self):
        self.save("knowledge_base.json", {"chunks": [
            {"pmid": "123", "section": "Results", "text": "Assay result"},
            {"pmid": "123", "section": "Methods", "text": "Assay method"}]})
        vector = [{"pmid": "9", "text": "Synonym passage", "score": .9}] * 10
        with patch.object(ct, "_upstash_search", return_value=vector):
            rows = ct.search_papers("assay", top_k=3)["results"]
        self.assertEqual(len(rows), 3)
        self.assertEqual(len({(r["pmid"], r["text"]) for r in rows}), 3)

    def test_empty_vector_rows_cannot_suppress_local_evidence(self):
        self.save("corpus.json", {"papers": {"123": {"title": "Assay", "abstract": "Assay finding"}}})
        with patch.object(ct, "_upstash_search", return_value=[{}, {"pmid": "9", "text": "   "}]):
            rows = ct.search_papers("assay")["results"]
        self.assertEqual([r["pmid"] for r in rows], ["123"])

    def test_empty_query_never_calls_vector_backend(self):
        with patch.object(ct, "_upstash_search") as vector:
            self.assertEqual(ct.search_papers("   ")["results"], [])
        vector.assert_not_called()

    def test_result_limit_is_bounded_and_deterministic(self):
        vector = [{"pmid": str(i), "text": f"Passage {i}"} for i in range(1, 50)]
        with patch.object(ct, "_upstash_search", return_value=vector):
            first = ct.search_papers("assay", top_k=1000)
            self.assertEqual(first, ct.search_papers("assay", top_k=1000))
            self.assertEqual(first["count"], 20)
            self.assertEqual(ct.search_papers("assay", top_k=-1)["count"], 1)

    def test_same_long_passage_deduplicates_despite_different_excerpts(self):
        passage = "Background. " * 80 + "RareAssay result."
        self.save("knowledge_base.json", {"chunks": [
            {"pmid": 123, "section": "Results", "text": passage}]})
        payload = {"result": [{"score": .8, "metadata": {
            "pmid": "123", "section": "Results", "text": passage}}]}
        with patch.object(ct, "UPSTASH_URL", "https://vector.test"), patch.object(ct, "UPSTASH_TOKEN", "test"), \
                patch.object(ct.urllib.request, "urlopen", return_value=io.BytesIO(json.dumps(payload).encode())):
            rows = ct.search_papers("RareAssay")["results"]
        self.assertEqual(len(rows), 1)
        self.assertIn("RareAssay", rows[0]["text"])
        self.assertEqual(rows[0]["retrieval_methods"], ["keyword", "semantic"])
        self.assertNotIn("_passage_hash", rows[0])

    def test_distinct_passages_sharing_display_prefix_do_not_collapse(self):
        prefix = "Background. " * 80
        payload = {"result": [{"score": .8, "metadata": {
            "pmid": "123", "text": prefix + ending}} for ending in ("First result", "Second result")]}
        with patch.object(ct, "UPSTASH_URL", "https://vector.test"), patch.object(ct, "UPSTASH_TOKEN", "test"), \
                patch.object(ct.urllib.request, "urlopen", return_value=io.BytesIO(json.dumps(payload).encode())):
            rows = ct.search_papers("assay")["results"]
        self.assertEqual(len(rows), 2)

    def test_raw_score_magnitudes_do_not_change_fused_order(self):
        self.save("corpus.json", {"papers": {"123": {"title": "Assay", "abstract": "Assay finding"}}})
        order = []
        for score in (.01, 9999):
            with patch.object(ct, "_upstash_search", return_value=[{"pmid": "9", "text": "Other", "score": score}]):
                order.append([r["pmid"] for r in ct.search_papers("assay")["results"]])
        self.assertEqual(order[0], order[1])

    def test_local_cache_failure_keeps_available_semantic_results(self):
        (self.root / "data" / "knowledge_base.json").write_text("invalid JSON")
        with patch.object(ct, "_upstash_search", return_value=[{"pmid": "9", "text": "Vector passage"}]):
            result = ct.search_papers("assay")
        self.assertEqual(result["results"][0]["pmid"], "9")
        self.assertEqual(result["unavailable_retrievers"], ["keyword"])

    def test_vector_http_failure_keeps_local_results(self):
        self.save("corpus.json", {"papers": {"123": {"title": "Assay", "abstract": "Assay finding"}}})
        with patch.object(ct, "UPSTASH_URL", "https://vector.test"), patch.object(ct, "UPSTASH_TOKEN", "test"), \
                patch.object(ct.urllib.request, "urlopen", side_effect=OSError("offline")):
            result = ct.search_papers("assay")
        self.assertEqual(result["results"][0]["pmid"], "123")

    def test_excerpt_includes_match_near_end_of_passage(self):
        self.save("knowledge_base.json", {"chunks": [
            {"pmid": 123, "section": "Results", "text": "Background. " * 100 + "RareAssay result."}]})
        row = ct.search_papers("RareAssay")["results"][0]
        self.assertIn("RareAssay", row["text"])
        self.assertLessEqual(len(row["text"]), 600)

    def test_semantic_http_metadata_retains_provenance_and_recovers_title(self):
        self.save("corpus.json", {"papers": {"123": {"title": "Recovered vector title"}}})
        payload = {"result": [{"score": .81, "metadata": {
            "pmid": "00123", "pmcid": "PMC456", "title": "", "section": " Results ", "text": "Saved assay"}}]}
        with patch.object(ct, "UPSTASH_URL", "https://vector.test"), patch.object(ct, "UPSTASH_TOKEN", "test"), \
             patch.object(ct.urllib.request, "urlopen", return_value=io.BytesIO(json.dumps(payload).encode())):
            row = ct.search_papers("assay")["results"][0]
        self.assertEqual(row["pmid"], "123")
        self.assertEqual(row["title"], "Recovered vector title")
        self.assertEqual(row["section"], "Results")
        self.assertEqual(row["pmcid"], "PMC456")
        self.assertEqual(row["source_kind"], "full_text")
        self.assertEqual(row["source_url"], "https://pmc.ncbi.nlm.nih.gov/articles/PMC456/")
        self.assertEqual(row["score"], .81)
        self.assertNotIn("confidence", row)

    def test_semantic_unknown_section_does_not_invent_fulltext_or_score(self):
        payload = {"result": [{"metadata": {"pmid": 123, "text": "Saved assay"}}]}
        with patch.object(ct, "UPSTASH_URL", "https://vector.test"), patch.object(ct, "UPSTASH_TOKEN", "test"), \
             patch.object(ct.urllib.request, "urlopen", return_value=io.BytesIO(json.dumps(payload).encode())):
            row = ct.search_papers("assay")["results"][0]
        self.assertEqual(row["source_kind"], "unknown")
        self.assertEqual(row["pmcid"], "")
        self.assertEqual(row["source_url"], "https://pubmed.ncbi.nlm.nih.gov/123/")
        self.assertIsNone(row["score"])

    def publications(self, *records):
        rows = []
        for number, overrides in records:
            rows.append(dict(id=f"EXP-{number:03}", number=number, status="published",
                             title=f"Study {number}", question="Question", method="Saved analysis",
                             summary="Study summary", limitations=["Unvalidated"], run_state="completed",
                             published_date="2026-07-02", model="gemma4", report=None,
                             results=None, page=None))
            rows[-1].update(overrides)
        self.save("experiments.json", rows)

    def test_later_experiment_nested_hypotheses_and_papers_analyzed(self):
        self.publications((10, {"results": "data/experiment_010_results.json"}))
        self.save("experiment_010_results.json", {"papers_analyzed": [
            {"pmid": "42", "key_finding": "NAD mitochondrial result"}], "synthesis": {
                "hypotheses": [{"drug": "NR", "target": "NAD", "rationale": "Saved rationale", "score": 95}]}})
        r = ct.dispatch("get_experiment_findings", {"experiment": "EXP-010", "query": "NAD"})
        self.assertEqual(r["top_experiment_hypotheses"][0]["drug"], "NR")
        self.assertEqual(r["top_experiment_hypotheses"][0]["hd_target"], "NAD")
        self.assertEqual(r["experiment_findings"][0]["experiment_id"], "EXP-010")
        self.assertTrue(any("NAD mitochondrial result" in x["summary"] for x in r["experiment_findings"]))
        self.assertTrue(all(x["source_path"] == "data/experiment_010_results.json" for x in r["experiment_findings"]))
        self.assertIn("unvalidated", r["disclaimer"])

    def test_query_matches_tracker_after_first_five(self):
        self.publications()
        self.save("hypotheses_tracker.json", {"hypotheses": [
            *[{"drug": "Other"} for _ in range(6)], {"drug": "NAD candidate"}]})
        r = ct.get_experiment_findings(query="NAD")
        self.assertEqual(r["tracked_hypotheses"], [{"drug": "NAD candidate"}])

    def test_report_only_is_retrievable_without_invented_results(self):
        self.publications((11, {"report": "data/report.md", "summary": "Footwear study"}))
        (self.root / "data/report.md").write_text("# Footwear\n\nSaved chorea footwear feasibility finding.")
        r = ct.get_experiment_findings(experiment=11, query="chorea")
        self.assertEqual(r["top_experiment_hypotheses"], [])
        self.assertEqual(r["experiment_findings"][0]["source_path"], "data/report.md")
        self.assertIn("feasibility", r["experiment_findings"][0]["summary"])

    def test_failed_synthesis_is_error_not_finding(self):
        self.publications((3, {"results": "data/failed.json", "run_state": "partial"}))
        self.save("failed.json", {"synthesis": {"error": "Read timed out"}, "analyses": [
            {"pmid": 1, "analysis": {"error": "Read timed out", "main_finding": "Analysis failed"}}]})
        r = ct.get_experiment_findings(experiment="EXP-003")
        self.assertEqual(r["experiment_findings"], [])
        self.assertEqual(r["top_experiment_hypotheses"], [])
        self.assertTrue(any("timed out" in x["error"] for x in r["errors"]))
        self.assertEqual(r["experiments"][0]["run_state"], "partial")

    def test_novel_hypotheses_are_retrievable_as_saved_findings(self):
        self.publications((7, {"results": "data/lipid.json"}))
        self.save("lipid.json", {"synthesis": {"novel_hypotheses": [
            {"hypothesis": "Lipid intervention window", "rationale": "Saved rationale"}]}})
        r = ct.get_experiment_findings(query="lipid")
        self.assertIn("Lipid intervention window", r["experiment_findings"][0]["summary"])

    def test_malformed_results_return_errors_not_crash(self):
        self.publications((8, {"results": "data/broken.json"}))
        (self.root / "data/broken.json").write_text("not json")
        r = ct.get_experiment_findings(experiment=8)
        self.assertEqual(r["experiment_findings"], [])
        self.assertEqual(r["errors"][0]["source_path"], "data/broken.json")

    def test_malformed_result_collections_do_not_break_other_findings(self):
        self.publications((8, {"results": "data/malformed.json"}))
        self.save("malformed.json", {"hypotheses": 42, "synthesis": {"top_findings": ["Saved finding"]}})
        r = ct.get_experiment_findings(experiment=8)
        self.assertEqual(r["experiment_findings"][0]["summary"], "Saved finding")

    def test_default_retains_legacy_hypothesis_keys_and_limit(self):
        self.publications((1, {"results": "data/experiment_001_results.json"}))
        self.save("experiment_001_results.json", {"hypotheses": [
            {"drug": f"Drug {i}", "hd_target": "HTT", "rationale": "Saved rationale", "score": 60}
            for i in range(7)]})
        r = ct.get_experiment_findings()
        self.assertEqual(len(r["top_experiment_hypotheses"]), 5)
        self.assertEqual({k: r["top_experiment_hypotheses"][0][k] for k in ("drug", "hd_target", "rationale", "score")},
                         {"drug": "Drug 0", "hd_target": "HTT", "rationale": "Saved rationale", "score": 60})
        self.assertEqual(r["tracked_hypotheses"], [])

    def test_experiment_filter_does_not_attribute_unlinked_tracker_rows(self):
        self.publications((10, {}))
        self.save("hypotheses_tracker.json", {"hypotheses": [{"drug": "NR"}]})
        self.assertEqual(ct.get_experiment_findings(experiment=10)["tracked_hypotheses"], [])

    def test_publication_category_survives_compaction_without_relabeling_findings(self):
        for category in ("analysis", "concept", "project_note"):
            with self.subTest(category=category):
                self.publications((26, {"category": category, "report": "data/report.md"}))
                (self.root / "data/report.md").write_text("Saved project context.")
                result = ct.get_experiment_findings(experiment=26)
                self.assertEqual(result["experiments"][0]["category"], category)
                self.assertEqual(result["experiments"][0]["run_state"], "completed")
                self.assertIn('"category":"' + category + '"', model_result(result))
                self.assertEqual(result["experiment_findings"][0]["source_kind"], "experiment_report")

    def test_compact_publication_does_not_infer_or_forward_invalid_category(self):
        for category in (None, "", "unknown", "<img onerror=alert(1)>", [], {}):
            with self.subTest(category=category):
                self.assertNotIn("category", ct._compact_publication({"category": category}))
        self.assertNotIn("category", ct._compact_publication({"run_state": "completed"}))

    def test_requested_design_metadata_survives_real_formatter_cap(self):
        self.publications((11, {"run_state": "design", "limitations": ["Not for wear"],
                               "report": "data/report.md", "page": "experiment-11.html",
                               "reviewed_sources": {"data/report.md": "a" * 64}, "image": "media/image.png"}))
        (self.root / "data/report.md").write_text(("Long finding " * 300 + "\n\n") * 6)
        r = ct.get_experiment_findings(experiment=11)
        prefix = model_result(r)
        for value in ('"run_state":"design"', "Not for wear", "data/report.md", "experiment-11.html", '"results":null'):
            self.assertIn(value, prefix)
        self.assertNotIn("reviewed_sources", r["experiments"][0])
        self.assertNotIn("image", r["experiments"][0])

    def test_named_study_metadata_survives_unmatched_topic(self):
        self.publications((11, {"run_state": "design"}))
        r = ct.get_experiment_findings(experiment="EXP-011", query="no-such-topic")
        self.assertEqual(r["experiments"][0]["id"], "EXP-011")
        self.assertEqual(r["experiment_findings"], [])

    def test_many_matches_limit_studies_and_keep_partial_warning_in_prefix(self):
        self.publications(*[(i, {"run_state": "partial", "summary": "Assay study",
                                 "limitations": ["Incomplete analysis"], "results": f"data/exp{i}.json"})
                            for i in range(1, 9)])
        for i in range(1, 9):
            self.save(f"exp{i}.json", {"synthesis": {"top_findings": ["Assay " * 1000]}})
        r = ct.get_experiment_findings(n=2, query="assay")
        self.assertEqual(len(r["experiments"]), 2)
        self.assertEqual(r["matched_experiments"], 8)
        self.assertEqual(r["omitted_experiments"], 6)
        self.assertIn("Incomplete analysis", model_result(r))
        self.assertIn('"run_state":"partial"', model_result(r))
        self.assertTrue(all(f["experiment_id"] in {"EXP-001", "EXP-002"} for f in r["experiment_findings"]))

    def test_saved_errors_are_counted_without_provider_trace_or_local_root(self):
        self.publications((3, {"results": "data/errors.json", "run_state": "partial"}))
        self.save("errors.json", {"analyses": [{"analysis": {
            "error": f"Read timed out at {self.root}/private.json?key=secret"}} for _ in range(30)]})
        r = ct.get_experiment_findings(experiment=3)
        self.assertLessEqual(len(r["errors"]), 2)
        self.assertEqual(sum(e["count"] for e in r["errors"]), 30)
        self.assertNotIn(str(self.root), json.dumps(r))
        self.assertNotIn("secret", json.dumps(r))
        self.assertIn("data/errors.json", model_result(r))

    def test_missing_artifact_error_does_not_expose_absolute_path(self):
        self.publications((3, {"results": "data/missing.json"}))
        r = ct.get_experiment_findings(experiment=3)
        self.assertNotIn(str(self.root), json.dumps(r))
        self.assertIn("missing or unreadable", r["errors"][0]["error"])

    def test_saved_finding_precedes_bulky_tracker_in_model_context(self):
        self.publications((10, {"results": "data/result.json"}))
        self.save("result.json", {"synthesis": {"top_findings": ["NAD saved finding"]}})
        self.save("hypotheses_tracker.json", {"hypotheses": [{"drug": "NAD", "evidence_for": ["Long text " * 1000]}]})
        r = ct.get_experiment_findings(query="NAD")
        self.assertIn("NAD saved finding", model_result(r))
        self.assertEqual(r["tracked_hypotheses"][0]["drug"], "NAD")

    def test_unicode_metadata_and_evidence_fit_complete_json_budget(self):
        huge = "\U0001f9ec" * 12000
        self.publications((11, {"run_state": "design", "title": huge, "summary": huge,
                               "limitations": [huge] * 20, "results": "data/large.json"}))
        self.save("large.json", {"synthesis": {"top_findings": [huge] * 30,
            "hypotheses": [{"drug": "Candidate", "rationale": huge, "score": 50}] * 30}})
        r = ct.get_experiment_findings(experiment=11, n=1000)
        self.assertLessEqual(len(json.dumps(r, separators=(",", ":"))), 5800)
        self.assertEqual(json.loads(model_result(r).split("RESULT: ", 1)[1]), r)
        self.assertEqual(r["experiments"][0]["run_state"], "design")
        self.assertTrue(r["experiment_findings"])
        self.assertTrue(r["top_experiment_hypotheses"])
        self.assertEqual(r["omitted_findings"], 30 - len(r["experiment_findings"]))
        self.assertEqual(r["omitted_hypotheses"], 30 - len(r["top_experiment_hypotheses"]))

    def test_requested_limit_is_capped_at_twenty(self):
        self.publications()
        self.save("hypotheses_tracker.json", {"hypotheses": [{"drug": "NR"}] * 30})
        r = ct.get_experiment_findings(n=1000)
        self.assertEqual(len(r["tracked_hypotheses"]), 20)
        self.assertEqual(r["omitted_tracked_hypotheses"], 10)

    def test_error_counts_include_errors_from_omitted_studies(self):
        self.publications(*[(i, {"results": f"data/missing{i}.json"}) for i in range(1, 5)])
        r = ct.get_experiment_findings(n=1)
        self.assertEqual(r["error_count"], 4)
        self.assertEqual(r["omitted_error_count"], 3)

    def test_unsafe_or_oversized_artifact_paths_are_not_returned(self):
        path = str(self.root / "private-secret.json")
        self.publications((3, {"results": path, "report": "data/" + "x" * 10000 + ".md"}))
        r = ct.get_experiment_findings(experiment=3)
        self.assertIsNone(r["experiments"][0]["results"])
        self.assertIsNone(r["experiments"][0]["report"])
        self.assertNotIn("private-secret", json.dumps(r))
        self.assertLessEqual(len(json.dumps(r, separators=(",", ":"))), 5800)


class SavedEvidenceFormatterTests(unittest.TestCase):
    def test_real_exp11_design_and_artifacts_survive_formatter(self):
        r = ct.get_experiment_findings(experiment="EXP-011")
        prefix = model_result(r)
        self.assertIn('"run_state":"design"', prefix)
        self.assertIn("not for wear", prefix)
        self.assertIn("data/experiment_011_chorea_footwear_report.md", prefix)
        self.assertIn("experiment-11.html", prefix)
        self.assertIn('"results":null', prefix)
        self.assertNotIn("reviewed_sources", prefix)
        self.assertLessEqual(len(json.dumps(r, separators=(",", ":"))), 5800)
        self.assertEqual(json.loads(prefix.split("RESULT: ", 1)[1]), r)

    def test_real_default_keeps_paper_and_drug_evidence_in_valid_json(self):
        r = ct.get_experiment_findings()
        self.assertLessEqual(len(json.dumps(r, separators=(",", ":"))), 5800)
        self.assertEqual(json.loads(model_result(r).split("RESULT: ", 1)[1]), r)
        self.assertTrue(any(f.get("pmid") for f in r["experiment_findings"]))
        self.assertTrue(r["top_experiment_hypotheses"][0]["drug"])
        self.assertIn("hd_target", r["top_experiment_hypotheses"][0])
        self.assertIn("score", r["top_experiment_hypotheses"][0])

    def test_real_partial_run_retains_status_and_sanitized_errors(self):
        r = ct.get_experiment_findings(experiment="EXP-003")
        prefix = model_result(r)
        self.assertIn('"run_state":"partial"', prefix)
        self.assertIn("Inference timeouts", prefix)
        self.assertIn("data/experiment_003_results.json", prefix)
        self.assertIn("timed out", prefix)
        self.assertGreater(r["error_count"], 0)
        self.assertNotIn("HTTPConnectionPool", prefix)
        self.assertNotIn("localhost", prefix)

    def test_real_shoe_metadata_keeps_source_corrections_inside_model_budget(self):
        result = ct.get_experiment_findings(experiment="EXP-011")
        formatted = model_result(result)
        self.assertIn("24677581", formatted)
        self.assertIn("retracted", formatted)
        self.assertIn("83%", formatted)
        self.assertIn("not a measured benefit", formatted)
        self.assertIn("not for wear", formatted)
        self.assertEqual(json.loads(formatted.split("RESULT: ", 1)[1]), result)


if __name__ == "__main__":
    unittest.main()
