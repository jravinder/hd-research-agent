"""The Bluesky feed is written by strangers, so it is treated as hostile data.

These tests use fixture payloads, never the network, so they pass on a machine
with no internet and they do not depend on what anyone happens to be posting.

Run with: python3 tests/test_social_feed.py
"""

import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import build_programmes
import social_fetcher


def post(text, handle="example.bsky.social", key="abc123", days_ago=1,
         display="Example Person"):
    when = (datetime.now(timezone.utc) - timedelta(days=days_ago))
    return {
        "uri": f"at://did:plc:xyz/app.bsky.feed.post/{key}",
        "author": {"handle": handle, "displayName": display},
        "record": {"text": text, "createdAt": when.strftime("%Y-%m-%dT%H:%M:%SZ")},
        "likeCount": 3,
        "repostCount": 1,
    }


class RelevanceTests(unittest.TestCase):
    def test_real_hd_posts_are_kept(self):
        for text in [
            "New AMT-130 three year data in The Lancet Neurology",
            "Our paper on somatic CAG repeat expansion is out",
            "Huntington's disease trial update from EHDN",
            "MSH3 is still the most interesting modifier in HD",
        ]:
            self.assertTrue(social_fetcher.keep(text), text)

    def test_the_other_meanings_of_hd_are_dropped(self):
        for text in [
            "Streaming in full HD tonight",
            "Sunset at Huntington Beach",
            "Huntington Bank opened a new branch",
            "4k and hd wallpaper pack",
        ]:
            self.assertFalse(social_fetcher.keep(text), text)

    def test_fundraising_appeals_are_dropped(self):
        # Charities fundraise, which is their business, but a page about
        # research should not read as an appeal.
        for text in [
            "This GivingTuesday, help HDBuzz keep HD research news free",
            "For every $1 you give to Huntington's disease research, $3 more",
            "Meet our HD postdoctoral fellow. Donate to fund more like her.",
            "Your gift moves Huntington's disease research forward",
        ]:
            self.assertFalse(social_fetcher.keep(text), text)

    def test_research_news_that_merely_mentions_funding_is_kept(self):
        self.assertTrue(social_fetcher.keep(
            "Latus Bio got FDA clearance to test LTS-201, a Huntington's "
            "disease gene therapy, with funding from its series A"))

    def test_the_shipped_feed_holds_no_appeal(self):
        feed = json.loads((ROOT / "data" / "bluesky_feed.json").read_text())
        for entry in feed["posts"]:
            self.assertTrue(social_fetcher.keep(entry["text"]), entry["text"][:60])

    def test_an_empty_post_is_dropped(self):
        self.assertFalse(social_fetcher.keep(""))


class CleaningTests(unittest.TestCase):
    def test_control_characters_are_stripped(self):
        out = social_fetcher.clean("Huntington\u0000 disease\u202e news")
        self.assertNotIn("\u0000", out)
        self.assertNotIn("\u202e", out)

    def test_long_posts_are_truncated(self):
        out = social_fetcher.clean("huntingtin " * 200)
        self.assertLessEqual(len(out), social_fetcher.MAX_TEXT + 4)
        self.assertTrue(out.endswith("..."))

    def test_newlines_survive_but_runs_collapse(self):
        self.assertEqual(social_fetcher.clean("a\n\n\n\nb"), "a\n\nb")


class NormaliseTests(unittest.TestCase):
    def test_a_post_becomes_a_canonical_url(self):
        entry = social_fetcher.normalise(
            post("AMT-130 results look real", handle="ed.bsky.social",
                 key="3kabc"))
        self.assertEqual(entry["url"],
                         "https://bsky.app/profile/ed.bsky.social/post/3kabc")
        self.assertEqual(entry["handle"], "ed.bsky.social")

    def test_a_post_without_a_usable_id_is_dropped(self):
        broken = post("Huntington's disease")
        broken["uri"] = "at://did:plc:xyz/app.bsky.feed.like/abc"
        self.assertIsNone(social_fetcher.normalise(broken))

    def test_an_irrelevant_post_is_dropped(self):
        self.assertIsNone(social_fetcher.normalise(post("full HD stream")))


class FetchTests(unittest.TestCase):
    class FakeSession:
        """Stands in for requests.Session. One account fails on purpose."""

        headers: dict = {}

        def __init__(self, payloads):
            self.payloads = payloads
            self.calls = []

        def get(self, url, params=None, timeout=None):
            self.calls.append(params["actor"])
            if params["actor"] not in self.payloads:
                raise RuntimeError("boom")
            body = {"feed": [item if "post" in item else {"post": item}
                             for item in self.payloads[params["actor"]]]}
            return type("R", (), {"json": lambda self_: body,
                                  "raise_for_status": lambda self_: None})()

    def test_one_failing_account_does_not_lose_the_others(self):
        good = social_fetcher.ACCOUNTS[0]
        session = self.FakeSession({good: [post("AMT-130 data published")]})
        feed = social_fetcher.fetch_posts(session=session)
        self.assertEqual(len(feed["posts"]), 1)
        self.assertEqual(len(feed["errors"]), len(social_fetcher.ACCOUNTS) - 1)

    def test_the_same_post_found_twice_appears_once(self):
        a, b = social_fetcher.ACCOUNTS[0], social_fetcher.ACCOUNTS[1]
        same = post("Huntington's disease trial news", key="dup")
        session = self.FakeSession({a: [same], b: [same]})
        feed = social_fetcher.fetch_posts(session=session)
        self.assertEqual(len(feed["posts"]), 1)

    def test_reposts_are_left_out(self):
        a = social_fetcher.ACCOUNTS[0]
        repost = {"post": post("Huntington's disease"), "reason": {"by": {}}}
        session = self.FakeSession({a: [repost]})
        self.assertEqual(social_fetcher.fetch_posts(session=session)["posts"], [])

    def test_old_posts_fall_outside_the_window(self):
        a = social_fetcher.ACCOUNTS[0]
        session = self.FakeSession({a: [post("huntingtin lowering", days_ago=400)]})
        self.assertEqual(social_fetcher.fetch_posts(session=session)["posts"], [])

    def test_the_feed_records_where_it_came_from(self):
        a = social_fetcher.ACCOUNTS[0]
        session = self.FakeSession({a: [post("Huntington's disease")]})
        feed = social_fetcher.fetch_posts(session=session)
        self.assertIn("Bluesky", feed["source"])
        self.assertIn("free read access", feed["why_not_x"])


class RenderTests(unittest.TestCase):
    FEED = {
        "fetched_at": "2026-12-27T10:00:00Z",
        "posts": [{
            "handle": "evil.bsky.social",
            "author": '<img src=x onerror=alert(1)>',
            "text": 'Huntington news <script>alert("x")</script> http://spam.example',
            "created_at": "2026-12-26T09:00:00",
            "url": "https://bsky.app/profile/evil.bsky.social/post/abc",
        }],
    }

    def test_post_text_is_escaped(self):
        markup = build_programmes.social(self.FEED)
        self.assertNotIn("<script>alert", markup)
        self.assertIn("&lt;script&gt;", markup)
        # The attribute survives as inert text, but never inside a real tag.
        self.assertNotIn("<img", markup)
        self.assertIn("&lt;img src=x onerror=alert(1)&gt;", markup)

    def test_links_inside_a_post_are_not_turned_into_links(self):
        markup = build_programmes.social(self.FEED)
        self.assertNotIn('href="http://spam.example"', markup)

    def test_the_post_link_is_marked_untrusted(self):
        markup = build_programmes.social(self.FEED)
        self.assertIn('rel="noopener noreferrer nofollow ugc"', markup)

    def test_the_section_says_these_are_not_our_words(self):
        markup = build_programmes.social(self.FEED)
        self.assertIn("we do not endorse them", markup)
        self.assertIn("Bluesky", markup)

    def test_no_feed_means_no_section_rather_than_an_empty_one(self):
        self.assertEqual(build_programmes.social(None), "")
        self.assertEqual(build_programmes.social({"posts": []}), "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
