#!/usr/bin/env python3
"""Where in the world each tracked HD programme is actually running.

The programme tracker said US, UK and EU, which is where the regulatory news
is but not where the trials are. This reads the real site list out of the
ClinicalTrials.gov registry for every trial named in
``data/programme_status.json`` and writes the countries per trial, so the page
can say which countries a person could take part in rather than guessing.

Registry data only. No model, no key, so this belongs on the Jetson with the
other fetching.

Run:  python3 src/trial_geography.py            # write data/trial_geography.json
      python3 src/trial_geography.py --check    # fail if the saved file is stale
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
PROGRAMMES = ROOT / "data" / "programme_status.json"
OUTPUT = ROOT / "data" / "trial_geography.json"

STUDY = "https://clinicaltrials.gov/api/v2/studies/{nct}?format=json"
TIMEOUT = 30
NCT_RE = re.compile(r"^NCT\d{8}$")

# Regions, so a reader sees shape rather than an alphabetical wall of names.
# A country the registry returns that is not listed here lands in "Elsewhere",
# which is visible on the page rather than silently dropped.
REGIONS = [
    ("north_america", "North America", ["United States", "Canada", "Mexico"]),
    ("europe", "Europe and the UK", [
        "United Kingdom", "Ireland", "France", "Germany", "Italy", "Spain",
        "Portugal", "Netherlands", "Belgium", "Luxembourg", "Austria",
        "Switzerland", "Denmark", "Sweden", "Norway", "Finland", "Iceland",
        "Poland", "Czechia", "Czech Republic", "Slovakia", "Hungary",
        "Romania", "Bulgaria", "Greece", "Croatia", "Slovenia", "Serbia",
        "Estonia", "Latvia", "Lithuania", "Cyprus", "Malta", "Ukraine",
        "Turkey", "Georgia", "Russia"]),
    ("asia_pacific", "Asia Pacific", [
        "Australia", "New Zealand", "Japan", "China", "South Korea",
        "Korea, Republic of", "Taiwan", "India", "Singapore", "Hong Kong",
        "Thailand", "Malaysia", "Philippines", "Indonesia", "Vietnam"]),
    ("latin_america", "Latin America", [
        "Argentina", "Brazil", "Chile", "Colombia", "Peru", "Uruguay",
        "Costa Rica", "Panama", "Ecuador"]),
    ("middle_east_africa", "Middle East and Africa", [
        "Israel", "Saudi Arabia", "United Arab Emirates", "Egypt",
        "South Africa", "Qatar", "Kuwait", "Lebanon", "Jordan", "Morocco",
        "Tunisia", "Nigeria", "Kenya"]),
]

COUNTRY_REGION = {c: key for key, _, countries in REGIONS for c in countries}
REGION_LABELS = {key: label for key, label, _ in REGIONS}
REGION_LABELS["elsewhere"] = "Elsewhere"


def region_of(country: str) -> str:
    return COUNTRY_REGION.get(country, "elsewhere")


def trial_ids() -> list[tuple[str, str]]:
    """Every (programme id, NCT) pair we track, in page order."""
    data = json.loads(PROGRAMMES.read_text())
    pairs = []
    for prog in data["programmes"]:
        for trial in prog.get("trials", []):
            nct = trial.get("nct")
            if nct and NCT_RE.match(nct):
                pairs.append((prog["id"], nct))
    return pairs


def fetch_study(nct: str, session: requests.Session) -> dict:
    response = session.get(STUDY.format(nct=nct), timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def summarise(nct: str, study: dict) -> dict:
    protocol = study.get("protocolSection") or {}
    locations = ((protocol.get("contactsLocationsModule") or {})
                 .get("locations") or [])
    countries: dict[str, int] = {}
    for site in locations:
        country = site.get("country")
        if country:
            countries[country] = countries.get(country, 0) + 1
    status = (protocol.get("statusModule") or {}).get("overallStatus", "")
    return {
        "nct": nct,
        "status": status,
        "recruiting": status in {"RECRUITING", "ENROLLING_BY_INVITATION",
                                 "NOT_YET_RECRUITING"},
        "site_count": len(locations),
        "countries": dict(sorted(countries.items())),
    }


def collect(session: requests.Session | None = None,
            pairs: list[tuple[str, str]] | None = None) -> dict:
    own = session is None
    session = session or requests.Session()
    if own:
        session.headers["User-Agent"] = "hd-research-hub/1.0"
    pairs = trial_ids() if pairs is None else pairs

    trials: dict[str, dict] = {}
    by_programme: dict[str, list[str]] = {}
    errors: list[str] = []
    for programme, nct in pairs:
        by_programme.setdefault(programme, []).append(nct)
        if nct in trials:
            continue
        try:
            trials[nct] = summarise(nct, fetch_study(nct, session))
        except Exception as exc:  # one dead record must not lose the rest
            errors.append(f"{nct}: {type(exc).__name__}")

    # Roll the trial-level country lists up to programmes and to the world.
    programmes: dict[str, dict] = {}
    world: dict[str, dict] = {}
    for programme, ncts in by_programme.items():
        countries: dict[str, int] = {}
        open_countries: set[str] = set()
        for nct in ncts:
            trial = trials.get(nct)
            if not trial:
                continue
            for country, sites in trial["countries"].items():
                countries[country] = countries.get(country, 0) + sites
                if trial["recruiting"]:
                    open_countries.add(country)
        programmes[programme] = {
            "countries": dict(sorted(countries.items())),
            "open_to_join": sorted(open_countries),
            "trials": ncts,
        }
        for country in countries:
            entry = world.setdefault(country, {"programmes": [], "open": []})
            entry["programmes"].append(programme)
            if country in open_countries:
                entry["open"].append(programme)

    for country, entry in world.items():
        entry["region"] = region_of(country)
        entry["programmes"] = sorted(set(entry["programmes"]))
        entry["open"] = sorted(set(entry["open"]))

    return {
        "source": "ClinicalTrials.gov API v2, study records",
        "note": ("Counted from the site list on each trial's registry record. "
                 "A country appears when at least one site there is listed. "
                 "Registry site lists can lag what a sponsor has actually "
                 "opened, so treat this as a guide and check the record."),
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "regions": [{"id": k, "label": l} for k, l, _ in REGIONS]
                   + [{"id": "elsewhere", "label": "Elsewhere"}],
        "errors": errors,
        "trials": dict(sorted(trials.items())),
        "programmes": dict(sorted(programmes.items())),
        "world": dict(sorted(world.items())),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="fail if the saved country lists are stale")
    args = ap.parse_args()

    fresh = collect()
    for error in fresh["errors"]:
        print(f"  {error}", file=sys.stderr)

    if args.check:
        if not OUTPUT.exists():
            print("data/trial_geography.json is missing.", file=sys.stderr)
            return 1
        saved = json.loads(OUTPUT.read_text())
        # Compare the facts, not the timestamp.
        if saved.get("world") != fresh["world"]:
            print("Trial countries have changed. Run src/trial_geography.py.",
                  file=sys.stderr)
            return 1
        print("Trial countries are up to date.")
        return 0

    if fresh["errors"] and not fresh["trials"]:
        print("Every registry call failed. Keeping the saved file.",
              file=sys.stderr)
        return 1

    OUTPUT.write_text(json.dumps(fresh, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} "
          f"({len(fresh['trials'])} trials, {len(fresh['world'])} countries)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
