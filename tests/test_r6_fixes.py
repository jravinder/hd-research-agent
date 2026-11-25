"""Round-six regressions for clinical evidence and research data integrity."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from src import chat_tools, clinical_validator
from src.agents import hypothesis_refiner, preprint_scout, target_tracker


class RoundSixRegressions(unittest.TestCase):
    def test_clinical_api_error_does_not_publish_no_trials_verdict(self):
        with tempfile.TemporaryDirectory() as temp:
            tracker = Path(temp) / "hypotheses.json"
            output = Path(temp) / "clinical_validation.json"
            tracker.write_text(json.dumps({"hypotheses": [{"id": "h1", "drug": "Metformin"}]}))
            output.write_text('{"validated_at":"old"}')
            response = Mock(ok=False, status_code=503)
            with patch.object(clinical_validator, "TRACKER", tracker), \
                    patch.object(clinical_validator, "OUT", output), \
                    patch.object(clinical_validator.requests, "get", return_value=response), \
                    patch.object(clinical_validator.time, "sleep"):
                with self.assertRaises(RuntimeError):
                    clinical_validator.validate()
            self.assertEqual(output.read_text(), '{"validated_at":"old"}')

    def test_corrupt_preprint_cache_is_not_reset(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "preprints.json"
            path.write_text("corrupt existing cache")
            with patch.object(preprint_scout, "PREPRINTS_FILE", path), \
                    patch.object(preprint_scout, "load_corpus_titles", return_value=set()), \
                    patch.object(preprint_scout, "fetch_server_window", return_value=[]), \
                    patch.object(preprint_scout.time, "sleep"):
                with self.assertRaises(ValueError):
                    preprint_scout.run(days=1)
            self.assertEqual(path.read_text(), "corrupt existing cache")

    def test_invalid_model_score_does_not_poison_hypothesis(self):
        hypothesis = {"drug": "Metformin", "target": "AMPK", "rationale": "Test",
                      "scores": [60], "dates": ["old"], "status": "exploring",
                      "evidence_for": [], "evidence_against": []}
        paper = Mock(pmid="123", title="Study", abstract="Abstract")
        with patch.object(hypothesis_refiner, "search_pubmed", return_value=["123"]), \
                patch.object(hypothesis_refiner, "fetch_papers", return_value=[paper]), \
                patch.object(hypothesis_refiner, "ask_json", return_value={"new_score": "high"}), \
                patch.object(hypothesis_refiner.time, "sleep"):
            hypothesis_refiner.refine_hypothesis(hypothesis)
        self.assertEqual(hypothesis["scores"], [60])
        self.assertEqual(hypothesis["dates"], ["old"])

    def test_target_rankings_do_not_assign_every_compound_to_every_target(self):
        with tempfile.TemporaryDirectory() as temp:
            log = Path(temp) / "analysis_log.json"
            output = Path(temp) / "target_rankings.json"
            log.write_text(json.dumps({"analyzed": {"123": {"analysis": {
                "targets": ["HTT", "MSH3"], "compounds": ["Drug A"],
                "clinical_readiness": "concept"}}}}))
            with patch.object(target_tracker, "ANALYSIS_LOG", log), \
                    patch.object(target_tracker, "RANKINGS_FILE", output):
                target_tracker.run()
            rows = json.loads(output.read_text())["targets"]
            self.assertTrue(rows)
            self.assertTrue(all(not row["top_compounds"] for row in rows))
        published = json.loads((ROOT / "data" / "target_rankings.json").read_text())["targets"]
        self.assertTrue(all(not row["top_compounds"] for row in published))

    def test_hd_keyword_does_not_match_adhd(self):
        kb = {"papers": {}, "chunks": [{"pmid": "123", "title": "ADHD study",
                                        "section": "abstract", "text": "ADHD only"}]}
        with patch.object(chat_tools, "_upstash_search", return_value=[]), \
                patch.object(chat_tools, "_load", side_effect=lambda name: kb if name == "knowledge_base.json" else {"papers": {}}):
            result = chat_tools.search_papers("HD")
        self.assertEqual(result["results"], [])

    def test_keyword_still_matches_plural_and_longer_word_forms(self):
        kb = {"papers": {}, "chunks": [{"pmid": "123", "title": "HTT study", "section": "results",
                                        "text": "Mutant huntingtin aggregates were reduced."}]}
        with patch.object(chat_tools, "_upstash_search", return_value=[]), \
                patch.object(chat_tools, "_load", side_effect=lambda name: kb if name == "knowledge_base.json" else {"papers": {}}):
            result = chat_tools.search_papers("huntingtin aggregate")
        self.assertEqual([r["score"] for r in result["results"]], [2])


if __name__ == "__main__":
    unittest.main()
