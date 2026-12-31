#!/usr/bin/env python3
"""Generate accuracy.html from the saved accuracy audit runs.

The audit itself lives in scripts/accuracy_audit.py and docs/ACCURACY_AUDIT.md.
This script only renders what a run recorded: the per-type shares, every
statement that failed, and the whole checked sample. It invents nothing, so a
re-run of the audit changes the page by changing the data underneath it.

Run:  python3 scripts/build_accuracy.py            # write accuracy.html
      python3 scripts/build_accuracy.py --check    # fail if the file is stale
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import accuracy_audit as audit_tool  # noqa: E402

OUTPUT = ROOT / "accuracy.html"

TYPE_LABELS = {
    "registry": "Registry facts",
    "literature": "Literature claims",
    "records": "Our own records",
    "synthesis": "Our own synthesis",
}

TYPE_BLURBS = {
    "registry": "What a trial registry, a label or a company says: phases, enrolment, "
                "status, countries, approvals.",
    "literature": "What a published paper found, as we state it on the page.",
    "records": "What we say about our own runs, corpora, counts and code.",
    "synthesis": "Our own reasoning: mechanisms we connect, rankings we make, framing we add.",
}

TRUTH_LABELS = {
    "accurate": "Accurate",
    "partly": "Partly accurate",
    "inaccurate": "Inaccurate",
    "undetermined": "Could not be settled",
}

CITED_LABELS = {
    "supported": "Source supports it",
    "partly": "Source partly supports it",
    "not_supported": "Source does not support it",
    "no_source": "No source cited",
}

SKIP_LABELS = {
    "not_a_claim": "not a claim",
    "judgement": "a statement of intent or judgement",
    "repeat": "the same statement again",
}

TRUTH_TONE = {"accurate": "ok", "partly": "mid", "inaccurate": "bad", "undetermined": "mid"}
CITED_TONE = {"supported": "ok", "partly": "mid", "not_supported": "bad", "no_source": "none"}


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def pct(part: int, whole: int) -> str:
    return f"{(part / whole * 100):.0f}%" if whole else "n/a"


def source_label(url: str) -> str:
    if url.startswith("repo:"):
        return url[5:]
    cut = url.split("//", 1)[-1]
    return cut[:70] + ("..." if len(cut) > 70 else "")


def source_link(url: str) -> str:
    if url.startswith("repo:"):
        href = ("https://github.com/jravinder/hd-research-agent/blob/main/" + url[5:])
    else:
        href = url
    return (f'<a class="src" href="{esc(href)}" target="_blank" rel="noopener noreferrer">'
            f'{esc(source_label(url))}</a>')


def statement_row(row: dict) -> str:
    verdicts = (f'<span class="chip {TRUTH_TONE[row["truth"]]}">{esc(TRUTH_LABELS[row["truth"]])}</span>'
                f'<span class="chip {CITED_TONE[row["cited"]]}">{esc(CITED_LABELS[row["cited"]])}</span>')
    sources = "".join(source_link(item["url"]) for item in row.get("evidence", []))
    return f'''<article class="st" data-truth="{esc(row["truth"])}" data-cited="{esc(row["cited"])}">
<div class="st-h"><span class="st-page">{esc(row["page"])}</span>{verdicts}</div>
<p class="st-t">{esc(row["text"])}</p>
<p class="st-n">{esc(row["note"])}</p>
{f'<p class="st-s">{sources}</p>' if sources else ''}
</article>'''


def movement(previous: dict, tallies: dict) -> str:
    """One row per kind: what the accurate share was last run and what it is now."""
    was = audit_tool.tally(previous)
    rows = []
    for kind, t in tallies.items():
        old = was.get(kind)
        if not old:
            continue
        then = old["truth"]["accurate"] / old["checked"]
        now = t["truth"]["accurate"] / t["checked"]
        step = now - then
        tone = "ok" if step > 0.01 else "bad" if step < -0.01 else "mid"
        rows.append(f'''<tr>
<th scope="row">{esc(TYPE_LABELS[kind])}</th>
<td class="num">{then:.0%}</td>
<td class="num big">{now:.0%}</td>
<td class="num"><span class="chip {tone}">{step:+.0%}</span></td>
</tr>''')
    return "".join(rows)


def build(run: dict, number: int, previous: dict | None = None) -> str:
    tallies = audit_tool.tally(run)
    checked = [r for r in run["statements"] if not r.get("skip")]
    skipped = [r for r in run["statements"] if r.get("skip")]
    rev = run["revision"][:7]

    truth_share, truth_low, truth_high = audit_tool.overall(tallies, "truth", "accurate")
    # Some sampled statements name no source a reader can reach. The page has always
    # counted them as a miss in the cited column; it now says so in the opening line too.
    no_source = sum(t["cited"]["no_source"] for t in tallies.values())
    undet = sum(1 for r in checked
                if r["truth"] == "undetermined" and r["cited"] == "no_source")
    cited_share, cited_low, cited_high = audit_tool.overall(tallies, "cited", "supported")

    weakest = min(tallies, key=lambda k: tallies[k]["truth"]["accurate"] / tallies[k]["checked"])

    headline = []
    for kind, t in tallies.items():
        low, high = audit_tool.wilson(t["truth"]["accurate"], t["checked"])
        sourced = t["checked"] - t["cited"]["no_source"]
        s_low, s_high = audit_tool.wilson(t["cited"]["supported"], sourced)
        headline.append(f'''<tr>
<th scope="row">{esc(TYPE_LABELS[kind])}<span class="sub">{esc(TYPE_BLURBS[kind])}</span></th>
<td class="num big">{pct(t["truth"]["accurate"], t["checked"])}<span class="rng">{low:.0%} to {high:.0%}</span></td>
<td class="num">{t["truth"]["partly"]}</td>
<td class="num">{t["truth"]["inaccurate"]}</td>
<td class="num">{t["truth"]["undetermined"]}</td>
<td class="num">{pct(t["cited"]["supported"], sourced)}<span class="rng">{s_low:.0%} to {s_high:.0%}</span></td>
<td class="num">{t["cited"]["no_source"]}</td>
</tr>''')

    failures = [r for r in checked if r["truth"] in ("inaccurate", "partly")
                or r["cited"] == "not_supported"]
    wrong = [r for r in failures if r["truth"] == "inaccurate"]
    thin = [r for r in failures if r["truth"] != "inaccurate"]

    skip_counts = {}
    for row in skipped:
        skip_counts[row["skip"]] = skip_counts.get(row["skip"], 0) + 1
    skip_text = ", ".join(f"{count} {SKIP_LABELS.get(reason, reason)}"
                          for reason, count in sorted(skip_counts.items(), key=lambda kv: -kv[1]))

    if previous:
        prev_share, prev_low, prev_high = audit_tool.overall(
            audit_tool.tally(previous), "truth", "accurate")
        caution_line = (
            "The method was written and committed before the first sample was drawn and has not "
            "changed since. This run is a fresh random draw taken after the wrong statements the "
            f"first run found were corrected: {prev_share:.0%} accurate then, {truth_share:.0%} "
            "now, two separate samples whose ranges overlap, so read the move as a reading rather "
            "than as proof the fixes caused it. The failures below are still on the pages as this "
            "run found them, and every statement is listed, including the ones we got wrong.")
    else:
        caution_line = (
            "The method was written and committed before the sample was drawn, and nothing found "
            "here was quietly fixed first: the failures below are still on the pages as the audit "
            "found them, and the fixes come after the count. Every statement is listed, including "
            "the ones we got wrong.")

    moved = movement(previous, tallies) if previous else ""
    moved_block = f'''<h2>What moved since run {number - 1}</h2>
<div class="scroll"><table>
<thead><tr><th>Kind</th><th>Run {number - 1}</th><th>Run {number}</th><th>Change</th></tr></thead>
<tbody>
{moved}
</tbody></table></div>
<p class="caution"><b>This comparison cannot show that the fixes caused the improvement.</b> The two runs sampled different statements and their 95% ranges overlap ({prev_low:.0%} to {prev_high:.0%} then, {truth_low:.0%} to {truth_high:.0%} now), so the difference is not statistically separable from chance: with 50 statements a kind, a swing of about 14 points either way is within the noise. What the fixes did directly is narrower and can be stated exactly: every statement run {number - 1} judged plainly wrong was corrected or removed, and two recurring citation faults were fixed at their source, a drug code being turned into a link to a PubMed record that does not exist, and a card-level source list being labelled as though it cited every line. That relabelling does not flatter the source column here: the method counts a source listed anywhere on the same card as one the reader can reach, so those statements counted as citing something both times.</p>''' if previous else ""

    frame = run["frame"]
    frame_text = ", ".join(f'{TYPE_LABELS[k].lower()} {frame["by_type"][k]:,}'
                           for k in audit_tool.TYPES)

    return f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>Accuracy audit: {truth_share:.0%} accurate in our own self-check | HD Research Hub</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg"/>
<meta name="description" content="We sampled {len(checked)} statements from across the HD Research Hub at random and checked each one against its cited source, or recorded that it cites none ({no_source} of {len(checked)}). {truth_share:.0%} are accurate in Claude's self-check, and {cited_share:.0%} are fully supported by the source they cite. Here is the method, every failure, and the full sample."/>
<link rel="canonical" href="https://hdresearch.xyz/accuracy.html"/>
<meta property="og:type" content="article"/>
<meta property="og:site_name" content="HD Research Hub"/>
<meta property="og:title" content="{truth_share:.0%} accurate in Claude's self-check, {cited_share:.0%} fully supported by cited sources"/>
<meta property="og:description" content="An audit of our own accuracy: {len(checked)} statements sampled at random, each checked against its source or recorded as citing none. {truth_share:.0%} accurate in this self-check, {cited_share:.0%} fully supported by the source cited, every failure published."/>
<meta property="og:url" content="https://hdresearch.xyz/accuracy.html"/>
<meta property="og:image" content="https://hdresearch.xyz/og-image.svg"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:title" content="{truth_share:.0%} accurate in Claude's self-check, {cited_share:.0%} fully supported by cited sources"/>
<meta name="twitter:description" content="{len(checked)} statements from the HD Research Hub sampled at random and checked against the source each one cites, or recorded as citing none. Method, every failure and the full sample."/>
<meta name="twitter:image" content="https://hdresearch.xyz/og-image.svg"/>
<script src="analytics.js"></script>
<script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"/>
<link href="shared.css" rel="stylesheet"/>
<style>
/* The same white paper and hairlines as the drug ideas page: this is a record,
   not a brochure. One accent colour, used for the kicker and for failures. */
:root {{
  --ink: #121214; --ink-2: #2b2b30; --ink-3: #4a4a51; --muted: #6c6c73;
  --rule: #e9e9e6; --accent: #8a1c1c; --accent-soft: #ead6d6;
  --ok: #2f6b4c; --mid: #8a6a1c;
  --disp: 'IBM Plex Sans', Inter, system-ui, sans-serif;
  --micro: 'IBM Plex Mono', ui-monospace, SFMono-Regular, monospace;
}}
body.audit {{ background: #fff; color: var(--ink); font-family: var(--disp); font-size: 18px; line-height: 1.6; }}
body.audit .wrap {{ max-width: 920px; margin: 0 auto; padding: 0 24px 80px; }}
body.audit header[data-universal-nav], body.audit > header, body.audit nav.sticky {{ background: #fff !important; box-shadow: none !important; border-bottom: 1px solid var(--rule); backdrop-filter: none !important; }}
body.audit header a.text-amber-700, body.audit nav a.text-amber-700 {{ color: var(--ink) !important; }}
body.audit header a.bg-amber-500, body.audit nav a.bg-amber-500 {{ background: var(--ink) !important; border-radius: 6px; }}
body.audit header .bg-amber-50, body.audit nav .bg-amber-50 {{ background: #fff !important; }}
body.audit header .border-amber-200, body.audit nav .border-amber-200 {{ border-color: var(--rule) !important; }}
body.audit header .text-amber-800, body.audit nav .text-amber-800, body.audit header .text-amber-600, body.audit nav .text-amber-600 {{ color: var(--ink-3) !important; }}
body.audit .kicker {{ font: 600 12px var(--micro); letter-spacing: .17em; text-transform: uppercase; color: var(--accent); margin: 52px 0 12px; }}
body.audit h1 {{ font: 600 clamp(38px, 6.2vw, 62px)/1.04 var(--disp); letter-spacing: -.03em; margin: 0 0 24px; }}
body.audit .lead {{ font: 400 clamp(20px, 2.4vw, 22px)/1.5 var(--disp); max-width: 34em; margin: 0 0 20px; }}
body.audit .caution {{ font-size: 16px; color: var(--ink-3); max-width: 46em; margin: 0 0 22px; }}
body.audit .dates {{ font-size: 14px; color: var(--ink-3); padding-bottom: 36px; border-bottom: 1px solid var(--rule); }}
body.audit .dates b {{ font: 500 14px var(--micro); color: var(--ink); }}
body.audit h2 {{ font: 600 12px var(--micro) !important; letter-spacing: .17em; text-transform: uppercase; color: var(--muted); margin: 52px 0 18px; }}
body.audit h3 {{ font: 600 19px var(--disp); margin: 32px 0 10px; letter-spacing: -.01em; }}
body.audit p {{ max-width: 44em; }}
body.audit .big-n {{ display: flex; flex-wrap: wrap; gap: 36px; margin: 0 0 8px; padding: 26px 0; border-bottom: 1px solid var(--rule); }}
body.audit .big-n div {{ flex: 1 1 200px; }}
body.audit .big-n b {{ display: block; font: 600 clamp(38px, 5vw, 54px)/1 var(--micro); letter-spacing: -.03em; }}
body.audit .big-n span {{ display: block; font-size: 15px; color: var(--ink-3); margin-top: 8px; max-width: 17em; }}
body.audit .scroll {{ overflow-x: auto; margin: 0 0 14px; }}
body.audit table {{ border-collapse: collapse; width: 100%; min-width: 720px; font-size: 15px; }}
body.audit thead th {{ font: 600 11px var(--micro); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); text-align: right; padding: 0 0 10px 14px; border-bottom: 1px solid var(--ink); vertical-align: bottom; }}
body.audit thead th:first-child {{ text-align: left; padding-left: 0; }}
body.audit tbody th {{ text-align: left; font-weight: 600; padding: 16px 14px 16px 0; border-bottom: 1px solid var(--rule); vertical-align: top; }}
body.audit tbody th .sub {{ display: block; font-weight: 400; font-size: 14px; color: var(--ink-3); margin-top: 4px; max-width: 26em; }}
body.audit td.num {{ text-align: right; font: 500 16px var(--micro); padding: 16px 0 16px 14px; border-bottom: 1px solid var(--rule); vertical-align: top; white-space: nowrap; }}
body.audit td.big {{ font-size: 22px; }}
body.audit .rng {{ display: block; font: 400 12px var(--micro); color: var(--muted); margin-top: 4px; }}
body.audit .st {{ border-top: 1px solid var(--rule); padding: 18px 0; }}
body.audit .st-h {{ display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 8px; }}
body.audit .st-page {{ font: 500 12px var(--micro); color: var(--muted); margin-right: 6px; }}
body.audit .chip {{ font: 500 11px var(--micro); letter-spacing: .05em; text-transform: uppercase; padding: 3px 8px; border: 1px solid var(--rule); border-radius: 3px; color: var(--ink-3); }}
body.audit .chip.ok {{ color: var(--ok); border-color: #cfe0d6; }}
body.audit .chip.mid {{ color: var(--mid); border-color: #e8ddc4; }}
body.audit .chip.bad {{ color: var(--accent); border-color: var(--accent-soft); }}
body.audit .st-t {{ margin: 0 0 8px; font-size: 17px; }}
body.audit .st-n {{ margin: 0; font-size: 15px; color: var(--ink-3); }}
body.audit .st-s {{ margin: 8px 0 0; display: flex; flex-wrap: wrap; gap: 10px; }}
body.audit a.src {{ font: 400 12px var(--micro); color: var(--muted); text-decoration: none; border-bottom: 1px solid var(--rule); }}
body.audit a.src:hover {{ color: var(--accent); }}
body.audit a.inline {{ color: var(--accent); text-decoration: underline; text-underline-offset: 2px; }}
body.audit .filters {{ display: flex; flex-wrap: wrap; gap: 22px; border-bottom: 1px solid var(--ink); padding-bottom: 11px; margin: 18px 0; }}
body.audit .filters button {{ font: 500 13px var(--micro); color: var(--muted); background: none; border: 0; padding: 0; cursor: pointer; }}
body.audit .filters button[aria-pressed="true"] {{ color: var(--ink); border-bottom: 2px solid var(--accent); margin-bottom: -13px; padding-bottom: 11px; }}
body.audit pre {{ font: 400 13px/1.7 var(--micro); background: #fafaf8; border: 1px solid var(--rule); border-radius: 4px; padding: 16px 18px; overflow-x: auto; margin: 0 0 18px; }}
body.audit ul.plain {{ list-style: none; margin: 0 0 20px; padding: 0; font-size: 16px; color: var(--ink-3); }}
body.audit ul.plain li {{ margin: 0 0 12px; padding-left: 18px; position: relative; max-width: 44em; }}
body.audit ul.plain li::before {{ content: ''; position: absolute; left: 0; top: 11px; width: 7px; height: 1px; background: var(--accent); }}
body.audit .hidden {{ display: none; }}
@media (max-width: 640px) {{ body.audit {{ font-size: 17px; }} body.audit .big-n {{ gap: 28px; }} }}
</style>
</head>
<body class="audit">
<div class="wrap">
<p class="kicker">Accuracy audit, run {number}</p>
<h1>How much of this site is right?</h1>
<p class="lead">We took {len(checked)} statements from across these pages at random, {run["per_type"]} of each kind, and checked every one against the source it cites, or recorded that it cites none: {no_source} of the {len(checked)} named no source a reader could reach, so they count as a miss in the cited column and {undet} of them could not be judged true or false either. <b>{truth_share:.0%} are accurate in this self-check, and {cited_share:.0%} are fully supported by the source they cite.</b> Claude did the checking, and Claude wrote much of what was checked.</p>
<p class="caution">{caution_line}</p>
<p class="dates">Audited revision <b>{esc(rev)}</b> &middot; sample drawn with that commit's own hash as the seed &middot; checked by Claude, which also wrote much of the text being checked</p>

<div class="big-n">
<div><b>{truth_share:.0%}</b><span>of statements accurate, weighted across the site. 95% range {truth_low:.0%} to {truth_high:.0%}.</span></div>
<div><b>{cited_share:.0%}</b><span>of statements whose cited source fully supports them, counting the {sum(t["cited"]["no_source"] for t in tallies.values())} that cite nothing as a miss.</span></div>
<div><b>{len(wrong)}</b><span>statements plainly wrong, out of {len(checked)}. Each one is named below.</span></div>
</div>

<h2>By kind of statement</h2>
<div class="scroll"><table>
<thead><tr><th>Kind</th><th>Accurate</th><th>Partly</th><th>Wrong</th><th>Unsettled</th><th>Source supports it</th><th>No source</th></tr></thead>
<tbody>
{"".join(headline)}
</tbody></table></div>
<p class="caution">Accurate means the statement holds up, whatever it cites. Source supports it is a stricter question asked only of the statements that do cite something: whether the cited paper, registry record or file actually carries the claim. No source counts the statements that cite nothing at all, which we judged against published knowledge instead.</p>
<p class="caution"><b>{esc(TYPE_LABELS[weakest])} is our weakest category</b>, at {pct(tallies[weakest]["truth"]["accurate"], tallies[weakest]["checked"])} accurate. That is what we expected: the further a statement travels from a record someone else keeps, the more of it is ours to get wrong. The pattern inside it is consistent, too. Most of what fails is not invention but overreach, a hedged mechanism written as a finding, or a citation attached to a sentence the cited paper never addresses.</p>

{moved_block}

<h2>Everything that failed</h2>
<p class="caution">{len(wrong)} statements are wrong and {len(thin)} are partly right, overstated, or carry a citation that does not support them. All of them are listed, with what we checked them against.</p>
<h3>Wrong</h3>
{"".join(statement_row(r) for r in wrong)}
<h3>Partly right, overstated, or wrongly cited</h3>
{"".join(statement_row(r) for r in thin)}

<h2>The whole sample</h2>
<p class="caution">All {len(checked)} checked statements, in the order the shuffle drew them.</p>
<div class="filters" id="filters">
<button data-filter="all" aria-pressed="true">All {len(checked)}</button>
<button data-filter="accurate" aria-pressed="false">Accurate</button>
<button data-filter="partly" aria-pressed="false">Partly</button>
<button data-filter="inaccurate" aria-pressed="false">Wrong</button>
<button data-filter="undetermined" aria-pressed="false">Unsettled</button>
</div>
<div id="sample">
{"".join(statement_row(r) for r in checked)}
</div>

<h2>How the sample was drawn</h2>
<ul class="plain">
<li>Every sentence, bullet and table cell of six words or more on the site's public pages went into the frame: <b>{frame["total"]:,} statements</b> ({frame_text}). Legal pages, the chatbot and this page are left out, and so is text that is not ours to be right about, such as paper titles, trial titles and news headlines.</li>
<li>Each statement is one of four kinds, assigned by a fixed rule in the script rather than by hand.</li>
<li>Each kind's list was shuffled with the audited commit's own hash as the seed, so the order cannot be chosen after the fact, and we worked down it until {run["per_type"]} statements of that kind had been checked.</li>
<li>Along the way {len(skipped)} lines were skipped as not claims at all: {esc(skip_text)}. Skips are recorded with a reason and do not count towards the {run["per_type"]}.</li>
<li>Each checked statement gets two verdicts: whether the source it cites supports it, and whether it is true. Both stay in the count. Nothing was dropped for being inconvenient.</li>
</ul>

<h2>What this number is not</h2>
<ul class="plain">
<li><b>It is not independent.</b> The checker is Claude, and Claude wrote much of the text being checked. Edison Scientific's Kosmos reports were judged 79.4% accurate by outside scientists, which is a different and harder test. Ours is a self-check with its working shown, and an outside reviewer would be the honest next step.</li>
<li><b>{run["per_type"]} per kind is a small sample.</b> Each per-kind figure carries about 14 points of uncertainty either way, which is why every range is printed beside it.</li>
<li><b>Scores are not audited.</b> The numbers we attach to drug ideas are our own ranking, not a claim about the world, so they are not in the frame.</li>
<li><b>Some sources cannot be read from a script.</b> A few pages refuse automated requests and a few papers are abstract-only, so a handful of statements are marked unsettled rather than scored either way.</li>
</ul>

<h2>Run it yourself</h2>
<p class="caution">The sampling, the verdicts and the checking are all in the repository. The run file holds every statement with its verdict, its reason and the quote it was checked against, and <code>verify</code> re-downloads each source to confirm the quotes are really there.</p>
<pre>python3 scripts/accuracy_audit.py frame  --rev {esc(rev)}
python3 scripts/accuracy_audit.py sample --rev {esc(rev)} --out data/accuracy_audit_{number:03d}.json
python3 scripts/accuracy_audit.py verify --run {number}
python3 scripts/accuracy_audit.py report --run {number}
python3 scripts/build_accuracy.py</pre>
<p class="caution"><a class="inline" href="https://github.com/jravinder/hd-research-agent/blob/main/docs/ACCURACY_AUDIT.md" target="_blank" rel="noopener noreferrer">The method in full</a> &middot; <a class="inline" href="https://github.com/jravinder/hd-research-agent/blob/main/data/accuracy_audit_{number:03d}.json" target="_blank" rel="noopener noreferrer">this run's data</a> &middot; <a class="inline" href="https://github.com/jravinder/hd-research-agent/blob/main/scripts/accuracy_audit.py" target="_blank" rel="noopener noreferrer">the script</a></p>
</div>
<footer data-universal-footer="true" class="text-center py-4 px-4"><p class="text-xs text-stone-500">For education only, not medical advice. For HD support, visit <a href="https://hdsa.org" target="_blank" rel="noopener noreferrer" class="underline text-stone-600">hdsa.org</a>.</p></footer>
<script>
(function () {{
  var bar = document.getElementById('filters');
  if (!bar) return;
  bar.addEventListener('click', function (event) {{
    var button = event.target.closest('button[data-filter]');
    if (!button) return;
    var want = button.getAttribute('data-filter');
    bar.querySelectorAll('button[data-filter]').forEach(function (other) {{
      other.setAttribute('aria-pressed', String(other === button));
    }});
    document.querySelectorAll('#sample .st').forEach(function (card) {{
      var show = want === 'all' || card.getAttribute('data-truth') === want;
      card.classList.toggle('hidden', !show);
    }});
  }});
}})();
</script>
<script src="shared.js"></script>
</body></html>
'''


def render() -> str:
    numbers = sorted(int(path.stem.split("_")[-1])
                     for path in (ROOT / "data").glob("accuracy_audit_*.json"))
    if not numbers:
        raise SystemExit("no accuracy audit run found in data/")
    number = numbers[-1]
    previous = audit_tool.load_run(numbers[-2]) if len(numbers) > 1 else None
    return build(audit_tool.load_run(number), number, previous)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="exit non-zero if accuracy.html differs from the audit data")
    args = parser.parse_args()

    markup = render()
    if args.check:
        current = OUTPUT.read_text() if OUTPUT.exists() else ""
        if current != markup:
            print("accuracy.html is stale. Run: python3 scripts/build_accuracy.py", file=sys.stderr)
            return 1
        print("accuracy.html matches the audit data.")
        return 0

    OUTPUT.write_text(markup)
    print(f"Wrote {OUTPUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
