"""Presentation regressions for #348; run with python3 tests/test_experiment_9_claims.py."""

from html.parser import HTMLParser
from pathlib import Path
import re
import unittest
from urllib.parse import urljoin, urlsplit


ROOT = Path(__file__).resolve().parents[1]
PAGE_URL = "https://hd-research-agent.vercel.app/experiment-9.html"
ARTIFACTS = (
    "docs/METHODOLOGY_LIMITATIONS.md",
    "data/experiment_009_gut_brain_axis_report.md",
    "data/experiment_009_gut_brain_axis_results.json",
)


def normalized(text):
    return " ".join(text.split()).casefold()


class VisibleReport(HTMLParser):
    """Collect static body text, sections and links, excluding hidden markup.

    This deliberately does not execute JavaScript or evaluate stylesheets.
    Inline formatting stays contiguous; block boundaries separate words.
    """

    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
            "link", "meta", "param", "source", "track", "wbr"}
    BLOCKS = {"div", "p", "section", "main", "li", "h1", "h2", "h3",
              "table", "tr", "td", "th", "br"}

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.parts = []
        self.sections = []
        self.section_records = []
        self.paragraphs = []
        self.links = []
        self.feed(html)
        self.close()

    def append(self, data):
        if not any(node["hidden"] for node in self.stack):
            self.parts.append(data)
            for node in self.stack:
                node["parts"].append(data)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        style = attrs.get("style") or ""
        hidden = (
            tag in {"head", "script", "style", "template"}
            or "hidden" in attrs
            or "hidden" in (attrs.get("class") or "").split()
            or bool(re.search(r"(?:display\s*:\s*none|visibility\s*:\s*hidden)",
                              style, re.I))
            or any(node["hidden"] for node in self.stack)
        )
        if tag in self.BLOCKS:
            self.append(" ")
        if tag not in self.VOID:
            self.stack.append({"tag": tag, "attrs": attrs,
                               "hidden": hidden, "parts": [], "links": []})

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]["tag"] == tag:
                node = self.stack[index]
                del self.stack[index:]
                if not node["hidden"]:
                    text = normalized("".join(node["parts"]))
                    if tag == "section":
                        self.sections.append(text)
                        self.section_records.append({"id": node["attrs"].get("id"),
                                                     "text": text, "links": node["links"]})
                    if tag == "p":
                        self.paragraphs.append(text)
                    if tag == "a" and text and node["attrs"].get("href"):
                        self.links.append(node["attrs"]["href"])
                        for parent in self.stack:
                            parent["links"].append(node["attrs"]["href"])
                break
        if tag in self.BLOCKS:
            self.append(" ")

    def handle_data(self, data):
        self.append(data)

    @property
    def text(self):
        return normalized("".join(self.parts))

    def sections_with_id(self, section_id):
        return [section for section in self.section_records if section["id"] == section_id]


class VisibleReportTests(unittest.TestCase):
    def test_section_id_selects_only_local_visible_evidence(self):
        report = VisibleReport('''<section id="recorded-outcome">Renamed heading
            <p>Local evidence</p><a href="local.md">Local source</a></section>
            <section>Verdict model-generated hypotheses, overlapping corpora,
            uncalibrated scores<a href="elsewhere.md">Other source</a></section>
            <section hidden id="recorded-outcome">Hidden evidence</section>''')
        self.assertEqual(report.sections_with_id("recorded-outcome"), [{
            "id": "recorded-outcome", "text": "renamed heading local evidence local source",
            "links": ["local.md"],
        }])
        self.assertEqual(report.sections_with_id("missing"), [])

    def test_visible_text_ignores_metadata_scripts_comments_and_hidden_content(self):
        report = VisibleReport('''<head><title>Strong Evidence</title></head>
            <body><!-- High Confidence --><script>"90% confidence"</script>
            <style>.x { color: red; }</style><div hidden>hidden claim</div>
            <div style="display: none"><b>hidden claim</b></div>
            <template>hidden claim</template><div class="hidden">hidden claim</div>
            <section>Verdict <strong>model-generated</strong> hypotheses &amp; limits
            <a href="docs/METHODOLOGY_LIMITATIONS.md">Read limits</a></section>
            <a hidden href="wrong.md">Hidden link</a></body>''')
        self.assertEqual(report.text,
                         "verdict model-generated hypotheses & limits read limits")
        self.assertEqual(report.sections, [report.text])
        self.assertEqual(report.links, [ARTIFACTS[0]])


class Experiment9ClaimsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = VisibleReport((ROOT / "experiment-9.html").read_text(encoding="utf-8"))

    def section(self, section_id):
        sections = self.report.sections_with_id(section_id)
        self.assertEqual(len(sections), 1,
                         "Keep one visible section with id=" + section_id)
        return sections[0]

    def verdict(self):
        return self.section("recorded-outcome")["text"]

    def test_no_overstated_confidence_or_independence(self):
        for phrase in ("90% confidence", "Three independent experiments",
                       "High Confidence", "Strong Evidence"):
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase.casefold(), self.report.text)

    def test_upstream_trigger_is_not_presented_as_established(self):
        # Check each mention locally so a distant footer cannot qualify a claim.
        uncertainty = r"\b(?:hypothes\w*|propos\w*|possible|potential|could|may|might|if|not|unproven|unestablished)\b"
        for section in self.report.sections:
            for match in re.finditer(r"\bupstream trigger\b", section):
                context = section[max(0, match.start() - 100):match.end() + 100]
                with self.subTest(context=context):
                    self.assertRegex(context, uncertainty,
                                     "Qualify upstream-trigger claims as unestablished hypotheses")
        self.assertNotRegex(self.report.text, r"\bthe gut sits at the very top\b")

    def test_verdict_identifies_model_generated_hypotheses(self):
        verdict = self.verdict()
        self.assertRegex(verdict, r"\bhypothes\w*\b")
        self.assertRegex(verdict,
                         r"\b(?:model|ai|llm)[ -](?:generated|proposed|derived)\b"
                         r"|\bgenerat\w*\b.{0,60}\b(?:model|ai|llm)\b")

    def test_verdict_discloses_overlapping_corpora(self):
        verdict = self.verdict()
        corpus = r"\b(?:corpora|corpus|papers|literature|datasets|sources)\b"
        overlap = r"\b(?:overlap\w*|shared|reused)\b"
        self.assertRegex(verdict, overlap + r".{0,100}" + corpus
                         + "|" + corpus + r".{0,100}" + overlap)

    def test_verdict_explains_scores_are_uncalibrated(self):
        verdict = self.verdict()
        scores = r"\bscores?\b"
        calibration = r"\b(?:uncalibrated|not calibrated|not statistically calibrated)\b"
        self.assertRegex(verdict, calibration + r".{0,100}" + scores
                         + "|" + scores + r".{0,100}" + calibration)

    def test_visible_links_to_methodology_and_original_artifacts(self):
        paths = set()
        for href in self.report.links:
            url = urlsplit(urljoin(PAGE_URL, href))
            if url.netloc == urlsplit(PAGE_URL).netloc:
                paths.add(url.path.lstrip("/"))
        for artifact in ARTIFACTS:
            with self.subTest(artifact=artifact):
                self.assertTrue((ROOT / artifact).is_file(), artifact)
                self.assertIn(artifact, paths, "Expose a visible link to " + artifact)

    def test_proposed_tests_are_explicitly_unperformed(self):
        proposals = [text for text in self.report.paragraphs
                     if re.search(r"\bproposed (?:test|experiment|validation)\b", text)]
        self.assertTrue(proposals, "Retain proposed validation with its execution status")
        for proposal in proposals:
            with self.subTest(proposal=proposal):
                self.assertRegex(proposal,
                                 r"\b(?:not|never) (?:yet )?(?:performed|conducted|run|tested)\b"
                                 r"|\b(?:unperformed|unconducted)\b")

    def test_archive_provenance_is_next_to_original_artifact_links(self):
        source = self.section("source-record")
        text = source["text"]
        self.assertRegex(text, r"\b(?:original|archived)\b")
        self.assertRegex(text, r"\b(?:preserv\w*|unchanged|unmodified)\b")
        self.assertRegex(text, r"\b(?:overconfident|overstat\w*|uncalibrated)\b")
        self.assertRegex(text, r"\b(?:correct\w*|refram\w*)\b")
        paths = {urlsplit(urljoin(PAGE_URL, href)).path.lstrip("/")
                 for href in source["links"]
                 if urlsplit(urljoin(PAGE_URL, href)).netloc == urlsplit(PAGE_URL).netloc}
        for artifact in ARTIFACTS[1:]:
            with self.subTest(artifact=artifact):
                self.assertIn(artifact, paths, "Keep archive provenance beside its artifact links")


if __name__ == "__main__":
    unittest.main()
