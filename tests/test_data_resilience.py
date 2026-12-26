"""Offline regressions for #273. Run: python3 tests/test_data_resilience.py.

PR266 (Claude, commit 175842a) supplied the per-source cache fallback approach;
these tests also distinguish successful empty responses from upstream failures.
Only HTTP/LLM responses and temporary storage are replaced. All JSON artifacts
are confined to a TemporaryDirectory, never the tracked research data.
"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import data_fetcher as df
import knowledge_base as kb
from agents import paper_analyzer as pa
from agents import run_all


OLD = "2026-01-02T03:04:05"
OT_URL = "https://api.platform.opentargets.org/api/v4/graphql"
PMC_CONVERT = "https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/"
FINDING = {"main_finding": "A supported research finding.", "relevance_score": 7}
FULL_TEXT = "The methods describe a reproducible experiment using a controlled research protocol."
PMC_XML = f"<article><body><sec><title>Methods</title><p>{FULL_TEXT}</p></sec></body></article>"


def response(payload, status=200):
    result = requests.Response()
    result.status_code = status
    result._content = (payload if isinstance(payload, str) else json.dumps(payload)).encode()
    result.encoding = "utf-8"
    return result


class OfflineTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.directory = Path(self.tmp.name)
        self.routes = {}
        self.enterContext(patch("requests.sessions.Session.request", side_effect=self.request))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        for module in (df, kb, pa, run_all):
            self.enterContext(patch.object(module, "DATA_DIR", self.directory))
        for module, name, filename in (
            (df, "DATA_FILE", "data.json"),
            (kb, "KB_FILE", "knowledge_base.json"),
            (kb, "CORPUS_FILE", "corpus.json"),
            (pa, "KB_FILE", "knowledge_base.json"),
            (pa, "CORPUS_FILE", "corpus.json"),
            (pa, "ANALYSIS_LOG", "analysis_log.json"),
            (run_all, "RUN_LOG", "pipeline_log.json"),
        ):
            self.enterContext(patch.object(module, name, self.directory / filename))

    def request(self, method, url, **kwargs):
        fixture = self.routes.get(url, requests.ConnectionError("offline fixture"))
        if isinstance(fixture, Exception):
            raise fixture
        if callable(fixture):
            return fixture(method, url, **kwargs)
        return fixture

    def write_json(self, filename, value):
        (self.directory / filename).write_text(json.dumps(value), encoding="utf-8")

    def read_json(self, filename):
        return json.loads((self.directory / filename).read_text(encoding="utf-8"))

    def assert_failed_replace_keeps_cache(self, run, filename):
        before = (self.directory / filename).read_bytes()
        with patch("os.replace", side_effect=OSError("simulated storage failure")):
            with self.assertRaises(OSError):
                run()
        self.assertEqual((self.directory / filename).read_bytes(), before)
        self.assertEqual(list(self.directory.glob(".*.json")), [])


class FetchResilienceTests(OfflineTest):
    def setUp(self):
        super().setUp()
        self.cached = {
            "last_updated": OLD,
            "papers": [{"pmid": "1", "title": "Cached paper"}],
            "trials": [{"nct_id": "NCT1", "enrollment": 25, "status": "RECRUITING"}],
            "hdbuzz": [{"title": "Cached news"}],
            "targets": [{"symbol": "HTT"}],
        }
        self.write_json("data.json", self.cached)

    def empty_successes(self):
        self.routes.update({
            df.PUBMED_SEARCH: response({"esearchresult": {"idlist": []}}),
            df.CT_API: response({"studies": [], "totalCount": 0}),
            df.HDBUZZ_RSS: response("<rss><channel /></rss>"),
            OT_URL: response({"data": {"disease": {"associatedTargets": {"rows": []}}}}),
        })

    def test_total_outage_preserves_every_source_and_freshness(self):
        df.run()
        result = self.read_json("data.json")
        for key in ("papers", "trials", "hdbuzz", "targets", "last_updated"):
            self.assertEqual(result[key], self.cached[key], key)
        self.assertEqual(result["stats"]["total_enrollment"], 25)
        for key in ("papers", "trials", "hdbuzz", "targets"):
            self.assertIn("source_status", result)
            self.assertEqual(result["source_status"][key]["status"], "error")
            self.assertEqual(result["source_status"][key]["last_updated"], OLD)

    def test_cli_reports_partial_refresh_as_failure(self):
        with patch.object(df, "run", return_value={"source_status": {
            "papers": {"status": "ok"},
            "trials": {"status": "error"},
            "hdbuzz": {"status": "ok"},
            "targets": {"status": "ok"},
        }}):
            self.assertEqual(df.main(), 1)

    def test_partial_failure_retains_source_age_across_repeated_runs(self):
        self.routes[df.CT_API] = response({"totalCount": 1, "studies": [{"protocolSection": {
            "identificationModule": {"nctId": "NCT2"},
            "statusModule": {"overallStatus": "RECRUITING"},
            "designModule": {"enrollmentInfo": {"count": 40}},
        }}]})
        first = df.run()
        second = df.run()
        self.assertEqual(second["papers"], self.cached["papers"])
        self.assertEqual(second["trials"][0]["nct_id"], "NCT2")
        self.assertEqual(second["stats"]["total_enrollment"], 40)
        self.assertEqual(second["last_updated"], OLD)
        self.assertEqual(second["source_status"]["papers"]["last_updated"], OLD)
        self.assertEqual(second["source_status"]["trials"]["status"], "ok")
        self.routes.clear()
        third = df.run()
        self.assertEqual(third["source_status"]["trials"]["last_updated"],
                         second["source_status"]["trials"]["last_updated"])
        self.assertNotEqual(first["source_status"]["trials"]["last_updated"], OLD)

    def test_failed_fetch_keeps_newer_source_written_during_network_wait(self):
        newer = "2026-01-03T04:05:06"
        updated = dict(self.cached)
        updated["papers"] = [{"pmid": "2", "title": "Newer paper"}]
        updated["source_status"] = {"papers": {
            "status": "ok", "last_attempt": newer, "last_updated": newer,
        }}
        updated["last_updated"] = newer

        def concurrent_update():
            self.write_json("data.json", updated)
            return None  # This refresh's PubMed request failed.

        with patch.object(df, "fetch_pubmed", side_effect=concurrent_update), \
             patch.object(df, "fetch_trials", return_value=None), \
             patch.object(df, "fetch_hdbuzz", return_value=None), \
             patch.object(df, "fetch_open_targets", return_value=None):
            df.run()

        saved = self.read_json("data.json")
        self.assertEqual(saved["papers"], updated["papers"])
        self.assertEqual(saved["source_status"]["papers"]["last_updated"], newer)
        self.assertEqual(saved["last_updated"], newer)

    def test_successfully_empty_sources_replace_old_cache(self):
        self.empty_successes()
        result = df.run()
        for key in ("papers", "trials", "hdbuzz", "targets"):
            self.assertEqual(result[key], [])
            self.assertIn("source_status", result)
            self.assertEqual(result["source_status"][key]["status"], "ok")
            self.assertEqual(result["source_status"][key]["last_updated"], result["last_updated"])
        self.assertNotEqual(result["last_updated"], OLD)
        self.assertEqual(result["stats"]["total_enrollment"], 0)

    def test_http_errors_preserve_cache(self):
        for url in (df.PUBMED_SEARCH, df.CT_API, df.HDBUZZ_RSS, OT_URL):
            self.routes[url] = response("unavailable", 503)
        self.assertEqual(df.run()["targets"], self.cached["targets"])

    def test_malformed_success_payloads_do_not_clear_cache(self):
        for url, key, payload in (
            (df.PUBMED_SEARCH, "papers", {}),
            (df.CT_API, "trials", {"error": "upstream failure"}),
            (df.HDBUZZ_RSS, "hdbuzz", "<html><body>Error</body></html>"),
            (OT_URL, "targets", {"errors": [{"message": "unavailable"}]}),
        ):
            with self.subTest(source=key):
                self.routes[url] = response(payload)
                self.assertEqual(df.run()[key], self.cached[key])

    def test_incomplete_hdbuzz_item_keeps_cached_feed(self):
        self.routes[df.HDBUZZ_RSS] = response(
            "<rss><channel>"
            "<item><title>New article</title><link>https://en.hdbuzz.net/1</link></item>"
            "<item><title>Incomplete article</title></item>"
            "</channel></rss>"
        )
        result = df.run()
        self.assertEqual(result["hdbuzz"], self.cached["hdbuzz"])
        self.assertEqual(result["source_status"]["hdbuzz"]["status"], "error")
        self.assertEqual(result["source_status"]["hdbuzz"]["last_updated"], OLD)
    def test_trial_without_nct_id_preserves_cached_trials_and_freshness(self):
        self.routes[df.CT_API] = response({"studies": [{"protocolSection": {
            "identificationModule": {"briefTitle": "Incomplete trial"},
            "statusModule": {"overallStatus": "RECRUITING"},
        }}]})
        result = df.run()
        self.assertEqual(result["trials"], self.cached["trials"])
        self.assertEqual(result["source_status"]["trials"]["status"], "error")
        self.assertEqual(result["source_status"]["trials"]["last_updated"], OLD)

    def test_pubmed_detail_failure_preserves_papers(self):
        self.routes[df.PUBMED_SEARCH] = response({"esearchresult": {"idlist": ["1"]}})
        self.routes[df.PUBMED_FETCH] = response("<ERROR>unavailable</ERROR>")
        self.assertEqual(df.run()["papers"], self.cached["papers"])

    def test_partial_pubmed_detail_response_preserves_papers(self):
        self.routes[df.PUBMED_SEARCH] = response({"esearchresult": {"idlist": ["2", "3"]}})
        self.routes[df.PUBMED_FETCH] = response("""<PubmedArticleSet><PubmedArticle>
            <MedlineCitation><PMID>2</PMID><Article>
            <ArticleTitle>Huntington disease research</ArticleTitle>
            <Abstract><AbstractText>Huntingtin mechanism</AbstractText></Abstract>
            </Article></MedlineCitation></PubmedArticle></PubmedArticleSet>""")
        result = df.run()
        self.assertEqual(result["papers"], self.cached["papers"])
        self.assertEqual(result["source_status"]["papers"]["status"], "error")
    def test_partial_trial_response_preserves_cached_trials_and_freshness(self):
        self.routes[df.CT_API] = response({"studies": [{"protocolSection": {
            "identificationModule": {"nctId": "NCT2"},
        }}], "totalCount": 2})
        result = df.run()
        self.assertEqual(result["trials"], self.cached["trials"])
    def test_trial_missing_status_preserves_cached_trials(self):
        self.routes[df.CT_API] = response({"studies": [{"protocolSection": {
            "identificationModule": {"nctId": "NCT2", "briefTitle": "HD study"},
            "designModule": {"enrollmentInfo": {"count": 40}},
        }}]})
        result = df.run()
        self.assertEqual(result["trials"], self.cached["trials"])
        self.assertEqual(result["stats"]["recruiting_count"], 1)
        self.assertEqual(result["source_status"]["trials"]["status"], "error")
        self.assertEqual(result["source_status"]["trials"]["last_updated"], OLD)

    def test_graphql_partial_error_does_not_claim_fresh_success(self):
        self.routes[OT_URL] = response({
            "data": {"disease": {"associatedTargets": {"rows": []}}},
            "errors": [{"message": "partial result"}],
        })
        self.assertEqual(df.run()["targets"], self.cached["targets"])

    def test_open_targets_incomplete_row_preserves_cached_targets(self):
        self.routes[OT_URL] = response({
            "data": {"disease": {"associatedTargets": {"rows": [
                {"target": {"approvedSymbol": ""}, "score": 0.9},
            ]}}},
        })
        result = df.run()
        self.assertEqual(result["targets"], self.cached["targets"])
        self.assertEqual(result["source_status"]["targets"]["status"], "error")
        self.assertEqual(result["source_status"]["targets"]["last_updated"], OLD)

    def test_first_run_outage_does_not_invent_freshness(self):
        df.DATA_FILE.unlink()
        result = df.run()
        self.assertIsNone(result["last_updated"])
        self.assertEqual(result["stats"]["papers_count"], 0)

    def test_source_missing_from_legacy_cache_has_unknown_freshness(self):
        del self.cached["targets"]
        self.write_json("data.json", self.cached)
        result = df.run()
        self.assertIsNone(result["source_status"]["targets"]["last_updated"])

    def test_failed_replace_keeps_original_cache(self):
        self.empty_successes()
        self.assert_failed_replace_keeps_cache(df.run, "data.json")

    def test_corrupt_cache_is_not_silently_overwritten(self):
        df.DATA_FILE.write_text("{broken", encoding="utf-8")
        self.empty_successes()
        with self.assertRaises(json.JSONDecodeError):
            df.run()
        self.assertEqual(df.DATA_FILE.read_text(encoding="utf-8"), "{broken")

    def test_successful_nonempty_refresh_updates_all_sources(self):
        self.routes.update({
            df.PUBMED_SEARCH: response({"esearchresult": {"idlist": ["2"]}}),
            df.PUBMED_FETCH: response("""<PubmedArticleSet><PubmedArticle>
                <MedlineCitation><PMID>2</PMID><Article>
                <ArticleTitle>Huntington disease research</ArticleTitle>
                <Abstract><AbstractText>Huntingtin mechanism</AbstractText></Abstract>
                </Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"""),
            df.CT_API: response({"totalCount": 1, "studies": [{"protocolSection": {
                "identificationModule": {"nctId": "NCT2"},
                "statusModule": {"overallStatus": "RECRUITING"},
            }}]}),
            df.HDBUZZ_RSS: response("<rss><channel><item><title>Fresh news</title>"
                                     "<link>https://en.hdbuzz.net/fresh</link></item></channel></rss>"),
            OT_URL: response({"data": {"disease": {"associatedTargets": {"rows": [
                {"target": {"approvedSymbol": "MSH3", "approvedName": "MSH3"}, "score": 0.9},
            ]}}}}),
        })
        result = df.run()
        self.assertEqual(result["papers"][0]["pmid"], "2")
        self.assertEqual(result["trials"][0]["nct_id"], "NCT2")
        self.assertEqual(result["hdbuzz"][0]["title"], "Fresh news")
        self.assertEqual(result["targets"][0]["symbol"], "MSH3")
        self.assertNotEqual(result["last_updated"], OLD)


class KnowledgeBaseResilienceTests(OfflineTest):
    def setUp(self):
        super().setUp()
        self.papers = {
            "1": {"title": "Huntington paper one", "abstract": "Abstract one."},
            "2": {"title": "Huntington paper two", "abstract": "Abstract two."},
        }
        self.write_json("corpus.json", {"papers": self.papers})
        self.cached = {
            "papers": {"1": {"pmid": "1", "pmcid": "PMC1", "title": "Original title",
                              "sections": ["Results"], "chunk_count": 1}},
            "chunks": [{"pmid": "1", "pmcid": "PMC1", "title": "Original title",
                        "section": "Results", "text": "Cached results."}],
            "built": OLD,
            "stats": {"total_papers": 1, "full_text_papers": 1, "abstract_only_papers": 0,
                      "total_chunks": 1, "total_characters": 15},
        }
        self.write_json("knowledge_base.json", self.cached)
        self.routes[PMC_CONVERT] = response({"records": [
            {"pmid": "1", "pmcid": "PMC1"}, {"pmid": "2", "pmcid": "PMC2"},
        ]})

    def test_failed_download_keeps_cached_chunks_and_metadata(self):
        kb.build_kb()
        result = self.read_json("knowledge_base.json")
        self.assertEqual(result["papers"].get("1"), self.cached["papers"]["1"])
        self.assertEqual([c for c in result["chunks"] if c["pmid"] == "1"], self.cached["chunks"])

    def test_legacy_numeric_full_text_survives_failed_refresh(self):
        # Real saved KBs contain numeric chunk PMIDs, sometimes without a
        # matching papers entry. The daily bounded refresh must not replace
        # those full-text passages with an abstract or create a duplicate.
        self.cached["papers"] = {}
        self.cached["chunks"][0]["pmid"] = 1
        self.write_json("knowledge_base.json", self.cached)
        kb.build_kb(max_new=1)
        result = self.read_json("knowledge_base.json")
        self.assertEqual([c["text"] for c in result["chunks"] if str(c["pmid"]) == "1"],
                         ["Cached results."])
        self.assertEqual(result["papers"]["1"]["pmcid"], "PMC1")
        self.assertEqual(result["stats"]["full_text_papers"], 1)

    def test_max_new_only_adds_new_hd_papers_and_keeps_cache(self):
        # Critique #3: the daily job adds new papers only, bounded, and skips off-topic ones.
        self.papers["3"] = {"title": "Cancer grade transformer (HTT)", "abstract": "Pathology reports."}
        self.papers["4"] = {"title": "Huntington paper four", "abstract": "Abstract four."}
        self.write_json("corpus.json", {"papers": self.papers})
        kb.build_kb(max_new=1)
        result = self.read_json("knowledge_base.json")
        self.assertEqual(result["papers"].get("1"), self.cached["papers"]["1"])
        self.assertIn("2", result["papers"])
        self.assertNotIn("3", result["papers"])
        self.assertNotIn("4", result["papers"])

    def test_failed_download_without_cache_falls_back_to_abstract(self):
        kb.build_kb()
        result = self.read_json("knowledge_base.json")
        self.assertEqual([c["text"] for c in result["chunks"] if c["pmid"] == "2"], ["Abstract two."])
        self.assertEqual(result["stats"]["full_text_papers"], 1)
        self.assertEqual(result["stats"]["abstract_only_papers"], 1)
        self.assertEqual(result["stats"]["total_chunks"], 2)
        self.assertEqual(result["stats"]["total_characters"], 28)

    def test_daily_refresh_upgrades_cached_abstract_when_full_text_arrives(self):
        self.write_json("corpus.json", {"papers": {"1": self.papers["1"]}})
        self.cached["papers"]["1"].update(pmcid=None, sections=["Abstract"])
        self.cached["chunks"][0].update(pmcid=None, section="Abstract", text="Abstract one.")
        self.write_json("knowledge_base.json", self.cached)
        self.routes[kb.PMC_FETCH] = response(PMC_XML)

        kb.build_kb(max_new=1)
        result = self.read_json("knowledge_base.json")
        self.assertEqual([c["text"] for c in result["chunks"]], [FULL_TEXT])
        self.assertEqual(result["papers"]["1"]["pmcid"], "PMC1")

    def test_unavailable_cached_abstract_does_not_block_new_paper(self):
        self.cached["papers"]["1"].update(pmcid=None, sections=["Abstract"])
        self.cached["chunks"][0].update(pmcid=None, section="Abstract", text="Abstract one.")
        self.write_json("knowledge_base.json", self.cached)
        self.routes[PMC_CONVERT] = response({"records": [{"pmid": "2", "pmcid": "PMC2"}]})

        kb.build_kb(max_new=1)
        result = self.read_json("knowledge_base.json")
        self.assertEqual([c["text"] for c in result["chunks"] if c["pmid"] == "1"],
                         ["Abstract one."])
        self.assertIn("2", result["papers"])

    def test_unparseable_or_empty_fulltext_is_not_ingested(self):
        for payload in ("not xml", "<article><body /></article>"):
            with self.subTest(payload=payload):
                self.routes[kb.PMC_FETCH] = response(payload)
                kb.build_kb()
                result = self.read_json("knowledge_base.json")
                self.assertEqual(result["stats"]["full_text_papers"], 1)
                self.assertEqual(len(result["chunks"]), 2)

    def test_conversion_outage_cannot_downgrade_cached_fulltext(self):
        self.routes.clear()
        kb.build_kb()
        result = self.read_json("knowledge_base.json")
        self.assertEqual(result["papers"].get("1"), self.cached["papers"]["1"])
        self.assertEqual(result["chunks"][0], self.cached["chunks"][0])

    def test_successful_refresh_replaces_chunks_without_duplicates(self):
        self.routes[kb.PMC_FETCH] = response(PMC_XML)
        kb.build_kb()
        kb.build_kb()
        result = self.read_json("knowledge_base.json")
        self.assertEqual([c["text"] for c in result["chunks"]], [FULL_TEXT, FULL_TEXT])
        self.assertEqual(result["stats"]["full_text_papers"], 2)
        self.assertEqual(result["stats"]["abstract_only_papers"], 0)
        self.assertEqual(result["stats"]["total_characters"], 2 * len(FULL_TEXT))

    def test_unavailable_paper_without_text_is_not_counted_as_indexed(self):
        self.papers["2"]["abstract"] = ""
        self.write_json("corpus.json", {"papers": self.papers})
        kb.build_kb()
        result = self.read_json("knowledge_base.json")
        self.assertEqual(result["stats"]["total_papers"], 1)
        self.assertEqual(result["stats"]["abstract_only_papers"], 0)

    def test_whole_outage_retains_build_freshness_when_nothing_ingested(self):
        self.write_json("corpus.json", {"papers": {"1": self.papers["1"]}})
        self.routes.clear()
        kb.build_kb()
        result = self.read_json("knowledge_base.json")
        self.assertEqual(result["built"], OLD)
        self.assertEqual(result["chunks"], self.cached["chunks"])

    def test_empty_corpus_does_not_erase_cached_knowledge(self):
        self.write_json("corpus.json", {"papers": {}})
        kb.build_kb()
        result = self.read_json("knowledge_base.json")
        self.assertEqual(result["chunks"], self.cached["chunks"])
        self.assertEqual(result["papers"], self.cached["papers"])

    def test_removed_corpus_paper_is_removed_from_cached_kb(self):
        self.write_json("corpus.json", {"papers": {"2": self.papers["2"]}})
        kb.build_kb()
        result = self.read_json("knowledge_base.json")
        self.assertNotIn("1", result["papers"])
        self.assertEqual({chunk["pmid"] for chunk in result["chunks"]}, {"2"})
        self.assertEqual(result["stats"]["total_papers"], 1)

    def test_numeric_chunk_pmid_of_a_current_paper_is_kept(self):
        # r22 review: 1,526 of 1,571 saved chunks hold the PMID as a number,
        # while corpus keys are text. Comparing them directly dropped them all.
        cached = self.read_json("knowledge_base.json")
        for chunk in cached["chunks"]:
            chunk["pmid"] = int(chunk["pmid"])
        self.write_json("knowledge_base.json", cached)
        kb.build_kb()  # The full-text download fails, so the cached chunk is the only copy.
        texts = [c["text"] for c in self.read_json("knowledge_base.json")["chunks"]]
        self.assertIn("Cached results.", texts)

    def test_mixed_refresh_keeps_failed_paper_and_ingests_successful_paper(self):
        def fulltext(method, url, **kwargs):
            return response(PMC_XML) if kwargs["params"]["id"] == "PMC2" else response("outage", 503)

        self.routes[kb.PMC_FETCH] = fulltext
        kb.build_kb()
        result = self.read_json("knowledge_base.json")
        self.assertEqual(result["papers"]["1"], self.cached["papers"]["1"])
        self.assertEqual([c["text"] for c in result["chunks"]], ["Cached results.", FULL_TEXT])
        self.assertEqual(result["stats"]["full_text_papers"], 2)

    def test_failed_replace_keeps_original_kb(self):
        self.assert_failed_replace_keeps_cache(kb.build_kb, "knowledge_base.json")

    def test_concurrent_build_cannot_replace_newer_full_text(self):
        newer = json.loads(json.dumps(self.cached))
        newer["papers"]["2"] = {"pmid": "2", "pmcid": "PMC2", "title": "New full text"}
        newer["chunks"].append({"pmid": "2", "pmcid": "PMC2", "title": "New full text",
                                "section": "Results", "text": "Newer full text from another build."})

        def concurrent_save(_pmids):
            self.write_json("knowledge_base.json", newer)
            return {}  # This build would otherwise replace it with an abstract.

        with patch.object(kb, "get_pmc_ids", side_effect=concurrent_save):
            with self.assertRaisesRegex(RuntimeError, "changed during build"):
                kb.build_kb(max_new=1)
        self.assertEqual(self.read_json("knowledge_base.json"), newer)

    def test_corrupt_kb_is_not_silently_overwritten(self):
        kb.KB_FILE.write_text("{broken", encoding="utf-8")
        with self.assertRaises(json.JSONDecodeError):
            kb.build_kb()
        self.assertEqual(kb.KB_FILE.read_text(encoding="utf-8"), "{broken")


class AnalyzerResilienceTests(OfflineTest):
    def setUp(self):
        super().setUp()
        self.good = {"timestamp": OLD, "pmcid": None, "analysis": FINDING}
        self.write_json("corpus.json", {"papers": {
            "1": {"title": "Already analyzed", "abstract": "Existing abstract."},
            "2": {"title": "Needs retry", "abstract": "Retry abstract."},
        }})
        self.write_json("analysis_log.json", {"analyzed": {
            "1": self.good,
            "2": {"timestamp": OLD, "analysis": {"error": "temporary outage"}},
        }, "total_analyzed": 2})
        self.routes[PMC_CONVERT] = response({"records": []})

    def test_orchestrator_retries_legacy_failed_entries(self):
        self.assertEqual(run_all.check_new_papers(), 1)

    def test_pmc_conversion_outage_does_not_mark_abstract_analyzed(self):
        self.routes[PMC_CONVERT] = requests.ConnectionError("idconv unavailable")
        before = self.read_json("analysis_log.json")
        with patch.object(pa, "analyze_paper") as analyze, patch.object(pa.time, "sleep"):
            with self.assertRaises(requests.ConnectionError):
                pa.run()
        analyze.assert_not_called()
        self.assertEqual(self.read_json("analysis_log.json"), before)

    def test_failed_analysis_is_retried_and_good_analysis_is_untouched(self):
        self.routes[f"{pa.OLLAMA_BASE}/api/chat"] = response({"message": {"content": json.dumps(FINDING)}})
        pa.run()
        result = self.read_json("analysis_log.json")
        self.assertEqual(result["analyzed"]["1"], self.good)
        self.assertEqual(result["analyzed"]["2"]["analysis"], FINDING)
        self.assertEqual(result["total_analyzed"], 2)
        self.assertEqual(run_all.check_new_papers(), 0)

    def test_repeated_llm_failure_stays_pending_and_is_not_counted(self):
        pa.run()
        result = self.read_json("analysis_log.json")
        self.assertEqual(result["total_analyzed"], 1)
        self.assertEqual(result["analyzed"]["1"], self.good)
        self.assertEqual(run_all.check_new_papers(), 1)

    def test_invalid_analysis_shapes_remain_pending(self):
        for analysis in (None, {}, [], "not an analysis", {"main_finding": ""},
                         {"main_finding": "   "}, {"relevance_score": 9}):
            with self.subTest(analysis=analysis):
                self.write_json("analysis_log.json", {"analyzed": {
                    "1": self.good, "2": {"analysis": analysis},
                }})
                self.assertEqual(run_all.check_new_papers(), 1)

    def test_llm_nonobject_output_is_failure_not_a_crash(self):
        self.write_json("analysis_log.json", {"analyzed": {"1": self.good}})
        self.routes[f"{pa.OLLAMA_BASE}/api/chat"] = response({"message": {"content": '["invalid"]'}})
        try:
            pa.run()
        except (AttributeError, TypeError) as error:
            self.fail(f"Malformed LLM output must remain retryable, not crash: {error}")
        result = self.read_json("analysis_log.json")
        self.assertEqual(result["total_analyzed"], 1)
        self.assertEqual(run_all.check_new_papers(), 1)

    def test_no_text_is_pending_not_analyzed(self):
        self.write_json("corpus.json", {"papers": {"1": {"title": "No text"}}})
        self.write_json("analysis_log.json", {"analyzed": {}})
        pa.run()
        self.assertEqual(self.read_json("analysis_log.json")["total_analyzed"], 0)
        self.assertEqual(run_all.check_new_papers(), 1)

    def test_no_work_recomputes_success_count(self):
        self.write_json("corpus.json", {"papers": {"1": {"title": "Complete"}}})
        pa.run()
        self.assertEqual(self.read_json("analysis_log.json")["total_analyzed"], 1)

    def test_new_failure_can_recover_on_next_run(self):
        self.write_json("analysis_log.json", {"analyzed": {"1": self.good}})
        pa.run()
        self.assertEqual(run_all.check_new_papers(), 1)
        self.routes[f"{pa.OLLAMA_BASE}/api/chat"] = response({"message": {"content": json.dumps(FINDING)}})
        pa.run()
        result = self.read_json("analysis_log.json")
        self.assertEqual(result["analyzed"]["1"], self.good)
        self.assertEqual(result["analyzed"]["2"]["analysis"], FINDING)
        self.assertEqual(result["total_analyzed"], 2)
        self.assertEqual(run_all.check_new_papers(), 0)

    def test_unseen_papers_precede_retries_then_oldest_attempts_run_first(self):
        attempts = {
            str(i): {"timestamp": f"2026-01-02T{10-i:02d}:00:00",
                     "analysis": {"error": "persistent failure"}}
            for i in range(10)
        }
        papers = {pmid: {"title": pmid, "abstract": "Research abstract."}
                  for pmid in attempts}
        papers["unseen"] = {"title": "New paper", "abstract": "New research abstract."}
        self.write_json("corpus.json", {"papers": papers})
        self.write_json("analysis_log.json", {"analyzed": attempts})
        self.routes[f"{pa.OLLAMA_BASE}/api/chat"] = response({"message": {"content": json.dumps(FINDING)}})

        pa.run()

        result = self.read_json("analysis_log.json")
        self.assertIn("unseen", result["analyzed"])
        self.assertEqual(result["analyzed"]["unseen"]["analysis"], FINDING)
        self.assertEqual(result["analyzed"]["0"], attempts["0"], "Newest failed attempt must wait")
        for pmid in map(str, range(1, 10)):
            self.assertEqual(result["analyzed"][pmid]["analysis"], FINDING)
        self.assertEqual(result["total_analyzed"], 10)
        self.assertEqual(run_all.check_new_papers(), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
