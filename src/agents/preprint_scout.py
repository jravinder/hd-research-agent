"""Preprint Scout Agent — discovers new HD preprints from biorxiv + medrxiv.

Preprints land weeks before peer-reviewed papers do. This agent fills the gap
between cutting-edge HD science and the PubMed pipeline.

Queries the biorxiv + medrxiv public REST APIs, filters client-side for
HD-related keywords in title or abstract, dedupes against the existing corpus,
and saves new preprints to data/preprints.json.

Usage:
    python3 src/agents/preprint_scout.py
    python3 src/agents/preprint_scout.py --days 60
"""

import argparse
import json
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import requests

ROOT = Path(__file__).parent.parent.parent
DATA_DIR = ROOT / "data"
PREPRINTS_FILE = DATA_DIR / "preprints.json"
CORPUS_FILE = DATA_DIR / "corpus.json"

SERVERS = ("biorxiv", "medrxiv")
API_BASE = "https://api.biorxiv.org/details"

# HD-specific keywords. Long, unambiguous terms use substring match;
# short / ambiguous terms (HTT, CAG, mHTT, polyQ) use word-boundary regex to
# avoid false positives like "Togaram" matching "htt" or "cage" matching "cag".
HD_SUBSTRINGS = (
    "huntington",
    "huntingtin",
    "polyq",
    "poly-q",
)
HD_WORD_PATTERNS = (
    re.compile(r"\bHTT\b"),
    re.compile(r"\bmHTT\b", re.IGNORECASE),
    re.compile(r"\bCAG\b"),
    re.compile(r"\bCAG\s*repeats?\b", re.IGNORECASE),
)

REQUEST_TIMEOUT = 20  # seconds
RATE_LIMIT_SLEEP = 0.5  # polite ~2 req/sec — biorxiv API is tolerant
# biorxiv/medrxiv return ~30 records per page. A 90-day window can hold 20K+
# preprints, so we need a generous page bound. 1000 pages * 30 = 30K records,
# enough to cover any reasonable lookback. We stop early via `total`/`count`.
MAX_PAGES_PER_SERVER = 1000


def load_preprints():
    if PREPRINTS_FILE.exists():
        try:
            with open(PREPRINTS_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return {"preprints": {}, "last_run": None, "total_preprints": 0}


def save_preprints(state):
    PREPRINTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(PREPRINTS_FILE, "w") as f:
        json.dump(state, f, indent=2, default=str)


def load_corpus_titles():
    """Return a set of lowercase titles from the existing paper corpus, for dedupe."""
    titles = set()
    if not CORPUS_FILE.exists():
        return titles
    try:
        with open(CORPUS_FILE) as f:
            corpus = json.load(f)
        for paper in (corpus.get("papers") or {}).values():
            t = (paper.get("title") or "").strip().lower()
            if t:
                titles.add(t)
    except Exception:
        pass
    return titles


def is_hd_relevant(title, abstract):
    blob = f"{title or ''} {abstract or ''}"
    blob_lower = blob.lower()
    if any(kw in blob_lower for kw in HD_SUBSTRINGS):
        return True
    # Case-sensitive word-boundary checks against the original-cased text
    # to keep "HTT" and "CAG" from matching common words.
    return any(p.search(blob) for p in HD_WORD_PATTERNS)


def fetch_server_window(server, start_date, end_date):
    """Page through one server's API for a date range. Yields preprint dicts.

    biorxiv/medrxiv API:
        GET https://api.biorxiv.org/details/{server}/{start}/{end}/{cursor}
    Response: { "collection": [...], "messages": [{"count": N, "total": T, ...}] }
    Each page returns up to 100 records. Increment cursor by 100 until exhausted.
    """
    cursor = 0
    pages = 0
    while pages < MAX_PAGES_PER_SERVER:
        url = f"{API_BASE}/{server}/{start_date}/{end_date}/{cursor}"
        try:
            resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        except requests.exceptions.RequestException as e:
            print(f"    {server} network error: {e}")
            return
        if resp.status_code >= 400:
            print(f"    {server} HTTP {resp.status_code} — stopping")
            return
        try:
            payload = resp.json()
        except ValueError:
            print(f"    {server} returned non-JSON — stopping")
            return

        collection = payload.get("collection") or []
        if not collection:
            return

        for rec in collection:
            yield rec

        # Determine if we've reached the end
        messages = payload.get("messages") or []
        msg = messages[0] if messages else {}
        # API reports `count` for this page and `total` for the full window
        try:
            total = int(msg.get("total", 0))
        except (TypeError, ValueError):
            total = 0
        cursor += len(collection)
        pages += 1
        if total and cursor >= total:
            return
        # API returns ~30 records per page. Use the actual page size (count)
        # to decide whether to keep paging.
        try:
            page_count = int(msg.get("count", len(collection)))
        except (TypeError, ValueError):
            page_count = len(collection)
        if page_count == 0:
            return
        time.sleep(RATE_LIMIT_SLEEP)


def normalize_record(rec, server):
    """Coerce a biorxiv/medrxiv record into our preprint schema."""
    doi = (rec.get("doi") or "").strip()
    title = (rec.get("title") or "").strip()
    abstract = (rec.get("abstract") or "").strip()
    authors = (rec.get("authors") or "").strip()
    posted_date = (rec.get("date") or "").strip()
    category = (rec.get("category") or "").strip()
    try:
        version = max(1, int(rec.get("version") or 1))
    except (TypeError, ValueError):
        version = 1
    url = f"https://www.{server}.org/content/{doi}v{version}" if doi else ""
    return {
        "doi": doi,
        "title": title,
        "authors": authors,
        "abstract": abstract[:1200],
        "posted_date": posted_date,
        "server": server,
        "category": category,
        "version": version,
        "url": url,
        "ingested_at": datetime.now().isoformat(),
    }


def run(days=30):
    state = load_preprints()
    seen_keys = set(state["preprints"].keys())
    corpus_titles = load_corpus_titles()

    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=days)
    start_s = start_date.isoformat()
    end_s = end_date.isoformat()

    print(f"\n{'='*50}")
    print(f"Preprint Scout Agent — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"Window: {start_s} -> {end_s} ({days} days)")
    print(f"Existing preprints: {len(seen_keys)}")
    print(f"{'='*50}\n")

    counts = {"biorxiv": 0, "medrxiv": 0}
    seen_titles_run = {t for t in corpus_titles}
    seen_titles_run.update(
        (p.get("title") or "").strip().lower() for p in state["preprints"].values()
    )

    network_ok = False

    for server in SERVERS:
        print(f"  Querying {server} ...")
        server_new = 0
        seen_any = False
        try:
            for rec in fetch_server_window(server, start_s, end_s):
                seen_any = True
                pre = normalize_record(rec, server)
                title_key = pre["title"].lower()
                if not pre["doi"] and not title_key:
                    continue
                if not is_hd_relevant(pre["title"], pre["abstract"]):
                    continue
                key = pre["doi"] or title_key
                if key in seen_keys:
                    old = state["preprints"][key]
                    if pre["version"] > int(old.get("version") or 1):
                        pre["ingested_at"] = old.get("ingested_at", pre["ingested_at"])
                        state["preprints"][key] = pre
                    continue
                if title_key and title_key in seen_titles_run:
                    continue

                state["preprints"][key] = pre
                seen_keys.add(key)
                if title_key:
                    seen_titles_run.add(title_key)
                counts[server] += 1
                server_new += 1
                print(f"    + [{server}] {pre['title'][:80]}")
        except Exception as e:
            print(f"    {server} unexpected error: {e}")
        if seen_any:
            network_ok = True
        print(f"    {server}: {server_new} new HD preprints")
        time.sleep(RATE_LIMIT_SLEEP)

    state["last_run"] = datetime.now().isoformat()
    state["total_preprints"] = len(state["preprints"])
    save_preprints(state)

    new_total = counts["biorxiv"] + counts["medrxiv"]
    print(
        f"\nPreprint scout: {new_total} new HD preprints from biorxiv "
        f"({counts['biorxiv']}) and medrxiv ({counts['medrxiv']}). "
        f"Posted in last {days} days."
    )
    if not network_ok:
        print(
            "  Note: no records returned from either server — likely a network "
            "or API issue. Empty/unchanged preprints.json written."
        )
    return new_total, counts, network_ok


def main():
    parser = argparse.ArgumentParser(description="HD Preprint Scout (biorxiv + medrxiv)")
    parser.add_argument("--days", type=int, default=30, help="Lookback window in days (default 30)")
    args = parser.parse_args()
    run(days=args.days)


if __name__ == "__main__":
    main()
