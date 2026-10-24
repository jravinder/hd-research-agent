"""Bounded indexing contracts using temporary data and stubbed HTTP only."""

import contextlib
import io
import json
import runpy
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import knowledge_base as kb

XML = "<article><body><sec><title>Methods</title><p>" + "Research evidence. " * 8 + "</p></sec></body></article>"


def response(payload, status=200):
    result = requests.Response()
    result.status_code = status
    result._content = (payload if isinstance(payload, str) else json.dumps(payload)).encode()
    return result


class IndexingTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.calls = []
        self.conversion = "mapped"
        self.fetch = XML
        self.enterContext(patch.object(kb.time, "sleep"))
        self.enterContext(patch("requests.sessions.Session.request", side_effect=self.http))
        self.enterContext(contextlib.redirect_stdout(io.StringIO()))

    def http(self, method, url, **kwargs):
        self.calls.append((url, kwargs["params"]))
        if url == kb.PMC_ID_CONV:
            if self.conversion == "outage":
                raise requests.ConnectionError("offline")
            if self.conversion == "malformed":
                return response({"error": "failed"})
            ids = kwargs["params"]["ids"].split(",")
            return response({"records": [{"pmid": p, **({"pmcid": "PMC" + p}
                             if self.conversion == "mapped" else {})} for p in ids]})
        if url == kb.PMC_FETCH:
            return response(self.fetch, 503 if self.fetch == "outage" else 200)
        raise AssertionError("Unexpected network route")

    def corpus(self, count):
        (self.root / "corpus.json").write_text(json.dumps({"papers": {
            str(i): {"title": f"Paper {i}", "abstract": f"Abstract {i}"}
            for i in range(1, count + 1)}}))

    def build(self, limit=20):
        return kb.build_kb(data_dir=self.root, max_papers=limit)

    def saved(self):
        return json.loads((self.root / "knowledge_base.json").read_text())

    def test_twenty_paper_bound_and_daily_skips_cached_fulltext(self):
        self.corpus(25)
        summary = self.build()
        self.assertEqual(summary["attempted_papers"], 20)
        self.assertEqual(summary["deferred_papers"], 5)
        self.assertEqual(summary["full_text_ingested"], 20)
        self.assertEqual(sum(url == kb.PMC_FETCH for url, _ in self.calls), 20)
        self.calls.clear()
        self.assertEqual(self.build()["attempted_papers"], 5)
        self.assertEqual(sum(url == kb.PMC_FETCH for url, _ in self.calls), 5)
        self.calls.clear()
        built = self.saved()["built"]
        self.assertEqual(self.build()["status"], "no_work")
        self.assertEqual(self.calls, [])
        self.assertEqual(self.saved()["built"], built)

    def test_unbounded_refresh_is_idempotent_in_content(self):
        self.corpus(2)
        self.build(None)
        before = self.saved()
        self.calls.clear()
        summary = self.build(None)
        after = self.saved()
        for field in ("built", "papers", "chunks", "stats"):
            self.assertEqual(before[field], after[field])
        self.assertEqual(summary["full_text_ingested"], 0)
        self.assertEqual(summary["attempted_papers"], 2)
        self.assertEqual(sum(url == kb.PMC_FETCH for url, _ in self.calls), 2)

    def test_new_papers_precede_abstract_retries_and_retry_slot_is_reserved(self):
        self.corpus(3)
        self.conversion = "none"
        self.build()
        self.corpus(8)
        self.calls.clear()
        self.build(3)
        ids = next(params["ids"].split(",") for url, params in self.calls if url == kb.PMC_ID_CONV)
        self.assertEqual(len(set(ids)), 3)
        self.assertTrue(set(ids[:2]) <= {"4", "5", "6", "7", "8"})
        self.assertIn(ids[2], {"1", "2", "3"})

    def test_abstract_retry_rotation_and_built_timestamp(self):
        self.corpus(3)
        self.conversion = "none"
        self.build()
        built = self.saved()["built"]
        selected = []
        for _ in range(3):
            self.calls.clear()
            summary = self.build(1)
            selected.extend(next(p["ids"].split(",") for url, p in self.calls if url == kb.PMC_ID_CONV))
            self.assertEqual(summary["abstracts_ingested"], 0)
            self.assertEqual(self.saved()["built"], built)
        self.assertCountEqual(selected, ["1", "2", "3"])

    def test_outage_adds_abstract_without_claiming_success(self):
        self.corpus(2)
        self.conversion = "outage"
        summary = self.build()
        self.assertEqual(summary["status"], "error")
        self.assertEqual(summary["failed_papers"], 2)
        self.assertEqual(summary["abstracts_ingested"], 2)
        self.assertEqual(self.saved()["indexing"], summary)
        self.assertTrue(all(r["status"] == "conversion_error" for r in self.saved()["indexing_attempts"].values()))

    def test_no_mapping_is_distinct_from_failed_conversion(self):
        self.corpus(1)
        self.conversion = "none"
        self.assertEqual(self.build()["status"], "ok")
        self.conversion = "malformed"
        built = self.saved()["built"]
        self.assertEqual(self.build()["status"], "error")
        self.assertEqual(self.saved()["built"], built)

    def test_service_error_and_malformed_conversion_rows_are_failures(self):
        self.corpus(1)
        for payload in ({"status": "error", "records": []}, {"records": [{}]},
                        {"records": [None]}, {"records": [{"pmid": "1", "pmcid": 4}]}):
            with self.subTest(payload=payload), patch.object(kb.requests, "get", return_value=response(payload)):
                self.assertEqual(self.build()["status"], "error")

    def test_partial_download_failure_is_not_ok(self):
        self.corpus(2)
        original = self.http

        def mixed(method, url, **kwargs):
            if url == kb.PMC_FETCH and kwargs["params"]["id"] == "PMC2":
                return response("unavailable", 503)
            return original(method, url, **kwargs)

        with patch("requests.sessions.Session.request", side_effect=mixed):
            result = self.build()
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["failed_papers"], 1)
        self.assertEqual(result["full_text_ingested"], 1)
        self.assertEqual(result["abstracts_ingested"], 1)

    def test_clean_runners_service_distinct_age_retries_and_mixed_categories(self):
        for mixed in (False, True):
            self.corpus(4 if mixed else 2)
            baseline = {"papers": {}, "chunks": [], "indexing": {"retry_papers": 1},
                        "indexing_attempts": {
                            "1": {"attempted_at": "2026-10-01T00:00:00+00:00", "status": "fetch_error"},
                            "2": {"attempted_at": "2026-10-02T00:00:00+00:00", "status": "fetch_error"}}}
            selected = []
            for offset in range(4 if mixed else 2):
                day = datetime(2026, 10, 24, 8, tzinfo=timezone.utc) + timedelta(days=offset)

                class Clock(datetime):
                    @classmethod
                    def now(cls, tz=None):
                        return day.astimezone(tz) if tz else day.replace(tzinfo=None)

                (self.root / "knowledge_base.json").write_text(json.dumps(baseline))
                self.calls.clear()
                original = self.http

                def mixed_http(method, url, **kwargs):
                    if url == kb.PMC_FETCH and kwargs["params"]["id"] != "PMC2":
                        return response("unavailable", 503)
                    return original(method, url, **kwargs)

                with patch.object(kb, "datetime", Clock), \
                        patch("requests.sessions.Session.request", side_effect=mixed_http):
                    summary = self.build(1)
                pmid = next(p["ids"] for url, p in self.calls if url == kb.PMC_ID_CONV)
                selected.append(pmid)
                self.assertEqual(summary["status"], "ok" if pmid == "2" else "error")
            self.assertCountEqual(selected, ["1", "2", "3", "4"] if mixed else ["1", "2"])

    def test_explicit_directory_does_not_change_globals(self):
        self.corpus(1)
        original = (kb.DATA_DIR, kb.CORPUS_FILE, kb.KB_FILE)
        self.build()
        self.assertEqual((kb.DATA_DIR, kb.CORPUS_FILE, kb.KB_FILE), original)

    def test_empty_cached_chunk_is_not_a_fulltext_index(self):
        self.corpus(1)
        (self.root / "knowledge_base.json").write_text(json.dumps({
            "papers": {}, "chunks": [{"pmid": "1", "pmcid": "PMC1", "text": " "}]}))
        self.assertEqual(self.build()["full_text_ingested"], 1)

    def test_invalid_cached_provenance_remains_eligible(self):
        self.corpus(1)
        variants = [{"pmcid": value, "section": "Results"}
                    for value in (True, 1, {}, ["PMC1"], "bogus", "PMC0", "PMC01", "PMC1junk")]
        variants += [{"pmcid": "PMC1", "section": value}
                     for value in (None, "", "  ", [], 7, " ABSTRACT ")]
        variants.append({"pmcid": "PMC1"})
        for fields in variants:
            with self.subTest(fields=fields):
                (self.root / "knowledge_base.json").write_text(json.dumps({
                    "papers": {}, "chunks": [{"pmid": "1", "text": "Cached text", **fields}]}))
                self.calls.clear()
                summary = self.build(1)
                self.assertEqual(summary["attempted_papers"], 1)
                self.assertEqual(summary["full_text_ingested"], 1)
                self.assertEqual(sum(url == kb.PMC_FETCH for url, _ in self.calls), 1)

    def test_invalid_cached_pmcid_is_not_sent_to_fetch_or_counted(self):
        self.corpus(1)
        self.conversion = "outage"
        for pmcid in (True, "invalid", "PMC0", ["PMC1"]):
            with self.subTest(pmcid=pmcid):
                (self.root / "knowledge_base.json").write_text(json.dumps({
                    "papers": {"1": {"pmcid": pmcid}},
                    "chunks": [{"pmid": "1", "pmcid": pmcid,
                                "section": "Results", "text": "Cached text"}]}))
                self.calls.clear()
                summary = self.build()
                self.assertEqual(summary["status"], "error")
                self.assertFalse(any(url == kb.PMC_FETCH for url, _ in self.calls))
                self.assertEqual(self.saved()["stats"]["full_text_papers"], 0)

    def test_conversion_outage_recovered_via_cached_id_is_success_with_warning(self):
        self.corpus(1)
        self.build()
        before = self.saved()
        self.conversion = "outage"
        for changed in (False, True):
            with self.subTest(changed=changed):
                self.fetch = XML.replace("Research", "New research") if changed else XML
                summary = self.build(None)
                self.assertEqual(summary["status"], "ok")
                self.assertEqual(summary["failed_papers"], 0)
                self.assertEqual(summary["full_text_ingested"], int(changed))
                self.assertEqual(summary["conversion_failed_papers"], 1)
                attempt = self.saved()["indexing_attempts"]["1"]
                self.assertEqual(attempt["status"], "full_text")
                self.assertEqual(attempt["warnings"], ["conversion_error"])
                if not changed:
                    self.assertEqual(self.saved()["built"], before["built"])
        with patch.object(sys, "argv", [str(ROOT / "src/knowledge_base.py"),
                         "--data-dir", str(self.root)]), self.assertRaises(SystemExit) as error:
            runpy.run_path(str(ROOT / "src/knowledge_base.py"), run_name="__main__")
        self.assertEqual(error.exception.code, 0)

    def test_cli_outage_and_missing_corpus_exit_nonzero(self):
        argv = [str(ROOT / "src/knowledge_base.py"), "--data-dir", str(self.root), "--max-papers", "1"]
        with patch.object(sys, "argv", argv), self.assertRaises(SystemExit) as error:
            runpy.run_path(argv[0], run_name="__main__")
        self.assertEqual(error.exception.code, 1)
        self.corpus(1)
        self.conversion = "outage"
        with patch.object(sys, "argv", argv), self.assertRaises(SystemExit) as error:
            runpy.run_path(argv[0], run_name="__main__")
        self.assertEqual(error.exception.code, 1)
        self.assertEqual(self.saved()["indexing"]["status"], "error")

    def test_malformed_attempt_metadata_does_not_overwrite_cache(self):
        self.corpus(1)
        path = self.root / "knowledge_base.json"
        for field, value in (("indexing", None), ("indexing", []),
                             ("indexing", {"retry_papers": "1"}),
                             ("indexing", {"retry_papers": True}),
                             ("indexing", {"retry_papers": -1}),
                             ("indexing_attempts", {"1": None})):
            with self.subTest(field=field, value=value):
                path.write_text(json.dumps({"papers": {}, "chunks": [], field: value}))
                original = path.read_bytes()
                with self.assertRaises(ValueError):
                    self.build()
                self.assertEqual(path.read_bytes(), original)
        self.assertEqual(self.calls, [])

    def test_cli_partial_succeeds_and_persists_progress_offline(self):
        self.corpus(2)
        wrapper = '''import runpy,sys,json
from unittest.mock import patch
import requests
def offline(method,url,**kwargs):
    response=requests.Response()
    response.status_code=200
    if 'idconv' in url:
        payload=json.dumps({'records':[{'pmid':'1','pmcid':'PMC1'},{'pmid':'2','pmcid':'PMC2'}]})
    elif kwargs['params']['id']=='PMC1':
        payload='<article><body><sec><title>Results</title><p>'+'Saved research. '*8+'</p></sec></body></article>'
    else:
        response.status_code=503
        payload='unavailable'
    response._content=payload.encode()
    return response
script=sys.argv.pop(1)
with patch('requests.sessions.Session.request',side_effect=offline), patch('time.sleep'):
    runpy.run_path(script,run_name='__main__')
'''
        result = subprocess.run([sys.executable, "-B", "-c", wrapper,
            str(ROOT / "src/knowledge_base.py"), "--data-dir", str(self.root),
            "--max-papers", "20"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        saved = self.saved()
        self.assertEqual(saved["indexing"]["status"], "partial")
        self.assertEqual(saved["indexing"]["failed_papers"], 1)
        self.assertEqual(saved["indexing"]["full_text_ingested"], 1)
        self.assertEqual(saved["indexing_attempts"]["2"]["status"], "fetch_error")

    def test_failed_refresh_keeps_fulltext_and_content_date(self):
        self.corpus(1)
        self.build()
        before = self.saved()
        for failure in ("outage", "invalid xml", "<article><body /></article>"):
            self.fetch = failure
            self.assertEqual(self.build(None)["status"], "error")
            for field in ("built", "papers", "chunks"):
                self.assertEqual(self.saved()[field], before[field])

    def test_missing_or_invalid_inputs_do_not_write_or_call_network(self):
        with self.assertRaises(FileNotFoundError):
            self.build()
        self.corpus(1)
        path = self.root / "knowledge_base.json"
        for malformed in ("{broken", "[]", '{"papers": [], "chunks": []}',
                          '{"papers": {}, "chunks": [{"pmid":"1","text":null}]}'):
            path.write_text(malformed)
            with self.assertRaises(ValueError):
                self.build()
            self.assertEqual(path.read_text(), malformed)
        self.assertEqual(self.calls, [])

    def test_atomic_failure_preserves_content_and_attempt_metadata(self):
        self.corpus(1)
        self.build()
        path = self.root / "knowledge_base.json"
        before = path.read_bytes()
        with patch.object(kb.os, "replace", side_effect=OSError("disk error")):
            with self.assertRaises(OSError):
                self.build(None)
        self.assertEqual(path.read_bytes(), before)
        self.assertEqual(list(self.root.glob(".kb-*")), [])

    def test_invalid_limits_rejected_before_network(self):
        self.corpus(1)
        for value in (0, -1, True, 1.5, "20"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.build(value)
        self.assertEqual(self.calls, [])

    def test_cli_isolated_empty_corpus_and_invalid_limit(self):
        self.corpus(0)
        wrapper = ("import runpy,sys; from unittest.mock import patch; "
                   "script=sys.argv.pop(1); "
                   "guard=patch('requests.sessions.Session.request', side_effect=AssertionError('Network forbidden')); "
                   "guard.start(); runpy.run_path(script, run_name='__main__')")
        command = [sys.executable, "-B", "-c", wrapper, str(ROOT / "src/knowledge_base.py"),
                   "--data-dir", str(self.root), "--max-papers", "20"]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.saved()["indexing"]["status"], "no_work")
        result = subprocess.run(command[:-1] + ["0"], capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
