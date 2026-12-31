"""The hypotheses page is generated from the tracker, not hand-written.

Run with: python3 tests/test_hypotheses_page.py
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))

import build_hypotheses
import chat_tools


TRACKER = {
    "last_run": "2026-07-15T18:04:56",
    "hypotheses": [
        {
            "id": "h083",
            "drug": "MSH3 ATPase inhibitors",
            "target": "MSH2-MSH3 (MutSb) heterodimer",
            "rationale": "Somatic CAG expansion drives progression. PMID 42436050 links it to MSN loss.",
            "scores": [76],
            "dates": ["2026-07-15T18:04:56.361259"],
            "status": "preclinical",
            "source_pmids": ["42436050"],
            "evidence_for": ["MSH3 is the top genetic modifier of onset"],
            "evidence_against": ["No clinical MSH3 inhibitor exists yet"],
        },
        {
            "id": "h003",
            "drug": "Metformin",
            "target": "mTOR / AMPK",
            "rationale": "Promotes autophagy.",
            "scores": [72],
            "dates": ["2026-03-29T00:31:43"],
            "status": "exploring",
            "source": "EXP-007-LIPID-PROTEOSTASIS",
            "evidence_for": [],
            "evidence_against": [],
        },
        {
            "id": "h999",
            "drug": '<script>alert("x")</script>',
            "target": "injection probe",
            "rationale": "Nothing to see.",
            "scores": [10],
            "dates": ["2026-01-01T00:00:00"],
            "status": "exploring",
            "evidence_for": [],
            "evidence_against": [],
        },
    ],
}

VALIDATION = {"h003": {"drug": "Metformin", "verdict": "in_hd_trials",
                       "trials": [{"nct_id": "NCT04826692", "phase": "PHASE3", "status": "COMPLETED"}]}}
FALSIFICATION = {"h083": {"id": "h083", "verdict": "survives", "summary": "No counter-paper found."}}
WORKSPACE = {"publications": [{"id": "EXP-007", "page": "experiment-7.html"}]}


class HypothesesPageTests(unittest.TestCase):
    def markup(self):
        with patch.object(build_hypotheses, "load",
                          side_effect=lambda name: {"research_workspace.json": WORKSPACE}.get(name, {})):
            return build_hypotheses.build(TRACKER, VALIDATION, FALSIFICATION)

    def test_every_tracked_hypothesis_is_rendered(self):
        markup = self.markup()
        self.assertEqual(markup.count('class="hyp-card'), len(TRACKER["hypotheses"]))
        for h in TRACKER["hypotheses"]:
            self.assertIn(f'id="{h["id"]}"', markup)

    def test_scores_sort_highest_first(self):
        markup = self.markup()
        self.assertLess(markup.index('id="h083"'), markup.index('id="h003"'))
        self.assertLess(markup.index('id="h003"'), markup.index('id="h999"'))

    def test_sources_link_back_to_pubmed_trials_and_experiments(self):
        markup = self.markup()
        self.assertIn("https://pubmed.ncbi.nlm.nih.gov/42436050/", markup)
        self.assertIn("https://clinicaltrials.gov/study/NCT04826692", markup)
        self.assertIn('href="experiment-7.html"', markup)

    def test_tracker_text_is_escaped(self):
        markup = self.markup()
        self.assertNotIn("<script>alert", markup)
        self.assertIn("&lt;script&gt;alert", markup)

    def test_verdicts_from_both_cross_references_are_shown(self):
        markup = self.markup()
        self.assertIn("In a real HD trial", markup)
        self.assertIn("Survived a counter-evidence search", markup)

    def test_page_states_where_the_work_stops(self):
        markup = self.markup()
        self.assertIn("has been tested in a cell or an animal by this project", markup)
        self.assertIn("not medical advice", markup.lower())

    def test_checked_in_page_matches_the_tracked_data(self):
        expected = build_hypotheses.render()
        self.assertEqual((ROOT / "hypotheses.html").read_text(), expected,
                         "hypotheses.html is stale. Run: python3 scripts/build_hypotheses.py")

    def test_a_source_url_in_the_evidence_becomes_one_link(self):
        out = build_hypotheses.linkify("Letter (https://example.org/a/NCT05686551.pdf). See NCT05686551 — done")
        self.assertEqual(out.count("<a "), 2)
        self.assertIn('href="https://example.org/a/NCT05686551.pdf"', out)
        self.assertIn('href="https://clinicaltrials.gov/study/NCT05686551"', out)
        self.assertNotIn("—", out)


    def test_a_source_url_in_the_evidence_becomes_one_link(self):
        out = build_hypotheses.linkify("Letter (https://example.org/a/NCT05686551.pdf). See NCT05686551 — done")
        self.assertEqual(out.count("<a "), 2)
        self.assertIn('href="https://example.org/a/NCT05686551.pdf"', out)
        self.assertIn('href="https://clinicaltrials.gov/study/NCT05686551"', out)
        self.assertNotIn("—", out)


class ValidationKeyTests(unittest.TestCase):
    """The trial cross-reference is joined to a hypothesis by its drug string."""

    def test_every_validation_entry_names_the_same_drug_as_its_hypothesis(self):
        # convergence_analyzer and evidence_synthesizer match a validation entry to its
        # hypothesis by comparing these two strings, so a drug renamed in the tracker and
        # not here drops that hypothesis's trials from both analyses while the page still
        # looks right. That is how the corrected stem cell card kept rendering ER2001.
        tracker = json.loads((ROOT / "data" / "hypotheses_tracker.json").read_text())
        validation = json.loads((ROOT / "data" / "clinical_validation.json").read_text())
        drugs = {h["id"]: h["drug"] for h in tracker["hypotheses"]}
        for hid, entry in validation["results"].items():
            with self.subTest(hypothesis=hid):
                self.assertEqual(
                    entry.get("drug"), drugs.get(hid),
                    f"{hid}: clinical_validation.json names a different drug from the "
                    "tracker. Re-run src/clinical_validator.py for it, or correct the entry.")

class DeliveryRouteTests(unittest.TestCase):
    """Every tracked idea has to say whether a drug could reach the brain."""

    ROUTES = json.loads((ROOT / "data" / "hypothesis_routes.json").read_text())

    def test_every_tracked_hypothesis_has_a_route(self):
        tracked = {h["id"] for h in json.loads(
            (ROOT / "data" / "hypotheses_tracker.json").read_text())["hypotheses"]}
        routed = set(self.ROUTES["routes"])
        self.assertEqual(tracked - routed, set(), "ideas with no route recorded")
        self.assertEqual(routed - tracked, set(), "routes for ideas we do not track")

    def test_every_route_uses_a_known_bucket_and_says_something(self):
        for hid, entry in self.ROUTES["routes"].items():
            self.assertIn(entry["bucket"], self.ROUTES["buckets"], hid)
            self.assertGreater(len(entry.get("note", "")), 30, hid)

    def test_the_page_says_the_route_is_our_reading(self):
        markup = (ROOT / "hypotheses.html").read_text()
        self.assertIn("our reading", markup)
        self.assertIn("not a company statement", markup)
        self.assertIn('href="programmes.html"', markup)

    def test_the_blocked_drugs_are_labelled_blocked(self):
        # Complement inhibitors and antibodies have no way into the brain, and
        # saying so is the point of the label.
        self.assertEqual(self.ROUTES["routes"]["h039"]["bucket"], "no_route")
        self.assertEqual(self.ROUTES["routes"]["h001"]["bucket"], "no_route")

    def test_the_gene_therapies_need_a_procedure(self):
        for hid in ("h033", "h034", "h032", "h056", "h071"):
            self.assertEqual(self.ROUTES["routes"][hid]["bucket"], "brain_direct", hid)

    def test_a_route_chip_is_rendered_for_a_tracked_idea(self):
        markup = (ROOT / "hypotheses.html").read_text()
        self.assertIn("badge route route-no_route", markup)
        self.assertIn("How it would get in", markup)


class TargetFallbackTests(unittest.TestCase):
    """A target question must stay grounded when the ranked table lacks the gene."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        data = Path(self.dir.name)
        (data / "target_rankings.json").write_text(json.dumps(
            {"targets": [{"symbol": "HTT", "full_name": "Huntingtin"}]}))
        (data / "hypotheses_tracker.json").write_text(json.dumps(TRACKER))
        self.patches = [patch.object(chat_tools, "DATA_DIR", data),
                        patch.object(chat_tools, "_CACHE", {})]
        for p in self.patches:
            p.start()
            self.addCleanup(p.stop)

    def test_unranked_gene_returns_tracked_hypotheses(self):
        out = chat_tools.get_target_info("MSH3")
        self.assertEqual(out["matches"], [])
        tracked = out["matches_from_hypotheses"]
        self.assertEqual(tracked[0]["hypothesis_id"], "h083")
        self.assertEqual(tracked[0]["score"], 76)
        self.assertIn("unvalidated", out["note"])

    def test_ranked_gene_is_unchanged(self):
        out = chat_tools.get_target_info("HTT")
        self.assertEqual([t["symbol"] for t in out["matches"]], ["HTT"])
        self.assertNotIn("matches_from_hypotheses", out)

    def test_unknown_gene_claims_nothing(self):
        out = chat_tools.get_target_info("ZZZ9")
        self.assertEqual(out["matches"], [])
        self.assertNotIn("matches_from_hypotheses", out)

    def test_partial_token_does_not_match(self):
        self.assertNotIn("matches_from_hypotheses", chat_tools.get_target_info("MSH"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
