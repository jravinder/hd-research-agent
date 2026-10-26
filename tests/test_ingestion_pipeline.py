"""Offline #366 acceptance: real discovery, XML ingestion and packaged retrieval.

Synthetic PubMed/PMC responses replace HTTP transport only. Pipeline functions,
XML parsers, chunking, persistence and retrieval execute unchanged in temp dirs.
Run: python3 -B tests/test_ingestion_pipeline.py
"""

import contextlib
import io
import json
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import chat_tools as ct
import knowledge_base as kb
import literature_agent as literature
from agents import paper_scout as scout


FULL_PMID = "39000001"
ABSTRACT_PMID = "39000002"
PMCID = "PMC1234567"
METHODS = "Methodsentinel describes a controlled assay with blinded sample allocation and repeated measurements."
RESULTS = "Resultsentinel reports a measured difference between the synthetic groups with explicit uncertainty."
ABSTRACT = "Abstractsentinel describes a synthetic research summary without an available full-text article."
PMC_XML = f"""<article><body>
<sec><title>Methods</title><p>{METHODS}</p></sec>
<sec><title>Results</title><p>{RESULTS}</p></sec>
</body></article>"""


def pubmed_xml(pmids):
    articles = []
    for pmid in pmids:
        abstract = ABSTRACT if pmid == ABSTRACT_PMID else "Synthetic full-text paper abstract."
        articles.append(f"""<PubmedArticle><MedlineCitation><PMID>{pmid}</PMID><Article>
<ArticleTitle>Synthetic ingestion paper {pmid}</ArticleTitle>
<Abstract><AbstractText>{abstract}</AbstractText></Abstract>
<Journal><Title>Fixture Journal</Title><JournalIssue><PubDate><Year>2026</Year><Month>10</Month></PubDate></JournalIssue></Journal>
</Article></MedlineCitation></PubmedArticle>""")
    return "<PubmedArticleSet>" + "".join(articles) + "</PubmedArticleSet>"


def response(payload):
    result = requests.Response()
    result.status_code = 200
    result.encoding = "utf-8"
    result._content = (payload if isinstance(payload, str) else json.dumps(payload)).encode()
    return result


class IngestionPipelineTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.data = self.root / "data"
        self.data.mkdir()
        (self.data / "data.json").write_text("{}")
        self.calls = []
        self.unexpected = []
        self.pmc_outage = None
        for module, name, value in (
            (scout, "ROOT", self.root),
            (scout, "CORPUS_FILE", self.data / "corpus.json"),
            (scout, "PIPELINE_LOG", self.data / "pipeline_log.json"),
            (kb, "ROOT", self.root), (kb, "DATA_DIR", self.data),
            (kb, "CORPUS_FILE", self.data / "corpus.json"),
            (kb, "KB_FILE", self.data / "knowledge_base.json"),
            (ct, "REPO_ROOT", self.root), (ct, "DATA_DIR", self.data),
            (ct, "_CACHE", {}), (ct, "UPSTASH_URL", ""), (ct, "UPSTASH_TOKEN", ""),
        ):
            self.enterContext(patch.object(module, name, value))
        self.enterContext(patch("requests.sessions.Session.request", side_effect=self.transport))
        self.urlopen = self.enterContext(patch("urllib.request.urlopen", side_effect=AssertionError("Unexpected urllib transport")))
        # Observe, rather than replace, the model entry point. No model invocation
        # is permitted; requests transport is still blocked if a regression calls it.
        self.model = self.enterContext(patch.object(scout, "ask_json", wraps=scout.ask_json))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def tearDown(self):
        self.model.assert_not_called()
        self.urlopen.assert_not_called()
        self.assertEqual(self.unexpected, [], "Unexpected network/model transport attempted")

    def transport(self, method, url, **kwargs):
        params = kwargs.get("params", {})
        self.calls.append((method.upper(), url, dict(params)))
        if method.upper() == "GET":
            if url == literature.PUBMED_SEARCH:
                return response({"esearchresult": {"idlist": [FULL_PMID, ABSTRACT_PMID]}})
            if url == literature.PUBMED_FETCH and params.get("db") == "pubmed":
                return response(pubmed_xml(params["id"].split(",")))
            if url == kb.PMC_ID_CONV:
                if self.pmc_outage == "conversion":
                    raise requests.ConnectionError("Synthetic PMC conversion outage")
                return response({"records": [{"pmid": FULL_PMID, "pmcid": PMCID},
                                              {"pmid": ABSTRACT_PMID}]})
            if url == kb.PMC_FETCH and params.get("db") == "pmc" and params.get("id") == PMCID:
                if self.pmc_outage in ("fetch", "conversion"):
                    raise requests.ConnectionError("Synthetic PMC fetch outage")
                return response(PMC_XML)
        self.unexpected.append((method, url))
        raise AssertionError(f"Unexpected transport: {method} {url}")

    def discover(self):
        self.assertIn(scout.run(discover_only=True), (None, 0))
        corpus = json.loads((self.data / "corpus.json").read_text())
        self.assertEqual(set(corpus["papers"]), {FULL_PMID, ABSTRACT_PMID})
        self.assertTrue(all(p["analysis"]["status"] == "not_analyzed"
                            for p in corpus["papers"].values()))
        self.model.assert_not_called()
        return corpus

    def ingest(self):
        self.discover()
        kb.build_kb()
        ct._CACHE.clear()
        return json.loads((self.data / "knowledge_base.json").read_text())

    def assert_fulltext_retrievable(self):
        for section, text in (("Methods", METHODS), ("Results", RESULTS)):
            with self.subTest(section=section):
                rows = ct.search_papers(text.split()[0])["results"]
                self.assertEqual(len(rows), 1)
                row = rows[0]
                self.assertEqual(row["text"], text)
                self.assertEqual(row["section"], section)
                self.assertEqual(row["pmid"], FULL_PMID)
                self.assertEqual(row["pmcid"], PMCID)
                self.assertEqual(row["source_kind"], "full_text")
                self.assertEqual(row["source_url"], f"https://pmc.ncbi.nlm.nih.gov/articles/{PMCID}/")
                self.assertEqual(row["retrieval_source"], "knowledge_base.json")

    def test_discovery_build_and_section_retrieval(self):
        built = self.ingest()
        self.assertEqual(built["stats"]["full_text_papers"], 1)
        self.assertEqual(built["stats"]["abstract_only_papers"], 1)
        self.assertEqual(built["stats"]["total_chunks"], 3)
        self.assert_fulltext_retrievable()

    def test_abstract_only_remains_pubmed_evidence(self):
        self.ingest()
        rows = ct.search_papers("Abstractsentinel")["results"]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["text"], ABSTRACT)
        self.assertEqual(rows[0]["pmid"], ABSTRACT_PMID)
        self.assertEqual(rows[0]["source_kind"], "abstract")
        self.assertFalse(rows[0]["pmcid"])
        self.assertEqual(rows[0]["source_url"], f"https://pubmed.ncbi.nlm.nih.gov/{ABSTRACT_PMID}/")

    def test_fresh_pmc_outage_falls_back_to_abstract_not_fulltext(self):
        self.pmc_outage = "fetch"
        built = self.ingest()
        self.assertEqual(built["indexing"]["status"], "partial")
        self.assertEqual(built["indexing"]["full_text_ingested"], 0)
        self.assertEqual(built["indexing_attempts"][FULL_PMID]["status"], "fetch_error")
        self.assertEqual(built["stats"]["full_text_papers"], 0)
        self.assertEqual(built["stats"]["abstract_only_papers"], 2)
        self.assertEqual(ct.search_papers("Methodsentinel")["results"], [])
        rows = ct.search_papers("Synthetic full-text paper abstract")["results"]
        row = next(row for row in rows if row["pmid"] == FULL_PMID)
        self.assertEqual(row["source_kind"], "abstract")
        self.assertFalse(row["pmcid"])
        self.assertEqual(row["source_url"], f"https://pubmed.ncbi.nlm.nih.gov/{FULL_PMID}/")

    def test_outages_retain_previously_ingested_fulltext(self):
        before = self.ingest()
        for outage in ("fetch", "conversion"):
            with self.subTest(outage=outage):
                self.pmc_outage = outage
                after = self.ingest()
                self.assert_content_unchanged(before, after)
                self.assertEqual(after["indexing"]["status"],
                                 "error" if outage == "conversion" else "partial")
                self.assertEqual(after["indexing"]["failed_papers"],
                                 2 if outage == "conversion" else 1)
                self.assertEqual(after["indexing"]["full_text_ingested"], 0)
                self.assertEqual(after["indexing"]["abstracts_ingested"], 0)
                self.assert_attempts(after, {
                    FULL_PMID: "conversion_error" if outage == "conversion" else "fetch_error",
                    ABSTRACT_PMID: "conversion_error" if outage == "conversion" else "abstract_only",
                })
                self.assertNotEqual(after["indexing"]["attempted_at"],
                                    before["indexing"]["attempted_at"])
                self.assert_fulltext_retrievable()

    def test_repeated_ingestion_is_idempotent(self):
        before = self.ingest()
        after = self.ingest()
        self.assert_content_unchanged(before, after)
        self.assertEqual(before["indexing"]["full_text_ingested"], 1)
        self.assertEqual(after["indexing"]["status"], "ok")
        self.assertEqual(after["indexing"]["full_text_ingested"], 0)
        self.assertEqual(after["indexing"]["abstracts_ingested"], 0)
        self.assertNotEqual(after["indexing"]["attempted_at"], before["indexing"]["attempted_at"])
        self.assert_attempts(after, {FULL_PMID: "full_text", ABSTRACT_PMID: "abstract_only"})
        self.assert_fulltext_retrievable()

    def test_cli_partial_exits_zero_and_all_failed_exits_one(self):
        before = self.ingest()
        for outage, status, exit_code in (("fetch", "partial", 0), ("conversion", "error", 1)):
            with self.subTest(outage=outage):
                self.pmc_outage = outage
                with patch.object(sys, "argv", [kb.__file__, "--data-dir", str(self.data)]):
                    with self.assertRaises(SystemExit) as stopped:
                        runpy.run_path(kb.__file__, run_name="__main__")
                self.assertEqual(stopped.exception.code, exit_code)
                after = json.loads((self.data / "knowledge_base.json").read_text())
                self.assertEqual(after["indexing"]["status"], status)
                self.assertEqual(after["indexing"]["full_text_ingested"], 0)
                self.assert_content_unchanged(before, after)
                ct._CACHE.clear()
                self.assert_fulltext_retrievable()

    def assert_attempts(self, built, outcomes):
        self.assertEqual(set(built["indexing_attempts"]), set(outcomes))
        for pmid, outcome in outcomes.items():
            with self.subTest(attempt_pmid=pmid):
                expected = {"attempted_at": built["indexing"]["attempted_at"], "status": outcome}
                if outcome == "conversion_error":
                    expected["warnings"] = ["conversion_error"]
                self.assertEqual(built["indexing_attempts"][pmid], expected)

    def assert_content_unchanged(self, before, after):
        for field in ("papers", "chunks", "stats", "built"):
            with self.subTest(content_field=field):
                self.assertEqual(after[field], before[field])

    def test_copied_packaged_kb_retains_section_provenance(self):
        self.ingest()
        packaged = self.root / "public" / "data"
        packaged.mkdir(parents=True)
        for name in ("knowledge_base.json", "corpus.json"):
            shutil.copy2(self.data / name, packaged / name)
        with patch.object(ct, "REPO_ROOT", packaged.parent), \
                patch.object(ct, "DATA_DIR", packaged), patch.object(ct, "_CACHE", {}):
            self.assert_fulltext_retrievable()


if __name__ == "__main__":
    unittest.main()
