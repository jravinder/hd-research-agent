#!/usr/bin/env python3
"""Generate hypotheses.html from data/hypotheses_tracker.json.

The page used to carry 13 hand-written cards while the tracker held 80 scored
hypotheses. This script renders every tracked hypothesis, with its evidence for
and against, its PubMed and ClinicalTrials.gov sources, the ClinicalTrials.gov
cross-reference verdict (data/clinical_validation.json) and the adversarial
falsification verdict (data/falsification_report.json) when one exists.

Run:  python3 scripts/build_hypotheses.py            # write hypotheses.html
      python3 scripts/build_hypotheses.py --check    # fail if the file is stale
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from evidence_quality import ENDPOINT_LABELS, MODEL_LABELS, describe  # noqa: E402

DATA = ROOT / "data"
OUTPUT = ROOT / "hypotheses.html"

# A PMID is 7 to 9 digits with no leading zero, standing on its own, or written
# after the PMID- prefix a source key uses. Without the guards, a drug code such as
# PF-06409577 or RGT-0474060, or the tail of a preprint DOI, was turned into a link
# to a PubMed record that does not exist, which the accuracy audit caught twice.
PMID_RE = re.compile(r"(?:(?<=PMID-)|(?<![\w.\-/]))([1-9]\d{6,8})\b(?!\.\d)")
NCT_RE = re.compile(r"\b(NCT\d{8})\b")
URL_RE = re.compile(r"(https://[^\s<>\"')]+)")
EXP_RE = re.compile(r"\b(EXP-\d{3})\b")

# Status label and colour band. Clinical reality first: what a reader wants to
# know is how far a candidate has actually travelled.
STATUS_STYLES = {
    "regulatory_submission": ("Regulatory submission", "clinical"),
    "in_trials": ("In HD trials", "clinical"),
    "clinical_stage": ("Clinical stage", "clinical"),
    "known_tested": ("Already tested in HD", "neutral"),
    "terminated": ("Programme stopped", "neutral"),
    "preclinical": ("Preclinical", "neutral"),
    "exploring": ("Early exploration", "neutral"),
}

STATUS_GROUPS = [
    ("all", "All"),
    ("clinical", "In or past HD trials"),
    ("preclinical", "Preclinical"),
    ("exploring", "Early exploration"),
]

CLINICAL_STATUSES = {"in_trials", "clinical_stage", "regulatory_submission",
                     "known_tested", "terminated"}

VERDICT_LABELS = {
    "in_hd_trials": ("In a real HD trial", "clinical"),
    "drug_in_other_trials": ("In trials for other conditions", "neutral"),
    "no_trials_found": ("No trials found", "neutral"),
    "not_verified": ("Not verified", "neutral"),
}

# How a drug would actually reach the brain. Loaded from
# data/hypothesis_routes.json, which is our own reading of each drug's class
# rather than a company statement, and says so on the page.
ROUTE_FILE = "hypothesis_routes.json"

FALSIFICATION_LABELS = {
    "weakened": ("Counter-evidence weakens this", "caution"),
    "survives": ("Survived a counter-evidence search", "clinical"),
    "no_counter_evidence_found": ("No counter-evidence found yet", "neutral"),
}


def esc(value) -> str:
    return html.escape(str(value or ""), quote=True)


def load(name: str) -> dict:
    path = DATA / name
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def group_of(status: str) -> str:
    if status in CLINICAL_STATUSES:
        return "clinical"
    if status == "preclinical":
        return "preclinical"
    return "exploring"


def score_of(h: dict) -> int:
    scores = h.get("scores") or []
    for value in reversed(scores):
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            return int(value)
        if isinstance(value, dict) and isinstance(value.get("score"), (int, float)):
            return int(value["score"])
    return 0


def score_band(score: int) -> str:
    """Which of the three score bands a candidate sits in.

    The band is drawn as a short rail under the numeral, not as a colour wash,
    so eighty of them in a column stay quiet.
    """
    if score >= 85:
        return "strong"
    if score >= 70:
        return "mid"
    return "low"


def evidence_marks(entry, tone: str = "for") -> str:
    """Where a finding came from, shown next to it.

    Read on 2026-12-27 across the never-run experiments: toxin-model studies and
    genetic-model studies were being presented identically, and a trial that
    missed its primary endpoint reads as a positive finding once it has been
    summarised. A reader cannot tell any of that from the sentence alone, so the
    labels recorded with the evidence are shown here.
    """
    entry = entry if isinstance(entry, dict) else {"finding": str(entry or "")}
    if tone != "for":
        # Deriving a label from a sentence is only worth the risk where a weak
        # study could read as support. Against-evidence keeps whatever labels
        # were recorded with it and nothing is inferred.
        return "".join(_mark_html(entry))
    if not entry.get("model_type") and not entry.get("endpoint_status"):
        # Older entries are plain sentences with no labels recorded. Read the
        # sentence itself, and show only what it says plainly: a toxin model, a
        # review, a missed endpoint, a one-sided p value. Anything less clear
        # stays unlabelled rather than guessed at.
        derived = describe(str(entry.get("finding") or entry.get("text") or ""))
        entry = dict(entry)
        if derived["model_type"] in {"toxin_model", "review"}:
            entry["model_type"] = derived["model_type"]
        if derived["endpoint_status"] in {"missed", "worse_on_drug"}:
            entry["endpoint_status"] = derived["endpoint_status"]
        if derived["one_sided_p"]:
            entry["one_sided_p"] = True
    return "".join(_mark_html(entry))


def _mark_html(entry: dict) -> list:
    marks = []
    model = str(entry.get("model_type") or "")
    if model and model != "unknown":
        marks.append((MODEL_LABELS.get(model, model),
                      "warn" if model in {"toxin_model", "review"} else ""))
    endpoint = str(entry.get("endpoint_status") or "")
    endpoint_text = ENDPOINT_LABELS.get(endpoint, "")
    if endpoint_text:
        marks.append((endpoint_text,
                      "warn" if endpoint in {"missed", "worse_on_drug"} else ""))
    if entry.get("one_sided_p"):
        marks.append(("p value reported one-sided", "warn"))
    return [f'<span class="mark{(" " + warn) if warn else ""}">{esc(text)}</span>'
            for text, warn in marks]


def evidence_text(entry) -> str:
    """Tracker entries are either a plain string or {pmid, finding}."""
    if isinstance(entry, dict):
        finding = str(entry.get("finding") or entry.get("text") or "")
        pmid = str(entry.get("pmid") or "")
        return f"{finding} [{pmid}]" if pmid else finding
    return str(entry or "")


def linkify(text_value: str) -> str:
    """Escape, then link URLs, bare PMIDs and NCT numbers back to their source.

    Tracker prose carries em dashes from the model. The house style has none,
    so they are rendered as commas. Nothing else about the text changes.
    """
    # A URL links as a whole, so an ID inside it is never linked a second time.
    head, *rest = URL_RE.split(str(text_value or ""), maxsplit=1)
    if rest:
        url, tail = rest
        host = url.split("/")[2]
        return (f'{linkify(head)}<a href="{esc(url)}" target="_blank" rel="noopener noreferrer" '
                f'class="src">{esc(host)}</a>{linkify(tail)}')
    out = esc(head.replace(" — ", ", ").replace("—", ", "))
    out = NCT_RE.sub(
        lambda m: f'<a href="https://clinicaltrials.gov/study/{m.group(1)}" target="_blank" '
                  f'rel="noopener noreferrer" class="src">{m.group(1)}</a>',
        out,
    )
    out = PMID_RE.sub(
        lambda m: f'<a href="https://pubmed.ncbi.nlm.nih.gov/{m.group(1)}/" target="_blank" '
                  f'rel="noopener noreferrer" class="src">{m.group(1)}</a>',
        out,
    )
    return out


def experiment_pages() -> dict:
    """Map EXP id to the published write-up page, when one exists."""
    workspace = load("research_workspace.json") or {}
    pages = {}
    for record in workspace.get("publications") or []:
        page = record.get("page")
        if isinstance(page, str) and re.fullmatch(r"experiment-[0-9]+\.html", page):
            pages[str(record.get("id"))] = page
    return pages


def experiment_chips(h: dict, pages: dict) -> str:
    """Link a hypothesis back to the experiment that produced it."""
    blob = " ".join([str(h.get("source") or ""), str(h.get("rationale") or "")])
    chips = []
    for exp in dict.fromkeys(EXP_RE.findall(blob)):
        href = pages.get(exp) or f"research.html?experiment={exp}"
        chips.append(
            f'<a href="{href}" class="chip chip-exp">From {exp}</a>'
        )
    return "\n            ".join(chips)


def source_chips(h: dict) -> str:
    """Link every identifier the tracker recorded for this hypothesis."""
    blob = " ".join([
        str(h.get("source") or ""),
        " ".join(str(p) for p in (h.get("source_pmids") or [])),
        str(h.get("source_pmid") or ""),
        str(h.get("rationale") or ""),
        " ".join(evidence_text(e) for e in (h.get("evidence_for") or [])),
        " ".join(evidence_text(e) for e in (h.get("evidence_against") or [])),
    ])
    chips = []
    for nct in dict.fromkeys(NCT_RE.findall(blob)):
        chips.append(
            f'<a href="https://clinicaltrials.gov/study/{nct}" target="_blank" rel="noopener noreferrer" '
            f'class="chip">{nct}</a>'
        )
    for pmid in dict.fromkeys(PMID_RE.findall(blob)):
        chips.append(
            f'<a href="https://pubmed.ncbi.nlm.nih.gov/{pmid}/" target="_blank" rel="noopener noreferrer" '
            f'class="chip">PMID {pmid}</a>'
        )
    if not chips:
        return ('<span class="muted">No PubMed or trial identifier recorded yet. '
                'Treat this one as an untested idea.</span>')
    return "\n            ".join(chips[:10])


def evidence_list(entries, tone: str) -> str:
    rows = []
    for entry in entries[:6]:
        body = evidence_text(entry).strip()
        if not body:
            continue
        rows.append(f'<li>{linkify(body)}{evidence_marks(entry, tone)}</li>')
    return "\n              ".join(rows)


def route_summary(routes: dict) -> tuple[str, str]:
    """The key under the heading, and a one-line count for the paragraph."""
    buckets = routes.get("buckets") or {}
    tally: dict[str, int] = {}
    for entry in (routes.get("routes") or {}).values():
        tally[entry.get("bucket")] = tally.get(entry.get("bucket"), 0) + 1
    order = [k for k in buckets if tally.get(k)]
    legend = "".join(
        f'<span><i style="background:{esc(buckets[k].get("accent", "#999"))}"></i>'
        f'{esc(buckets[k].get("label", k))} '
        f'<b class="f-n">{tally[k]}</b><br><span class="muted">'
        f'{esc(buckets[k].get("blurb", ""))}</span></span>'
        for k in order)
    counts = ", ".join(
        f"{tally[k]} {buckets[k].get('label', k).lower()}" for k in order)
    return legend, counts


def route_badge(hid: str, routes: dict) -> tuple[str, str]:
    """The route chip for the badge row, and the sentence under the card."""
    entry = (routes.get("routes") or {}).get(hid)
    if not entry:
        return "", ""
    bucket = (routes.get("buckets") or {}).get(entry.get("bucket")) or {}
    label = bucket.get("label", "Route not recorded")
    chip = (f'<span class="badge route route-{esc(entry.get("bucket"))}">'
            f'{esc(label)}</span>')
    line = (f'<p class="route-line"><span class="route-h">How it would get in</span> '
            f'{esc(entry.get("note", ""))}</p>')
    return chip, line


def card(h: dict, validation: dict, falsification: dict, pages: dict,
         routes: dict | None = None) -> str:
    """One candidate as a row in a list, not a box.

    The score sits in the left margin, the name and one paragraph of reasoning
    carry the row, and everything else, the evidence lists, the trials, the
    counter-evidence search and the sources, sits behind one control.
    """
    hid = str(h.get("id") or "")
    score = score_of(h)
    band = score_band(score)
    status = str(h.get("status") or "exploring")
    status_label, status_tone = STATUS_STYLES.get(
        status, (status.replace("_", " ").title(), "neutral"))

    badges = [f'<span class="badge {status_tone}">{esc(status_label)}</span>']
    route_chip, route_line = route_badge(hid, routes or {})
    if route_chip:
        badges.append(route_chip)

    checked = validation.get(hid) or {}
    verdict = checked.get("verdict")
    trial_rows = []
    if verdict in VERDICT_LABELS:
        label, tone = VERDICT_LABELS[verdict]
        badges.append(f'<span class="badge {tone}">{esc(label)}</span>')
        for trial in (checked.get("trials") or [])[:3]:
            nct = str(trial.get("nct_id") or "")
            if not NCT_RE.fullmatch(nct):
                continue
            detail = " · ".join(x for x in [str(trial.get("phase") or ""),
                                            str(trial.get("status") or "")] if x)
            trial_rows.append(
                f'<li><a href="https://clinicaltrials.gov/study/{nct}" target="_blank" '
                f'rel="noopener noreferrer" class="src">{nct}</a> '
                f'<span class="muted">{esc(detail)}</span> '
                f'{esc(str(trial.get("title") or "")[:120])}</li>'
            )

    fals = falsification.get(hid)
    if fals and fals.get("verdict") in FALSIFICATION_LABELS:
        label, tone = FALSIFICATION_LABELS[fals["verdict"]]
        badges.append(f'<span class="badge {tone}">{esc(label)}</span>')

    # Lead paragraph: enough to judge the idea, the rest folded with the detail.
    rationale = str(h.get("rationale") or "")
    cut = rationale[:300]
    if len(rationale) > 300:
        stop = max(cut.rfind(". "), cut.rfind("; "))
        if stop > 120:
            cut = cut[:stop + 1]
        else:
            # No sentence break to land on: end on a whole word, and mark it.
            space = cut.rfind(" ")
            cut = (cut[:space] if space > 120 else cut).rstrip(" ,;:") + "…"
    rest = rationale[len(cut.rstrip("…")):].strip()
    if rest and cut.rstrip().endswith(";"):
        cut = cut.rstrip().rstrip(";") + "…"

    supports = h.get("evidence_for") or []
    against = h.get("evidence_against") or []
    source_html = source_chips(h)
    experiment_html = experiment_chips(h, pages)

    detail_parts = []
    if rest:
        detail_parts.append(f'<p class="rat">{linkify(rest)}</p>')
    if supports or against:
        detail_parts.append(f"""<div class="ev">
            <div>
              <h4 class="ev-h">What supports it</h4>
              <ul class="ev-list">
              {evidence_list(supports, "for") or '<li class="muted">Nothing recorded yet.</li>'}
              </ul>
            </div>
            <div>
              <h4 class="ev-h against">What argues against it</h4>
              <ul class="ev-list">
              {evidence_list(against, "against") or '<li class="muted">Nothing recorded yet.</li>'}
              </ul>
            </div>
          </div>""")
    if route_line:
        detail_parts.append(route_line)
    if trial_rows:
        detail_parts.append(
            '<div><h4 class="ev-h">Huntington\'s trials of this drug</h4>'
            '<ul class="ev-list">' + "".join(trial_rows) + "</ul></div>")
    if fals and fals.get("summary"):
        detail_parts.append(
            '<p class="note"><span class="note-h">Counter-evidence search</span> '
            + linkify(str(fals["summary"])) + "</p>")
    detail_parts.append(
        '<div><h4 class="ev-h">Papers and trials named in this entry</h4>'
        '<p class="note">Every identifier recorded anywhere in this entry. A chip here is not a '
        'citation of each line above: where a line has a source, the identifier is in the line itself.</p>'
        f'<div class="chips">{experiment_html}\n            {source_html}</div></div>')

    # The one control that opens everything, labelled with what is inside.
    counts = []
    if supports:
        counts.append(f"{len(supports)} for")
    if against:
        counts.append(f"{len(against)} against")
    if trial_rows:
        counts.append(f"{len(trial_rows)} trial" + ("s" if len(trial_rows) > 1 else ""))
    summary_label = "Evidence and sources" + (" · " + ", ".join(counts) if counts else "")

    updated = str((h.get("dates") or [""])[-1])[:10]

    return f'''
    <article class="hyp-card row" data-group="{esc(group_of(status))}" data-score="{score}" id="{esc(hid)}">
      <div class="num">
        <span class="num-v">{score}</span>
        <span class="num-u">/100</span>
        <span class="num-rail {band}"><i style="width:{max(score, 4)}%"></i></span>
      </div>
      <div class="rowbody">
        <h3>{linkify(h.get("drug") or "Unnamed candidate")}</h3>
        <p class="target">{linkify(h.get("target") or "not recorded")}</p>
        <p class="badges">{"".join(badges)}</p>
        <p class="rat">{linkify(cut)}</p>
        <details>
          <summary>{esc(summary_label)}</summary>
          <div class="detail">
          {"".join(detail_parts)}
          </div>
        </details>
        <p class="rowfoot">{esc(hid)}{f" · scored {esc(updated)}" if updated else ""}</p>
      </div>
    </article>'''


def build(tracker: dict, validation: dict, falsification: dict) -> str:
    hypotheses = tracker.get("hypotheses") or []
    ranked = sorted(hypotheses, key=lambda h: (score_of(h), str((h.get("dates") or [""])[-1])), reverse=True)
    pages = experiment_pages()
    routes = load(ROUTE_FILE)
    route_legend, route_counts = route_summary(routes)
    cards = "\n".join(card(h, validation, falsification, pages, routes)
                      for h in ranked)

    counts = {key: 0 for key, _ in STATUS_GROUPS}
    counts["all"] = len(ranked)
    for h in ranked:
        counts[group_of(str(h.get("status") or "exploring"))] += 1

    tabs = "\n      ".join(
        f'<button type="button" data-group-filter="{key}" class="f-btn{" on" if key == "all" else ""}">'
        f'{esc(label)} <span class="f-n">{counts.get(key, 0)}</span></button>'
        for key, label in STATUS_GROUPS
    )

    steps = [
        ("Papers", 'Open-access HD papers are pulled from PubMed daily and chunked by section. '
                   '<a href="chat.html" class="src">Ask them anything</a>.'),
        ("Experiments", 'A model reads a slice of that corpus and proposes mechanisms. '
                        '<a href="research.html" class="src">Every run is written up</a>, including the ones that failed.'),
        ("Score", "Each idea gets a 0 to 100 triage score for mechanism, evidence and novelty. "
                  "It is a sorting number, not a measure of efficacy."),
        ("Reality check", "Candidates are cross-referenced against ClinicalTrials.gov, so clinical "
                          "momentum is told apart from speculation."),
        ("Counter-evidence", "A second pass searches for papers that would weaken the idea, and "
                             "records the verdict on the row."),
    ]
    steps_html = "\n      ".join(
        f'<li><span class="step-n">{n + 1}</span><b>{esc(title)}</b> {body}</li>'
        for n, (title, body) in enumerate(steps)
    )

    validated_at = esc(str(load("clinical_validation.json").get("validated_at", ""))[:10])
    fals_at = esc(str(load("falsification_report.json").get("generated_at", ""))[:10])
    last_run = esc(str(tracker.get("last_run", ""))[:10])

    return f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>Drug ideas, scored and sourced | HD Research Hub</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg"/>
<meta name="description" content="Every AI-generated Huntington's Disease drug repurposing hypothesis we track, scored, with the evidence for and against each one and its ClinicalTrials.gov cross-reference."/>
<link rel="canonical" href="https://hdresearch.xyz/hypotheses.html"/>
<meta property="og:type" content="article"/>
<meta property="og:site_name" content="HD Research Hub"/>
<meta property="og:title" content="Drug hypotheses, grounded in real clinical trials"/>
<meta property="og:description" content="AI-scored HD drug candidates, cross-referenced against ClinicalTrials.gov so you can tell clinical momentum from speculation."/>
<meta property="og:url" content="https://hdresearch.xyz/hypotheses.html"/>
<meta property="og:image" content="https://hdresearch.xyz/og-image.svg"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:image" content="https://hdresearch.xyz/og-image.svg"/>
<script src="analytics.js"></script>
<script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600&display=swap" rel="stylesheet"/>
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
<link href="shared.css" rel="stylesheet"/>
<style>
/* Drug ideas has a look of its own: white paper, hairlines, a score in the
   margin and no boxes. IBM Plex Sans carries the text and IBM Plex Mono the
   labels, dates and numerals, which reads as a lab record rather than a
   brand. One accent colour, used sparingly. */
:root {{
  --ink: #121214; --ink-2: #2b2b30; --ink-3: #4a4a51; --muted: #6c6c73;
  --rule: #e9e9e6; --accent: #8a1c1c; --accent-soft: #ead6d6;
  --clinical: #2f6b4c;
  --disp: 'IBM Plex Sans', Inter, system-ui, sans-serif;
  --micro: 'IBM Plex Mono', ui-monospace, SFMono-Regular, monospace;
}}
body.ideas {{ background: #fff; color: var(--ink); font-family: var(--disp); font-size: 18px; line-height: 1.6; }}
body.ideas .wrap {{ max-width: 900px; margin: 0 auto; padding: 0 24px 80px; }}
/* The shared nav is warm by default. On this page it is quiet. */
body.ideas header[data-universal-nav], body.ideas > header, body.ideas nav.sticky {{ background: #fff !important; box-shadow: none !important; border-bottom: 1px solid var(--rule); backdrop-filter: none !important; }}
body.ideas header a.text-amber-700, body.ideas nav a.text-amber-700 {{ color: var(--ink) !important; }}
body.ideas header a.bg-amber-500, body.ideas nav a.bg-amber-500 {{ background: var(--ink) !important; border-radius: 6px; }}
body.ideas .kicker {{ font: 600 12px var(--micro); letter-spacing: .17em; text-transform: uppercase; color: var(--accent); margin: 52px 0 12px; }}
body.ideas h1 {{ font: 600 clamp(40px, 6.6vw, 66px)/1.03 var(--disp); letter-spacing: -.03em; margin: 0 0 24px; }}
body.ideas .lead {{ font: 400 clamp(20px, 2.4vw, 22px)/1.5 var(--disp); letter-spacing: -.005em; max-width: 34em; margin: 0 0 20px; color: var(--ink); }}
body.ideas .caution {{ font-size: 16px; color: var(--ink-3); max-width: 44em; margin: 0 0 22px; }}
body.ideas .dates {{ font-size: 14px; color: var(--ink-3); padding-bottom: 40px; border-bottom: 1px solid var(--rule); }}
body.ideas .dates b {{ font: 500 14px var(--micro); color: var(--ink); }}
body.ideas h2.sect {{ font: 600 12px var(--micro) !important; letter-spacing: .17em; text-transform: uppercase; color: var(--muted); margin: 46px 0 20px; }}
body.ideas .crc h2 {{ font-size: 12px !important; }}
/* The shared nav's warm pills are neutral here too. */
body.ideas header .bg-amber-50, body.ideas nav .bg-amber-50 {{ background: #fff !important; }}
body.ideas header .border-amber-200, body.ideas nav .border-amber-200 {{ border-color: var(--rule) !important; }}
body.ideas header .text-amber-800, body.ideas nav .text-amber-800, body.ideas header .text-amber-600, body.ideas nav .text-amber-600 {{ color: var(--ink-3) !important; }}
body.ideas ol.steps {{ list-style: none; margin: 0 0 24px; padding: 0; font-size: 16px; color: var(--ink-3); }}
@media (min-width: 720px) {{ body.ideas ol.steps {{ columns: 2; column-gap: 48px; }} }}
body.ideas ol.steps li {{ break-inside: avoid; margin: 0 0 15px; padding-left: 38px; position: relative; line-height: 1.5; }}
body.ideas ol.steps li b {{ color: var(--ink); font-weight: 600; }}
body.ideas .step-n {{ position: absolute; left: 0; top: 1px; width: 26px; height: 26px; border: 1px solid var(--accent-soft); border-radius: 4px; display: grid; place-items: center; font: 600 12px var(--micro); color: var(--accent); }}
body.ideas .stop {{ border-left: 2px solid var(--accent-soft); padding: 2px 0 2px 18px; margin: 0 0 8px; font-size: 16px; color: var(--ink-2); max-width: 44em; }}
body.ideas .legend {{ display: flex; flex-wrap: wrap; gap: 20px; font-size: 14px; color: var(--muted); margin: 0 0 18px; }}
body.ideas .legend i {{ display: inline-block; width: 22px; height: 3px; margin-right: 8px; vertical-align: middle; }}
body.ideas .filters {{ display: flex; flex-wrap: wrap; gap: 26px; border-bottom: 1px solid var(--ink); padding-bottom: 11px; margin-bottom: 18px; }}
body.ideas .f-btn {{ background: none; border: 0; padding: 0 0 2px; font: 400 15px var(--disp); color: var(--ink-3); cursor: pointer; }}
body.ideas .f-btn .f-n {{ color: var(--muted); font: 500 13px var(--micro); }}
body.ideas .f-btn.on {{ color: var(--ink); font-weight: 600; box-shadow: 0 2px 0 var(--accent); }}
body.ideas .f-btn:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 3px; }}
body.ideas .search {{ display: block; position: relative; margin: 0 0 10px; }}
body.ideas .search input {{ width: 100%; border: 0; border-bottom: 1px solid var(--rule); background: #fff; padding: 12px 0 12px 30px; font-size: 16px; color: var(--ink); }}
body.ideas .search input:focus {{ outline: none; border-bottom-color: var(--accent); }}
body.ideas .search .material-symbols-outlined {{ position: absolute; left: 0; top: 50%; transform: translateY(-50%); color: var(--muted); font-size: 20px; }}
body.ideas .count {{ font-size: 14px; color: var(--muted); margin: 0 0 6px; }}
body.ideas .row {{ display: grid; grid-template-columns: 96px 1fr; gap: 30px; padding: 32px 0; border-bottom: 1px solid var(--rule); }}
@media (max-width: 640px) {{ body.ideas .row {{ grid-template-columns: 1fr; gap: 10px; padding: 26px 0; }} }}
body.ideas .num {{ text-align: right; }}
@media (max-width: 640px) {{ body.ideas .num {{ text-align: left; }} }}
body.ideas .num-v {{ font: 500 42px/1 var(--micro); letter-spacing: -.03em; font-variant-numeric: tabular-nums; }}
body.ideas .num-u {{ font: 500 11px var(--micro); letter-spacing: .1em; color: #9a9aa0; margin-left: 3px; }}
body.ideas .num-rail {{ display: block; height: 3px; background: #f0f0ed; margin-top: 10px; }}
@media (max-width: 640px) {{ body.ideas .num-rail {{ max-width: 120px; }} }}
body.ideas .num-rail i {{ display: block; height: 100%; }}
body.ideas .num-rail.strong i {{ background: var(--accent); }}
body.ideas .num-rail.mid i {{ background: #9a9aa0; }}
body.ideas .num-rail.low i {{ background: #d7d7d2; }}
body.ideas .rowbody h3 {{ font: 600 23px/1.3 var(--disp); letter-spacing: -.015em; margin: 0 0 6px; color: var(--ink); }}
body.ideas .target {{ margin: 0 0 12px; font-size: 16px; color: var(--ink-3); }}
body.ideas .badges {{ margin: 0 0 14px; display: flex; flex-wrap: wrap; gap: 8px 16px; }}
body.ideas .badge {{ font: 600 11px var(--micro); letter-spacing: .13em; text-transform: uppercase; color: var(--muted); }}
body.ideas .badge.clinical {{ color: var(--clinical); }}
body.ideas .badge.caution {{ color: var(--accent); }}
/* The delivery route reads as a chip, because it is a different kind of fact
   from the clinical status: it is our reading, not a registry record. */
body.ideas .badge.route {{ border-left: 3px solid currentColor; padding-left: 7px; }}
body.ideas .badge.route-oral_proven {{ color: #166A4C; }}
body.ideas .badge.route-oral_unproven {{ color: #8A6A1F; }}
body.ideas .badge.route-brain_direct {{ color: #16324F; }}
body.ideas .badge.route-no_route {{ color: #7F1D1D; }}
body.ideas .badge.route-not_a_drug {{ color: #6B7280; }}
body.ideas .route-line {{ margin: 0 0 12px; font-size: 16px; color: var(--ink-2); max-width: 70ch; }}
body.ideas .route-h {{ display: block; font: 600 11px var(--micro); letter-spacing: .13em; text-transform: uppercase; color: var(--muted); margin-bottom: 3px; }}
body.ideas .rat {{ margin: 0 0 14px; font-size: 17px; color: var(--ink-2); max-width: 46em; }}
body.ideas details > summary {{ list-style: none; cursor: pointer; font-size: 15px; color: var(--accent); border-bottom: 1px solid var(--accent-soft); display: inline-block; padding-bottom: 1px; }}
body.ideas details > summary::-webkit-details-marker {{ display: none; }}
body.ideas details > summary:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 3px; }}
body.ideas .detail {{ margin-top: 22px; padding-top: 20px; border-top: 1px solid var(--rule); display: grid; gap: 22px; }}
body.ideas .ev {{ display: grid; gap: 28px; }}
@media (min-width: 720px) {{ body.ideas .ev {{ grid-template-columns: 1fr 1fr; }} }}
body.ideas .ev-h {{ font: 600 11px var(--micro); letter-spacing: .14em; text-transform: uppercase; color: var(--clinical); margin: 0 0 10px; }}
body.ideas .ev-h.against {{ color: var(--accent); }}
body.ideas .ev-list {{ margin: 0; padding-left: 18px; font-size: 15px; line-height: 1.55; color: var(--ink-3); }}
body.ideas .ev-list li {{ margin-bottom: 8px; }}
body.ideas .note {{ margin: 0; font-size: 15px; color: var(--ink-3); border-left: 2px solid var(--rule); padding-left: 16px; }}
body.ideas .note-h {{ font: 600 11px var(--micro); letter-spacing: .13em; text-transform: uppercase; color: var(--muted); margin-right: 8px; }}
body.ideas .chips {{ display: flex; flex-wrap: wrap; gap: 8px; }}
body.ideas .chip {{ font: 500 13px var(--micro); color: var(--ink-3); border: 1px solid var(--rule); border-radius: 4px; padding: 4px 9px; text-decoration: none; }}
body.ideas .chip:hover {{ border-color: var(--accent-soft); color: var(--accent); }}
body.ideas .chip-exp {{ color: var(--accent); border-color: var(--accent-soft); }}
body.ideas .rowfoot {{ margin: 16px 0 0; font: 500 12px var(--micro); letter-spacing: .06em; color: #9a9aa0; }}
body.ideas .muted {{ color: var(--muted); }}
body.ideas .mark {{ display: inline-block; margin-left: 8px; font-family: var(--mono); font-size: 11px;
  letter-spacing: 0.04em; text-transform: uppercase; color: var(--muted); white-space: nowrap; }}
body.ideas .mark::before {{ content: "\2022"; margin-right: 6px; }}
body.ideas .mark.warn {{ color: var(--accent); }}
body.ideas a.src {{ color: var(--accent); text-decoration: none; border-bottom: 1px solid var(--accent-soft); }}
body.ideas .closing {{ border-top: 1px solid var(--rule); margin-top: 48px; padding-top: 28px; font-size: 15px; color: var(--ink-3); }}
body.ideas .crc {{ border: 1px solid var(--rule); padding: 22px 24px; margin: 0 0 40px; }}
body.ideas .crc h2 {{ font: 600 12px var(--micro); letter-spacing: .17em; text-transform: uppercase; color: var(--clinical); margin: 0 0 12px; }}
body.ideas .crc-n {{ display: grid; gap: 18px; margin: 18px 0; }}
@media (min-width: 640px) {{ body.ideas .crc-n {{ grid-template-columns: repeat(3, 1fr); }} }}
body.ideas .crc-n div b {{ display: block; font: 500 32px/1 var(--micro); letter-spacing: -.03em; }}
body.ideas .crc-n div span {{ font-size: 14px; color: var(--ink-3); }}
body.ideas .crc-row {{ display: flex; flex-wrap: wrap; gap: 10px; align-items: center; font-size: 14px; padding: 7px 0; border-top: 1px solid var(--rule); }}
</style>
</head>
<body class="ideas antialiased min-h-screen">

<header data-universal-nav="true" class="sticky top-0 z-50">
  <div class="flex justify-between items-center max-w-5xl mx-auto px-6 h-16">
    <a href="index.html" class="text-lg font-semibold tracking-tight text-amber-700">HD Research Hub</a>
    <div class="flex items-center gap-3">
      <div id="google_translate_element"></div>
      <a href="chat.html" class="bg-amber-500 text-white px-4 py-2 text-sm font-semibold">Ask HD Research</a>
    </div>
  </div>
</header>

<main id="main-content" class="wrap">

  <p class="kicker">Open, scored and sourced</p>
  <h1>Drug ideas</h1>
  <p class="lead">{counts.get("all", 0)} drug repurposing candidates for Huntington's disease, each scored 0 to 100, each with the evidence for and against it and the sources behind both.</p>
  <p class="caution">These are computational ideas, not findings. None has been tested in an animal or a person by us. The score is a triage number from a language model reading published literature, not a measure of efficacy. We are data scientists, not doctors, and nothing here is medical advice.</p>
  <p class="dates">Scores refreshed <b>{last_run or "not recorded"}</b> &nbsp;/&nbsp; Trial cross-reference <b>{validated_at or "not recorded"}</b> &nbsp;/&nbsp; Counter-evidence search <b>{fals_at or "not recorded"}</b></p>

  <!-- Where a hypothesis on this page comes from, and where it stops. -->
  <section aria-labelledby="pipeline-heading">
    <h2 class="sect" id="pipeline-heading">How an idea gets on this page</h2>
    <ol class="steps">
      {steps_html}
    </ol>
    <p class="stop">Where it stops: none of these candidates has been tested in a cell or an animal by this project. The step after scoring is a real preclinical study, and that needs people who run them. If that is you, <a href="collaborate.html" class="src">here is what we would ask</a>.</p>
  </section>

  <section class="crc">
    <h2 class="sect">Could it even reach the brain?</h2>
    <p class="stop">A drug can be right about the target and still have no way in. Every candidate below now carries one of five route labels, and the counts say a lot on their own: {route_counts}. The label is <b>our reading</b> of the drug's class and what has been published about its brain penetration, not a company statement and not something we measured. For the programmes that are actually in trials, grouped the same way, see the <a href="programmes.html" class="src">programme tracker</a>.</p>
    <div class="legend">{route_legend}</div>
  </section>

  <h2 class="sect">The candidates</h2>

  <!-- Clinical reality check, populated from data/clinical_validation.json -->
  <section id="clinical-reality-check" class="crc hidden">
    <h2>Clinical reality check <span id="crc-source" class="muted"></span></h2>
    <p class="muted" style="font-size:15px;">We cross-reference tracked hypotheses against <a href="https://clinicaltrials.gov" target="_blank" rel="noopener noreferrer" class="src">ClinicalTrials.gov</a>, real trials, not model output. Candidates added after the last cross-reference run carry no verdict yet.</p>
    <div class="crc-n">
      <div><b id="crc-hd">&ndash;</b><span>in real HD trials</span></div>
      <div><b id="crc-other">&ndash;</b><span>in trials for other diseases, repurposing-ready</span></div>
      <div><b id="crc-none">&ndash;</b><span>no trials yet, speculative</span></div>
    </div>
    <div id="crc-hd-list"></div>
  </section>

  <div class="legend">
    <span><i style="background:#8a1c1c"></i>85 to 100, strong signal</span>
    <span><i style="background:#9a9aa0"></i>70 to 84, promising</span>
    <span><i style="background:#d7d7d2"></i>under 70, early exploration</span>
  </div>

  <div class="filters" id="filters">
      {tabs}
  </div>

  <label class="search">
    <span class="sr-only">Search hypotheses by drug, target or mechanism</span>
    <span class="material-symbols-outlined" translate="no" aria-hidden="true">search</span>
    <input id="hyp-search" type="search" placeholder="Search by drug, target or mechanism (try MSH3, metabolic, GLP-1)"/>
  </label>

  <p class="count" id="hyp-count" role="status" aria-live="polite"></p>

  <div id="hypotheses-list">
{cards}
  </div>

  <p class="hidden count" id="hyp-empty">Nothing matches that search. Try a drug name, a gene, or a mechanism.</p>

  <section class="closing">
    <p>AI-generated hypotheses for educational purposes only. Not clinical advice. Scores reflect mechanistic plausibility based on published literature, not clinical trial evidence. Generated from <code>data/hypotheses_tracker.json</code>, cross-referenced against ClinicalTrials.gov and PubMed. <a href="chat.html" class="src">Ask the chatbot</a> about any of these candidates, or <a href="collaborate.html" class="src">tell us where one is wrong</a>.</p>
  </section>

</main>

<script>
(function () {{
  var cards = Array.prototype.slice.call(document.querySelectorAll('.hyp-card'));
  var countEl = document.getElementById('hyp-count');
  var emptyEl = document.getElementById('hyp-empty');
  var searchEl = document.getElementById('hyp-search');
  var activeGroup = 'all';

  function apply() {{
    var needle = (searchEl.value || '').trim().toLowerCase();
    var shown = 0;
    cards.forEach(function (card) {{
      var groupOk = activeGroup === 'all' || card.dataset.group === activeGroup;
      var textOk = !needle || card.textContent.toLowerCase().indexOf(needle) !== -1;
      var visible = groupOk && textOk;
      card.style.display = visible ? '' : 'none';
      if (visible) shown++;
      // A search term may sit in the folded detail; show it rather than hide it.
      var details = card.querySelector('details');
      if (details && needle) {{
        var lead = card.querySelector('h3').textContent + ' ' + (card.querySelector('.target') || {{}}).textContent;
        details.open = visible && lead.toLowerCase().indexOf(needle) === -1;
      }} else if (details && !needle) {{
        details.open = false;
      }}
    }});
    countEl.textContent = 'Showing ' + shown + ' of ' + cards.length + ' hypotheses';
    emptyEl.classList.toggle('hidden', shown !== 0);
  }}

  document.querySelectorAll('[data-group-filter]').forEach(function (btn) {{
    btn.addEventListener('click', function () {{
      activeGroup = btn.dataset.groupFilter;
      document.querySelectorAll('[data-group-filter]').forEach(function (other) {{
        other.className = 'f-btn' + (other === btn ? ' on' : '');
      }});
      apply();
    }});
  }});

  searchEl.addEventListener('input', apply);

  apply();
}})();

// Clinical reality check, load real trial validation and render the banner.
(function () {{
  fetch('data/clinical_validation.json')
    .then(function (r) {{ return r.ok ? r.json() : null; }})
    .then(function (data) {{
      if (!data || !data.results) return;
      var results = data.results;
      var counts = {{ in_hd_trials: 0, drug_in_other_trials: 0, no_trials_found: 0 }};
      var hdList = [];
      Object.keys(results).forEach(function (hid) {{
        var r = results[hid];
        if (counts[r.verdict] !== undefined) counts[r.verdict]++;
        if (r.verdict === 'in_hd_trials' && r.trials && r.trials.length) {{
          hdList.push(r);
        }}
      }});
      document.getElementById('crc-hd').textContent = counts.in_hd_trials;
      document.getElementById('crc-other').textContent = counts.drug_in_other_trials;
      document.getElementById('crc-none').textContent = counts.no_trials_found;
      if (data.validated_at) {{
        document.getElementById('crc-source').textContent =
          'Checked ' + data.validated_at.slice(0, 10);
      }}
      var listEl = document.getElementById('crc-hd-list');
      hdList.forEach(function (r) {{
        var t = r.trials[0];
        var row = document.createElement('div');
        row.className = 'crc-row';
        var name = document.createElement('span');
        name.style.fontWeight = '600';
        name.textContent = (r.drug.split('/')[0].split('(')[0]).trim();
        var phase = document.createElement('span');
        phase.className = 'muted';
        phase.textContent = (t.phase || 'N/A') + ' \u00b7 ' + (t.status || '');
        var link = document.createElement('a');
        link.href = 'https://clinicaltrials.gov/study/' + t.nct_id;
        link.target = '_blank'; link.rel = 'noopener noreferrer';
        link.className = 'src';
        link.style.marginLeft = 'auto';
        link.textContent = t.nct_id;
        row.appendChild(name); row.appendChild(phase); row.appendChild(link);
        listEl.appendChild(row);
      }});
      document.getElementById('clinical-reality-check').classList.remove('hidden');
    }})
    .catch(function () {{ /* banner stays hidden if validation data is absent */ }});
}})();
</script>
<footer data-universal-footer="true" class="text-center py-4 px-4"><p class="text-xs text-stone-500">For education only, not medical advice. For HD support, visit <a href="https://hdsa.org" target="_blank" rel="noopener noreferrer" class="underline text-stone-600">hdsa.org</a>.</p></footer>
<script src="shared.js"></script>
</body></html>
'''


def render() -> str:
    tracker = load("hypotheses_tracker.json")
    validation = (load("clinical_validation.json") or {}).get("results") or {}
    falsification = {row.get("id"): row
                     for row in ((load("falsification_report.json") or {}).get("results") or [])
                     if isinstance(row, dict)}
    return build(tracker, validation, falsification)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="exit non-zero if hypotheses.html differs from the data")
    args = parser.parse_args()

    markup = render()
    if args.check:
        current = OUTPUT.read_text() if OUTPUT.exists() else ""
        if current != markup:
            print("hypotheses.html is stale. Run: python3 scripts/build_hypotheses.py", file=sys.stderr)
            return 1
        print("hypotheses.html matches the tracked data.")
        return 0

    OUTPUT.write_text(markup)
    count = len((load("hypotheses_tracker.json").get("hypotheses") or []))
    print(f"Wrote {OUTPUT.relative_to(ROOT)} with {count} hypotheses.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
