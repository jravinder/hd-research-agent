"""A single paper cannot vote twice for the same normalized target."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import target_tracker


class TargetTrackerDedupeTests(unittest.TestCase):
    def test_failed_serialization_preserves_previous_rankings(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            log_path = data / "analysis_log.json"
            rankings_path = data / "target_rankings.json"
            log_path.write_text(json.dumps({"analyzed": {
                "123": {"analysis": {"targets": ["HTT"], "compounds": [],
                                      "clinical_readiness": "clinical"}}
            }}))
            previous = '{"targets": [{"symbol": "MSH3"}]}\n'
            rankings_path.write_text(previous)

            def interrupted_dump(_value, handle, **_kwargs):
                handle.write('{"targets": [')
                raise OSError("interrupted write")

            with patch.object(target_tracker, "ANALYSIS_LOG", log_path), \
                 patch.object(target_tracker, "RANKINGS_FILE", rankings_path), \
                 patch.object(target_tracker.json, "dump", side_effect=interrupted_dump):
                with self.assertRaisesRegex(OSError, "interrupted write"):
                    target_tracker.run()

            self.assertEqual(rankings_path.read_text(), previous)
            self.assertEqual(sorted(p.name for p in data.iterdir()),
                             ["analysis_log.json", "target_rankings.json"])
    def test_empty_analysis_does_not_erase_existing_rankings(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            log = data / "analysis_log.json"
            output = data / "target_rankings.json"
            log.write_text(json.dumps({"analyzed": {}}))
            previous = json.dumps({"targets": [{"symbol": "HTT", "score": 5}]})
            output.write_text(previous)
            with patch.object(target_tracker, "ANALYSIS_LOG", log), \
                 patch.object(target_tracker, "RANKINGS_FILE", output):
                with self.assertRaisesRegex(ValueError, "no ranked targets"):
                    target_tracker.run()
            self.assertEqual(output.read_text(), previous)

    def test_case_variants_count_once_per_pmid(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            (data / "analysis_log.json").write_text(json.dumps({"analyzed": {
                "123": {"analysis": {"targets": ["HTT", " htt ", "HTT"],
                                     "compounds": [], "clinical_readiness": "preclinical"}}
            }}))
            with patch.object(target_tracker, "ANALYSIS_LOG", data / "analysis_log.json"), \
                 patch.object(target_tracker, "RANKINGS_FILE", data / "target_rankings.json"):
                target_tracker.run()
            row = json.loads((data / "target_rankings.json").read_text())["targets"][0]
            self.assertEqual(row["symbol"], "HTT")
            self.assertEqual(row["mentions"], 1)
            self.assertEqual(row["paper_count"], 1)
            self.assertEqual(row["score"], 5)

    def test_only_curated_molecular_targets_are_ranked(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            (data / "analysis_log.json").write_text(json.dumps({"analyzed": {
                "123": {"analysis": {"targets": ["Putamen (site of administration)",
                                               "CNS (general target organ)",
                                               "Huntingtin protein (HTT)", "HTT"],
                                     "compounds": [], "clinical_readiness": "clinical"}}
            }}))
            with patch.object(target_tracker, "ANALYSIS_LOG", data / "analysis_log.json"), \
                 patch.object(target_tracker, "RANKINGS_FILE", data / "target_rankings.json"):
                target_tracker.run()
            rows = json.loads((data / "target_rankings.json").read_text())["targets"]
            self.assertEqual([row["symbol"] for row in rows], ["HTT"])
            self.assertEqual(rows[0]["mentions"], 1)


    def test_real_spellings_map_to_curated_targets(self):
        # r21 review: the alias list missed spellings found in the real analysis log.
        cases = {"huntingtin gene (htt)": "htt", "mutant huntingtin (mhtt) aggregation": "htt",
                 "msh3 (muts homolog 3)": "msh3", "putamen (site of administration)": None,
                 "cns (general target organ)": None, "fan1 and msh3": None}
        for label, symbol in cases.items():
            with self.subTest(label=label):
                self.assertEqual(target_tracker.canonical_target(label), symbol)

if __name__ == "__main__":
    unittest.main()
