"""Offline provenance and output contracts for the research-first homepage."""
import json
from html.parser import HTMLParser
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import research_home as home


class HomeLinks(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs))


def publication(identifier, number, category, state="completed", **overrides):
    return {"id": identifier, "number": number, "status": "published", "version": 1,
            "category": category, "run_state": state, "published_date": "2026-01-01",
            "title": identifier, "summary": "Recorded study",
            "page": f"experiment-{number}.html", **overrides}


def panel(html, name):
    return html.split(f'id="{name}" data-home-view')[1].split('</section>')[0]


class ResearchHomeTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "data").mkdir()

    def save(self, name, data):
        (self.root / "data" / name).write_text(json.dumps(data))

    def test_coverage_comes_from_nonempty_passages_not_metadata(self):
        self.save("knowledge_base.json", {"papers": {"1": {"pmid": 1, "chunk_count": 99}}, "chunks": [
            {"pmid": 2, "section": "Abstract", "text": "Abstract evidence"},
            {"pmid": 3, "section": "Methods", "text": "Measured method"},
            {"pmid": 1, "section": "Results", "text": "  "},
        ]})
        records = {row["pmid"]: row for row in home.paper_records({}, self.root)}
        self.assertEqual(records["1"]["coverage"], "discovered")
        self.assertEqual(records["2"]["coverage"], "abstract")
        self.assertEqual(records["3"]["coverage"], "full_text")

    def test_deduplicates_normalized_ids_and_prefers_nonempty_feed_metadata(self):
        self.save("corpus.json", {"papers": {"01": {"pmid": "01", "title": "Original", "journal": "Journal"}}})
        records = home.paper_records({"papers": [{"pmid": 1, "title": "Current", "journal": ""}]}, self.root)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["title"], "Current")
        self.assertEqual(records[0]["journal"], "Journal")

    def test_unrecorded_sections_are_not_called_abstracts(self):
        self.save("knowledge_base.json", {"chunks": [{"pmid": 1, "text": "Saved passage"}]})
        record = home.paper_records({}, self.root)[0]
        self.assertEqual(record["coverage"], "unknown")
        self.assertNotIn("Abstract indexed", home.paper_html(record))

    def test_malformed_snapshots_and_urls_do_not_crash(self):
        for value in (None, [], 4):
            self.save("knowledge_base.json", value)
            self.save("corpus.json", value)
            self.assertEqual(home.paper_records({}, self.root), [])
        html = home.render_home({"trials": None, "hdbuzz": None, "targets": None, "papers": None}, self.root, [], "")
        self.assertIn("0 papers indexed", html)
        self.assertEqual(home.external("https://[invalid", "Source"), "Source")

    def test_results_preview_is_real_saved_text(self):
        self.save("knowledge_base.json", {"chunks": [
            {"pmid": 1, "section": "Methods", "text": "Method passage"},
            {"pmid": 1, "section": "Results", "text": "Result passage"},
        ]})
        record = home.paper_records({}, self.root)[0]
        self.assertEqual(record["preview"]["text"], "Result passage")
        html = home.paper_html(record)
        self.assertIn("Result passage", html)
        self.assertIn("Ask about this paper", html)

    def test_discovered_only_has_source_but_no_indexed_question_promise(self):
        record = home.paper_records({"papers": [{"pmid": "123", "title": "New record"}]}, self.root)[0]
        html = home.paper_html(record)
        self.assertIn("Discovered only", html)
        self.assertIn("https://pubmed.ncbi.nlm.nih.gov/123/", html)
        self.assertNotIn("chat.html?", html)
        self.assertNotIn("Indexed passage", html)

    def test_metadata_and_passages_are_escaped(self):
        attack = '<img src=x onerror="alert(1)">'
        self.save("knowledge_base.json", {"chunks": [{"pmid": 1, "section": "Results", "text": attack}]})
        record = home.paper_records({"papers": [{"pmid": 1, "title": attack}]}, self.root)[0]
        html = home.paper_html(record)
        self.assertNotIn("<img", html)
        self.assertIn("&lt;img", html)
        self.assertNotIn('data-search="<', html)
        self.assertNotIn("href=\"javascript:", home.news_html({"title": attack, "link": "javascript:alert(1)"}))

    def test_pubmed_month_dates_sort_and_missing_dates_do_not_invent_recency(self):
        self.assertLess(home.date_key("2026 Sep"), home.date_key("2026 Oct"))
        self.assertEqual(home.date_key("unknown"), "")
        self.assertEqual(home.date_key(None), "")

    def test_empty_home_keeps_native_question_form_and_all_views(self):
        html = home.render_home({}, self.root, [], "Source freshness unknown")
        self.assertIn('action="chat.html" method="get"', html)
        self.assertIn('name="q"', html)
        for name in ("papers", "trials", "news", "experiments", "concepts"):
            self.assertIn(f'id="{name}" data-home-view', html)
        self.assertIn("0 papers indexed", html)
        self.assertNotIn("Mountain peaks", html)

    def test_design_and_analysis_have_distinct_views(self):
        html = home.render_home({}, self.root, [publication("EXP-001", 1, "analysis"),
                                publication("EXP-011", 11, "concept", "design")], "")
        experiments = html.split('id="experiments" data-home-view')[1].split('</section>')[0]
        concepts = html.split('id="concepts" data-home-view')[1].split('</section>')[0]
        self.assertIn("EXP-001", experiments)
        self.assertNotIn("EXP-011", experiments)
        self.assertIn("EXP-011", concepts)
        self.assertIn("concept-poster-v3.png", concepts)

    def test_explicit_categories_not_completion_state_control_home_views(self):
        records = [publication("EXP-001", 1, "analysis"),
                   publication("EXP-011", 11, "concept"),
                   publication("EXP-026", 26, "project_note")]
        html = home.render_home({}, self.root, records, "")
        self.assertIn("EXP-001", panel(html, "experiments"))
        self.assertNotIn("EXP-011", panel(html, "experiments"))
        self.assertIn("EXP-011", panel(html, "concepts"))
        self.assertIn("concept-poster-v3.png", panel(html, "concepts"))
        self.assertIn("Open concept", panel(html, "concepts"))
        self.assertNotIn("EXP-001", panel(html, "concepts"))
        for view in ("experiments", "concepts"):
            self.assertNotIn("EXP-026", panel(html, view), "Completed notes are not research analyses")

    def test_completed_project_note_never_leaks_into_featured_records(self):
        html = home.render_home({}, self.root, [publication("EXP-026", 26, "project_note")], "")
        for view in ("experiments", "concepts"):
            self.assertNotIn("EXP-026", panel(html, view))

    def test_missing_or_unknown_category_is_not_inferred_from_run_state(self):
        for category in (None, "", "unexpected"):
            for state in ("completed", "design"):
                with self.subTest(category=category, state=state):
                    html = home.render_home({}, self.root,
                                            [publication("EXP-011", 11, category, state)], "")
                    for view in ("experiments", "concepts"):
                        self.assertNotIn("EXP-011", panel(html, view))

    def test_partial_analysis_stays_noncanonical(self):
        records = [publication("EXP-001", 1, "analysis", "partial", superseded_by="EXP-001-V2"),
                   publication("EXP-001-V2", 1, "analysis", version=2)]
        html = home.render_home({}, self.root, records, "")
        experiments = panel(html, "experiments")
        self.assertIn("research.html?experiment=EXP-001-V2", experiments)
        self.assertNotIn('research.html?experiment=EXP-001"', experiments)
        self.assertNotIn("EXP-001", panel(html, "concepts"))

    def test_unsuperseded_partial_analysis_is_not_featured(self):
        html = home.render_home({}, self.root,
                                [publication("EXP-001", 1, "analysis", "partial")], "")
        for view in ("experiments", "concepts"):
            self.assertNotIn("EXP-001", panel(html, view))

    def test_project_notes_have_plain_catalog_link_not_a_home_view(self):
        html = home.render_home({}, self.root, [publication("EXP-026", 26, "project_note")], "")
        links = HomeLinks(html).links
        note_links = [link for link in links if link.get("href") == "research.html?category=project_note"]
        self.assertTrue(note_links, "Expose project notes through the filtered catalog")
        self.assertTrue(all("data-view-link" not in link for link in note_links))
        self.assertNotIn('id="project_note" data-home-view', html)


if __name__ == "__main__":
    unittest.main()
