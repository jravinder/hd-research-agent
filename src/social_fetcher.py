#!/usr/bin/env python3
"""Pull recent posts from Huntington's disease organisations on Bluesky.

Why Bluesky and not X. X removed free read access, so pulling posts from there
needs a paid API key and a billing relationship. Bluesky's public AppView at
public.api.bsky.app serves account feeds with no key and no cost.

Why named accounts and not a search. Bluesky returns 403 for post search
without a login (checked 2026-12-27). Account feeds are open. To follow another
organisation, add its handle to ``ACCOUNTS``.

This job needs no model, only network and a little parsing, so it belongs on
the Jetson rather than the Mac.

Everything written here was typed by a stranger. Treat it as data:

* post text is cleaned of control characters and truncated
* no link inside a post is ever rendered, only the canonical post URL
* the author handle is recorded exactly as the API returned it
* the renderer escapes every field

Run:  python3 src/social_fetcher.py                 # write data/bluesky_feed.json
      python3 src/social_fetcher.py --limit 40      # keep more posts
      python3 src/social_fetcher.py --dry-run       # print, write nothing
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "data" / "bluesky_feed.json"

API = "https://public.api.bsky.app/xrpc/app.bsky.feed.getAuthorFeed"
POST_URL = "https://bsky.app/profile/{handle}/post/{rkey}"
TIMEOUT = 25
USER_AGENT = "hd-research-hub/1.0 (open source HD research site)"

# Organisations that post about HD research. This is an editorial choice, so
# keep it to organisations and not private individuals. Some of these post
# rarely; they cost one request each and appear when they do post. On 2026-12-27
# no active national HD organisation was found on Bluesky for Canada, Australia,
# New Zealand, Japan, China, India, South Korea or Latin America.
ACCOUNTS = [
    "hdbuzzfeed.bsky.social",      # HDBuzz, international
    "hdyofeed.bsky.social",        # HD Youth Organization, international
    "hdfcures.bsky.social",        # Huntington's Disease Foundation, US
    "hdsanational.bsky.social",    # HD Society of America, US
    "hda.org.uk",                  # HD Association, England and Wales
    "hdai-ie.bsky.social",         # HD Association of Ireland
    "ehdn-news.bsky.social",       # European HD Network newsletter
    "socialhdlancos.bsky.social",  # European HD Network language coordinators
]

# A post has to look like it is actually about the disease before it is kept.
RELEVANT = re.compile(
    r"huntington|huntingtin|\bHTT\b|\bHD\b|CAG repeat|AMT-?130|tominersen|"
    r"votoplam|PTC518|pridopidine|SKY-?0515|brezosiran|somatic expansion|"
    r"MSH3|PMS1|enroll-?hd|hdbuzz|\bCHDI\b",
    re.I)

# Charities fundraise, and that is their business, but a page about research
# should not read as an appeal. A post asking for money is dropped even when
# it mentions the disease.
FUNDRAISING = re.compile(
    r"givingtuesday|giving tuesday|your gift|donate|donation|"
    r"every \$\d|matching gift|match your|fundrais|\bgala\b|raffle|"
    r"bridge campaign|giving day|\bpledge\b|chip in",
    re.I)

# And it has to not look like the other things "HD" means.
NOISE = re.compile(
    r"\b(1080p|4k|hd ?wallpaper|hd ?stream|hd ?quality|full hd|hd video|"
    r"huntington beach|huntington bank|huntington park|huntington station|"
    r"huntington ingalls|marshall thundering herd)\b",
    re.I)

MAX_TEXT = 420


def clean(text: str) -> str:
    """Strip anything that could break out of a text node or a log line."""
    text = unicodedata.normalize("NFC", text or "")
    text = "".join(ch for ch in text
                   if ch == "\n" or not unicodedata.category(ch).startswith("C"))
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) > MAX_TEXT:
        text = text[:MAX_TEXT].rsplit(" ", 1)[0] + "..."
    return text


def rkey(uri: str) -> str | None:
    """The post id at the end of an at:// URI."""
    match = re.search(r"/app\.bsky\.feed\.post/([A-Za-z0-9]+)$", uri or "")
    return match.group(1) if match else None


def keep(text: str) -> bool:
    return (bool(text) and bool(RELEVANT.search(text))
            and not NOISE.search(text) and not FUNDRAISING.search(text))


def author_posts(account: str, limit: int, session: requests.Session) -> list[dict]:
    """The account's own posts. Reposts carry a ``reason`` and are left out."""
    response = session.get(API, params={"actor": account, "limit": limit,
                                        "filter": "posts_no_replies"},
                           timeout=TIMEOUT)
    response.raise_for_status()
    return [item["post"] for item in response.json().get("feed", [])
            if "reason" not in item]


def normalise(post: dict) -> dict | None:
    record = post.get("record") or {}
    author = post.get("author") or {}
    handle = author.get("handle")
    key = rkey(post.get("uri", ""))
    text = clean(record.get("text", ""))
    created = record.get("createdAt") or post.get("indexedAt") or ""
    if not (handle and key and keep(text)):
        return None
    return {
        "id": f"{handle}/{key}",
        "handle": handle,
        "author": clean(author.get("displayName") or handle)[:80],
        "text": text,
        "created_at": created[:19],
        "url": POST_URL.format(handle=handle, rkey=key),
        "likes": int(post.get("likeCount") or 0),
        "reposts": int(post.get("repostCount") or 0),
    }


def fetch_posts(limit: int = 25, days: int = 45,
                session: requests.Session | None = None) -> dict:
    """Collect recent, relevant posts. Never raises on a single account failing."""
    own = session is None
    session = session or requests.Session()
    if own:
        session.headers["User-Agent"] = USER_AGENT
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)

    found: dict[str, dict] = {}
    errors: list[str] = []
    for account in ACCOUNTS:
        try:
            raw = author_posts(account, min(limit * 2, 100), session)
        except Exception as exc:  # a dead account must not lose the others
            errors.append(f"{account}: {type(exc).__name__}")
            continue
        for post in raw:
            entry = normalise(post)
            if not entry:
                continue
            try:
                when = datetime.fromisoformat(
                    entry["created_at"]).replace(tzinfo=timezone.utc)
            except ValueError:
                continue
            if when < cutoff:
                continue
            found.setdefault(entry["id"], entry)

    posts = sorted(found.values(), key=lambda p: p["created_at"], reverse=True)
    return {
        "source": "Bluesky public API, public.api.bsky.app",
        "why_not_x": ("X removed free read access, so pulling posts from there "
                      "needs a paid API key. Bluesky account feeds are free "
                      "and need no key."),
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window_days": days,
        "accounts": ACCOUNTS,
        "errors": errors,
        "posts": posts[:limit],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=25, help="posts to keep")
    ap.add_argument("--days", type=int, default=45, help="how far back to look")
    ap.add_argument("--dry-run", action="store_true", help="print, write nothing")
    args = ap.parse_args()

    feed = fetch_posts(limit=args.limit, days=args.days)
    for error in feed["errors"]:
        print(f"  account failed: {error}", file=sys.stderr)

    if args.dry_run:
        print(json.dumps(feed, indent=2)[:4000])
        return 0

    if not feed["posts"]:
        # A bad network day must not blank the page. Keep what we had, and fail
        # so the run log shows it.
        print("No posts returned. Any previous feed is kept.", file=sys.stderr)
        return 1

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(feed, indent=2, ensure_ascii=False) + "\n")
    print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(feed['posts'])} posts)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
