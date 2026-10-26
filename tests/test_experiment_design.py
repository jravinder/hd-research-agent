"""Experiment design contracts. Run with python3 tests/test_experiment_design.py."""

import ast
import json
from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
SHOE_PAGE = "experiment-11.html"


class ExperimentPageParser(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.elements = []
        self.stylesheets = []
        self.navigation = []
        self.nav_stack = []
        self.anchor = None
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.elements.append((tag, attrs))
        if tag == "link" and "stylesheet" in attrs.get("rel", "").split():
            self.stylesheets.append(urlsplit(attrs.get("href", "")).path)
        if tag == "nav":
            nav = {"attrs": attrs, "links": []}
            self.navigation.append(nav)
            self.nav_stack.append(nav)
        if tag == "a" and self.nav_stack:
            self.anchor = {"href": attrs.get("href"), "text": ""}
            self.nav_stack[-1]["links"].append(self.anchor)

    def handle_endtag(self, tag):
        if tag == "a":
            self.anchor = None
        if tag == "nav" and self.nav_stack:
            self.nav_stack.pop()

    def handle_data(self, data):
        if self.anchor is not None:
            self.anchor["text"] += data

    def attributes(self, tag):
        return [attrs for name, attrs in self.elements if name == tag]


class ExperimentDesignTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.details = sorted(ROOT.glob("experiment-*.html"))
        cls.pages = {
            path.name: ExperimentPageParser(path.read_text(encoding="utf-8"))
            for path in [ROOT / "research.html", *cls.details]
        }

    def test_index_and_all_writeups_load_design_after_shared_styles(self):
        self.assertTrue(self.details, "No experiment writeups discovered")
        for name, page in self.pages.items():
            with self.subTest(page=name):
                self.assertEqual(page.stylesheets.count("shared.css"), 1)
                self.assertEqual(page.stylesheets.count("experiment-design.css"), 1)
                self.assertGreater(
                    page.stylesheets.index("experiment-design.css"),
                    page.stylesheets.index("shared.css"),
                )

    def test_all_writeups_have_experiment_body_class(self):
        for path in self.details:
            with self.subTest(page=path.name):
                bodies = self.pages[path.name].attributes("body")
                self.assertEqual(len(bodies), 1)
                self.assertIn("experiment-page", bodies[0].get("class", "").split())

    def test_non_shoe_writeups_have_report_main_class(self):
        for path in self.details:
            if path.name == SHOE_PAGE:
                continue
            with self.subTest(page=path.name):
                mains = self.pages[path.name].attributes("main")
                self.assertEqual(len(mains), 1)
                self.assertIn("experiment-report", mains[0].get("class", "").split())

    def test_all_writeups_have_static_experiment_navigation(self):
        for path in self.details:
            with self.subTest(page=path.name):
                navs = [nav for nav in self.pages[path.name].navigation
                        if nav["attrs"].get("aria-label") == "Experiment navigation"]
                self.assertEqual(len(navs), 1)
                records = json.loads((ROOT / "data/research_workspace.json").read_text())["publications"]
                matching = [record for record in records if record.get("page") == path.name]
                self.assertTrue(matching, "Write-up must have a published record")
                experiment_id = next((record["id"] for record in matching
                                      if not record.get("superseded_by")), matching[0]["id"])
                for label, destination in (
                    ("All experiments", "research.html"),
                    ("Publication record", "research.html?experiment=" + experiment_id),
                ):
                    with self.subTest(link=label):
                        links = [link for link in navs[0]["links"]
                                 if label in " ".join(link["text"].split())]
                        self.assertEqual(len(links), 1)
                        self.assertEqual(links[0]["href"], destination)

    def test_shoe_keeps_unconstrained_main_and_viewer(self):
        page = self.pages[SHOE_PAGE]
        self.assertIn("shoe-lab", page.attributes("body")[0].get("class", "").split())
        mains = page.attributes("main")
        self.assertEqual(len(mains), 1)
        self.assertEqual(mains[0].get("id"), "main-content")
        classes = mains[0].get("class", "").split()
        self.assertNotIn("experiment-report", classes)
        self.assertFalse(any(name.startswith("max-w-") or name == "container"
                             for name in classes), "Shoe main must remain full width")
        ids = {attrs.get("id") for _, attrs in page.elements}
        self.assertTrue({"shoe-viewer", "shoe-fallback", "viewer-tools"} <= ids)
        self.assertTrue(any(
            script.get("type") == "module"
            and urlsplit(script.get("src", "")).path == "media/experiment-11/lab/lab.mjs"
            for script in page.attributes("script")
        ), "Shoe viewer module must remain loaded")

    def test_design_stylesheet_exists_and_is_packaged(self):
        with self.subTest(check="asset"):
            asset = ROOT / "experiment-design.css"
            self.assertTrue(asset.is_file(), "Shared experiment stylesheet is missing")
            self.assertTrue(asset.read_text(encoding="utf-8").strip())
        with self.subTest(check="packaging"):
            source = (ROOT / "scripts/prepare_vercel_static.py").read_text(encoding="utf-8")
            tree = ast.parse(source)
            asset_lists = [ast.literal_eval(node.iter) for node in ast.walk(tree)
                           if isinstance(node, ast.For)
                           and isinstance(node.target, ast.Name)
                           and node.target.id == "asset_name"]
            self.assertTrue(asset_lists, "Static asset packaging allowlist not found")
            self.assertTrue(any("experiment-design.css" in assets for assets in asset_lists),
                            "Vercel packaging must include experiment-design.css")


if __name__ == "__main__":
    unittest.main()
