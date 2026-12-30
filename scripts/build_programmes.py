#!/usr/bin/env python3
"""Generate programmes.html from data/programme_status.json.

The hub already tracked papers, trials and our own drug idea scores. What a
reader could not see was how a drug would actually reach the brain, where each
programme stands with regulators, and how the US, UK and EU have diverged.
This page carries those three kinds of information, grouped by delivery route.

Run:  python3 scripts/build_programmes.py          # write programmes.html
      python3 scripts/build_programmes.py --check  # fail if the file is stale
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "programme_status.json"
GEOGRAPHY = ROOT / "data" / "trial_geography.json"
SOCIAL = ROOT / "data" / "bluesky_feed.json"
OUTPUT = ROOT / "programmes.html"

# The decision every other date on this page is measured against.
PDUFA = date(2027, 5, 1)
PDUFA_SOURCE = "https://www.neurologylive.com/view/fda-grants-priority-review-to-huntington-disease-gene-therapy-bla"

# How far a programme has travelled. The track is drawn with these rungs, so a
# reader can compare two programmes without reading a word.
LADDER = ["Preclinical", "Phase 1", "Phase 2", "Phase 3", "Filed", "Approved"]

# The route groups are five real ways into the brain plus one group for targets
# that have no way in at all. That last group is the absence of a route, so it
# is never counted as one, and a programme in it is not a halted programme:
# `stopped` stays a separate flag, reserved for a programme a sponsor actually
# stopped, and the blocked group gets its own label on the stage track.
BLOCKED_ROUTE = "blocked"
BLOCKED_LABEL = "No route in yet"

# Region chip colouring. Plain words, one tone each.
REGION_TONES = {
    "filed": ("filed", "Filed"),
    "trial": ("trial", "In trials"),
    "preclinical": ("pre", "Preclinical"),
    "refused": ("bad", "Refused"),
    "stopped": ("off", "Stopped"),
    "blocked": ("bad", "Blocked"),
    "none": ("off", "No sites"),
    "unknown": ("off", "Unknown"),
}

REGION_NAMES = [("us", "United States", "US"), ("uk", "United Kingdom", "UK"),
                ("eu", "European Union", "EU")]


def esc(value) -> str:
    return html.escape(str(value or ""), quote=True)


def day(value: str) -> str:
    try:
        return date.fromisoformat(value).strftime("%-d %b %Y")
    except ValueError:
        return value


# The New flag is measured against the data file's own generated date, not against
# today. Anchored to today, the checked-in page went stale by the clock rather than
# by a change, and the staleness check failed the morning after any build.
ANCHOR = date.today()


def fresh(value: str, within: int = 45) -> bool:
    """True when a dated update landed recently enough, as of the data's own date."""
    try:
        when = date.fromisoformat(value)
    except ValueError:
        return False
    return 0 <= (ANCHOR - when).days <= within


def link(source: dict | None) -> str:
    if not source:
        return ""
    url, label = source.get("url", ""), source.get("label", "Source")
    if not url:
        return f'<span class="src">{esc(label)}</span>'
    external = url.startswith("http")
    attrs = ' target="_blank" rel="noopener noreferrer"' if external else ""
    arrow = '<span class="ext">&#8599;</span>' if external else ""
    return f'<a class="src" href="{esc(url)}"{attrs}>{esc(label)}{arrow}</a>'


def track(rank: int, accent: str, stopped: bool, blocked: bool = False) -> str:
    """The stage ladder, drawn as rungs that fill up to where a drug has got.

    A stopped programme and a route-blocked one both show an empty ladder, but
    they are not the same thing, so they do not share a label.
    """
    rungs = []
    for i, name in enumerate(LADDER):
        on = (not stopped) and (not blocked) and i <= rank
        cls = "rung on" if on else "rung"
        style = f' style="--c:{esc(accent)}"' if on else ""
        rungs.append(f'<span class="{cls}"{style} title="{esc(name)}"></span>')
    if stopped:
        label = "Stopped"
    elif blocked:
        label = BLOCKED_LABEL
    else:
        label = LADDER[min(rank, len(LADDER) - 1)]
    return (f'<div class="track" aria-label="Stage: {esc(label)}">'
            + "".join(rungs) + f'<b class="track-label">{esc(label)}</b></div>')


def regions(prog: dict) -> str:
    out = []
    for key, full, short in REGION_NAMES:
        entry = prog.get("regions", {}).get(key) or {}
        tone, _ = REGION_TONES.get(entry.get("state", "unknown"),
                                   REGION_TONES["unknown"])
        out.append(
            f'<div class="rg rg-{tone}">'
            f'<b class="rg-k">{esc(short)}</b>'
            f'<span class="rg-v">{esc(entry.get("label", "Unknown"))}</span>'
            f'<span class="rg-d">{esc(entry.get("detail", ""))} {link(entry.get("source"))}</span>'
            f'<span class="rg-full">{esc(full)}</span>'
            "</div>")
    return '<div class="rgs">' + "".join(out) + "</div>"


def countries_row(prog: dict, geo: dict) -> str:
    """The real country list from the registry, grouped by region."""
    entry = (geo.get("programmes") or {}).get(prog["id"]) or {}
    countries = entry.get("countries") or {}
    if not countries:
        return ""
    open_now = set(entry.get("open_to_join") or [])
    labels = {r["id"]: r["label"] for r in geo.get("regions", [])}
    by_region: dict[str, list[str]] = {}
    for country in countries:
        by_region.setdefault(region_of(country, geo), []).append(country)

    blocks = []
    for region in [r["id"] for r in geo.get("regions", [])]:
        names = sorted(by_region.get(region, []))
        if not names:
            continue
        chips = "".join(
            f'<span class="cty{" open" if n in open_now else ""}">{esc(n)}'
            f'<b>{countries[n]}</b></span>' for n in names)
        blocks.append(f'<div class="cty-r"><span class="cty-rl">'
                      f'{esc(labels.get(region, region))}</span>{chips}</div>')

    note = (f"{len(open_now)} of {len(countries)} "
            f"{'country has' if len(countries) == 1 else 'countries have'} a site still "
            "taking part" if open_now else
            "No country has a site still taking part")
    heading = "Where you could take part" if open_now else "Where trials ran"
    noun = "country" if len(countries) == 1 else "countries"
    return (f'<div class="rowlab">{heading} '
            f'<span class="rowlab-n">{len(countries)} {noun}</span></div>'
            f'<div class="ctys">{"".join(blocks)}</div>'
            f'<p class="cty-note">{esc(note)}. The number after each country '
            f'is how many sites the registry lists there, and a filled chip '
            f'means at least one trial there is still open.</p>')


def region_of(country: str, geo: dict) -> str:
    return ((geo.get("world") or {}).get(country) or {}).get("region", "elsewhere")


def world_map(geo: dict) -> str:
    """Every country with an HD trial site, across all tracked programmes."""
    world = geo.get("world") or {}
    if not world:
        return ""
    labels = {r["id"]: r["label"] for r in geo.get("regions", [])}
    by_region: dict[str, list[str]] = {}
    for country, entry in world.items():
        by_region.setdefault(entry.get("region", "elsewhere"), []).append(country)
    most = max((len(e["programmes"]) for e in world.values()), default=1)

    blocks = []
    for region in [r["id"] for r in geo.get("regions", [])]:
        names = sorted(by_region.get(region, []),
                       key=lambda n: (-len(world[n]["programmes"]), n))
        if not names:
            continue
        rows = "".join(
            f'<li{" class=open" if world[n]["open"] else ""}>'
            f'<span class="w-n">{esc(n)}</span>'
            f'<span class="w-bar"><i style="width:'
            f'{round(100 * len(world[n]["programmes"]) / most)}%"></i></span>'
            f'<span class="w-v">{len(world[n]["programmes"])}</span>'
            f'<span class="w-o">{len(world[n]["open"])} open</span></li>'
            for n in names)
        blocks.append(f'<div class="w-r"><h3>{esc(labels.get(region, region))}'
                      f'<b>{len(names)}</b></h3><ul>{rows}</ul></div>')
    countries_open = sum(1 for e in world.values() if e["open"])
    return (f'<p class="caution">Counted from the site list on every trial '
            f'record we track: {len(world)} countries have at least one site, '
            f'and {countries_open} of them have a trial still open. The bar is '
            f'how many of the tracked programmes run there. Registry site '
            f'lists can lag what a sponsor has opened, so check the record '
            f'before acting on this.</p>'
            f'<div class="world">{"".join(blocks)}</div>')


def trials(prog: dict) -> str:
    rows = []
    for t in prog.get("trials", []):
        nct = t.get("nct")
        name = esc(t.get("name", ""))
        if nct:
            href = f"https://clinicaltrials.gov/study/{esc(nct)}"
            head = (f'<a href="{href}" target="_blank" rel="noopener noreferrer">'
                    f'{esc(nct)}<span class="ext">&#8599;</span></a> {name}')
        else:
            head = name
        rows.append(f'<li><span class="t-head">{head}</span>'
                    f'<span class="t-note">{esc(t.get("note", ""))}</span></li>')
    if not rows:
        return '<p class="no-trials">No registered trial yet.</p>'
    return '<ul class="trials">' + "".join(rows) + "</ul>"


def updates(prog: dict) -> str:
    rows = []
    for u in prog.get("updates", []):
        flag = ('<i class="new">New</i>'
                if fresh(u.get("date", "")) and u.get("kind") != "check"
                else '<i class="noflag"></i>')
        rows.append(
            f'<li><time datetime="{esc(u.get("date", ""))}">{esc(day(u.get("date", "")))}</time>'
            f'{flag}<span>{esc(u.get("text", ""))} '
            f'{link({"label": u.get("source", "Source"), "url": u.get("url", "")})}</span></li>')
    return '<ol class="ups">' + "".join(rows) + "</ol>"


def card(prog: dict, group: dict, geo: dict) -> str:
    accent = group.get("accent", "#333")
    stopped = bool(prog.get("stopped"))
    blocked = group.get("id") == BLOCKED_ROUTE
    latest = prog.get("update") or {}
    new = fresh(latest.get("date", "")) and latest.get("kind") != "check"
    generic = prog.get("generic")
    sub = f'<span class="generic">{esc(generic)}</span>' if generic else ""
    return f"""
<article class="prog{' is-stopped' if stopped else ''}" style="--c:{esc(accent)};--cs:{esc(group.get('accent_soft', '#eee'))}" data-route="{esc(prog['route'])}" data-stage="{esc(prog.get('stage', ''))}">
  <header class="prog-head">
    <div class="prog-id">
      <h3>{esc(prog['name'])}{' <i class="newdot" title="Updated in the last six weeks"></i>' if new else ''}</h3>
      {sub}
      <p class="co">{esc(prog['company'])}</p>
    </div>
    {track(prog.get('stage_rank', 0), accent, stopped, blocked)}
  </header>
  <p class="headline">{esc(prog.get('headline', ''))}</p>
  <div class="rowlab">How it gets in</div>
  <p class="route">{esc(prog.get('route_detail', ''))} {link(prog.get('route_source'))}</p>
  <div class="rowlab">What the regulators have done</div>
  {regions(prog)}
  {countries_row(prog, geo)}
  <div class="rowlab">Trials</div>
  {trials(prog)}
  <div class="rowlab">What changed</div>
  {updates(prog)}
  {f'<p class="where"><b>On the ground.</b> {esc(prog["where"])} {link(prog.get("where_source"))}</p>' if prog.get('where') else ''}
  {f'<p class="caveat"><b>Read it carefully.</b> {esc(prog["caveat"])}</p>' if prog.get('caveat') else ''}
  <p class="modality">{esc(prog.get('modality', ''))}</p>
</article>"""


def group_block(group: dict, progs: list[dict], geo: dict) -> str:
    accent = group.get("accent", "#333")
    newest = max((p.get("update", {}).get("date", "") for p in progs), default="")
    return f"""
<section class="grp" id="route-{esc(group['id'])}" style="--c:{esc(accent)};--cs:{esc(group.get('accent_soft', '#eee'))}">
  <div class="grp-bar">
    <span class="grp-n">{len(progs):02d}</span>
    <div class="grp-t">
      <h2>{esc(group['label'])}</h2>
      <p>{esc(group.get('how', ''))}</p>
    </div>
  </div>
  <div class="grp-why">
    <p><b>Why this route.</b> {esc(group.get('why', ''))}</p>
    <p><b>What it costs.</b> {esc(group.get('cost', ''))}</p>
    {f'<p class="grp-last">Newest update in this group: <b>{esc(day(newest))}</b></p>' if newest else ''}
  </div>
  <div class="grp-progs">{''.join(card(p, group, geo) for p in progs)}</div>
</section>"""


def scoreboard(data: dict, geo: dict) -> str:
    progs = data["programmes"]
    in_trials = sum(1 for p in progs if p.get("trials"))
    filed = sum(1 for p in progs
                if any((p.get("regions", {}).get(k) or {}).get("state") == "filed"
                       for k in ("us", "uk", "eu")))
    # The blocked group is the absence of a route, so it is not counted as one.
    routes = len({p["route"] for p in progs} - {BLOCKED_ROUTE})
    blocked = sum(1 for p in progs if p["route"] == BLOCKED_ROUTE)
    route_note = "Surgery, spinal fluid, pill, vein, cells"
    if blocked:
        route_note += (f". One more group is listed with no route in yet: "
                       f"{blocked} {'entry' if blocked == 1 else 'entries'}")
    tiles = [
        ("Programmes tracked", f"{len(progs)}", "Grouped by how the drug reaches the brain", ""),
        ("With a registered trial", f"{in_trials}", "The rest are preclinical or route-blocked", ""),
        ("Filed with a regulator", f"{filed}", "AMT-130 only, in the US and the UK", ""),
        ("Days to the FDA decision", "&mdash;", "Target action date 1 May 2027 for AMT-130",
         ' id="pdufa-countdown"'),
        ("Delivery routes in use", f"{routes}", route_note, ""),
        ("Countries with a trial", f"{len(geo.get('world') or {})}",
         "Counted from the site list on every trial record we track", ""),
    ]
    cells = "".join(
        f'<div class="tile"><b{attr}>{v if attr else esc(v)}</b>'
        f'<span class="tile-k">{esc(k)}</span>'
        f'<span class="tile-d">{esc(d)}</span></div>'
        for k, v, d, attr in tiles)
    return f'<div class="board">{cells}</div>'


def legend(data: dict) -> str:
    chips = "".join(
        f'<a class="chip" href="#route-{esc(g["id"])}" style="--c:{esc(g["accent"])}">'
        f'<i></i>{esc(g["label"])}'
        f'<b>{sum(1 for p in data["programmes"] if p["route"] == g["id"])}</b></a>'
        for g in data["route_groups"])
    return f'<div class="legend" role="navigation" aria-label="Jump to a delivery route">{chips}</div>'


def recent(data: dict, limit: int = 8) -> str:
    rows = []
    for p in data["programmes"]:
        accent = next((g["accent"] for g in data["route_groups"]
                       if g["id"] == p["route"]), "#333")
        for u in p.get("updates", []):
            if u.get("kind") == "check":
                continue  # a routine registry check is not news
            rows.append((u.get("date", ""), p["name"], accent, u))
    rows.sort(key=lambda r: r[0], reverse=True)
    out = []
    for when, name, accent, u in rows[:limit]:
        flag = ('<i class="new">New</i>' if fresh(when)
                else '<i class="noflag"></i>')  # feed excludes routine checks
        out.append(
            f'<li style="--c:{esc(accent)}">'
            f'<time datetime="{esc(when)}">{esc(day(when))}</time>'
            f'<b>{esc(name)}</b>{flag}'
            f'<span>{esc(u.get("text", ""))} '
            f'{link({"label": u.get("source", "Source"), "url": u.get("url", "")})}</span></li>')
    return '<ol class="feed">' + "".join(out) + "</ol>"


def social(feed: dict | None) -> str:
    """Posts from Bluesky. Written by strangers, so every field is escaped and
    only the canonical post URL is ever linked, never a link inside a post."""
    posts = (feed or {}).get("posts") or []
    if not posts:
        return ""
    rows = []
    for post in posts[:12]:
        when = (post.get("created_at") or "")[:10]
        flag = '<i class="new">New</i>' if fresh(when, 7) else '<i class="noflag"></i>'
        rows.append(
            f'<li><time datetime="{esc(when)}">{esc(day(when))}</time>{flag}'
            f'<span><b>{esc(post.get("author", ""))}</b> '
            f'<span class="handle">@{esc(post.get("handle", ""))}</span><br>'
            f'{esc(post.get("text", ""))} '
            f'<a class="src" href="{esc(post.get("url", ""))}" target="_blank" '
            f'rel="noopener noreferrer nofollow ugc">Open the post'
            f'<span class="ext">&#8599;</span></a></span></li>')
    fetched = (feed or {}).get("fetched_at", "")[:10]
    return f"""
<h2 class="sect">What HD organisations are posting</h2>
<p class="caution">Recent Bluesky posts from Huntington's disease organisations, last refreshed {esc(day(fetched))}. These are their posts, not ours. We do not check them and we do not endorse them. Treat anything here as a pointer, not a finding, and follow the link before you believe it.</p>
<ol class="social">{''.join(rows)}</ol>"""


def unverified(data: dict) -> str:
    rows = "".join(
        f'<li><b>{esc(item["claim"])}</b><span>{esc(item["status"])}</span></li>'
        for item in data.get("unverified", []))
    return f'<ul class="unver">{rows}</ul>'


COUNTDOWN_JS = """<script>
// Filled in by the browser so the checked-in page does not go stale each day.
(function () {
  var el = document.getElementById('pdufa-countdown');
  if (!el) return;
  var target = Date.UTC(2027, 4, 1);
  var now = new Date();
  var today = Date.UTC(now.getUTCFullYear(), now.getUTCMonth(), now.getUTCDate());
  var days = Math.round((target - today) / 86400000);
  el.textContent = days > 0 ? String(days) : 'Due';
})();
</script>"""

STYLE = """
:root {
  --ink: #15151a; --ink-2: #33333b; --ink-3: #55555f; --muted: #7a7a84;
  --rule: #e7e7e3; --paper: #ffffff; --accent: #8a1c1c;
  --disp: 'IBM Plex Sans', Inter, system-ui, sans-serif;
  --micro: 'IBM Plex Mono', ui-monospace, SFMono-Regular, monospace;
}
body.prg { background: var(--paper); color: var(--ink); font-family: var(--disp); font-size: 18px; line-height: 1.6; }
body.prg .wrap { max-width: 1040px; margin: 0 auto; padding: 0 22px 90px; }
body.prg header[data-universal-nav], body.prg > header, body.prg nav.sticky { background: #fff !important; box-shadow: none !important; border-bottom: 1px solid var(--rule); backdrop-filter: none !important; }
body.prg header a.text-amber-700, body.prg nav a.text-amber-700 { color: var(--ink) !important; }
body.prg header a.bg-amber-500, body.prg nav a.bg-amber-500 { background: var(--ink) !important; border-radius: 6px; }
body.prg header .bg-amber-50, body.prg nav .bg-amber-50 { background: #fff !important; }
body.prg header .border-amber-200, body.prg nav .border-amber-200 { border-color: var(--rule) !important; }
body.prg header .text-amber-800, body.prg nav .text-amber-800, body.prg header .text-amber-600, body.prg nav .text-amber-600 { color: var(--ink-3) !important; }

body.prg .kicker { font: 600 12px var(--micro); letter-spacing: .17em; text-transform: uppercase; color: var(--accent); margin: 46px 0 12px; }
body.prg h1 { font: 600 clamp(38px, 6.2vw, 62px)/1.04 var(--disp); letter-spacing: -.03em; margin: 0 0 20px; }
body.prg .lead { font: 400 clamp(19px, 2.2vw, 22px)/1.5 var(--disp); max-width: 34em; margin: 0 0 18px; }
body.prg .caution { font-size: 15px; color: var(--ink-3); max-width: 46em; margin: 0 0 26px; }

/* Scoreboard. Big numerals, colour-banded, the way a broadcast graphic reads. */
body.prg .board { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 2px; background: var(--rule); border: 1px solid var(--rule); margin: 0 0 14px; }
body.prg .tile { background: #fff; padding: 16px 16px 14px; }
body.prg .tile b { display: block; font: 600 clamp(30px, 4.4vw, 42px)/1 var(--micro); letter-spacing: -.03em; color: var(--ink); }
body.prg .tile-k { display: block; font: 600 11px var(--micro); letter-spacing: .13em; text-transform: uppercase; color: var(--accent); margin: 9px 0 5px; }
body.prg .tile-d { display: block; font-size: 13px; line-height: 1.4; color: var(--muted); }

body.prg .legend { display: flex; flex-wrap: wrap; gap: 8px; margin: 0 0 34px; }
body.prg .chip { display: inline-flex; align-items: center; gap: 9px; border: 1px solid var(--rule); border-left: 4px solid var(--c); padding: 7px 12px; font: 500 14px var(--disp); color: var(--ink-2); text-decoration: none; background: #fff; }
body.prg .chip:hover { border-color: var(--c); color: var(--ink); }
body.prg .chip i { display: none; }
body.prg .chip b { font: 600 12px var(--micro); color: var(--c); }

body.prg h2.sect { font: 600 12px var(--micro) !important; letter-spacing: .17em; text-transform: uppercase; color: var(--muted); margin: 54px 0 18px; padding-top: 22px; border-top: 1px solid var(--rule); }

/* Group band */
body.prg .grp { margin: 0 0 10px; scroll-margin-top: 80px; }
body.prg .grp-bar { display: flex; gap: 18px; align-items: flex-start; background: var(--c); color: #fff; padding: 18px 20px; }
body.prg .grp-n { font: 600 clamp(30px, 4vw, 40px)/1 var(--micro); letter-spacing: -.03em; opacity: .55; }
body.prg .grp-t h2 { font: 600 clamp(21px, 2.6vw, 27px)/1.15 var(--disp) !important; letter-spacing: -.02em; margin: 0 0 6px; color: #fff; }
body.prg .grp-t p { margin: 0; font-size: 15px; line-height: 1.5; color: rgba(255,255,255,.88); max-width: 60ch; }
body.prg .grp-why { background: var(--cs); padding: 14px 20px; font-size: 15px; color: var(--ink-2); }
body.prg .grp-why p { margin: 0 0 6px; max-width: 72ch; }
body.prg .grp-why p:last-child { margin: 0; }
body.prg .grp-why b { font: 600 11px var(--micro); letter-spacing: .1em; text-transform: uppercase; }
body.prg .grp-last { font: 500 13px var(--micro) !important; color: var(--ink-3); }

body.prg .grp-progs { display: grid; gap: 0; }
body.prg .prog { border: 1px solid var(--rule); border-top: none; border-left: 4px solid var(--c); padding: 20px 20px 18px; }
body.prg .prog.is-stopped { background: #fbfbfa; }
body.prg .prog-head { display: flex; flex-wrap: wrap; gap: 14px 24px; justify-content: space-between; align-items: flex-start; }
body.prg .prog h3 { font: 600 22px/1.2 var(--disp) !important; letter-spacing: -.02em; margin: 0; color: var(--ink); }
body.prg .newdot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: var(--c); vertical-align: 3px; margin-left: 6px; }
body.prg .generic { font: 400 14px var(--micro); color: var(--muted); }
body.prg .co { margin: 4px 0 0; font-size: 15px; color: var(--ink-3); }
body.prg .headline { margin: 12px 0 2px; font-size: 17px; color: var(--ink-2); max-width: 62ch; }
body.prg .modality { margin: 14px 0 0; font-size: 14px; color: var(--muted); border-top: 1px dotted var(--rule); padding-top: 10px; }

/* Stage ladder */
body.prg .track { display: flex; align-items: center; gap: 4px; }
body.prg .rung { width: 18px; height: 9px; background: #ececea; }
body.prg .rung.on { background: var(--c); }
body.prg .track-label { font: 600 11px var(--micro); letter-spacing: .11em; text-transform: uppercase; color: var(--ink-2); margin-left: 8px; }

body.prg .rowlab { font: 600 11px var(--micro); letter-spacing: .14em; text-transform: uppercase; color: var(--muted); margin: 16px 0 7px; }
body.prg .route { margin: 0; font-size: 16px; color: var(--ink-2); max-width: 70ch; }

/* Region chips */
body.prg .rgs { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 8px; }
body.prg .rg { border: 1px solid var(--rule); border-top: 3px solid var(--rule); padding: 9px 11px 10px; }
body.prg .rg-k { font: 600 12px var(--micro); letter-spacing: .14em; color: var(--ink); }
body.prg .rg-full { display: none; }
body.prg .rg-v { display: block; font: 600 14px var(--disp); margin: 3px 0 4px; }
body.prg .rg-d { display: block; font-size: 13px; line-height: 1.45; color: var(--ink-3); }
body.prg .rg-filed { border-top-color: #047857; background: #f2fbf6; }
body.prg .rg-filed .rg-v { color: #046146; }
body.prg .rg-trial { border-top-color: #1D4ED8; background: #f4f7ff; }
body.prg .rg-trial .rg-v { color: #1b45b8; }
body.prg .rg-pre { border-top-color: #B45309; background: #fffaf2; }
body.prg .rg-pre .rg-v { color: #96450a; }
body.prg .rg-bad { border-top-color: #9F1239; background: #fff5f6; }
body.prg .rg-bad .rg-v { color: #8d1033; }
body.prg .rg-off { border-top-color: #c9c9c4; background: #fafaf9; }
body.prg .rg-off .rg-v { color: var(--ink-3); }

/* Country chips. A filled chip means a trial there is still open. */
body.prg .rowlab-n { font: 500 11px var(--micro); color: var(--c); margin-left: 8px; letter-spacing: 0; text-transform: none; }
body.prg .ctys { display: grid; gap: 7px; }
body.prg .cty-r { display: flex; flex-wrap: wrap; gap: 5px; align-items: baseline; }
body.prg .cty-rl { font: 600 10px var(--micro); letter-spacing: .12em; text-transform: uppercase; color: var(--muted); width: 100%; }
body.prg .cty { display: inline-flex; align-items: baseline; gap: 5px; border: 1px solid var(--rule); padding: 3px 8px; font-size: 13px; color: var(--ink-3); }
body.prg .cty b { font: 600 11px var(--micro); color: var(--muted); }
body.prg .cty.open { border-color: var(--c); background: var(--cs); color: var(--ink); }
body.prg .cty.open b { color: var(--c); }
body.prg .cty-note { margin: 8px 0 0; font-size: 13px; color: var(--muted); max-width: 72ch; }

/* The world view: one bar per country, grouped by region. */
body.prg .world { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 26px 34px; }
body.prg .world .w-r h3 { font: 600 12px var(--micro) !important; letter-spacing: .14em; text-transform: uppercase; color: var(--accent); margin: 0 0 9px; padding-bottom: 7px; border-bottom: 1px solid var(--rule); display: flex; justify-content: space-between; }
body.prg .world .w-r h3 b { color: var(--muted); }
body.prg .world ul { list-style: none; margin: 0; padding: 0; }
body.prg .world li { display: grid; grid-template-columns: 1fr 78px 26px 58px; gap: 9px; align-items: center; padding: 4px 0; font-size: 14px; color: var(--ink-3); }
body.prg .world li.open .w-n { color: var(--ink); font-weight: 500; }
body.prg .world .w-bar { background: #eeeeec; height: 7px; }
body.prg .world .w-bar i { display: block; height: 7px; background: #c9c9c4; }
body.prg .world li.open .w-bar i { background: #2563A8; }
body.prg .world .w-v { font: 600 12px var(--micro); color: var(--ink-2); text-align: right; }
body.prg .world .w-o { font: 500 11px var(--micro); color: var(--muted); }
body.prg .world li.open .w-o { color: #2563A8; }

body.prg .trials { list-style: none; margin: 0; padding: 0; }
body.prg .trials li { padding: 5px 0; border-bottom: 1px dotted var(--rule); font-size: 15px; }
body.prg .trials li:last-child { border-bottom: none; }
body.prg .t-head { font: 500 14px var(--micro); }
body.prg .t-head a { color: var(--c); text-decoration: none; border-bottom: 1px solid currentColor; }
body.prg .t-note { display: block; font-size: 14px; color: var(--ink-3); margin-top: 2px; }
body.prg .no-trials { margin: 0; font-size: 15px; color: var(--muted); }

body.prg .ups { list-style: none; margin: 0; padding: 0; }
body.prg .ups li { display: grid; grid-template-columns: 104px 52px auto; gap: 4px 12px; padding: 7px 0; border-bottom: 1px dotted var(--rule); font-size: 15px; align-items: baseline; }
body.prg .ups li:last-child { border-bottom: none; }
body.prg .ups time, body.prg .feed time { font: 500 13px var(--micro); color: var(--ink-3); white-space: nowrap; }
body.prg .ups span, body.prg .feed span { color: var(--ink-2); line-height: 1.5; }
body.prg .new { justify-self: start; align-self: center; font: 600 10px var(--micro); letter-spacing: .12em; text-transform: uppercase; background: var(--c); color: #fff; padding: 2px 6px; font-style: normal; margin-left: 0; }

body.prg .where, body.prg .caveat { margin: 14px 0 0; font-size: 15px; line-height: 1.5; color: var(--ink-2); padding: 10px 13px; background: #fafaf8; border-left: 2px solid var(--c); max-width: 76ch; }
body.prg .caveat { background: #fff8f8; border-left-color: #9F1239; }
body.prg .where b, body.prg .caveat b { font: 600 11px var(--micro); letter-spacing: .1em; text-transform: uppercase; }

body.prg .feed { list-style: none; margin: 0; padding: 0; }
body.prg .feed li { display: grid; grid-template-columns: 104px 190px 52px auto; gap: 4px 14px; padding: 11px 0 11px 12px; border-bottom: 1px solid var(--rule); border-left: 4px solid var(--c); font-size: 15px; align-items: baseline; }
body.prg .feed b { font: 600 15px var(--disp); color: var(--ink); }

body.prg .noflag { display: block; }
body.prg .social { list-style: none; margin: 0; padding: 0; }
body.prg .social li { display: grid; grid-template-columns: 104px 52px auto; gap: 4px 12px; padding: 12px 0; border-bottom: 1px solid var(--rule); font-size: 15px; align-items: baseline; }
body.prg .social b { font-weight: 600; color: var(--ink); }
body.prg .social .handle { font: 400 13px var(--micro); color: var(--muted); }
body.prg .social time { font: 500 13px var(--micro); color: var(--ink-3); white-space: nowrap; }
body.prg .social span { color: var(--ink-2); line-height: 1.5; }
body.prg .social .new { background: #0285FF; }
body.prg .unver { list-style: none; margin: 0; padding: 0; }
body.prg .unver li { padding: 10px 0; border-bottom: 1px dotted var(--rule); font-size: 15px; }
body.prg .unver b { display: block; font-weight: 600; color: var(--ink); }
body.prg .unver span { color: var(--ink-3); }

body.prg .src { font: 500 13px var(--micro); color: var(--ink-3); text-decoration: none; border-bottom: 1px solid var(--rule); white-space: nowrap; }
body.prg a.src:hover { color: var(--ink); border-bottom-color: var(--ink); }
body.prg .ext { font-size: 11px; margin-left: 2px; }
body.prg .foot { margin: 46px 0 0; padding-top: 20px; border-top: 1px solid var(--rule); font-size: 14px; color: var(--muted); max-width: 70ch; }

@media (max-width: 720px) {
  body.prg { font-size: 17px; }
  body.prg .board { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  body.prg h2.sect { font-size: 11px !important; }
  body.prg .grp-t h2 { font-size: 20px !important; }
  body.prg .prog h3 { font-size: 20px !important; }
  body.prg .prog-head { flex-direction: column; }
  body.prg .ups li { grid-template-columns: 1fr; }
  body.prg .feed li { grid-template-columns: 1fr; }
  body.prg .social li { grid-template-columns: 1fr; }
  body.prg .world li { grid-template-columns: 1fr 48px 24px; }
  body.prg .world .w-o { display: none; }
  body.prg .src { white-space: normal; }
  body.prg .noflag { display: none; }
  body.prg .rung { width: 14px; }
}
"""


def build(data: dict) -> str:
    geo = json.loads(GEOGRAPHY.read_text()) if GEOGRAPHY.exists() else {}
    groups = {g["id"]: g for g in data["route_groups"]}
    by_route: dict[str, list] = {g: [] for g in groups}
    for p in data["programmes"]:
        by_route.setdefault(p["route"], []).append(p)
    for progs in by_route.values():
        progs.sort(key=lambda p: (bool(p.get("stopped")),
                                  -p.get("stage_rank", 0), p["name"]))

    blocks = "".join(group_block(groups[gid], by_route.get(gid, []), geo)
                     for gid in groups if by_route.get(gid))
    checked = day(data.get("generated", str(date.today())))
    social_block = social(json.loads(SOCIAL.read_text()) if SOCIAL.exists() else None)

    return f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>How HD drugs reach the brain, and where each one stands | HD Research Hub</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg"/>
<meta name="description" content="Every Huntington's disease programme grouped by how the drug reaches the brain, with its regulatory status in the US, UK and EU, its trials and what changed most recently. Every line links to its source."/>
<link rel="canonical" href="https://hdresearch.xyz/programmes.html"/>
<meta property="og:type" content="article"/>
<meta property="og:site_name" content="HD Research Hub"/>
<meta property="og:title" content="How HD drugs reach the brain, and where each one stands"/>
<meta property="og:description" content="Delivery route, regulatory status and geography for every tracked Huntington's disease programme."/>
<meta property="og:url" content="https://hdresearch.xyz/programmes.html"/>
<meta property="og:image" content="https://hdresearch.xyz/og-image.svg"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:image" content="https://hdresearch.xyz/og-image.svg"/>
<script src="analytics.js"></script>
<script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"/>
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
<link href="shared.css" rel="stylesheet"/>
<style>{STYLE}</style>
</head>
<body class="prg">
<header data-universal-nav="true"></header>
<main class="wrap" id="main-content">
<p class="kicker">Programme tracker &middot; checked {esc(checked)}</p>
<h1>How a Huntington's drug reaches the brain, and where each one stands</h1>
<p class="lead">The hard part is not always the biology. A drug can be right about the target and still have no way in. This page groups every programme we track by how it is delivered, then shows what each regulator has done with it.</p>
<p class="caution">For education only, not medical advice. Nothing here is a recommendation and none of it is a substitute for a clinician. Every fact links to a company release, a regulator, a journal or a trial registry, and where we could not verify something we say so at the bottom of the page.</p>

{scoreboard(data, geo)}
<p class="caution">The countdown is to the FDA target action date of 1 May 2027 for AMT-130. <a class="src" href="{esc(PDUFA_SOURCE)}" target="_blank" rel="noopener noreferrer">Priority Review announcement<span class="ext">&#8599;</span></a></p>

{legend(data)}

<h2 class="sect">Every country with a Huntington's trial</h2>
{world_map(geo)}

<h2 class="sect">Newest first, across every programme</h2>
{recent(data)}

<h2 class="sect">Grouped by how the drug gets in</h2>
{blocks}

{social_block}
<h2 class="sect">What we could not verify</h2>
<p class="caution">These claims circulate but we found no primary source for them, so they are not stated as fact anywhere above.</p>
{unverified(data)}

<p class="foot">Built from <code>data/programme_status.json</code> by <code>scripts/build_programmes.py</code>. Checked by hand on {esc(checked)} against company releases, the FDA, the MHRA, the EMA, ClinicalTrials.gov and the EU Clinical Trials Information System. If you spot something out of date, the repository is public and corrections are welcome.</p>
</main>
<script src="shared.js"></script>
{COUNTDOWN_JS}
</body></html>
"""


def render() -> str:
    data = json.loads(DATA.read_text())
    global ANCHOR
    try:
        ANCHOR = date.fromisoformat(str(data.get("generated", "")))
    except ValueError:
        ANCHOR = date.today()
    return build(data)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="fail if programmes.html is stale")
    args = ap.parse_args()
    page = render()
    if args.check:
        current = OUTPUT.read_text() if OUTPUT.exists() else ""
        if current != page:
            print("programmes.html is stale. Run scripts/build_programmes.py.",
                  file=sys.stderr)
            return 1
        print("programmes.html is up to date.")
        return 0
    OUTPUT.write_text(page)
    print(f"Wrote {OUTPUT.relative_to(ROOT)} "
          f"({len(json.loads(DATA.read_text())['programmes'])} programmes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
