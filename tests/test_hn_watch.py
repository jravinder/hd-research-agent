import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import hn_watch


class WatchTests(unittest.TestCase):
    story = dict(objectID="123", title="Huntington’s disease research", points=50, created_at_i=100)

    def test_overlap_and_closed_issues(self):
        issues = list(hn_watch.watch([self.story, self.story], [], 100))
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["labels"], ["hn-watch"])
        self.assertIn("item?id=123", issues[0]["body"])
        self.assertIn("50 points", issues[0]["body"])
        self.assertEqual(list(hn_watch.watch([self.story], [dict(issues[0], state="closed")], 100)), [])

    def test_filter(self):
        hits = [dict(self.story, **fields) for fields in
                (dict(points=49), dict(created_at_i=99), dict(title="Huntington Beach"))]
        self.assertFalse(list(hn_watch.watch(hits, [], 100)))

    @patch("hn_watch.github")
    def test_all_issue_pages(self, github):
        github.side_effect = [[{}] * 100, [dict(body="<!-- hn-watch:123 -->")]]
        self.assertFalse(list(hn_watch.watch([self.story], hn_watch.pages("issues?state=all"), 100)))
        self.assertEqual(github.call_count, 2)


if __name__ == "__main__":
    unittest.main()
