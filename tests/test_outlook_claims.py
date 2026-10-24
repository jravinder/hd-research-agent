"""Offline contracts for the dated, selected-evidence outlook (#368)."""

from html.parser import HTMLParser
from pathlib import Path
import re
import unittest

from test_experiment_9_claims import VisibleReport

ROOT = Path(__file__).resolve().parents[1]


class SourceLinks(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.external = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href", "").startswith("https://"):
            self.external.append(attrs)


class OutlookClaimsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / "outlook.html").read_text()
        cls.page = VisibleReport(cls.source)

    def section(self, section_id):
        sections = self.page.sections_with_id(section_id)
        self.assertEqual(len(sections), 1)
        return sections[0]

    def test_review_is_dated_and_limited_in_scope(self):
        intro = self.section("review-scope")["text"]
        self.assertIn("2026-10-24", self.source)
        self.assertIn("not comprehensive", intro)
        self.assertIn("not an approval tracker", intro)
        self.assertNotIn("grounded in the live pipeline", self.source.lower())

    def test_amt130_sources_and_limits_are_local(self):
        section = self.section("amt-130")
        self.assertIn("https://uniqure.gcs-web.com/node/12991", section["links"])
        self.assertTrue(any("2026/09/29/3370692" in link for link in section["links"]))
        for phrase in ("september 2, 2026", "september 29, 2026", "submission is not approval",
                       "external", "12", "48", "cuhdrs", "not statistically significant", "nominal"):
            self.assertIn(phrase, section["text"])

    def test_sky0515_does_not_call_extension_randomized_efficacy(self):
        section = self.section("sky-0515")
        self.assertTrue(any("skyhawktx.com/article/" in link for link in section["links"]))
        for phrase in ("september 15, 2026", "15 participants", "external", "12-week",
                       "extension", "not a 15-month randomized"):
            self.assertIn(phrase, section["text"])

    def test_genetics_is_not_an_intervention_trial(self):
        section = self.section("somatic-genetics")
        self.assertIn("https://pubmed.ncbi.nlm.nih.gov/40490511/", section["links"])
        for phrase in ("june 9, 2025", "tissue", "association", "not an intervention"):
            self.assertIn(phrase, section["text"])

    def test_forecasts_replaced_by_questions_and_links_are_external(self):
        text = self.page.text
        self.assertNotRegex(text, r"\b\d+\s*[–-]\s*\d+ years|few-year|confidence:|furthest along|best science")
        for term in ("randomized", "durability", "safety", "regulator"):
            self.assertIn(term, self.section("what-to-watch")["text"])
        for link in SourceLinks(self.source).external:
            self.assertEqual(link.get("target"), "_blank")
            self.assertIn("noopener", link.get("rel", ""))
        self.assertGreaterEqual(self.source.count("open_in_new"), 4)
        self.assertNotIn("editorial-shadow", self.source)


if __name__ == "__main__":
    unittest.main()
