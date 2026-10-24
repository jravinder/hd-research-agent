"""Source-only presentation contracts for issue #368; no network or models."""

from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest

from test_experiment_9_claims import VisibleReport

ROOT = Path(__file__).resolve().parents[1]
PAGES = (1, 2, 3, 4, 7, 8)


class Metadata(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.claims = []
        self.bars = []
        self.score_labels = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "span" and "aria-label" in attrs:
            self.score_labels.append((attrs.get("title", ""), attrs["aria-label"]))
        if tag == "meta" and "description" in (attrs.get("name", "") + attrs.get("property", "")):
            self.claims.append(attrs.get("content", "").lower())
        if re.search(r"width\s*:\s*\d+%", attrs.get("style", "")):
            self.bars.append(attrs)


class ScientificClaimsTests(unittest.TestCase):
    def test_exact_page_variant_links_and_scores_match_saved_synthesis(self):
        registry = json.loads((ROOT / "data/experiments.json").read_text())
        for number, expected_id in ((3, "EXP-003-GEMMA"), (4, "EXP-004-V2")):
            with self.subTest(page=number):
                filename = f"experiment-{number}.html"
                matches = [entry for entry in registry if entry.get("page") == filename]
                self.assertEqual(len(matches), 1)
                entry = matches[0]
                self.assertEqual(entry["id"], expected_id)
                report = VisibleReport((ROOT / filename).read_text())
                self.assertIn("research.html?experiment=" + entry["id"], report.links)
                source = report.sections_with_id("source-record")
                self.assertEqual(len(source), 1)
                for key in ("report", "results"):
                    self.assertIn(entry[key], source[0]["links"])
                artifact = json.loads((ROOT / entry["results"]).read_text())
                synthesis = artifact["synthesis"]
                if number == 3:
                    expected = [h["score"] for h in synthesis["new_hypotheses"]]
                    self.assertEqual(artifact["model"], "gemma4:latest")
                    self.assertIn("8k", report.text)
                    self.assertIn("input characters", report.text)
                    self.assertIn("truncated", report.text)
                    self.assertNotRegex(report.text, r"\b26b\b|reasons deeper|better quality than|finds what llama|256k")
                    failed = json.loads((ROOT / "data/experiment_003_results.json").read_text())
                    self.assertIn("error", failed["synthesis"])
                    self.assertIn("data/experiment_003_results.json", source[0]["links"])
                else:
                    expected = [h["confidence"] for h in synthesis["drug_candidates_ranked"]]
                    expected += [h["score"] for h in synthesis["novel_hypotheses"]]
                    failures = sum("error" in row["analysis"] for row in artifact["analyses"])
                    self.assertEqual(failures, 7)
                    self.assertIn("68 parsed and 7 failed", source[0]["text"])
                    self.assertNotIn("fixed mid-run", report.text)
                actual = [int(value) for value in re.findall(r"\b(\d+)/100\b", report.text)]
                self.assertCountEqual(actual, expected)

    def test_scores_are_locally_labeled_uncalibrated_not_probabilities(self):
        for number in PAGES:
            with self.subTest(page=number):
                source = (ROOT / f"experiment-{number}.html").read_text()
                report = VisibleReport(source)
                self.assertNotRegex(report.text, r"\bhigh confidence\b|\b\d+% confidence\b")
                self.assertFalse(Metadata(source).bars, "Remove probability-style score bars")
                scores = list(re.finditer(r"\b\d+/100\b", report.text))
                self.assertTrue(scores)
                for score in scores:
                    local = report.text[max(0, score.start()-85):score.end()+85]
                    if number == 8 and "uncalibrated" not in local:
                        sections = report.sections_with_id("drug-candidates")
                        self.assertEqual(len(sections), 1)
                        context = sections[0]["text"]
                        self.assertIn(score.group(), context)
                        self.assertIn("model score", context)
                        self.assertIn("uncalibrated", context)
                        self.assertIn("not probabilities", context)
                        value = score.group().split("/")[0]
                        self.assertIn(("Uncalibrated model score",
                                       f"Uncalibrated model score: {value} out of 100"),
                                      Metadata(source).score_labels)
                        continue
                    self.assertIn("uncalibrated", local)
                    self.assertRegex(local, r"model[ -]score")

    def test_causal_verdicts_are_model_hypotheses_with_local_limits(self):
        for number in (7, 8):
            with self.subTest(page=number):
                source = (ROOT / f"experiment-{number}.html").read_text()
                report = VisibleReport(source)
                verdicts = report.sections_with_id("recorded-outcome")
                self.assertEqual(len(verdicts), 1)
                text = verdicts[0]["text"]
                for word in ("model", "hypothes", "uncalibrated", "not"):
                    self.assertIn(word, text)
                self.assertIn("docs/METHODOLOGY_LIMITATIONS.md", verdicts[0]["links"])
                for claim in [report.text, *Metadata(source).claims]:
                    self.assertNotRegex(claim, r"confirmed as the primary event|is the first event in hd|verdict: lipid raft disruption comes first")
                for claim in Metadata(source).claims:
                    self.assertRegex(claim, r"hypothes\w*|propos\w*")

    def test_ai_cross_reference_does_not_claim_confirmation(self):
        report = VisibleReport((ROOT / "experiment-4.html").read_text())
        self.assertNotIn("ml intern confirmed", report.text)
        paragraphs = [p for p in report.paragraphs if "ml intern" in p]
        self.assertTrue(paragraphs)
        self.assertTrue(any("synthesis" in p and "not" in p for p in paragraphs))

    def test_stage_claim_does_not_establish_cuproptosis_causality(self):
        report = VisibleReport((ROOT / "experiment-7.html").read_text())
        self.assertNotIn("is a secondary consequence of lipid raft disruption", report.text)
        self.assertRegex(report.text, r"model proposes.{0,100}cuproptosis.{0,100}could")


if __name__ == "__main__":
    unittest.main()
