"""Offline, deterministic HD programme timelines."""
import json
import re
from datetime import date
from email.utils import parsedate_to_datetime
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = "https://clinicaltrials.gov/study/"
PUBMED = "https://pubmed.ncbi.nlm.nih.gov/"


def clean(value):
    return escape(value.replace("—", " - "))


def stamp(day):
    return day if len(day) == 4 else date.fromisoformat(day).strftime("%d %b %Y")


def matches(p, text):
    return drug_named([*p["names"], p["origin"], *p["trials"]], text)


def matched_alias(names, text):
    for name in names:
        pattern = r"[\s-]*".join(map(re.escape, re.split("[ -]", name)))
        if re.search(r"\b" + pattern + r"\b", text, re.I):
            return name
    return None


def drug_named(names, text):
    return matched_alias(names, text) is not None


def timeline(p, sources, news):
    key = p["origin"]
    start = min((a["date"] for a in p.get("announcements", [])),
                default=sources["trials"][key]["posted"])
    before, after, repeats = [], [], []
    for nct in [key, *p["trials"], *sources.get("discovered", {}).get(key, [])]:
        t = sources["trials"][nct]
        entry = (t["posted"], t["title"], REGISTRY + nct, "Trial registered", nct)
        if nct == key:
            origin = entry
        else:
            after.append(entry)
        for change in t.get("changes", []):
            old, new = (change[k].lower().replace("_", " ") for k in ("old", "new"))
            after.append((change["date"], t["title"], REGISTRY + nct,
                          f"Trial status changed from {old} to {new}", nct))

    for paper in sources["papers"][key]:
        day = paper["date"]
        if day > sources["checked"]:
            continue
        kind = paper["kind"].lower()
        if any(x in kind for x in ("editorial", "retraction", "retracted", "comment", "letter", "preprint")):
            continue
        title_match = drug_named(p["names"], paper["title"])
        if not title_match and not (day < start and paper.get("abstract_match")):
            continue
        label = "Journal review" if "review" in kind else "Journal article"
        count = paper["citations"]
        meta = "PubMed" if count is None else f"PubMed · {count} citation{'s' if count != 1 else ''}"
        if not title_match:
            label = "Abstract mentions " + paper["abstract_match"]
        if paper.get("indexed"):
            label += ", date indexed"
        event = (day, paper["title"], PUBMED + paper["pmid"] + "/", label, meta)
        if day < start:
            before.append((count or 0, event))
        else:
            after.append(event)

    seen = set()
    dated = []
    for item in news:
        try:
            dated.append((parsedate_to_datetime(item["pub_date"]).date().isoformat(), item))
        except (TypeError, ValueError, OverflowError):
            continue
    for day, item in sorted(dated, key=lambda pair: pair[0]):
        text = item["title"] + " " + item.get("description", "")
        url = item["link"]
        if not matches(p, text) or url in seen or not url.startswith("https://en.hdbuzz.net/"):
            continue
        seen.add(url)
        if day < start:
            continue
        release = re.search(r'https://(?:www\.)?(?:prnewswire|globenewswire)\.com/[^\s"<>]+', text)
        if release and release[0] in seen:
            repeats.append((day, item["title"], url, "Same announcement", "HDBuzz"))
        elif release:
            seen.add(release[0])
            after.append((day, item["title"], release[0], "Press release cited", "HDBuzz"))
        elif re.search(r"\b(?:press release|news release|company announced)\b", text, re.I):
            after.append((day, item["title"], url, "Company update via HDBuzz", "HDBuzz"))
        elif re.search(r"\bFDA\b.{0,70}\b(?:decision date|accepted|approved)\b", text, re.I):
            after.append((day, item["title"], url, "FDA update via HDBuzz", "HDBuzz"))
        elif re.search(r"\bdosed (?:the )?first (?:participants?|patients?)\b", text, re.I):
            after.append((day, item["title"], url, "First dosing via HDBuzz", "HDBuzz"))
        else:
            repeats.append((day, item["title"], url, "No new source in feed", "HDBuzz"))
    return [e for _, e in sorted(before, reverse=True)[:3]], origin, sorted(after, reverse=True), sorted(repeats, reverse=True)


def card(event, programme=""):
    day, title, url, label, meta = event
    source = clean(programme or meta)
    return f"""<li><small>{stamp(day)} · {source}</small>
    <a href="{escape(url)}" target="_blank" rel="noopener noreferrer">{clean(title)} ↗</a>
    <span>{clean(label)}</span></li>"""


def listing(events, limit=2):
    if not events:
        return "<p>No matching sources in this collection.</p>"
    html = "<ul>" + "".join(map(card, events[:limit])) + "</ul>"
    if len(events) > limit:
        html += f'<details><summary>Show {len(events)-limit} more</summary><ul>' + "".join(map(card, events[limit:])) + "</ul></details>"
    return html


def render(programmes, sources, data):
    trees, jumps, latest = [], [], {}
    for p in programmes:
        name, key = clean(p["programme"]), p["origin"]
        before, origin, after, repeats = timeline(p, sources, data["hdbuzz"])
        releases = []
        for a in p.get("announcements", []):
            if not a["url"].startswith("https://"):
                raise ValueError("Announcement requires an HTTPS source")
            releases.append((a["date"], a["title"], a["url"], a["source"], p["programme"]))
        releases.sort()
        context = listing([origin])
        for event in [origin, *after, *releases]:
            # Reviews curated as claim context do not bypass journal title filtering.
            if event in releases and event[3].lower().endswith(" review"):
                continue
            latest.setdefault(event, []).append(p["programme"])
        if releases:
            earlier = [e for e in after if e[0] < releases[0][0]]
            context = ('<div class="announcements">' + listing(releases, len(releases))
                       + '</div><h3>Trial context</h3>' + listing([origin, *earlier]))
            after = [e for e in after if e[0] >= releases[0][0]]
        jumps.append(f'<a href="#{key}">{name}</a>')
        news = "<h3>News repeats, nothing new</h3>" + listing(repeats) if repeats else "<details><summary>News repeats, nothing new</summary><p>No repeats in this feed.</p></details>"
        trees.append(f"""<section id="{key}"><h2>{name} <small>{clean(p['company'])}</small></h2>
        <div class="tree"><div><h3>Built on</h3>{listing(before, 3)}</div>
        <div><h3>Origin of the claim</h3>{context}</div>
        <div><h3>Added since</h3>{listing(after)}{news}</div></div></section>""")
    rows = "".join(card(e, ", ".join(latest[e])) for e in sorted(latest, reverse=True)[:5])
    return (ROOT / "scripts/claims.template.html").read_text().format(
        checked=stamp(sources["checked"]), feed=stamp(data["last_updated"][:10]),
        jumps="".join(jumps), rows=rows, trees="".join(trees))


if __name__ == "__main__":
    def load(name):
        return json.loads((ROOT / "data" / (name + ".json")).read_text())

    (ROOT / "claims.html").write_text(render(load("claim_programmes"), load("claim_sources"), load("data")))
