"""Tests for heuristic signal summaries, isolated from archived research data.

Run: python3 tests/test_evidence_synthesizer.py
"""

import contextlib
import io
import json
import tempfile
import unittest
from unittest.mock import patch
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))
import evidence_synthesizer as es  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def check_runs_and_writes():
    brief = es.synthesize()
    check("has candidates", isinstance(brief.get("candidates"), list) and brief["candidates"])
    check("axes_available reported", "axes_available" in brief)
    check("json written", (es.DATA / "evidence_brief.json").exists())
    check("md written", (es.DATA / "evidence_brief.md").exists())


def check_terms_extraction():
    t = es._terms("CYP46A1 activators (efavirenz)")
    check("keeps parenthetical drug", "efavirenz" in t)


def check_every_candidate_has_axes_and_tier():
    brief = es.synthesize()
    for c in brief["candidates"]:
        check(f"{c['id']} has 4 axes", set(c["axes"]) == {"mechanistic", "clinical", "convergence", "funding"})
        check(f"{c['id']} has tier letter", c["tier"][0] in {"A", "B", "C", "D"})


def check_graceful_when_axis_missing():
    # On main, convergence/funding files may be absent; synth must not crash and
    # must report which axes were available.
    brief = es.synthesize()
    aa = brief["axes_available"]
    check("hypothesis axis always available", aa["hypothesis_score"] is True)
    check("axis flags are bools", all(isinstance(v, bool) for v in aa.values()))


class SignalSummaryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.data = Path(temporary.name)
        self.enterContext(patch.object(es, "DATA", self.data))
        self.stdout = io.StringIO()
        self.enterContext(contextlib.redirect_stdout(self.stdout))
        self.write("hypotheses_tracker.json", {"hypotheses": [
            {"id": "a", "drug": "Agent A", "scores": [90]},
            {"id": "b", "drug": "Agent B", "scores": [75]},
            {"id": "c", "drug": "Agent C", "scores": [0]},
            {"id": "d", "drug": "Agent D", "scores": [0]},
            {"id": "e", "drug": "Agent E", "scores": [0]},
        ]})
        self.write("clinical_validation.json", {"results": {
            "a": {"drug": "Agent A", "verdict": "in_hd_trials"},
            "b": {"drug": "Agent B", "verdict": "drug_in_other_trials"},
            "c": {"drug": "Agent C", "verdict": "in_hd_trials"},
        }})
        self.write("convergence.json", {"ranked": [
            {"id": "a", "experiment_count": 2},
            {"id": "b", "experiment_count": 2},
            {"id": "d", "experiment_count": 2},
        ]})
        self.write("funding.json", {"top_projects": [{"title": "Agent A study"}]})

    def write(self, name, value):
        (self.data / name).write_text(json.dumps(value))

    def test_existing_contracts_and_ranking(self):
        check_runs_and_writes()
        check_terms_extraction()
        check_every_candidate_has_axes_and_tier()
        check_graceful_when_axis_missing()
        brief = es.synthesize()
        self.assertEqual([r["id"] for r in brief["candidates"]], list("abcde"))
        self.assertEqual([r["tier"][0] for r in brief["candidates"]], list("ABCCD"))
        self.assertEqual([r["evidence_total"] for r in brief["candidates"]], [7, 4, 2, 2, 0])
        self.assertEqual(json.loads((self.data / "evidence_brief.json").read_text()), brief)

    def test_signal_count_retains_explicitly_deprecated_alias(self):
        brief = es.synthesize()
        self.assertIn("deprecated_fields", brief)
        self.assertIn("not independent", brief["deprecated_fields"]["independent_axes"])
        self.assertEqual([r["signal_categories"] for r in brief["candidates"]], [4, 3, 1, 1, 0])
        for row in brief["candidates"]:
            self.assertIn("signal_categories", row)
            self.assertEqual(row["independent_axes"], row["signal_categories"])

    def test_generated_wording_is_qualified(self):
        brief = es.synthesize()
        markdown = (self.data / "evidence_brief.md").read_text()
        output = json.dumps(brief) + markdown + self.stdout.getvalue()
        for phrase in ("three independent axes", "INDEPENDENT axes", "independent replication",
                       "Clinically active", "real HD trial", "clinical (real trials)",
                       "high-confidence bet", "Triangulated", "*independent* evidence"):
            self.assertNotIn(phrase, output)
        for phrase in ("uncalibrated", "not independent", "not clinical validation",
                       "funding-title", "shared papers"):
            self.assertIn(phrase, brief["method"])
            self.assertIn(phrase, markdown)
        self.assertIn("Saved HD-filtered matches", markdown)
        self.assertIn("Saved broader-search matches", markdown)
        self.assertNotIn("| Funded |", markdown)
        self.assertIn("Signal categories", markdown)

    def test_missing_sources_do_not_claim_trial_absence(self):
        for name in ("clinical_validation.json", "convergence.json", "funding.json"):
            (self.data / name).unlink()
        brief = es.synthesize()
        self.assertEqual(brief["axes_available"], {
            "hypothesis_score": True, "clinical_trials": False, "convergence": False, "funding": False})
        self.assertIn("Search outcome unknown", (self.data / "evidence_brief.md").read_text())

    def test_legacy_no_match_verdict_is_not_confirmed_absence(self):
        self.write("clinical_validation.json", {"results": {
            "a": {"drug": "Agent A", "verdict": "no_trials_found"},
        }})
        source_paths = list(self.data.glob("*.json"))
        before = {path: path.read_bytes() for path in source_paths}
        brief = es.synthesize()
        row = next(row for row in brief["candidates"] if row["id"] == "a")
        self.assertEqual(row["trial_verdict"], "no_trials_found")
        self.assertIn("Saved no-match verdict (query success unverified)",
                      (self.data / "evidence_brief.md").read_text())
        self.assertEqual({path: path.read_bytes() for path in source_paths}, before)


if __name__ == "__main__":
    unittest.main()
