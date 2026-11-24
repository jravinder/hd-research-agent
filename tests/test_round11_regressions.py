"""Round 11 evidence-integrity regressions."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import falsification_scanner as fx
import chat_tools as ct
from agents import hypothesis_refiner as hr
from agents import paper_scout as scout


class Round11Regressions(unittest.TestCase):
    def test_model_cannot_replace_measured_falsification_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "hypotheses_tracker.json").write_text(json.dumps({"hypotheses": [
                {"id": "h1", "drug": "Metformin", "scores": [80], "rationale": "test"}]}))
            counter = [{"pmid": "12345678", "title": "Negative", "abstract": "No benefit"}]
            injected = {"verdict": "survives", "summary": "No concern", "counter_pmids": [],
                        "id": "h999", "drug": "Other", "disconfirming_hits": 0,
                        "counter_papers_examined": 0}
            with patch.object(fx, "DATA", root), \
                 patch.object(fx, "OUT_JSON", root / "report.json"), \
                 patch.object(fx, "OUT_MD", root / "report.md"), \
                 patch.object(fx, "_llm_available", return_value=True), \
                 patch.object(fx, "esearch", return_value=(["12345678"], 12)), \
                 patch.object(fx, "fetch_abstracts", return_value=counter), \
                 patch.object(fx, "assess", return_value=injected), \
                 patch.object(fx.time, "sleep"):
                fx.run()
            row = json.loads((root / "report.json").read_text())["results"][0]
        self.assertEqual((row["id"], row["drug"]), ("h1", "Metformin"))
        self.assertEqual((row["disconfirming_hits"], row["counter_papers_examined"]), (12, 1))
        self.assertEqual(row["verdict"], "sample_limited")

    def test_five_sampled_papers_cannot_clear_a_large_counter_search(self):
        assessment = {"verdict": "survives", "summary": "Five were not challenging",
                      "counter_pmids": []}
        verdict = fx._coverage_verdict(assessment["verdict"], total_hits=149,
                                       papers_examined=5)
        self.assertEqual(verdict, "sample_limited")

    def test_same_pubmed_papers_do_not_create_new_score_or_promotion(self):
        hypothesis = {"drug": "Metformin", "target": "AMPK", "rationale": "test",
                      "scores": [72], "dates": ["2026-01-01"], "status": "exploring",
                      "evidence_for": [], "evidence_against": []}
        paper = SimpleNamespace(pmid="12345678", title="Same study", abstract="Huntington study")
        result = {"new_score": 75, "evidence_for": ["same evidence"],
                  "evidence_against": [], "assessment": "unchanged"}
        with patch.object(hr, "search_pubmed", return_value=["12345678"]), \
             patch.object(hr, "fetch_papers", return_value=[paper]), \
             patch.object(hr, "ask_json", return_value=result) as ask, \
             patch.object(hr.time, "sleep"):
            hr.refine_hypothesis(hypothesis)
            hr.refine_hypothesis(hypothesis)
        self.assertEqual(len(hypothesis["scores"]), 2)
        self.assertEqual(hypothesis["status"], "exploring")
        self.assertEqual(hypothesis["evaluated_pmids"], ["12345678"])
        ask.assert_called_once()

    def test_registered_trial_does_not_claim_safety_results(self):
        validation = {"results": {"h1": {"drug": "anle138b", "search_terms": ["anle138b"],
                                       "verdict": "drug_in_other_trials", "trials": [],
                                       "other_trials": [{"status": "RECRUITING"}]}}}
        with patch.object(ct, "_CACHE", {"clinical_validation.json": validation}):
            wording = ct.check_drug_trials("anle138b")["matches"][0]["verdict_plain"]
        self.assertNotIn("human safety data exists", wording.lower())
        self.assertIn("not established", wording.lower())

    def test_paper_scout_reads_more_than_top_ten_results(self):
        state = {"papers": {}, "last_run": None, "total_runs": 0}
        papers = [SimpleNamespace(pmid=str(i), title=f"Paper {i}", abstract="Huntington disease study",
                                  journal="J", pub_date="2026-11-01", authors="A")
                  for i in range(11)]
        def search(_query, **kwargs):
            ids = [str(i) for i in range(11)][:kwargs["max_results"]]
            return (ids, 11) if kwargs.get("include_count") else ids
        with patch.object(scout, "QUERIES", ["Huntington"]), \
             patch.object(scout, "load_corpus", return_value=state), \
             patch.object(scout, "search_pubmed", side_effect=search), \
             patch.object(scout, "fetch_papers", side_effect=lambda ids: [p for p in papers if p.pmid in ids]), \
             patch.object(scout, "save_corpus"), \
             patch.object(scout, "append_pipeline_log"), \
             patch.object(scout.time, "sleep"):
            scout.run(discover_only=True)
        self.assertEqual(len(state["papers"]), 11)

    def test_paper_scout_keeps_papers_but_not_checkpoint_when_truncated(self):
        state = {"papers": {}, "last_run": "2026-11-01T00:00:00", "total_runs": 1}
        found = [SimpleNamespace(pmid=p, title="Huntington disease", abstract="", journal="", pub_date="",
                                 authors=[]) for p in ("1", "2")]
        # The truncated query still records its papers; the other query's papers
        # must not be lost either.
        with patch.object(scout, "QUERIES", ["Huntington", "HD other"]), \
             patch.object(scout, "load_corpus", return_value=state), \
             patch.object(scout, "search_pubmed", side_effect=[(["1"], 1001), (["2"], 1)]), \
             patch.object(scout, "fetch_papers", side_effect=[[found[0]], [found[1]]]), \
             patch.object(scout, "save_corpus") as save, \
             patch.object(scout, "append_pipeline_log") as log, \
             patch.object(scout.time, "sleep"):
            status = scout.run(discover_only=True)
        self.assertEqual(status, 1)
        self.assertEqual(state["last_run"], "2026-11-01T00:00:00")
        self.assertEqual(sorted(save.call_args.args[0]["papers"]), ["1", "2"])
        log.assert_not_called()


if __name__ == "__main__":
    unittest.main()
