import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from build_claims import render, timeline
from refresh_claims import paper_record, record_status, papers
from unittest.mock import patch


class ClaimTests(unittest.TestCase):
    def setUp(self):
        self.programme = dict(programme="Test", company="Example", names=["ABC-123"],
                              origin="NCT00000001", trials=[])
        trial = dict(posted="2020-05-01", updated="2021-01-02",
                     status="NOT_YET_RECRUITING", title="ABC-123 <script>")
        paper = dict(pmid="1", date="2019-01-01", title="ABC-123 prior work",
                     kind="journal article", citations=3)
        self.sources = dict(checked="2025-01-01", trials={"NCT00000001": trial},
                            papers={"NCT00000001": [paper, dict(paper, pmid="2",
                            date="2022-01-01", title="ABC123 Later work", kind="review")]})
        self.news = dict(title="ABC123 update", link="https://en.hdbuzz.net/1/",
                         pub_date="Fri, 02 Jun 2023 00:00:00 +0000")

    def test_chronology_and_repeat(self):
        before, origin, after, repeats = timeline(self.programme, self.sources,
            [self.news, self.news, dict(self.news, title="ABC1234", link="https://en.hdbuzz.net/2/")])
        self.assertEqual(before[0][1], "ABC-123 prior work")
        self.assertEqual(origin[0], "2020-05-01")
        self.assertEqual([e[3] for e in after], ["Journal review"])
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
        self.assertEqual(len(after), 4)

    def test_year_only_does_not_predate_origin(self):
        paper = paper_record(dict(pmid="99", title="ABC123 November review",
                                  firstPublicationDate="2020-01-01", firstIndexDate="2020-12-04"))
        self.sources["papers"]["NCT00000001"] = [paper]
        before, _, after, _ = timeline(self.programme, self.sources, [])
        self.assertEqual(before, [])
        self.assertEqual(after[-1][0], "2020-12-04")
        self.assertIn("date indexed", after[-1][3])

    def test_rank_and_exclude_unrelated_references(self):
        records = self.sources["papers"][self.programme["origin"]]
        records.extend(dict(records[0], pmid=str(i), citations=i, title="Abstract match",
                            abstract_match="ABC-123") for i in (5, 40, 11, 1))
        records.extend([dict(records[0], title="Unrelated", citations=999, kind="cited"),
                        dict(records[1], title="General review", abstract_match="ABC-123")])
        before, _, after, _ = timeline(self.programme, self.sources, [])
        self.assertEqual([e[4] for e in before], [f"PubMed · {n} citations" for n in (40, 11, 5)])
        self.assertEqual(len(after), 1)

    @patch("refresh_claims.fetch")
    def test_verify_abstract(self, fetch):
        paper = dict(pmid="12", title="Trial report", firstPublicationDate="2018-01-02")
        fetch.return_value = dict(hitCount=2, resultList=dict(result=[
            dict(paper, abstractText="Evidence for ABC-123."),
            dict(paper, pmid="13", abstractText="ABC-1234")]))
        result = papers(["ABC-123"])
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["abstract_match"], "ABC-123")

    def test_registry_history(self):
        trials = self.sources["trials"]
        key = self.programme["origin"]
        trial = trials[key]
        initial = record_status(trial, {})
        self.assertEqual(initial["changes"], [])
        active = record_status(dict(trial, status="RECRUITING", updated="2023-05-02"), initial)
        trials[key] = record_status(dict(active, updated="2024-01-02"), active)
        self.programme["trials"].append("NCT00000002")
        trials["NCT00000002"] = record_status(dict(trial, posted="2023-06-01"), {})
        after = timeline(self.programme, self.sources, [])[2]
        self.assertEqual([event[0] for event in after], ["2023-06-01", "2023-05-02", "2022-01-01"])
        self.assertIn("from not yet recruiting to recruiting", after[1][3])

    def test_announcement_cutoff_and_context(self):
        self.programme["announcements"] = [dict(date="2023-01-01", source="Company",
            title="Topline results", url="https://example.org/announcement")]
        before, _, after, _ = timeline(self.programme, self.sources, [])
        self.assertEqual(len(before), 2)
        self.assertFalse(after)
        html = render([self.programme], self.sources, dict(last_updated="2025-01-01", hdbuzz=[]))
        self.assertIn('class="announcements"', html)
        self.assertIn("Trial context", html)
        self.assertIn("Topline results", html)

    def test_untrusted_and_undated_news(self):
        news = [dict(self.news, link="javascript:alert(1)"), dict(self.news, pub_date="")]
        self.assertFalse(timeline(self.programme, self.sources, news)[3])


if __name__ == "__main__":
    unittest.main()
