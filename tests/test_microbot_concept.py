"""Publication contract for the microbot hypothesis, not an experimental result."""

from html.parser import HTMLParser
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = set()
        self.links = []
        self.images = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.add(attrs["id"])
        if tag == "a":
            self.links.append(attrs)
        if tag == "img":
            self.images.append(attrs)


class MicrobotConceptTest(unittest.TestCase):
    def test_context_hypothesis_and_test_are_published_together(self):
        html = (ROOT / "microbot-delivery.html").read_text()
        document = Document(html)
        self.assertTrue({"purpose", "hypothesis", "delivery-path", "evidence", "proposed-test", "limitations"} <= document.ids)
        self.assertIn("Huntington", html)
        self.assertIn("Untested hypothesis", html)
        self.assertIn("No experiment has been run", html)
        self.assertIn("not medical advice", html)
        self.assertLess(html.index('id="purpose"'), html.index('id="delivery-path"'))

    def test_evidence_is_primary_and_external_links_are_safe(self):
        document = Document((ROOT / "microbot-delivery.html").read_text())
        hrefs = {link.get("href") for link in document.links}
        self.assertIn("https://pubmed.ncbi.nlm.nih.gov/41231973/", hrefs)
        self.assertIn("https://pmc.ncbi.nlm.nih.gov/articles/PMC12134885/", hrefs)
        for link in document.links:
            if link.get("href", "").startswith("https://"):
                self.assertEqual(link.get("target"), "_blank")
                self.assertIn("noopener", link.get("rel", ""))

    def test_schematic_is_local_and_described(self):
        document = Document((ROOT / "microbot-delivery.html").read_text())
        self.assertTrue(document.images)
        for image in document.images:
            self.assertTrue(image.get("alt"))
            self.assertTrue((ROOT / image["src"]).is_file())

    def test_walkthrough_has_stages_routes_and_an_honest_fallback(self):
        html = (ROOT / "microbot-delivery.html").read_text()
        document = Document(html)
        self.assertTrue({"delivery-stage", "delivery-scene", "stage-navigation", "route-controls",
                         "stage-title", "stage-text", "stage-evidence", "route-note",
                         "walkthrough-prev", "walkthrough-next"} <= document.ids)
        for step in ("navigate", "access", "release", "clear"):
            self.assertIn(f'data-delivery-step="{step}"', html)
            self.assertIn(f'data-scene-step="{step}"', html)
        self.assertIn('data-delivery-route="vascular"', html)
        self.assertIn('data-delivery-route="direct"', html)
        self.assertIn("Not a biological simulation", html)
        self.assertIn('class="delivery-figure"', html)

    def test_hypothesis_is_discoverable_without_a_fake_completed_run(self):
        document = Document((ROOT / "research.html").read_text())
        self.assertIn("microbot-delivery.html", {link.get("href") for link in document.links})
        self.assertNotIn("microbot-delivery", (ROOT / "data/experiments.json").read_text())


if __name__ == "__main__":
    unittest.main()
