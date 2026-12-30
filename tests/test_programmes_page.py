"""The programme tracker page is generated from data/programme_status.json.

It carries three kinds of information the hub did not have before: how each
drug reaches the brain, what each regulator has done with it, and how the US,
UK and EU have diverged. These tests guard the parts that matter: every
programme renders, every claim keeps a source, text is escaped, and the
checked-in page matches the data.

Run with: python3 tests/test_programmes_page.py
"""

import json
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_programmes


DATA = json.loads((ROOT / "data" / "programme_status.json").read_text())

PROBE = {
    "generated": "2026-12-27",
    "route_groups": [
        {"id": "pill", "label": "A pill that crosses in", "accent": "#047857",
         "accent_soft": "#D1FAE5", "how": "Swallowed.", "why": "Easiest route.",
         "cost": "Small molecules only."},
        {"id": "blocked", "label": "Route is the blocker", "accent": "#9F1239",
         "accent_soft": "#FFE4E6", "how": "No way in.", "why": "Delivery.",
         "cost": "Needs a shuttle."},
    ],
    "programmes": [
        {
            "id": "probe-a", "name": "Probe A", "generic": None,
            "company": "<script>alert(1)</script>", "modality": "Oral",
            "route": "pill", "route_detail": "A tablet.",
            "route_source": {"label": "Registry", "url": "https://clinicaltrials.gov/study/NCT00000001"},
            "stage": "Phase 3 recruiting", "stage_rank": 3, "stopped": False,
            "headline": "Furthest along.",
            "trials": [{"nct": "NCT00000001", "name": "Phase 3", "note": "Recruiting"}],
            "regions": {
                "us": {"state": "filed", "label": "Filed", "detail": "Submitted.",
                       "source": {"label": "Release", "url": "https://example.org/a"}},
                "uk": {"state": "trial", "label": "Sites open", "detail": "Open.",
                       "source": {"label": "Registry", "url": "https://example.org/b"}},
                "eu": {"state": "refused", "label": "Refused", "detail": "Negative opinion.",
                       "source": {"label": "EMA", "url": "https://example.org/c"}},
            },
            "update": {"date": "2026-12-20", "text": "Something happened.",
                       "url": "https://example.org/d", "source": "Press release"},
            "updates": [{"date": "2026-12-20", "text": "Something happened.",
                         "url": "https://example.org/d", "source": "Press release"}],
            "caveat": "External control, not a placebo arm.",
        },
        {
            "id": "probe-b", "name": "Probe B", "generic": "probe",
            "company": "Several", "modality": "Antibody",
            "route": "blocked", "route_detail": "No brain exposure.",
            "route_source": {"label": "Our review", "url": "experiment-13.html"},
            "stage": "Not testable", "stage_rank": 0, "stopped": False,
            "headline": "Blocked by delivery.",
            "trials": [],
            "regions": {
                "us": {"state": "blocked", "label": "Approved, not for HD", "detail": "No HD trial.",
                       "source": {"label": "Our review", "url": "experiment-13.html"}},
                "uk": {"state": "blocked", "label": "Approved, not for HD", "detail": "Same.",
                       "source": {"label": "Our review", "url": "experiment-13.html"}},
                "eu": {"state": "blocked", "label": "Approved, not for HD", "detail": "Same.",
                       "source": {"label": "Our review", "url": "experiment-13.html"}},
            },
            "update": {"date": "2026-12-27", "text": "Added as a route blocker.",
                       "url": "experiment-13.html", "source": "Experiment 13"},
            "updates": [{"date": "2026-12-27", "text": "Added as a route blocker.",
                         "url": "experiment-13.html", "source": "Experiment 13"}],
        },
        {
            "id": "probe-c", "name": "Probe C", "generic": None,
            "company": "Someone", "modality": "Oral",
            "route": "pill", "route_detail": "A tablet, no longer taken.",
            "route_source": {"label": "Registry", "url": "https://clinicaltrials.gov/study/NCT00000002"},
            "stage": "Stopped", "stage_rank": 3, "stopped": True,
            "headline": "The sponsor stopped it.",
            "trials": [],
            "regions": {
                "us": {"state": "stopped", "label": "Stopped", "detail": "Halted.",
                       "source": {"label": "Release", "url": "https://example.org/e"}},
                "uk": {"state": "stopped", "label": "Stopped", "detail": "Halted.",
                       "source": {"label": "Release", "url": "https://example.org/e"}},
                "eu": {"state": "stopped", "label": "Stopped", "detail": "Halted.",
                       "source": {"label": "Release", "url": "https://example.org/e"}},
            },
            "update": {"date": "2026-11-01", "text": "Development stopped.",
                       "url": "https://example.org/e", "source": "Press release"},
            "updates": [{"date": "2026-11-01", "text": "Development stopped.",
                         "url": "https://example.org/e", "source": "Press release"}],
        },
    ],
    "unverified": [{"claim": "Probe A holds Fast Track", "status": "Trade press only."}],
}


class RenderTests(unittest.TestCase):
    def setUp(self):
        self.markup = build_programmes.build(PROBE)

    def test_every_programme_renders_once(self):
        self.assertEqual(self.markup.count('<article class="prog'),
                         len(PROBE["programmes"]))
        for p in PROBE["programmes"]:
            self.assertIn(p["name"], self.markup)

    def test_each_programme_states_its_delivery_route(self):
        self.assertIn("How it gets in", self.markup)
        self.assertIn("A tablet.", self.markup)
        self.assertIn("No brain exposure.", self.markup)

    def test_all_three_regions_appear_for_each_programme(self):
        # Three region chips per programme.
        self.assertEqual(self.markup.count('class="rg-k"'),
                         3 * len(PROBE["programmes"]))
        self.assertIn("rg-filed", self.markup)
        self.assertIn("rg-bad", self.markup)

    def test_a_refusal_is_not_dressed_up_as_progress(self):
        self.assertIn("Refused", self.markup)
        self.assertIn("Negative opinion.", self.markup)

    def test_stopped_programmes_show_an_empty_ladder(self):
        stopped = self.markup.split('data-stage="Stopped"')[1]
        self.assertIn("Stage: Stopped", self.markup)
        self.assertNotIn('class="rung on"', stopped.split("</article>")[0])

    def test_a_route_blocked_programme_is_not_labelled_stopped(self):
        # No route to the brain is not the same thing as a halted programme,
        # so the blocked group gets its own label on the stage track.
        card = self.markup.split('data-route="blocked"')[1].split("</article>")[0]
        self.assertIn("No route in yet", card)
        self.assertNotIn("Stopped", card)
        self.assertNotIn('class="rung on"', card)

    def test_the_route_count_leaves_out_the_blocked_group(self):
        # One real route is in use here (pill). The blocked group is the
        # absence of a route, so it is counted and labelled separately.
        board = self.markup.split('class="board"')[1].split("</div></div>")[0]
        self.assertIn("Delivery routes in use", board)
        tile = board.split("Delivery routes in use")[0].split('<div class="tile">')[-1]
        self.assertIn(">1<", tile)
        self.assertIn("no route in yet", board)

    def test_untrusted_text_is_escaped(self):
        self.assertNotIn("<script>alert", self.markup)
        self.assertIn("&lt;script&gt;alert", self.markup)

    def test_external_links_open_safely(self):
        self.assertIn('rel="noopener noreferrer"', self.markup)
        # An internal page link must not carry a target.
        self.assertIn('href="experiment-13.html"', self.markup)

    def test_page_keeps_the_medical_disclaimer(self):
        self.assertIn("not medical advice", self.markup.lower())

    def test_unverified_claims_are_listed_as_unverified(self):
        self.assertIn("What we could not verify", self.markup)
        self.assertIn("Probe A holds Fast Track", self.markup)

    def test_countdown_is_left_to_the_browser(self):
        # Rendering a day count would make --check fail every day.
        self.assertIn('id="pdufa-countdown"', self.markup)

    def test_no_em_dashes(self):
        self.assertNotIn("\u2014", self.markup)
        self.assertNotIn("\u2013", self.markup)


class FreshnessTests(unittest.TestCase):
    """Freshness is measured against the data's own date, which the tests set."""

    def setUp(self):
        self.anchor = build_programmes.ANCHOR
        build_programmes.ANCHOR = date.today()

    def tearDown(self):
        build_programmes.ANCHOR = self.anchor

    def test_recent_dates_are_flagged_and_old_ones_are_not(self):
        self.assertTrue(build_programmes.fresh(str(date.today())))
        self.assertTrue(build_programmes.fresh(str(date.today() - timedelta(days=10))))
        self.assertFalse(build_programmes.fresh(str(date.today() - timedelta(days=200))))
        self.assertFalse(build_programmes.fresh("not a date"))

    def test_a_future_date_is_not_flagged_as_new(self):
        self.assertFalse(build_programmes.fresh(str(date.today() + timedelta(days=5))))

    def test_the_anchor_follows_the_data_file(self):
        build_programmes.render()
        data = json.loads((ROOT / "data" / "programme_status.json").read_text())
        self.assertEqual(str(build_programmes.ANCHOR), data["generated"])


class RealDataTests(unittest.TestCase):
    """The shipped data has to hold its own promises."""

    def test_every_programme_belongs_to_a_known_route_group(self):
        groups = {g["id"] for g in DATA["route_groups"]}
        for p in DATA["programmes"]:
            self.assertIn(p["route"], groups, p["name"])

    def test_every_programme_carries_a_route_and_a_source_for_it(self):
        for p in DATA["programmes"]:
            self.assertTrue(p.get("route_detail"), p["name"])
            self.assertTrue((p.get("route_source") or {}).get("url"), p["name"])

    def test_every_region_claim_carries_a_source(self):
        for p in DATA["programmes"]:
            for key in ("us", "uk", "eu"):
                entry = p["regions"][key]
                self.assertIn(entry["state"], build_programmes.REGION_TONES,
                              f"{p['name']} {key}")
                self.assertTrue((entry.get("source") or {}).get("url"),
                                f"{p['name']} {key}")

    def test_every_update_carries_a_date_and_a_link(self):
        for p in DATA["programmes"]:
            self.assertTrue(p.get("updates"), p["name"])
            for u in p["updates"]:
                date.fromisoformat(u["date"])
                self.assertTrue(u.get("url"), p["name"])
                self.assertTrue(u.get("source"), p["name"])

    def test_route_blocked_programmes_have_no_hd_trial(self):
        for p in DATA["programmes"]:
            if p["route"] == "blocked":
                self.assertEqual(p.get("trials"), [], p["name"])

    def test_no_programme_is_shown_as_approved(self):
        # Nothing is approved for HD modification yet. The top rung must stay
        # empty until a regulator actually says yes.
        for p in DATA["programmes"]:
            self.assertLess(p["stage_rank"], len(build_programmes.LADDER) - 1,
                            p["name"])

    def test_preclinical_is_not_confused_with_stopped(self):
        by_id = {p["id"]: p for p in DATA["programmes"]}
        self.assertEqual(by_id["lqt-23"]["stage_rank"], 0)
        self.assertFalse(by_id["lqt-23"]["stopped"])
        self.assertTrue(by_id["tominersen"]["stopped"])

    def test_route_blocked_is_not_confused_with_stopped(self):
        # `stopped` means a sponsor stopped the work. Having no way into the
        # brain is a different thing and must not borrow that flag.
        for p in DATA["programmes"]:
            if p["route"] == build_programmes.BLOCKED_ROUTE:
                self.assertFalse(p.get("stopped"), p["name"])

    def test_the_real_data_has_five_delivery_routes_plus_the_blocked_group(self):
        groups = {g["id"] for g in DATA["route_groups"]}
        self.assertIn(build_programmes.BLOCKED_ROUTE, groups)
        self.assertEqual(len(groups - {build_programmes.BLOCKED_ROUTE}), 5)

    def test_the_tracker_includes_the_filed_programme_and_a_stopped_one(self):
        states = {p["id"]: p["regions"]["us"]["state"] for p in DATA["programmes"]}
        self.assertEqual(states.get("amt-130"), "filed")
        self.assertEqual(states.get("tominersen"), "stopped")


class RoutineCheckTests(unittest.TestCase):
    """A registry check is not news and must not lead the feed."""

    def setUp(self):
        probe = json.loads(json.dumps(PROBE))
        probe["programmes"][0]["updates"][0]["kind"] = "check"
        probe["programmes"][0]["update"]["kind"] = "check"
        self.markup = build_programmes.build(probe)

    def test_a_checked_entry_stays_off_the_cross_programme_feed(self):
        feed = self.markup.split('class="feed"')[1].split("</ol>")[0]
        self.assertNotIn("Something happened.", feed)

    def test_a_checked_entry_still_shows_on_its_own_card(self):
        self.assertIn("Something happened.", self.markup)

    def test_a_checked_entry_carries_no_new_flag(self):
        card = self.markup.split('data-route="pill"')[1].split("</article>")[0]
        self.assertNotIn('class="new"', card)
        self.assertNotIn("newdot", card)


class CheckedInPageTests(unittest.TestCase):
    def test_checked_in_page_matches_the_data(self):
        self.assertEqual((ROOT / "programmes.html").read_text(),
                         build_programmes.render(),
                         "programmes.html is stale. Run: python3 scripts/build_programmes.py")

    def test_the_page_is_in_the_shared_nav(self):
        self.assertIn("programmes.html", (ROOT / "shared.js").read_text())
        self.assertIn("programmes.html", (ROOT / "index.html").read_text())
        self.assertIn("programmes.html", (ROOT / "src" / "build_site.py").read_text())


if __name__ == "__main__":
    unittest.main(verbosity=2)
