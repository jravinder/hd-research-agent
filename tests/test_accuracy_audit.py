"""The accuracy audit and the page it generates.

The audit's value is that it cannot be quietly improved after the fact, so
these tests guard the parts that would let that happen: the sample has to be
the seeded draw, every checked statement has to carry a verdict and a reason,
the arithmetic on the page has to match the run file, and nothing a source
wrote may reach the page unescaped.

Run with: python3 tests/test_accuracy_audit.py
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import accuracy_audit
import build_accuracy

RUNS = sorted(int(path.stem.split("_")[-1])
              for path in (ROOT / "data").glob("accuracy_audit_*.json"))
RUN = accuracy_audit.load_run(RUNS[-1]) if RUNS else None


class SavedRun(unittest.TestCase):
    def test_a_run_exists(self):
        self.assertTrue(RUNS, "no accuracy audit run is checked in")

    def test_every_type_reaches_the_promised_count(self):
        for kind in accuracy_audit.TYPES:
            rows = [r for r in RUN["statements"] if r["type"] == kind]
            checked = [r for r in rows if not r.get("skip")]
            self.assertEqual(len(checked), RUN["per_type"], kind)

    def test_every_checked_statement_carries_a_verdict_and_a_reason(self):
        for row in RUN["statements"]:
            if row.get("skip"):
                self.assertIn(row["skip"], accuracy_audit.SKIPS, row["id"])
                continue
            self.assertIn(row["cited"], accuracy_audit.CITED, row["id"])
            self.assertIn(row["truth"], accuracy_audit.TRUTH, row["id"])
            self.assertTrue(row["note"].strip(), row["id"])

    def test_a_verdict_on_a_cited_source_names_that_source(self):
        for row in RUN["statements"]:
            if row.get("skip") or row["cited"] == "no_source":
                continue
            self.assertTrue(row.get("evidence"), row["id"])
            if row["cited"] in ("supported", "partly"):
                self.assertTrue(any(item.get("quote") for item in row["evidence"]), row["id"])

    def test_the_seed_is_the_audited_commit(self):
        self.assertEqual(RUN["seed"], RUN["revision"])

    def test_statement_ids_are_unique(self):
        ids = [r["id"] for r in RUN["statements"]]
        self.assertEqual(len(ids), len(set(ids)))


class Arithmetic(unittest.TestCase):
    def test_wilson_range_brackets_the_share(self):
        low, high = accuracy_audit.wilson(31, 50)
        self.assertLess(low, 0.62)
        self.assertGreater(high, 0.62)

    def test_wilson_handles_the_edges(self):
        self.assertEqual(accuracy_audit.wilson(0, 0), (0.0, 0.0))
        low, high = accuracy_audit.wilson(0, 20)
        self.assertEqual(low, 0.0)
        self.assertGreater(high, 0.0)

    def test_tally_counts_match_the_run(self):
        tallies = accuracy_audit.tally(RUN)
        for kind, t in tallies.items():
            self.assertEqual(sum(t["truth"].values()), t["checked"], kind)
            self.assertEqual(sum(t["cited"].values()), t["checked"], kind)
            self.assertEqual(t["read"], t["checked"] + sum(t["skipped"].values()), kind)

    def test_the_whole_site_figure_sits_between_the_per_type_figures(self):
        tallies = accuracy_audit.tally(RUN)
        shares = [t["truth"]["accurate"] / t["checked"] for t in tallies.values()]
        share, low, high = accuracy_audit.overall(tallies, "truth", "accurate")
        self.assertGreaterEqual(share, min(shares))
        self.assertLessEqual(share, max(shares))
        self.assertLess(low, share)
        self.assertGreater(high, share)

    def test_a_quote_with_an_elision_still_has_to_be_present(self):
        text = accuracy_audit.squash("the trial enrolled 408 patients in 2013")
        parts = "the trial enrolled ... patients".split("...")
        self.assertTrue(all(accuracy_audit.squash(p) in text for p in parts if p.strip()))
        self.assertNotIn(accuracy_audit.squash("enrolled 500"), text)


class Page(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.markup = build_accuracy.render()

    def test_the_checked_in_page_matches_the_run(self):
        current = (ROOT / "accuracy.html").read_text()
        self.assertEqual(current, self.markup,
                         "accuracy.html is stale. Run: python3 scripts/build_accuracy.py")

    def test_every_checked_statement_is_on_the_page(self):
        import html as html_module
        for row in RUN["statements"]:
            if row.get("skip"):
                continue
            self.assertIn(html_module.escape(row["text"], quote=True), self.markup, row["id"])

    def test_failures_are_named_rather_than_summarised(self):
        import html as html_module
        wrong = [r for r in RUN["statements"]
                 if not r.get("skip") and r["truth"] == "inaccurate"]
        self.assertTrue(wrong, "an audit with no failures at all would be the suspicious case")
        self.assertIn("Everything that failed", self.markup)
        for row in wrong:
            self.assertIn(html_module.escape(row["note"][:40], quote=True), self.markup, row["id"])

    def test_the_headline_share_on_the_page_is_the_computed_one(self):
        tallies = accuracy_audit.tally(RUN)
        share, _, _ = accuracy_audit.overall(tallies, "truth", "accurate")
        self.assertIn(f"{share:.0%}", self.markup)

    def test_the_page_says_the_audit_is_not_independent(self):
        self.assertIn("not independent", self.markup)

    def test_text_from_a_statement_is_escaped(self):
        row = dict(RUN["statements"][0])
        row.update({"skip": None, "truth": "accurate", "cited": "no_source",
                    "text": '<script>alert(1)</script>', "note": "probe", "evidence": []})
        rendered = build_accuracy.statement_row(row)
        self.assertNotIn("<script>", rendered)
        self.assertIn("&lt;script&gt;", rendered)

    def test_a_repository_source_links_to_the_file(self):
        link = build_accuracy.source_link("repo:data/corpus.json")
        self.assertIn("github.com/jravinder/hd-research-agent/blob/main/data/corpus.json", link)
        self.assertIn('rel="noopener noreferrer"', link)

    def test_outside_links_open_in_a_new_tab(self):
        link = build_accuracy.source_link("https://pubmed.ncbi.nlm.nih.gov/32581130/")
        self.assertIn('target="_blank"', link)
        self.assertIn('rel="noopener noreferrer"', link)

    def test_the_page_is_registered_as_publishable(self):
        import public_assets
        self.assertIn("accuracy.html", public_assets.PUBLIC_HTML_FILES)

    def test_the_page_is_in_the_shared_navigation(self):
        self.assertIn("accuracy.html", (ROOT / "shared.js").read_text())
        self.assertIn("accuracy.html", (ROOT / "index.html").read_text())
        self.assertIn("accuracy.html", (ROOT / "src" / "build_site.py").read_text())

    def test_the_audit_excludes_itself_from_the_frame(self):
        self.assertIn("accuracy.html", accuracy_audit.SKIP_PAGES)



class Metadata(unittest.TestCase):
    """What a search result or a shared link says has to match the headline."""

    def test_the_page_says_how_many_statements_cited_nothing(self):
        """38 of the 200 named no source, so "checked against its citation" alone misleads."""
        page = (ROOT / "accuracy.html").read_text()
        run = json.loads((ROOT / "data" / "accuracy_audit_002.json").read_text())
        checked = [r for r in run["statements"] if not r.get("skip")]
        none = sum(1 for r in checked if r["cited"] == "no_source")
        lead = page.split('class="lead"')[1].split("</p>")[0]
        self.assertIn("cites none", lead)
        self.assertIn(f"{none} of the {len(checked)}", lead)

    def test_the_page_metadata_carries_both_numbers(self):
        page = (ROOT / "accuracy.html").read_text()
        head = page.split("</head>")[0]
        run = json.loads((ROOT / "data" / "accuracy_audit_002.json").read_text())
        tallies = accuracy_audit.tally(run)
        truth = accuracy_audit.overall(tallies, "truth", "accurate")[0]
        cited = accuracy_audit.overall(tallies, "cited", "supported")[0]
        for tag in ('<title>', 'name="description"', 'property="og:title"',
                    'property="og:description"', 'name="twitter:title"'):
            self.assertIn(tag, head, f"{tag} is missing from the page head")
        self.assertIn(f"{truth:.0%}", head.split("</title>")[0])
        for marker in (f"{truth:.0%}", f"{cited:.0%}", "self-check"):
            self.assertIn(marker, head, f"the page metadata does not say {marker}")


class SecondRun(unittest.TestCase):
    """Run 2 is a fresh draw after the fixes. Run 1 must stay as it was."""

    def test_the_page_renders_the_newest_run(self):
        markup = (ROOT / "accuracy.html").read_text()
        self.assertIn(f"Accuracy audit, run {RUNS[-1]}", markup)

    def test_each_run_was_drawn_at_its_own_revision(self):
        revisions = {n: accuracy_audit.load_run(n)["revision"] for n in RUNS}
        self.assertEqual(len(set(revisions.values())), len(RUNS), revisions)

    def test_a_later_run_draws_a_fresh_sample(self):
        if len(RUNS) < 2:
            self.skipTest("only one run is checked in")
        before = {r["id"] for r in accuracy_audit.load_run(RUNS[-2])["statements"]}
        now = {r["id"] for r in RUN["statements"]}
        self.assertNotEqual(before, now)

    def test_the_page_shows_what_moved_when_there_is_a_run_to_compare(self):
        if len(RUNS) < 2:
            self.skipTest("only one run is checked in")
        markup = (ROOT / "accuracy.html").read_text()
        self.assertIn(f"What moved since run {RUNS[-1] - 1}", markup)

    def test_the_movement_table_has_a_row_for_every_kind(self):
        if len(RUNS) < 2:
            self.skipTest("only one run is checked in")
        rows = build_accuracy.movement(accuracy_audit.load_run(RUNS[-2]),
                                       accuracy_audit.tally(RUN))
        for kind in accuracy_audit.TYPES:
            self.assertIn(build_accuracy.TYPE_LABELS[kind], rows, kind)


if __name__ == "__main__":
    unittest.main(verbosity=2)
