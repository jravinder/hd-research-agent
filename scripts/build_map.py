#!/usr/bin/env python3
"""Generate map.html: the hub's own records drawn as one connected picture.

Nothing here is a new claim. Every number is counted from, and every line is
drawn from, data the other pages already publish: drug ideas, their route
labels, the programme tracker, trial geography, experiments and the claim tree.

Run:  python3 scripts/build_map.py          # write map.html
      python3 scripts/build_map.py --check  # fail if the file is stale
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_programmes import BLOCKED_ROUTE, LADDER, REGION_TONES, day, esc  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "map.html"
REGIONS = [("us", "US"), ("uk", "UK"), ("eu", "EU")]
STOPPED = "#6B7280"

# Diagram geometry, in SVG units.
WIDTH, TOP, ROW, GAP = 1220, 54, 42, 18
NAME_X, STAGE_X, STAGE_STEP, REGION_X, REGION_STEP, PLACES_X = 236, 512, 68, 890, 84, 1220
BLOCK_W = 184


def load() -> dict:
    def read(name):
        return json.loads((ROOT / "data" / name).read_text())
    return {
        "ideas": read("hypotheses_tracker.json")["hypotheses"],
        "idea_routes": read("hypothesis_routes.json"),
        "programmes": read("programme_status.json"),
        "geography": read("trial_geography.json"),
        "claims": read("claim_programmes.json"),
        "stats": read("research_workspace.json")["stats"],
    }


def grouped(status: dict) -> list[tuple[dict, list[dict]]]:
    out = []
    for group in status["route_groups"]:
        progs = [p for p in status["programmes"] if p["route"] == group["id"]]
        progs.sort(key=lambda p: (bool(p.get("stopped")), -p.get("stage_rank", 0), p["name"]))
        if progs:
            out.append((group, progs))
    return out


def region_word(prog: dict, key: str) -> str:
    state = (prog.get("regions", {}).get(key) or {}).get("state", "unknown")
    return REGION_TONES.get(state, REGION_TONES["unknown"])[1]


def halted(prog: dict) -> bool:
    """Stopped by its sponsor, or with no way into the brain at all."""
    return bool(prog.get("stopped")) or prog["route"] == BLOCKED_ROUTE


def places(prog: dict, geo: dict) -> int:
    return len(((geo.get("programmes") or {}).get(prog["id"]) or {}).get("countries") or {})


def wrap(text: str, limit: int = 20) -> list[str]:
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + len(word) + 1 > limit:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line]


def diagram(status: dict, geo: dict) -> str:
    """One line per programme, from its route to the furthest stage it reached."""
    groups, body, y = grouped(status), [], TOP
    for group, progs in groups:
        height = max(len(progs), 1.4) * ROW
        mid, colour = y + height / 2, esc(group["accent"])
        lines = wrap(group["label"])
        label = "".join(
            f'<tspan x="14" y="{mid + 5 + (i - (len(lines) - 1) / 2) * 18:.0f}">{esc(t)}</tspan>'
            for i, t in enumerate(lines))
        body.append(
            f'<a href="programmes.html#route-{esc(group["id"])}">'
            f'<rect x="0" y="{y:.0f}" width="{BLOCK_W}" height="{height - 6:.0f}" fill="{colour}"/>'
            f'<text class="m-route">{label}</text></a>')
        first = mid - (len(progs) - 1) * ROW / 2 - 3
        for i, prog in enumerate(progs):
            row, stopped = first + i * ROW, halted(prog)
            line = STOPPED if stopped else colour
            end = STAGE_X + prog.get("stage_rank", 0) * STAGE_STEP
            dash = ' stroke-dasharray="5 5"' if stopped else ""
            body.append(f'<path d="M{BLOCK_W} {mid - 3:.0f} C{BLOCK_W + 28} {mid - 3:.0f} '
                        f'{BLOCK_W + 18} {row:.0f} {NAME_X - 8} {row:.0f}" fill="none" '
                        f'stroke="{colour}" stroke-width="3"/>')
            short = prog["name"].split(" (")[0]
            body.append(f'<text class="m-name" x="{NAME_X}" y="{row + 5:.0f}">{esc(short)}</text>')
            start = min(NAME_X + 10 + len(short) * 8.6, STAGE_X - 14)
            body.append(f'<path d="M{start:.0f} {row:.0f} H{end}" stroke="{line}" '
                        f'stroke-width="5"{dash}/>')
            if stopped:
                body.append(f'<path d="M{end - 7} {row - 7:.0f} l14 14 m0 -14 l-14 14" '
                            f'stroke="{line}" stroke-width="4"/>')
            else:
                body.append(f'<circle cx="{end}" cy="{row:.0f}" r="9" fill="{line}"/>')
            for j, (key, _) in enumerate(REGIONS):
                body.append(f'<text class="m-cell" x="{REGION_X + j * REGION_STEP}" '
                            f'y="{row + 5:.0f}">{esc(region_word(prog, key))}</text>')
            count = places(prog, geo)
            body.append(f'<text class="m-num" x="{PLACES_X}" y="{row + 5:.0f}">'
                        f'{count if count else "n/a"}</text>')
        y += height + GAP
    bottom = y - GAP
    grid = "".join(
        f'<path d="M{STAGE_X + i * STAGE_STEP} {TOP - 14} V{bottom:.0f}" stroke="#dededa"/>'
        f'<text class="m-head" text-anchor="middle" x="{STAGE_X + i * STAGE_STEP}" y="{TOP - 24}">{esc(n)}</text>'
        for i, n in enumerate(LADDER))
    heads = "".join(f'<text class="m-head" x="{REGION_X + j * REGION_STEP}" y="{TOP - 24}">{n}</text>'
                    for j, (_, n) in enumerate(REGIONS))
    return (f'<svg class="metro" viewBox="0 0 {WIDTH} {bottom + 6:.0f}" role="group" '
            f'aria-label="Each tracked programme, from delivery route to the furthest stage it reached">'
            f'<text class="m-head" x="0" y="{TOP - 24}">Route into the brain</text>'
            f'<text class="m-head" x="{NAME_X}" y="{TOP - 24}">Programme</text>{grid}{heads}'
            f'<text class="m-head" text-anchor="end" x="{WIDTH}" y="{TOP - 24}">Countries</text>'
            f'{"".join(body)}</svg>')


def phone_list(status: dict, geo: dict) -> str:
    blocks = []
    for group, progs in grouped(status):
        rows = []
        for prog in progs:
            stopped, rank = halted(prog), prog.get("stage_rank", 0)
            rungs = "".join(f'<i class="{"on" if i <= rank else ""}"></i>' for i in range(len(LADDER)))
            where = ", ".join(f"{n}: {region_word(prog, k)}" for k, n in REGIONS)
            count = places(prog, geo)
            sites = (f"Trial sites in {count} {'country' if count == 1 else 'countries'}"
                     if count else "No registry record attached")
            rows.append(f'<li class="{"off" if stopped else ""}"><b>{esc(prog["name"].split(" (")[0])}</b>'
                        f'<span class="rungs" aria-hidden="true">{rungs}</span>'
                        f'<span class="p-stage">{esc(prog.get("stage", ""))}</span>'
                        f'<span class="p-where">{esc(where)}. {sites}.</span></li>')
        blocks.append(f'<section style="--c:{esc(group["accent"])}"><h3>'
                      f'<a href="programmes.html#route-{esc(group["id"])}">{esc(group["label"])}</a></h3>'
                      f'<ul>{"".join(rows)}</ul></section>')
    return f'<div class="lines">{"".join(blocks)}</div>'


def layers(d: dict) -> str:
    progs, geo = d["programmes"]["programmes"], d["geography"]
    items = [
        ("#16324F", d["stats"]["corpus_papers"], "papers collected", "chat.html", "Ask the papers",
         "The raw material. The chat searches them, and the experiments read them."),
        ("#2563A8", d["stats"]["experiments"], "experiments", "research.html", "Read the experiments",
         "Mostly questions put to those papers, each with its method and limits."),
        ("#166A4C", len(d["ideas"]), "drug ideas", "hypotheses.html", "See the ideas",
         "Candidates scored by a language model. Each has a label for how it would reach the brain."),
        ("#A6365A", len(progs), "programmes", "programmes.html", "Open the tracker",
         "Named drugs and treatments others are developing, grouped by route into the brain."),
        ("#7F1D1D", len(geo.get("trials") or {}), "tracked trials", "programmes.html", "See trials by programme",
         "The registry records attached to those programmes."),
        ("#4B5563", len(geo.get("world") or {}), "countries", "programmes.html", "See the country list",
         "Where the trial sites are, next to what US, UK and EU regulators have done."),
    ]
    return '<ol class="layers">' + "".join(
        f'<li style="--c:{c}"><b class="n">{n}</b><span class="k">{esc(k)}</span>'
        f'<p>{esc(text)}</p><a href="{href}">{esc(cta)}</a></li>'
        for c, n, k, href, cta, text in items) + "</ol>"


def idea_bar(d: dict) -> str:
    buckets = d["idea_routes"]["buckets"]
    tracked = {h["id"] for h in d["ideas"]}
    counts = Counter(r["bucket"] for i, r in d["idea_routes"]["routes"].items() if i in tracked)
    total = sum(counts.values()) or 1
    order = [b for b in buckets if counts[b]]
    colours = {"oral_unproven": "#B4532A"}  # the data file's accent for this one is close to yellow
    bar = "".join(f'<i style="width:{100 * counts[b] / total:.2f}%;background:'
                  f'{colours.get(b, esc(buckets[b]["accent"]))}"></i>' for b in order)
    keys = "".join(f'<li style="--c:{colours.get(b, esc(buckets[b]["accent"]))}"><b>{counts[b]}</b>'
                   f'<span>{esc(buckets[b]["label"])}</span></li>' for b in order)
    return f'<div class="bar" aria-hidden="true">{bar}</div><ul class="keys">{keys}</ul>'


def gaps(d: dict) -> str:
    progs = d["programmes"]["programmes"]
    counts = Counter(r["bucket"] for r in d["idea_routes"]["routes"].values())
    no_trial = [p["name"].split(" (")[0] for p in progs if not places(p, d["geography"])]
    rows = [
        (counts["oral_unproven"], "drug ideas are pills with unsettled brain exposure.",
         "The route label is our own reading, not a measurement.", "hypotheses.html", "Check the labels"),
        (len(no_trial), "programmes have no registry record attached.",
         "So their countries are missing here, even where a trial is running. They are " + ", ".join(no_trial[:-1]) + (" and " if len(no_trial) > 1 else "") + no_trial[-1] + "."
         if no_trial else "Every programme has at least one.", "programmes.html", "See why"),
        (len(progs) - len(d["claims"]), "programmes have no history in the claim tree.",
         f"It follows {len(d['claims'])} drugs so far.", "claims.html", "Open the claim tree"),
    ]
    return '<ul class="gaps">' + "".join(
        f'<li><b>{n}</b><p><strong>{esc(head)}</strong> {esc(text)} <a href="{href}">{esc(cta)}</a></p></li>'
        for n, head, text, href, cta in rows) + "</ul>"


STYLE = """
body.mp { background: #fff; color: #15151a; font: 400 18px/1.6 'IBM Plex Sans', system-ui, sans-serif; }
body.mp .wrap { max-width: 1204px; margin: 0 auto; padding: 0 22px 80px; }
body.mp .kicker { font: 600 13px 'IBM Plex Mono', monospace; color: #8a1c1c; margin: 46px 0 12px; }
body.mp h1 { font: 600 clamp(36px, 6vw, 60px)/1.05 'IBM Plex Sans', sans-serif; letter-spacing: -.03em; margin: 0 0 20px; }
body.mp .lead { font-size: clamp(19px, 2.2vw, 22px); line-height: 1.5; max-width: 38em; margin: 0 0 14px; }
body.mp .note { font-size: 16px; color: #55555f; max-width: 48em; margin: 0 0 28px; }
body.mp h2 { font: 600 30px/1.2 'IBM Plex Sans', sans-serif !important; letter-spacing: -.02em; margin: 60px 0 10px; }
body.mp a:focus-visible { outline: 3px solid #15151a; outline-offset: 2px; }
body.mp .layers { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(6, 1fr); gap: 4px; }
body.mp .layers li { background: var(--c); color: #fff; padding: 18px 12px 18px 26px; display: flex; flex-direction: column;
  clip-path: polygon(0 0, calc(100% - 14px) 0, 100% 50%, calc(100% - 14px) 100%, 0 100%, 14px 50%); }
body.mp .layers .n { font: 600 40px/1 'IBM Plex Mono', monospace; letter-spacing: -.03em; }
body.mp .layers .k { font-weight: 600; font-size: 17px; margin-top: 6px; }
body.mp .layers p { font-size: 15px; line-height: 1.45; margin: 8px 12px 12px 0; }
body.mp .layers a { color: #fff; font-weight: 600; font-size: 15px; text-decoration: underline; text-underline-offset: 4px; margin-top: auto; padding-right: 12px; }
body.mp .layers a:focus-visible { outline-color: #fff; }
body.mp .metro { display: block; width: 100%; height: auto; margin-top: 18px; }
body.mp .metro text { font-family: 'IBM Plex Sans', sans-serif; fill: #15151a; }
body.mp .metro .m-head { font-size: 14px; font-weight: 600; fill: #55555f; }
body.mp .metro .m-route { font-size: 16px; font-weight: 600; fill: #fff; }
body.mp .metro .m-name { font-size: 16px; font-weight: 600; }
body.mp .metro .m-cell { font-size: 14px; fill: #33333b; }
body.mp .metro .m-num { font: 600 15px 'IBM Plex Mono', monospace; text-anchor: end; }
body.mp .lines { display: none; }
body.mp .bar { display: flex; gap: 3px; height: 54px; margin: 16px 0 14px; }
body.mp .bar i { display: block; }
body.mp .keys { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 12px 24px; }
body.mp .keys li { border-top: 5px solid var(--c); padding-top: 8px; }
body.mp .keys b { display: block; font: 600 28px/1.1 'IBM Plex Mono', monospace; color: var(--c); }
body.mp .keys span { font-size: 16px; line-height: 1.4; display: block; }
body.mp .gaps { list-style: none; margin: 0; padding: 0; }
body.mp .gaps li { display: grid; grid-template-columns: 84px 1fr; align-items: baseline; border-top: 1px solid #e7e7e3; padding: 14px 0; }
body.mp .gaps b { font: 600 36px/1 'IBM Plex Mono', monospace; color: #8a1c1c; }
body.mp .gaps p { margin: 0; max-width: 60ch; }
body.mp .gaps a, body.mp .note a { color: #15151a; text-decoration: underline; text-underline-offset: 4px; }
@media (max-width: 900px) {
  body.mp h2 { font-size: 25px !important; }
  body.mp .layers { grid-template-columns: 1fr; }
  body.mp .layers li { clip-path: polygon(0 0, 50% 12px, 100% 0, 100% calc(100% - 12px), 50% 100%, 0 calc(100% - 12px)); padding: 26px 20px 28px; }
  body.mp .metro { display: none; }
  body.mp .lines { display: block; margin-top: 16px; }
  body.mp .lines section { margin: 0 0 18px; }
  body.mp .lines h3 { margin: 0; background: var(--c); padding: 11px 16px; font: 600 18px/1.3 'IBM Plex Sans', sans-serif !important; }
  body.mp .lines h3 a { color: #fff; }
  body.mp .lines ul { list-style: none; margin: 0 0 0 16px; padding: 0; border-left: 5px solid var(--c); }
  body.mp .lines li { padding: 12px 0 12px 16px; border-bottom: 1px solid #e7e7e3; }
  body.mp .lines .rungs { display: flex; gap: 4px; margin: 7px 0 5px; }
  body.mp .lines .rungs i { flex: 1; height: 9px; background: #e7e7e3; }
  body.mp .lines .rungs i.on { background: var(--c); }
  body.mp .lines .off .rungs i.on { background: #a8adb5; }
  body.mp .p-stage { display: block; font-weight: 600; font-size: 16px; }
  body.mp .p-where { display: block; font-size: 15px; line-height: 1.45; color: #55555f; }
}
"""


def build(d: dict) -> str:
    title = "The hub on one page"
    about = "How the HD Research Hub's papers, experiments, drug ideas, programmes, trials and countries connect, drawn from its own records."
    checked = day(d["programmes"].get("generated", ""))
    return f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>{title} | HD Research Hub</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg"/>
<meta name="description" content="{esc(about)}"/>
<link rel="canonical" href="https://hdresearch.xyz/map.html"/>
<meta property="og:type" content="website"/>
<meta property="og:site_name" content="HD Research Hub"/>
<meta property="og:title" content="{title}"/>
<meta property="og:description" content="{esc(about)}"/>
<meta property="og:url" content="https://hdresearch.xyz/map.html"/>
<meta property="og:image" content="https://hdresearch.xyz/og-image.svg"/>
<script src="analytics.js"></script>
<script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap" rel="stylesheet"/>
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
<link href="shared.css" rel="stylesheet"/>
<style>{STYLE}</style>
</head>
<body class="mp">
<header data-universal-nav="true"></header>
<main id="main-content" class="wrap">
<p class="kicker">Map of the hub</p>
<h1>Everything the hub holds, and how it connects</h1>
<p class="lead">Papers feed experiments. Both feed drug ideas. Named programmes run alongside them, and each programme leads to its trials, its regulators and the countries it runs in.</p>
<p class="note">For education only, not medical advice. Every number and line here is drawn from the hub's own records. New to Huntington's? <a href="start.html">Start with the reading order</a>.</p>
{layers(d)}

<h2>Follow one programme across</h2>
<p class="note">Each line starts at the way the drug gets into the brain and runs to the furthest stage it has reached. A dashed line ending in a cross was stopped, or has no route into the brain yet. A combined Phase 1/2 is drawn at Phase 1, and a Phase 2/3 at Phase 3. Programme records were checked {esc(checked)}, and their sources are on the <a href="programmes.html">programme tracker</a>.</p>
{diagram(d["programmes"], d["geography"])}
{phone_list(d["programmes"], d["geography"])}

<h2>The same question, asked of the drug ideas</h2>
<p class="note">Each drug idea carries one label for how it would reach the brain. We assigned the labels ourselves from published information, and none of these ideas has been tested by us in an animal or a person.</p>
{idea_bar(d)}

<h2>Where the connections run out</h2>
{gaps(d)}
</main>
<script src="shared.js"></script>
</body></html>
"""


def render() -> str:
    return build(load())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="fail if map.html is stale")
    page = render()
    if ap.parse_args().check:
        if not OUTPUT.exists() or OUTPUT.read_text() != page:
            print("map.html is stale. Run scripts/build_map.py.", file=sys.stderr)
            return 1
        print("map.html is up to date.")
        return 0
    OUTPUT.write_text(page)
    print("Wrote map.html")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
