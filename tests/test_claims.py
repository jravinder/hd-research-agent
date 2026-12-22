import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_claims import render, timeline
from refresh_claims import paper_record


class ClaimTests(unittest.TestCase):
    def setUp(self):
        self.programme = dict(programme="Test", company="Example", names=["ABC-123"],
                              origin="NCT00000001", trials=[])
        trial = dict(posted="2020-05-01", updated="2021-01-02",
                     status="NOT_YET_RECRUITING", title="ABC-123 <script>")
        paper = dict(pmid="1", date="2019-01-01", title="Prior work",
                     kind="journal article", citations=3)
        self.sources = dict(checked="2025-01-01", trials={"NCT00000001": trial},
                            papers={"NCT00000001": [paper, dict(paper, pmid="2",
                            date="2022-01-01", title="Later work", kind="review")]})
        self.news = dict(title="ABC123 update", link="https://en.hdbuzz.net/1/",
                         pub_date="Fri, 02 Jun 2023 00:00:00 +0000")

    def test_chronology_and_repeat(self):
        before, origin, after, repeats = timeline(self.programme, self.sources,
            [self.news, self.news, dict(self.news, title="ABC1234", link="https://en.hdbuzz.net/2/")])
        self.assertEqual(before[0][1], "Prior work")
        self.assertEqual(origin[0], "2020-05-01")
        self.assertEqual([e[3] for e in after], ["Journal review", "Registry updated, not yet recruiting"])
        self.assertEqual(len(repeats), 1)

    def test_company_source_and_safe_output(self):
        news = dict(self.news, description="A press release from the sponsor")
        html = render([self.programme], self.sources, dict(last_updated="2024-01-01", hdbuzz=[news]))
        self.assertLess(html.index("Company update via HDBuzz"), html.index("Later work"))
        self.assertIn("ABC-123 &lt;script&gt;", html)
        self.assertIn("3 citations", html)
        self.assertNotIn("—", html)
        self.assertIn("not medical advice", html)

    def test_milestones_and_reused_release(self):
        release = "https://www.prnewswire.com/news-releases/example"
        items = [dict(self.news, link=f"https://en.hdbuzz.net/{i}/", description=description)
                 for i, description in enumerate([release, release, "FDA sets a decision date",
                                                 "The trial dosed the first participants"])]
        _, _, after, repeats = timeline(self.programme, self.sources, items)
        self.assertEqual(len(repeats), 1)
        self.assertEqual(repeats[0][3], "Same announcement")
        self.assertEqual(len(after), 5)

    def test_year_only_does_not_predate_origin(self):
        paper = paper_record(dict(pmid="99", title="November review",
                                  firstPublicationDate="2020-01-01", firstIndexDate="2020-12-04"))
        self.sources["papers"]["NCT00000001"] = [paper]
        before, _, after, _ = timeline(self.programme, self.sources, [])
        self.assertEqual(before, [])
        self.assertEqual(after[-1][0], "2020-12-04")
        self.assertIn("date indexed", after[-1][3])

    def test_untrusted_and_undated_news(self):
        news = [dict(self.news, link="javascript:alert(1)"), dict(self.news, pub_date="")]
        self.assertFalse(timeline(self.programme, self.sources, news)[3])


if __name__ == "__main__":
    unittest.main()
