"""Where the tracked HD trials actually run, read from the registry.

The page used to say US, UK and EU, which is where the regulatory news is but
not where the trials are. These tests use fixture payloads, never the network,
and then check the shipped file holds together.

Run with: python3 tests/test_trial_geography.py
"""

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import build_programmes
import trial_geography


def study(countries, status="RECRUITING"):
    return {"protocolSection": {
        "statusModule": {"overallStatus": status},
        "contactsLocationsModule": {
            "locations": [{"country": c} for c in countries]},
    }}


class SummaryTests(unittest.TestCase):
    def test_sites_are_counted_per_country(self):
        out = trial_geography.summarise(
            "NCT00000001", study(["United States", "United States", "Japan"]))
        self.assertEqual(out["countries"], {"Japan": 1, "United States": 2})
        self.assertEqual(out["site_count"], 3)

    def test_a_closed_trial_is_not_open_to_join(self):
        self.assertFalse(trial_geography.summarise(
            "NCT00000001", study(["Canada"], "COMPLETED"))["recruiting"])

    def test_a_trial_not_yet_recruiting_still_counts_as_joinable_later(self):
        self.assertTrue(trial_geography.summarise(
            "NCT00000001", study(["Canada"], "NOT_YET_RECRUITING"))["recruiting"])

    def test_a_record_with_no_sites_does_not_crash(self):
        out = trial_geography.summarise("NCT00000001", {"protocolSection": {}})
        self.assertEqual(out["countries"], {})
        self.assertEqual(out["status"], "")


class RegionTests(unittest.TestCase):
    def test_major_countries_land_in_the_right_region(self):
        for country, region in [
            ("United States", "north_america"), ("Canada", "north_america"),
            ("United Kingdom", "europe"), ("Germany", "europe"),
            ("Japan", "asia_pacific"), ("China", "asia_pacific"),
            ("Australia", "asia_pacific"), ("India", "asia_pacific"),
            ("Brazil", "latin_america"), ("Israel", "middle_east_africa"),
        ]:
            self.assertEqual(trial_geography.region_of(country), region, country)

    def test_an_unknown_country_is_visible_rather_than_dropped(self):
        self.assertEqual(trial_geography.region_of("Atlantis"), "elsewhere")


class CollectTests(unittest.TestCase):
    class FakeSession:
        headers: dict = {}

        def __init__(self, studies):
            self.studies = studies
            self.calls = 0

        def get(self, url, timeout=None):
            self.calls += 1
            nct = url.split("/studies/")[1].split("?")[0]
            if nct not in self.studies:
                raise RuntimeError("gone")
            body = self.studies[nct]
            return type("R", (), {"json": lambda self_: body,
                                  "raise_for_status": lambda self_: None})()

    PAIRS = [("alpha", "NCT00000001"), ("alpha", "NCT00000002"),
             ("beta", "NCT00000001")]

    def collect(self, studies):
        self.session = self.FakeSession(studies)
        return trial_geography.collect(session=self.session, pairs=self.PAIRS)

    def test_countries_roll_up_from_trials_to_programmes(self):
        out = self.collect({
            "NCT00000001": study(["United States", "Japan"]),
            "NCT00000002": study(["Canada"], "COMPLETED")})
        self.assertEqual(sorted(out["programmes"]["alpha"]["countries"]),
                         ["Canada", "Japan", "United States"])
        self.assertEqual(sorted(out["programmes"]["beta"]["countries"]),
                         ["Japan", "United States"])

    def test_a_country_only_reachable_through_a_closed_trial_is_not_open(self):
        out = self.collect({
            "NCT00000001": study(["United States"]),
            "NCT00000002": study(["Canada"], "COMPLETED")})
        self.assertEqual(out["programmes"]["alpha"]["open_to_join"],
                         ["United States"])
        self.assertEqual(out["world"]["Canada"]["open"], [])

    def test_a_trial_shared_by_two_programmes_is_fetched_once(self):
        self.collect({"NCT00000001": study(["United States"]),
                      "NCT00000002": study(["Canada"])})
        self.assertEqual(self.session.calls, 2)

    def test_one_dead_record_does_not_lose_the_others(self):
        out = self.collect({"NCT00000001": study(["United States"])})
        self.assertEqual(out["errors"], ["NCT00000002: RuntimeError"])
        self.assertIn("United States", out["world"])


class ShippedDataTests(unittest.TestCase):
    GEO = json.loads((ROOT / "data" / "trial_geography.json").read_text())

    def test_every_country_has_a_region_and_a_programme(self):
        for country, entry in self.GEO["world"].items():
            self.assertTrue(entry["region"], country)
            self.assertTrue(entry["programmes"], country)

    def test_the_tracker_reaches_well_beyond_the_us_uk_and_eu(self):
        countries = set(self.GEO["world"])
        for expected in ("United States", "United Kingdom", "Canada",
                         "Australia", "Japan", "China", "Brazil"):
            self.assertIn(expected, countries)
        self.assertGreater(len(countries), 25)

    def test_every_trial_we_track_was_either_read_or_reported_as_an_error(self):
        wanted = {nct for _, nct in trial_geography.trial_ids()}
        read = set(self.GEO["trials"])
        failed = {e.split(":")[0] for e in self.GEO["errors"]}
        self.assertEqual(wanted - read - failed, set())


class PageTests(unittest.TestCase):
    GEO = json.loads((ROOT / "data" / "trial_geography.json").read_text())

    def test_the_page_lists_countries_outside_the_us_uk_and_eu(self):
        markup = (ROOT / "programmes.html").read_text()
        for country in ("Canada", "Australia", "Japan", "China", "Brazil"):
            self.assertIn(country, markup)

    def test_the_page_says_where_the_country_list_came_from(self):
        markup = build_programmes.world_map(self.GEO)
        self.assertIn("at least one site", markup)
        self.assertIn("lag", markup)

    def test_no_geography_file_means_no_section_rather_than_a_broken_one(self):
        self.assertEqual(build_programmes.world_map({}), "")
        self.assertEqual(build_programmes.countries_row({"id": "nope"},
                                                        self.GEO), "")


if __name__ == "__main__":
    unittest.main(verbosity=2)
