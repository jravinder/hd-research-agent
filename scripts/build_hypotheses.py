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
DATA = ROOT / "data"
OUTPUT = ROOT / "hypotheses.html"

PMID_RE = re.compile(r"\b(\d{7,9})\b")
NCT_RE = re.compile(r"\b(NCT\d{8})\b")
EXP_RE = re.compile(r"\b(EXP-\d{3})\b")

# Status label and colour band. Clinical reality first: what a reader wants to
# know is how far a candidate has actually travelled.
STATUS_STYLES = {
    "regulatory_submission": ("Regulatory submission", "bg-green-100 text-green-800"),
    "in_trials": ("In HD trials", "bg-green-100 text-green-800"),
    "clinical_stage": ("Clinical stage", "bg-green-100 text-green-800"),
    "known_tested": ("Already tested in HD", "bg-stone-200 text-stone-700"),
    "terminated": ("Programme stopped", "bg-stone-200 text-stone-700"),
    "preclinical": ("Preclinical", "bg-amber-100 text-amber-800"),
    "exploring": ("Early exploration", "bg-stone-100 text-stone-600"),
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
    "in_hd_trials": ("In a real HD trial", "bg-green-50 text-green-800 border-green-200"),
    "drug_in_other_trials": ("In trials for other conditions", "bg-amber-50 text-amber-800 border-amber-200"),
    "no_trials_found": ("No trials found", "bg-stone-50 text-stone-600 border-stone-200"),
    "not_verified": ("Not verified", "bg-stone-50 text-stone-600 border-stone-200"),
}

FALSIFICATION_LABELS = {
    "weakened": ("Counter-evidence weakens this", "bg-rose-50 text-rose-800 border-rose-200"),
    "survives": ("Survived a counter-evidence search", "bg-green-50 text-green-800 border-green-200"),
    "no_counter_evidence_found": ("No counter-evidence found yet", "bg-stone-50 text-stone-600 border-stone-200"),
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


def score_colour(score: int):
    """Text, bar and card-edge colours for a score band."""
    if score >= 85:
        return "text-amber-800", "bg-amber-500", "border-l-amber-400", "bg-amber-50"
    if score >= 70:
        return "text-yellow-700", "bg-yellow-400", "border-l-yellow-300", "bg-yellow-50"
    return "text-stone-600", "bg-stone-400", "border-l-stone-300", "bg-stone-50"


def evidence_text(entry) -> str:
    """Tracker entries are either a plain string or {pmid, finding}."""
    if isinstance(entry, dict):
        finding = str(entry.get("finding") or entry.get("text") or "")
        pmid = str(entry.get("pmid") or "")
        return f"{finding} [{pmid}]" if pmid else finding
    return str(entry or "")


def linkify(text_value: str) -> str:
    """Escape, then link bare PMIDs and NCT numbers back to their source.

    Tracker prose carries em dashes from the model. The house style has none,
    so they are rendered as commas. Nothing else about the text changes.
    """
    out = esc(str(text_value or "").replace(" — ", ", ").replace("—", ", "))
    out = NCT_RE.sub(
        lambda m: f'<a href="https://clinicaltrials.gov/study/{m.group(1)}" target="_blank" '
                  f'rel="noopener noreferrer" class="text-amber-800 underline font-semibold">{m.group(1)}</a>',
        out,
    )
    out = PMID_RE.sub(
        lambda m: f'<a href="https://pubmed.ncbi.nlm.nih.gov/{m.group(1)}/" target="_blank" '
                  f'rel="noopener noreferrer" class="text-amber-800 underline font-semibold">{m.group(1)}</a>',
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
            f'<a href="{href}" class="text-sm font-semibold bg-amber-50 hover:bg-amber-100 '
            f'text-amber-800 px-2 py-1 rounded">From {exp}</a>'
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
            f'class="text-sm font-mono bg-stone-100 hover:bg-amber-100 text-stone-800 px-2 py-1 rounded">{nct}</a>'
        )
    for pmid in dict.fromkeys(PMID_RE.findall(blob)):
        chips.append(
            f'<a href="https://pubmed.ncbi.nlm.nih.gov/{pmid}/" target="_blank" rel="noopener noreferrer" '
            f'class="text-sm font-mono bg-stone-100 hover:bg-amber-100 text-stone-800 px-2 py-1 rounded">PMID {pmid}</a>'
        )
    if not chips:
        return ('<span class="text-sm text-stone-600">No PubMed or trial identifier recorded yet. '
                'Treat this one as an untested idea.</span>')
    return "\n            ".join(chips[:10])


def evidence_list(entries, tone: str) -> str:
    rows = []
    marks = {"for": ("✓", "text-green-700"), "against": ("✗", "text-rose-700")}
    mark, colour = marks[tone]
    for entry in entries[:6]:
        body = evidence_text(entry).strip()
        if not body:
            continue
        rows.append(
            f'<li class="flex gap-2 text-base text-stone-800 leading-relaxed">'
            f'<span class="{colour} font-bold shrink-0" aria-hidden="true">{mark}</span>'
            f'<span>{linkify(body)}</span></li>'
        )
    return "\n              ".join(rows)


def card(h: dict, validation: dict, falsification: dict, pages: dict) -> str:
    """One candidate: the headline and the verdicts first, the detail folded.

    A reader scanning 80 of these needs the name, the score, how far it has
    travelled and one paragraph of why. Everything else, the evidence lists,
    the trials, the counter-evidence search and the sources, sits behind one
    control on the card so nothing is lost and nothing shouts.
    """
    hid = str(h.get("id") or "")
    score = score_of(h)
    score_text_colour, bar_colour, edge_colour, chip_colour = score_colour(score)
    status = str(h.get("status") or "exploring")
    status_label, status_class = STATUS_STYLES.get(
        status, (status.replace("_", " ").title(), "bg-stone-100 text-stone-700"))

    badge = 'class="text-sm px-3 py-1 rounded-full font-semibold'
    badges = [f'<span {badge} {status_class}">{esc(status_label)}</span>']

    checked = validation.get(hid) or {}
    verdict = checked.get("verdict")
    trial_rows = []
    if verdict in VERDICT_LABELS:
        label, cls = VERDICT_LABELS[verdict]
        badges.append(f'<span {badge[:-10]} border {cls}">{esc(label)}</span>')
        for trial in (checked.get("trials") or [])[:3]:
            nct = str(trial.get("nct_id") or "")
            if not NCT_RE.fullmatch(nct):
                continue
            detail = " · ".join(x for x in [str(trial.get("phase") or ""),
                                            str(trial.get("status") or "")] if x)
            trial_rows.append(
                f'<li class="text-base text-stone-800 leading-relaxed">'
                f'<a href="https://clinicaltrials.gov/study/{nct}" target="_blank" '
                f'rel="noopener noreferrer" class="text-amber-800 underline font-semibold">{nct}</a> '
                f'<span class="text-stone-600">{esc(detail)}</span> '
                f'{esc(str(trial.get("title") or "")[:120])}</li>'
            )

    fals = falsification.get(hid)
    if fals and fals.get("verdict") in FALSIFICATION_LABELS:
        label, cls = FALSIFICATION_LABELS[fals["verdict"]]
        badges.append(f'<span {badge[:-10]} border {cls}">{esc(label)}</span>')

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
        detail_parts.append(
            f'<p class="text-base leading-relaxed text-stone-800">{linkify(rest)}</p>')
    if supports or against:
        detail_parts.append(f"""<div class="grid gap-5 md:grid-cols-2">
            <div>
              <h4 class="text-sm font-bold uppercase tracking-wider text-stone-600 mb-2">What supports it</h4>
              <ul class="space-y-2">
              {evidence_list(supports, "for") or '<li class="text-base text-stone-600">Nothing recorded yet.</li>'}
              </ul>
            </div>
            <div>
              <h4 class="text-sm font-bold uppercase tracking-wider text-stone-600 mb-2">What argues against it</h4>
              <ul class="space-y-2">
              {evidence_list(against, "against") or '<li class="text-base text-stone-600">Nothing recorded yet.</li>'}
              </ul>
            </div>
          </div>""")
    if trial_rows:
        detail_parts.append(
            '<div><h4 class="text-sm font-bold uppercase tracking-wider text-stone-600 mb-2">'
            "Huntington's trials of this drug</h4><ul class=\"space-y-2\">"
            + "".join(trial_rows) + "</ul></div>")
    if fals and fals.get("summary"):
        detail_parts.append(
            '<div class="bg-[#f8f4e4] rounded-xl p-4 text-base leading-relaxed text-stone-800">'
            '<span class="font-semibold">Counter-evidence search:</span> '
            + linkify(str(fals["summary"])) + "</div>")
    detail_parts.append(
        '<div><h4 class="text-sm font-bold uppercase tracking-wider text-stone-600 mb-2">Sources</h4>'
        f'<div class="flex flex-wrap items-center gap-2">{experiment_html}\n            {source_html}</div></div>')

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
    <article class="hyp-card bg-white rounded-2xl editorial-shadow border-l-4 {edge_colour} p-6 md:p-7 transition hover:-translate-y-0.5 hover:shadow-xl" data-group="{esc(group_of(status))}" data-score="{score}" id="{esc(hid)}">
      <div class="flex items-start justify-between gap-5">
        <div class="min-w-0">
          <h3 class="text-xl md:text-2xl font-bold text-stone-900 leading-snug">{linkify(h.get("drug") or "Unnamed candidate")}</h3>
          <p class="mt-2 text-base text-stone-700 leading-relaxed"><span class="font-semibold text-stone-800">Target:</span> {linkify(h.get("target") or "not recorded")}</p>
        </div>
        <div class="shrink-0 text-center">
          <div class="flex h-16 w-16 flex-col items-center justify-center rounded-full {chip_colour} border border-stone-200">
            <span class="text-2xl font-extrabold {score_text_colour} leading-none">{score}</span>
            <span class="text-[10px] font-semibold text-stone-600 mt-0.5">/100</span>
          </div>
        </div>
      </div>

      <div class="mt-4 flex flex-wrap gap-2">
        {"".join(badges)}
      </div>

      <p class="mt-4 text-base md:text-[17px] leading-relaxed text-stone-800">{linkify(cut)}</p>

      <details class="mt-4 border-t border-stone-200 pt-4">
        <summary class="inline-flex cursor-pointer items-center gap-2 rounded-full bg-amber-50 px-4 py-2 text-base font-semibold text-amber-800 hover:bg-amber-100">{esc(summary_label)}</summary>
        <div class="mt-4 space-y-5">
          {"".join(detail_parts)}
        </div>
      </details>

      <div class="mt-4 text-sm text-stone-600">{esc(hid)}{f" · scored {esc(updated)}" if updated else ""}</div>
    </article>'''


def build(tracker: dict, validation: dict, falsification: dict) -> str:
    hypotheses = tracker.get("hypotheses") or []
    ranked = sorted(hypotheses, key=lambda h: (score_of(h), str((h.get("dates") or [""])[-1])), reverse=True)
    pages = experiment_pages()
    cards = "\n".join(card(h, validation, falsification, pages) for h in ranked)

    counts = {key: 0 for key, _ in STATUS_GROUPS}
    counts["all"] = len(ranked)
    for h in ranked:
        counts[group_of(str(h.get("status") or "exploring"))] += 1

    tabs = "\n    ".join(
        f'<button type="button" data-group-filter="{key}" class="stage-btn px-5 py-2 rounded-full text-base font-semibold shadow-sm transition '
        f'{"bg-amber-600 text-white" if key == "all" else "bg-white text-stone-700 hover:bg-amber-50"}">'
        f'{esc(label)} <span class="opacity-70">{counts.get(key, 0)}</span></button>'
        for key, label in STATUS_GROUPS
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
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"/>
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
<link href="shared.css" rel="stylesheet"/>
<style>
.editorial-shadow {{ box-shadow: 0 20px 40px rgba(30,41,59,0.04); }}
.score-bar {{ transition: width 0.6s ease; }}
details > summary {{ list-style: none; }}
details > summary::-webkit-details-marker {{ display: none; }}
details > summary::before {{ content: "+ "; font-weight: 700; }}
details[open] > summary::before {{ content: "- "; }}
details > summary:focus-visible {{ outline: 2px solid #b45309; outline-offset: 3px; border-radius: 999px; }}
.hyp-card {{ transition: transform .18s ease, box-shadow .18s ease; }}
@media (prefers-reduced-motion: reduce) {{
  .hyp-card, .score-bar {{ transition: none; }}
  .hyp-card:hover {{ transform: none; }}
}}
</style>
</head>
<body class="bg-[#fdf9e9] text-[#1c1c13] antialiased min-h-screen" style="font-size:18px;">

<header data-universal-nav="true" class="sticky top-0 z-50 bg-[#fdf9e9]/80 backdrop-blur-md shadow-sm">
  <div class="flex justify-between items-center max-w-5xl mx-auto px-6 h-16">
    <a href="index.html" class="text-lg font-semibold tracking-tight text-stone-900 flex items-center gap-2">
      <span class="material-symbols-outlined text-amber-700">arrow_back</span> HD Research Hub
    </a>
    <div class="flex items-center gap-3">
      <div id="google_translate_element"></div>
      <a href="chat.html" class="text-amber-700 text-sm font-semibold flex items-center gap-1"><span class="material-symbols-outlined text-sm">chat</span> Ask HD Research</a>
    </div>
  </div>
</header>

<main id="main-content" class="max-w-5xl mx-auto px-6 pb-20">

  <section class="mt-8 mb-12 rounded-3xl border border-amber-200/70 bg-gradient-to-b from-[#fdefc9] via-[#fdf6e0] to-[#fdf9e9] px-6 py-12 md:px-12 md:py-16">
    <p class="inline-flex items-center gap-2 rounded-full bg-white/80 px-4 py-1.5 text-sm font-semibold text-amber-800 shadow-sm">
      <span class="material-symbols-outlined text-[18px]" translate="no">lightbulb</span> Open, scored, and sourced
    </p>
    <h1 class="mt-5 text-4xl md:text-6xl font-extrabold tracking-tighter text-stone-900 leading-[1.05]">Drug ideas</h1>
    <p class="mt-5 max-w-3xl text-xl md:text-2xl text-stone-700 leading-relaxed">{counts.get("all", 0)} drug repurposing candidates for Huntington's disease, each scored 0 to 100, each with the evidence for and against it and the sources behind both.</p>
    <p class="mt-5 max-w-3xl text-base text-stone-700 leading-relaxed">These are computational ideas, not findings. None has been tested in an animal or a person by us. The score is a triage number from a language model reading published literature, not a measure of efficacy. We are data scientists, not doctors, and nothing here is medical advice.</p>
    <dl class="mt-7 flex flex-wrap gap-2">
      <div class="rounded-full bg-white/80 px-4 py-2 text-sm shadow-sm"><dt class="inline font-semibold text-stone-800">Scores refreshed</dt> <dd class="inline text-stone-600">{last_run or "not recorded"}</dd></div>
      <div class="rounded-full bg-white/80 px-4 py-2 text-sm shadow-sm"><dt class="inline font-semibold text-stone-800">Trial cross-reference</dt> <dd class="inline text-stone-600">{validated_at or "not recorded"}</dd></div>
      <div class="rounded-full bg-white/80 px-4 py-2 text-sm shadow-sm"><dt class="inline font-semibold text-stone-800">Counter-evidence search</dt> <dd class="inline text-stone-600">{fals_at or "not recorded"}</dd></div>
    </dl>
  </section>

  <!-- Where a hypothesis on this page comes from, and where it stops. -->
  <section class="mb-12 bg-white rounded-3xl editorial-shadow p-6 md:p-8" aria-labelledby="pipeline-heading">
    <h2 id="pipeline-heading" class="flex items-center gap-3 text-2xl font-bold text-stone-900 mb-2"><span class="material-symbols-outlined text-amber-600" translate="no">route</span>How an idea gets on this page</h2>
    <p class="text-base text-stone-700 leading-relaxed mb-6 max-w-3xl">Each candidate travels the same five steps. Every step is open, and so is each step's date, so you can see what is fresh and what is not.</p>
    <ol class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 text-base">
      <li class="rounded-2xl bg-[#fdf6e3] p-5">
        <div class="flex items-center gap-3 mb-2">
          <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-amber-500 text-white font-bold">1</span>
          <span class="font-bold text-stone-900">Papers</span>
        </div>
        <p class="text-stone-700 leading-relaxed">Open-access HD papers are pulled from PubMed daily and chunked by section. <a href="chat.html" class="text-amber-800 underline font-semibold">Ask them anything</a>.</p>
      </li>
      <li class="rounded-2xl bg-[#fdf6e3] p-5">
        <div class="flex items-center gap-3 mb-2">
          <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-amber-500 text-white font-bold">2</span>
          <span class="font-bold text-stone-900">Experiments</span>
        </div>
        <p class="text-stone-700 leading-relaxed">A model reads a slice of that corpus and proposes mechanisms. <a href="research.html" class="text-amber-800 underline font-semibold">Every run is written up</a>, including the ones that failed.</p>
      </li>
      <li class="rounded-2xl bg-[#fdf6e3] p-5">
        <div class="flex items-center gap-3 mb-2">
          <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-amber-500 text-white font-bold">3</span>
          <span class="font-bold text-stone-900">Score</span>
        </div>
        <p class="text-stone-700 leading-relaxed">Each idea gets a 0 to 100 triage score for mechanism, evidence and novelty. It is a sorting number, not a measure of efficacy.</p>
      </li>
      <li class="rounded-2xl bg-[#fdf6e3] p-5">
        <div class="flex items-center gap-3 mb-2">
          <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-amber-500 text-white font-bold">4</span>
          <span class="font-bold text-stone-900">Reality check</span>
        </div>
        <p class="text-stone-700 leading-relaxed">Candidates are cross-referenced against ClinicalTrials.gov, so clinical momentum is told apart from speculation.</p>
      </li>
      <li class="rounded-2xl bg-[#fdf6e3] p-5">
        <div class="flex items-center gap-3 mb-2">
          <span class="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-amber-500 text-white font-bold">5</span>
          <span class="font-bold text-stone-900">Counter-evidence</span>
        </div>
        <p class="text-stone-700 leading-relaxed">A second pass searches for papers that would weaken the idea, and records the verdict on the card.</p>
      </li>
    </ol>
    <p class="mt-6 text-base leading-relaxed text-stone-800 bg-amber-50 border border-amber-200 rounded-xl p-5 max-w-3xl">Where it stops: none of these candidates has been tested in a cell or an animal by this project. The step after scoring is a real preclinical study, and that needs people who run them. If that is you, <a href="collaborate.html" class="text-amber-800 underline font-semibold">here is what we would ask</a>.</p>
  </section>

  <!-- Clinical reality check, populated from data/clinical_validation.json -->
  <section id="clinical-reality-check" class="mb-12 hidden">
    <div class="bg-white rounded-2xl editorial-shadow overflow-hidden border border-green-100">
      <div class="bg-green-50 px-6 py-4 border-b border-green-100 flex items-center gap-2">
        <span class="material-symbols-outlined text-green-700" translate="no">fact_check</span>
        <h2 class="font-bold text-green-900">Clinical reality check</h2>
        <span class="text-xs text-green-700 ml-auto" id="crc-source"></span>
      </div>
      <div class="p-6">
        <p class="text-stone-700 text-base leading-relaxed mb-5">We cross-reference tracked hypotheses against <a href="https://clinicaltrials.gov" target="_blank" rel="noopener noreferrer" class="text-amber-700 underline">ClinicalTrials.gov</a>, real trials, not model output. This shows which ideas already have clinical momentum versus which are pure speculation. Candidates added after the last cross-reference run carry no verdict yet.</p>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-6 text-center">
          <div class="bg-green-50 rounded-xl p-4"><div class="text-3xl font-extrabold text-green-700" id="crc-hd">–</div><div class="text-sm text-stone-700 mt-1">in real HD trials</div></div>
          <div class="bg-amber-50 rounded-xl p-4"><div class="text-3xl font-extrabold text-amber-700" id="crc-other">–</div><div class="text-sm text-stone-700 mt-1">in trials for other diseases<br/>(repurposing-ready)</div></div>
          <div class="bg-stone-50 rounded-xl p-4"><div class="text-3xl font-extrabold text-stone-600" id="crc-none">–</div><div class="text-sm text-stone-700 mt-1">no trials yet<br/>(speculative)</div></div>
        </div>
        <div id="crc-hd-list" class="space-y-2"></div>
      </div>
    </div>
  </section>

  <!-- Score legend -->
  <div class="flex flex-wrap gap-5 mb-6 text-base text-stone-700">
    <div class="flex items-center gap-2"><span class="inline-block w-3 h-3 rounded-full bg-amber-500"></span><span class="text-stone-600">85–100 Strong signal</span></div>
    <div class="flex items-center gap-2"><span class="inline-block w-3 h-3 rounded-full bg-yellow-400"></span><span class="text-stone-600">70–84 Promising</span></div>
    <div class="flex items-center gap-2"><span class="inline-block w-3 h-3 rounded-full bg-stone-300"></span><span class="text-stone-600">&lt;70 Early exploration</span></div>
  </div>

  <div class="flex flex-wrap gap-2 mb-4" id="filters">
    {tabs}
  </div>

  <label class="relative block mb-8">
    <span class="sr-only">Search hypotheses by drug, target or mechanism</span>
    <span class="material-symbols-outlined pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-amber-700" translate="no" aria-hidden="true">search</span>
    <input id="hyp-search" type="search" placeholder="Search by drug, target or mechanism (try MSH3, metabolic, GLP-1)"
           class="w-full rounded-full border border-amber-200 bg-white py-3.5 pl-12 pr-5 text-base text-stone-800 shadow-sm placeholder:text-stone-600 focus:border-amber-500 focus:outline-none"/>
  </label>

  <p class="text-base text-stone-700 mb-5" id="hyp-count" role="status" aria-live="polite"></p>

  <div class="space-y-5" id="hypotheses-list">
{cards}
  </div>

  <p class="hidden text-base text-stone-700 py-8" id="hyp-empty">Nothing matches that search. Try a drug name, a gene, or a mechanism.</p>

  <section class="border-t border-stone-200 pt-8 mt-12">
    <p class="text-base text-stone-600 leading-relaxed">AI-generated hypotheses for educational purposes only. Not clinical advice. Scores reflect mechanistic plausibility based on published literature, not clinical trial evidence. Generated from <code>data/hypotheses_tracker.json</code>, cross-referenced against ClinicalTrials.gov and PubMed. <a href="chat.html" class="text-amber-800 underline font-semibold">Ask the chatbot</a> about any of these candidates, or <a href="collaborate.html" class="text-amber-800 underline font-semibold">tell us where one is wrong</a>.</p>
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
        var lead = card.querySelector('h3').textContent + ' ' + (card.querySelector('p') || {{}}).textContent;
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
        var on = other === btn;
        other.className = 'stage-btn px-5 py-2 rounded-full text-base font-semibold shadow-sm transition ' +
          (on ? 'bg-amber-600 text-white' : 'bg-white text-stone-700 hover:bg-amber-50');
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
      if (hdList.length) {{
        var header = document.createElement('div');
        header.className = 'text-xs font-bold text-stone-400 uppercase tracking-wider mb-1';
        header.textContent = 'Already in Huntington\\u2019s trials';
        listEl.appendChild(header);
      }}
      hdList.forEach(function (r) {{
        var t = r.trials[0];
        var row = document.createElement('div');
        row.className = 'flex flex-wrap items-center gap-2 text-sm bg-green-50 rounded-lg px-3 py-2';
        var name = document.createElement('span');
        name.className = 'font-semibold text-stone-900';
        name.textContent = (r.drug.split('/')[0].split('(')[0]).trim();
        var phase = document.createElement('span');
        phase.className = 'text-xs bg-green-100 text-green-800 px-2 py-0.5 rounded-full';
        phase.textContent = (t.phase || 'N/A') + ' · ' + (t.status || '');
        var link = document.createElement('a');
        link.href = 'https://clinicaltrials.gov/study/' + t.nct_id;
        link.target = '_blank'; link.rel = 'noopener noreferrer';
        link.className = 'text-amber-700 underline text-xs ml-auto';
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
