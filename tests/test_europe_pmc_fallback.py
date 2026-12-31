"""Europe PMC as a second chance at full text, used only when NCBI gives nothing.

Offline only: every HTTP call and every sleep is patched out.
"""

import json
import shutil
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

import knowledge_base as kb  # noqa: E402


JATS_FIXTURE = """<?xml version="1.0" encoding="UTF-8"?>
<article xmlns:xlink="http://www.w3.org/1999/xlink" article-type="research-article">
  <front><article-meta><title-group>
    <article-title>Striatal markers in Huntington's disease</article-title>
  </title-group></article-meta></front>
  <body>
    <sec id="s1">
      <title>Methods</title>
      <p>We recruited forty participants and measured striatal volume with a
      three tesla scanner, following a protocol agreed in advance.</p>
    </sec>
    <sec id="s2">
      <title>Results</title>
      <p>Striatal volume was lower in the carrier group than in controls, and the
      difference held after adjusting for age and total intracranial volume.</p>
    </sec>
  </body>
</article>
"""

ERROR_BODY = json.dumps({"status": 500, "error": "Internal Server Error"})


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=None):
        self.status_code = status_code
        self.ok = 200 <= status_code < 300
        self._payload = payload
        self.text = text if text is not None else json.dumps(payload or {})

    def json(self):
        if self._payload is None:
            raise ValueError("no json")
        return self._payload


def epmc_search_payload(records):
    return {"resultList": {"result": records}}


class ParsesEuropePmcJats(unittest.TestCase):
    """The Europe PMC body is JATS in the shape parse_pmc_xml already handles."""

    def test_sections_and_text(self):
        sections = kb.parse_pmc_xml(JATS_FIXTURE)
        self.assertEqual([s["section"] for s in sections], ["Methods", "Results"])
        self.assertIn("three tesla scanner", sections[0]["text"])
        self.assertTrue(all(s["char_count"] > 0 for s in sections))

    def test_fetch_then_parse(self):
        with patch.object(kb.requests, "get",
                          return_value=FakeResponse(text=JATS_FIXTURE)) as get:
            xml = kb.fetch_europepmc_full_text("PMC123")
        self.assertIn("PMC123/fullTextXML", get.call_args[0][0])
        self.assertEqual(len(kb.parse_pmc_xml(xml)), 2)

    def test_error_body_is_not_full_text(self):
        with patch.object(kb.requests, "get",
                          return_value=FakeResponse(500, text=ERROR_BODY)):
            self.assertIsNone(kb.fetch_europepmc_full_text("PMC123"))

    def test_network_failure_is_contained(self):
        with patch.object(kb.requests, "get", side_effect=OSError("down")):
            self.assertIsNone(kb.fetch_europepmc_full_text("PMC123"))

    def test_no_pmcid_makes_no_request(self):
        with patch.object(kb.requests, "get") as get:
            self.assertIsNone(kb.fetch_europepmc_full_text(None))
        get.assert_not_called()


class EuropePmcIdLookup(unittest.TestCase):
    def search(self, records, pmids, **kwargs):
        response = FakeResponse(payload=epmc_search_payload(records))
        with patch.object(kb.time, "sleep"), \
             patch.object(kb.requests, "get", return_value=response) as get:
            result = kb.get_europepmc_ids(pmids, **kwargs)
        return result, get

    def test_accepts_in_epmc_or_open_access(self):
        result, _ = self.search([
            {"pmid": "1", "pmcid": "PMC1", "inEPMC": "Y", "isOpenAccess": "N"},
            {"pmid": "2", "pmcid": "PMC2", "inEPMC": "N", "isOpenAccess": "Y"},
        ], ["1", "2"])
        self.assertEqual(result, {"1": "PMC1", "2": "PMC2"})

    def test_rejects_record_without_either_flag(self):
        result, _ = self.search([
            {"pmid": "1", "pmcid": "PMC1"},
            {"pmid": "2", "pmcid": "PMC2", "inEPMC": "N", "isOpenAccess": "N"},
        ], ["1", "2"])
        self.assertEqual(result, {})

    def test_rejects_record_without_pmcid(self):
        result, _ = self.search(
            [{"pmid": "1", "pmcid": None, "inEPMC": "Y"}], ["1"])
        self.assertEqual(result, {})

    def test_batches_of_twenty(self):
        pmids = [str(n) for n in range(45)]
        _, get = self.search([], pmids)
        self.assertEqual(get.call_count, 3)
        queries = [call.kwargs["params"]["query"] for call in get.call_args_list]
        self.assertEqual([q.count("EXT_ID:") for q in queries], [20, 20, 5])
        self.assertTrue(queries[0].startswith("EXT_ID:0 OR EXT_ID:1 OR"))
        page_sizes = {call.kwargs["params"]["pageSize"] for call in get.call_args_list}
        self.assertEqual(page_sizes, {"100"})

    def test_batch_failure_does_not_lose_the_run(self):
        good = FakeResponse(payload=epmc_search_payload(
            [{"pmid": "40", "pmcid": "PMC40", "inEPMC": "Y"}]))
        with patch.object(kb.time, "sleep"), \
             patch.object(kb.requests, "get",
                          side_effect=[OSError("boom"), good]) as get:
            result = kb.get_europepmc_ids([str(n) for n in range(21)] + ["40"],
                                          batch_size=20)
        self.assertEqual(get.call_count, 2)
        self.assertEqual(result, {"40": "PMC40"})


class BuildKbFallback(unittest.TestCase):
    """build_kb asks Europe PMC only where NCBI gave nothing."""

    def setUp(self):
        self.tmp = Path(__file__).parent / "_epmc_tmp"
        self.tmp.mkdir(exist_ok=True)
        self.corpus = self.tmp / "corpus.json"
        self.kb_file = self.tmp / "knowledge_base.json"
        for path in (self.corpus, self.kb_file):
            path.unlink(missing_ok=True)
        self.corpus.write_text(json.dumps({"papers": {
            "1": {"title": "Huntington disease trial", "abstract": "A " * 60,
                  "journal": "J", "date": "2026-01-01"},
            "2": {"title": "Huntingtin lowering in HD", "abstract": "B " * 60,
                  "journal": "J", "date": "2026-01-02"},
        }}))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_build(self, *, pmc_ids, ncbi, epmc_ids=None, epmc_full=None):
        epmc_id_calls = []
        epmc_full_calls = []

        def fake_epmc_ids(pmids, **kwargs):
            epmc_id_calls.append(list(pmids))
            return dict(epmc_ids or {})

        def fake_epmc_full(pmcid):
            epmc_full_calls.append(pmcid)
            if epmc_full is None:
                return None
            return epmc_full.get(pmcid)

        with patch.object(kb.time, "sleep"), \
             patch.object(kb, "CORPUS_FILE", self.corpus), \
             patch.object(kb, "KB_FILE", self.kb_file), \
             patch.object(kb, "get_pmc_ids", return_value=dict(pmc_ids)), \
             patch.object(kb, "fetch_full_text", side_effect=lambda p: ncbi.get(p)), \
             patch.object(kb, "get_europepmc_ids", side_effect=fake_epmc_ids), \
             patch.object(kb, "fetch_europepmc_full_text", side_effect=fake_epmc_full):
            kb.build_kb()
        saved = json.loads(self.kb_file.read_text())
        return saved, epmc_id_calls, epmc_full_calls

    def test_europepmc_not_asked_when_ncbi_delivered(self):
        saved, id_calls, full_calls = self.run_build(
            pmc_ids={"1": "PMC1", "2": "PMC2"},
            ncbi={"PMC1": JATS_FIXTURE, "PMC2": JATS_FIXTURE})
        self.assertEqual(id_calls, [])
        self.assertEqual(full_calls, [])
        self.assertEqual(saved["papers"]["1"]["text_source"], "pmc")
        self.assertEqual(saved["stats"]["full_text_papers"], 2)
        self.assertEqual(saved["stats"]["full_text_sources"],
                         {"pmc": 2, "europepmc": 0})

    def test_id_lookup_only_for_unresolved_pmids(self):
        _, id_calls, _ = self.run_build(
            pmc_ids={"1": "PMC1"}, ncbi={"PMC1": JATS_FIXTURE})
        self.assertEqual(id_calls, [["2"]])

    def test_full_text_from_europepmc_when_ncbi_body_is_empty(self):
        saved, _, full_calls = self.run_build(
            pmc_ids={"1": "PMC1", "2": "PMC2"},
            ncbi={"PMC1": JATS_FIXTURE, "PMC2": "<article><front/></article>"},
            epmc_full={"PMC2": JATS_FIXTURE})
        self.assertEqual(full_calls, ["PMC2"])
        self.assertEqual(saved["papers"]["2"]["text_source"], "europepmc")
        self.assertEqual(saved["papers"]["2"]["pmcid"], "PMC2")
        self.assertEqual(saved["papers"]["2"]["sections"], ["Methods", "Results"])
        self.assertEqual(saved["stats"]["full_text_sources"],
                         {"pmc": 1, "europepmc": 1})
        chunks = [c for c in saved["chunks"] if c["pmid"] == "2"]
        self.assertTrue(chunks)
        self.assertTrue(all(c["text_source"] == "europepmc" for c in chunks))

    def test_europepmc_pmcid_is_used_for_the_fetch(self):
        saved, id_calls, full_calls = self.run_build(
            pmc_ids={"1": "PMC1"}, ncbi={"PMC1": JATS_FIXTURE},
            epmc_ids={"2": "PMC2"}, epmc_full={"PMC2": JATS_FIXTURE})
        self.assertEqual(id_calls, [["2"]])
        self.assertEqual(full_calls, ["PMC2"])
        self.assertEqual(saved["papers"]["2"]["text_source"], "europepmc")

    def test_europepmc_outage_leaves_the_ncbi_result_untouched(self):
        saved, _, full_calls = self.run_build(
            pmc_ids={"1": "PMC1", "2": "PMC2"},
            ncbi={"PMC1": JATS_FIXTURE, "PMC2": "<article><front/></article>"},
            epmc_full=None)
        self.assertEqual(full_calls, ["PMC2"])
        self.assertEqual(saved["papers"]["1"]["text_source"], "pmc")
        self.assertEqual(saved["papers"]["1"]["sections"], ["Methods", "Results"])
        # Paper 2 falls back to its abstract, as it did before this change.
        self.assertEqual(saved["papers"]["2"]["sections"], ["Abstract"])
        self.assertIsNone(saved["papers"]["2"]["pmcid"])
        self.assertEqual(saved["papers"]["2"]["text_source"], "abstract")
        self.assertEqual(saved["stats"]["full_text_papers"], 1)

    def test_existing_record_shape_is_kept(self):
        saved, _, _ = self.run_build(
            pmc_ids={"1": "PMC1"}, ncbi={"PMC1": JATS_FIXTURE})
        paper = saved["papers"]["1"]
        for field in ("pmid", "pmcid", "title", "journal", "date",
                      "sections", "chunk_count"):
            self.assertIn(field, paper)
        chunk = next(c for c in saved["chunks"] if c["pmid"] == "1")
        for field in ("pmid", "pmcid", "section", "text", "title"):
            self.assertIn(field, chunk)


if __name__ == "__main__":
    unittest.main()
