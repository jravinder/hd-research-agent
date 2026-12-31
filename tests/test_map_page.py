"""The hub map must agree with the records it is drawn from."""

import copy
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_map  # noqa: E402


class MapPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = build_map.load()
        cls.page = build_map.build(cls.data)

    def test_checked_in_page_matches_the_data(self):
        self.assertEqual((ROOT / "map.html").read_text(), self.page,
                         "map.html is stale. Run: python3 scripts/build_map.py")

    def test_every_programme_is_on_the_diagram_and_the_phone_list(self):
        status, geo = self.data["programmes"], self.data["geography"]
        for view in (build_map.diagram(status, geo), build_map.phone_list(status, geo)):
            for prog in status["programmes"]:
                self.assertIn(f'>{build_map.esc(prog["name"].split(" (")[0])}<', view)

    def test_stopped_and_blocked_programmes_end_in_a_cross_not_a_dot(self):
        status = self.data["programmes"]
        svg = build_map.diagram(status, self.data["geography"])
        stopped = sum(bool(p.get("stopped")) or p["route"] == "blocked"
                      for p in status["programmes"])
        self.assertEqual(svg.count("stroke-dasharray"), stopped)
        self.assertEqual(svg.count("<circle"), len(status["programmes"]) - stopped)

    def test_idea_labels_add_up_to_every_idea(self):
        counts = [int(n) for n in re.findall(r"<b>(\d+)</b>", build_map.idea_bar(self.data))]
        self.assertEqual(sum(counts), len(self.data["ideas"]))

    def test_local_links_exist(self):
        for href in re.findall(r'href="([\w-]+\.html)(?:#([\w-]+))?"', self.page):
            target = ROOT / href[0]
            self.assertTrue(target.exists(), href[0])
            if href[1]:
                self.assertIn(f'id="{href[1]}"', target.read_text())

    def test_record_text_is_escaped(self):
        data = copy.deepcopy(self.data)
        data["programmes"]["programmes"][0]["name"] = "<script>x</script>"
        self.assertNotIn("<script>x", build_map.build(data))

    def test_wording_rules(self):
        self.assertNotIn("\u2014", self.page)
        self.assertIn("not medical advice", self.page)


if __name__ == "__main__":
    unittest.main()
