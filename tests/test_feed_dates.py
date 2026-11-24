"""Regression test: news feed must sort by real date, not by weekday name.

Guards the bug where HDBuzz RFC-822 dates ('Mon, 20 Jul 2026...') were sorted as
raw strings — which orders by weekday ('Mon' < 'Thu' < 'Tue'), so the homepage's
'latest news' showed a stale item. Run: python3 tests/test_feed_dates.py
"""

import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import build_site as bs  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_rfc822_sorts_chronologically():
    items = [
        {"pub_date": "Tue, 30 Jun 2026 17:27:12 +0000", "title": "older"},
        {"pub_date": "Mon, 20 Jul 2026 13:00:00 +0000", "title": "newest"},
        {"pub_date": "Thu, 09 Jul 2026 13:01:00 +0000", "title": "middle"},
    ]
    newest = sorted(items, key=bs._feed_dt, reverse=True)[0]
    check("newest item wins (not weekday-string sort)", newest["title"] == "newest")


def test_paper_and_iso_formats_parse():
    check("'2026 Jul' parses", bs._feed_dt({"pub_date": "2026 Jul"}) != datetime.min)
    check("ISO parses", bs._feed_dt({"pub_date": "2026-07-20T13:00:00"}) != datetime.min)
    items = [
        {"pub_date": "Mon, 20 Jul 2026 13:00:00 +0000", "title": "older"},
        {"pub_date": "2026-07-21T08:00:00+00:00", "title": "newest"},
    ]
    check("offset ISO sorts with RFC", sorted(items, key=bs._feed_dt, reverse=True)[0]["title"] == "newest")
    check("offset ISO displays", bs._fmt_feed_date(items[1]) == "21 Jul 2026")


def test_undated_sinks_to_bottom():
    items = [{"pub_date": "", "title": "undated"},
             {"pub_date": "Mon, 20 Jul 2026 13:00:00 +0000", "title": "dated"}]
    check("undated sorts last", sorted(items, key=bs._feed_dt, reverse=True)[0]["title"] == "dated")


def test_friendly_format():
    out = bs._fmt_feed_date({"pub_date": "Mon, 20 Jul 2026 13:00:00 +0000"})
    check("clean date, no weekday", "Jul" in out and "Mon" not in out and "2026" in out)


if __name__ == "__main__":
    test_rfc822_sorts_chronologically()
    test_paper_and_iso_formats_parse()
    test_undated_sinks_to_bottom()
    test_friendly_format()
    print("\nAll feed-date tests passed.")
