"""Build Site — regenerates index.html with fresh data from data.json.

Pulls real numbers from data.json (written by data_fetcher.py) and
injects them into the landing page. Then commits and pushes to trigger
Vercel auto-deploy.
"""

import json
import os
import re
import subprocess
import sys
from html import escape
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parent.parent
DATA_FILE = ROOT / "data" / "data.json"
HYPOTHESES_FILE = ROOT / "data" / "hypotheses_tracker.json"
INDEX_FILE = ROOT / "index.html"
HYPOTHESES_PAGE_FILE = ROOT / "hypotheses.html"


def load_data():
    """Load data.json."""
    if not DATA_FILE.exists():
        print("No data.json found — run data_fetcher.py first")
        sys.exit(1)
    with open(DATA_FILE) as f:
        return json.load(f)


def load_hypotheses():
    """Load tracked hypotheses if available."""
    if not HYPOTHESES_FILE.exists():
        return []
    with open(HYPOTHESES_FILE) as f:
        tracker = json.load(f)
    return tracker.get("hypotheses", [])


def sanitize_url(url):
    """Allow only http(s) URLs and escape for safe HTML attribute insertion."""
    candidate = (url or "").strip()
    parsed = urlparse(candidate)
    if parsed.scheme not in {"http", "https"}:
        return "#"
    return escape(candidate, quote=True)


def text(value):
    """Escape arbitrary text for safe HTML rendering."""
    return escape(str(value or ""))


SOURCES = (
    ("papers", "PubMed", "https://pubmed.ncbi.nlm.nih.gov"),
    ("trials", "ClinicalTrials.gov", "https://clinicaltrials.gov"),
    ("hdbuzz", "HDBuzz", "https://en.hdbuzz.net"),
    ("targets", "Open Targets", "https://platform.opentargets.org"),
)


def _source_timestamp(value):
    """Normalize known offsets without inventing a timezone for legacy data."""
    try:
        stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return "Unknown"
    if stamp.tzinfo is not None:
        return stamp.astimezone(timezone.utc).strftime("%B %d, %Y at %I:%M %p UTC")
    return stamp.strftime("%B %d, %Y at %I:%M %p (timezone not recorded)")


def build_source_freshness(data):
    """Keep source success distinct from attempts and legacy snapshot dates."""
    statuses = data.get("source_status") or {}
    rows = []
    for key, label, url in SOURCES:
        status = statuses.get(key) if isinstance(statuses, dict) else None
        if isinstance(status, dict):
            result = {"ok": "Refresh succeeded", "error": "Refresh failed; cached data"}.get(
                status.get("status"), "Source freshness unknown"
            )
            detail = (
                f"{result}. Last successful refresh: {_source_timestamp(status.get('last_updated'))}. "
                f"Last attempt: {_source_timestamp(status.get('last_attempt'))}."
            )
        else:
            detail = "Source freshness unknown; per-source refresh history not recorded."
        rows.append(
            f'<p><a href="{url}" target="_blank" rel="noopener noreferrer" '
            f'class="text-amber-700 underline">{label}</a>: {text(detail)}</p>'
        )
    snapshot = _source_timestamp(data.get("last_updated"))
    return (
        '<div class="text-xs text-stone-600 mt-4 space-y-2">'
        f'<p>Snapshot recorded: {text(snapshot)}. Refreshes scheduled daily; source results below.</p>'
        + "".join(rows) + "</div>"
    )


def _extract_topics(paper):
    """Extract relevant topic tags from a paper title and abstract."""
    title_abs = f"{paper.get('title', '')} {paper.get('abstract', '')}".lower()
    topic_map = {
        "gene therapy": ["gene therapy", "aav", "amt-130", "viral vector", "crispr"],
        "biomarker": ["biomarker", "neurofilament", "nfl", "uch-l1", "gfap"],
        "drug repurposing": ["repurpos", "repositioning", "fda-approved"],
        "somatic expansion": ["somatic expansion", "cag repeat", "msh3", "fan1", "pms1", "mismatch repair"],
        "neuroinflammation": ["neuroinflam", "microglia", "astrocyte", "il-6", "cytokine"],
        "autophagy": ["autophagy", "mtor", "clearance", "aggregate"],
        "AI / ML": ["machine learning", "deep learning", "artificial intelligence", "neural network", "computational"],
        "clinical trial": ["clinical trial", "phase i", "phase ii", "phase iii", "randomized"],
        "protein structure": ["protein structure", "huntingtin", "polyglutamine", "cryo-em", "alphafold"],
        "TDP-43": ["tdp-43", "tdp43"],
    }
    tags = []
    for tag, keywords in topic_map.items():
        if any(kw in title_abs for kw in keywords):
            tags.append(tag)
    return tags[:3]  # max 3 tags per paper


def build_papers_html(papers):
    """Build HTML for latest papers section with topic tags."""
    if not papers:
        return ""

    tag_colors = {
        "gene therapy": "purple", "biomarker": "blue", "drug repurposing": "orange",
        "somatic expansion": "red", "neuroinflammation": "pink", "autophagy": "green",
        "AI / ML": "amber", "clinical trial": "emerald", "protein structure": "indigo",
        "TDP-43": "amber",
    }

    cards = []
    for p in papers[:6]:
        journal = text(p.get("journal", "")[:40])
        date = text(p.get("pub_date", ""))
        title = text(p.get("title", "")[:100])
        url = sanitize_url(p.get("url", "#"))
        abstract = text(p.get("abstract", "")[:200])
        topics = _extract_topics(p)

        tags_html = ""
        if topics:
            tag_spans = []
            for t in topics:
                color = tag_colors.get(t, "gray")
                tag_spans.append(f'<span class="px-2 py-0.5 bg-{color}-100 text-{color}-700 rounded text-xs font-medium">{t}</span>')
            tags_html = f'<div class="flex flex-wrap gap-1 mb-2">{"".join(tag_spans)}</div>'

        cards.append(f'''
      <div class="bg-white border border-stone-200 rounded-xl p-5 hover:shadow-md transition-shadow">
        <div class="text-xs text-amber-700 font-bold uppercase mb-2">{date} — {journal}</div>
        {tags_html}
        <h3 class="text-base font-bold text-stone-900 mb-2">{title}</h3>
        <p class="text-stone-600 text-sm line-clamp-3">{abstract}</p>
        <a href="{url}" target="_blank" rel="noopener noreferrer" class="text-amber-700 text-sm font-medium mt-2 inline-flex items-center gap-1">PubMed <span class="material-symbols-outlined text-sm">open_in_new</span></a>
      </div>''')
    return "\n".join(cards)


def build_trials_html(trials):
    """Build HTML rows for trials table."""
    if not trials:
        return ""
    rows = []
    for t in trials[:10]:
        phase = text(t.get("phase", "N/A"))
        status = t.get("status", "")
        status_color = "green" if status == "RECRUITING" else "amber" if "ACTIVE" in status else "gray"
        status_label = text(status.replace("_", " ").title())
        intervention = text(t.get("intervention", "")[:40])
        title = text(t.get("title", "")[:50])
        sponsor = text(t.get("sponsor", "")[:25])
        nct_id = text(t.get("nct_id", ""))
        url = sanitize_url(t.get("url", "#"))
        rows.append(f'''
          <tr class="hover:bg-amber-50/50 transition-colors">
            <td class="py-3 px-6 font-bold text-stone-900"><a href="{url}" target="_blank" rel="noopener noreferrer" class="hover:text-amber-700">{nct_id}</a></td>
            <td class="py-3 px-6 text-stone-800 text-sm">{title}</td>
            <td class="py-3 px-6 text-stone-800 text-sm">{sponsor}</td>
            <td class="py-3 px-6"><span class="px-2 py-1 bg-amber-100 text-amber-800 rounded-md text-xs font-medium">{phase}</span></td>
            <td class="py-3 px-6"><span class="px-2 py-1 bg-{status_color}-100 text-{status_color}-700 rounded-md text-xs font-medium">{status_label}</span></td>
            <td class="py-3 px-6 text-stone-700 text-sm">{intervention}</td>
          </tr>''')
    return "\n".join(rows)


def _feed_dt(item):
    """Parse a feed item's publish date into a sortable datetime.

    Handles HDBuzz RSS (RFC-822, 'Mon, 20 Jul 2026 13:00:00 +0000') and paper
    formats ('2026 Jul', ISO). Returns datetime.min if unparseable so undated
    items sink to the bottom instead of corrupting the order. This fixes the bug
    where sorting the raw RFC-822 string sorted by weekday name, not real date.
    """
    from email.utils import parsedate_to_datetime
    s = (item.get("pub_date") or item.get("date") or item.get("published") or "").strip()
    if not s:
        return datetime.min
    try:
        dt = parsedate_to_datetime(s)
        return dt.replace(tzinfo=None) if dt else datetime.min
    except Exception:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%Y %b", "%Y %B", "%Y"):
        try:
            return datetime.strptime(s[:len(datetime.now().strftime(fmt)) + 4], fmt)
        except Exception:
            continue
    return datetime.min


def _fmt_feed_date(item):
    """Human-friendly date like '20 Jul 2026', or the raw string if unparseable."""
    dt = _feed_dt(item)
    if dt != datetime.min:
        return dt.strftime("%-d %b %Y")
    return (item.get("pub_date") or "")[:16]


def build_hdbuzz_html(articles):
    """Build HTML for HDBuzz news, newest first."""
    if not articles:
        return ""
    items = []
    for a in sorted(articles, key=_feed_dt, reverse=True)[:5]:
        link = sanitize_url(a.get("link", "#"))
        pub_date = text(_fmt_feed_date(a))
        title = text(a.get("title", ""))
        items.append(f'''
      <a href="{link}" target="_blank" rel="noopener noreferrer" class="block border border-stone-200 rounded-xl p-5 hover:shadow-md hover:border-amber-300 transition-all">
        <div class="text-xs text-green-600 font-medium mb-1">{pub_date}</div>
        <h3 class="text-base font-bold text-stone-900">{title}</h3>
      </a>''')
    return "\n".join(items)


def build_hypotheses_html(hypotheses):
    """Build HTML for tracked hypotheses instead of hard-coded cards."""
    if not hypotheses:
        return ""

    status_styles = {
        "exploring": ("amber", "Exploring"),
        "promising": ("green", "Promising"),
        "known_tested": ("stone", "Known/Tested"),
        "deprioritized": ("red", "Deprioritized"),
    }

    cards = []
    ranked = sorted(
        hypotheses,
        key=lambda h: (h.get("scores", [0])[-1] if h.get("scores") else 0, h.get("dates", [""])[-1] if h.get("dates") else ""),
        reverse=True,
    )

    for h in ranked[:6]:
        score = h.get("scores", [0])[-1] if h.get("scores") else 0
        status_key = h.get("status", "exploring")
        color, status_label = status_styles.get(status_key, ("stone", text(status_key.replace("_", " ").title())))
        drug = text(h.get("drug", "Unknown"))
        target = text(h.get("target", ""))
        rationale = text(h.get("rationale", "")[:220])
        evidence_for = len(h.get("evidence_for", []))
        evidence_against = len(h.get("evidence_against", []))
        updated = ""
        if h.get("dates"):
            updated = text(str(h["dates"][-1])[:10])

        cards.append(f'''
      <div class="border border-{color}-200 bg-{color}-50/30 rounded-xl p-5 hover:shadow-md transition-shadow">
        <div class="flex items-center justify-between mb-3 gap-3">
          <span class="text-lg font-bold text-stone-900">{drug}</span>
          <span class="px-2 py-0.5 bg-{color}-100 text-{color}-700 rounded text-xs font-medium">{status_label}</span>
        </div>
        <div class="text-sm text-stone-800 font-medium mb-2">Target: {target}</div>
        <p class="text-sm text-stone-700">{rationale}</p>
        <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-xs text-stone-600">
          <span>Latest score: {score}/100</span>
          <span>Support: {evidence_for}</span>
          <span>Concerns: {evidence_against}</span>
          {f"<span>Updated: {updated}</span>" if updated else ""}
        </div>
      </div>''')
    return "\n".join(cards)


STATUS_META = {
    "promising": ("green", "Promising"),
    "exploring": ("amber", "Exploring"),
    "known_tested": ("stone", "Known/Tested"),
    "deprioritized": ("red", "Deprioritized"),
}


def _score_band(score):
    """(text color class, bar color class) for a 0-100 score, matching the legend on hypotheses.html."""
    if score >= 85:
        return "text-amber-700", "bg-amber-500"
    if score >= 70:
        return "text-yellow-600", "bg-yellow-400"
    return "text-stone-400", "bg-stone-300"


def build_hypotheses_page_cards(hypotheses):
    """Build a hyp-card for every tracked hypothesis, ranked by latest score.

    Unlike build_hypotheses_html (top-6 homepage teaser), this renders the
    full tracker so hypotheses.html stops being a hand-curated snapshot that
    silently stops growing while the tracker does.
    """
    ranked = sorted(
        hypotheses,
        key=lambda h: (h.get("scores", [0])[-1] if h.get("scores") else 0, h.get("dates", [""])[-1] if h.get("dates") else ""),
        reverse=True,
    )
    cards = []
    for h in ranked:
        score = h.get("scores", [0])[-1] if h.get("scores") else 0
        status_key = h.get("status", "exploring")
        color, status_label = STATUS_META.get(status_key, ("stone", text(status_key.replace("_", " ").title())))
        score_text_color, score_bar_color = _score_band(score)
        drug = text(h.get("drug", "Unknown"))
        target = text(h.get("target", ""))
        rationale = text((h.get("rationale") or "")[:320])
        hid = text(h.get("id", ""))
        search_blob = text(f"{h.get('drug', '')} {h.get('target', '')} {h.get('id', '')}".lower())

        chips = []
        for item in (h.get("evidence_for") or [])[:3]:
            chips.append(f'<span class="text-xs bg-green-50 text-green-700 px-2 py-1 rounded">✓ {text(item)[:140]}</span>')
        for item in (h.get("evidence_against") or [])[:2]:
            chips.append(f'<span class="text-xs bg-red-50 text-red-700 px-2 py-1 rounded">✗ {text(item)[:140]}</span>')
        chips_html = "\n            ".join(chips)

        cards.append(f'''
    <div class="hyp-card bg-white rounded-xl editorial-shadow overflow-hidden" data-status="{text(status_key)}" data-score="{score}" data-search="{search_blob}">
      <div class="flex items-start gap-4 p-6">
        <div class="shrink-0 text-center">
          <div class="text-2xl font-extrabold {score_text_color}">{score}</div>
          <div class="text-xs text-stone-400 font-semibold">/100</div>
          <div class="w-10 h-1.5 bg-stone-100 rounded-full mt-1 overflow-hidden"><div class="h-full {score_bar_color} rounded-full score-bar" style="width:{score}%"></div></div>
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex flex-wrap items-center gap-2 mb-1">
            <h3 class="font-bold text-stone-900 text-lg">{drug}</h3>
            <span class="text-xs px-2 py-0.5 rounded-full bg-{color}-100 text-{color}-700 font-semibold">{status_label}</span>
            <span class="text-xs text-stone-300 font-mono">{hid}</span>
          </div>
          <p class="text-stone-500 text-sm mb-3">Target: {target}</p>
          <p class="text-stone-700 leading-relaxed text-sm">{rationale}</p>
          {f'<div class="mt-3 flex flex-wrap gap-2">{chips_html}</div>' if chips else ""}
        </div>
      </div>
    </div>''')
    return "\n".join(cards)


def build_hypotheses_page(hypotheses):
    """Regenerate hypotheses.html from the full tracker (all hypotheses, not a fixed snapshot)."""
    status_counts = {}
    for h in hypotheses:
        status_counts[h.get("status", "exploring")] = status_counts.get(h.get("status", "exploring"), 0) + 1

    filter_buttons = ['<button onclick="filterStatus(\'all\')" data-status="all" class="stage-btn active px-4 py-1.5 rounded-full text-sm font-semibold bg-amber-700 text-white">All ({})</button>'.format(len(hypotheses))]
    for key, count in sorted(status_counts.items(), key=lambda kv: -kv[1]):
        _, label = STATUS_META.get(key, ("stone", text(key.replace("_", " ").title())))
        filter_buttons.append(
            f'<button onclick="filterStatus(\'{text(key)}\')" data-status="{text(key)}" class="stage-btn px-4 py-1.5 rounded-full text-sm font-semibold bg-stone-100 text-stone-600 hover:bg-stone-200">{label} ({count})</button>'
        )
    filters_html = "\n    ".join(filter_buttons)
    cards_html = build_hypotheses_page_cards(hypotheses)

    html = f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>Drug Hypotheses | HD Research Hub</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg"/>
<meta name="description" content="AI-generated Huntington's Disease drug repurposing candidates, each scored and cross-referenced against real ClinicalTrials.gov data."/>
<link rel="canonical" href="https://hd-research-agent.vercel.app/hypotheses.html"/>
<meta property="og:type" content="article"/>
<meta property="og:site_name" content="HD Research Hub"/>
<meta property="og:title" content="Drug Hypotheses — grounded in real clinical trials"/>
<meta property="og:description" content="AI-scored HD drug candidates, cross-referenced against ClinicalTrials.gov so you can tell clinical momentum from speculation."/>
<meta property="og:url" content="https://hd-research-agent.vercel.app/hypotheses.html"/>
<meta property="og:image" content="https://hd-research-agent.vercel.app/og-image.svg"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:image" content="https://hd-research-agent.vercel.app/og-image.svg"/>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-N8BMJ7ZG5V"></script>
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-N8BMJ7ZG5V');</script>
<script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet"/>
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
<link href="shared.css" rel="stylesheet"/>
<style>
.editorial-shadow {{ box-shadow: 0 20px 40px rgba(30,41,59,0.04); }}
.score-bar {{ transition: width 0.6s ease; }}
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

<main class="max-w-5xl mx-auto px-6 pb-20">

  <section class="py-12 md:py-16">
    <h1 class="text-4xl md:text-5xl font-extrabold tracking-tighter text-stone-900 leading-[1.1] mb-4">Drug Hypotheses</h1>
    <p class="text-lg text-stone-500 max-w-2xl">AI-generated drug repurposing candidates for Huntington's Disease. Each hypothesis is scored 0–100 based on mechanistic plausibility and evidence strength, and regenerated from the live tracker ({len(hypotheses)} candidates) on every research loop run.</p>
    <p class="mt-3 text-sm text-stone-400 max-w-2xl">We are data scientists, not doctors, and this is not medical advice. Always talk to a neurologist or genetic counselor before making any health decisions.</p>
  </section>

  <!-- Clinical reality check, populated from data/clinical_validation.json -->
  <section id="clinical-reality-check" class="mb-12 hidden">
    <div class="bg-white rounded-2xl editorial-shadow overflow-hidden border border-green-100">
      <div class="bg-green-50 px-6 py-4 border-b border-green-100 flex items-center gap-2">
        <span class="material-symbols-outlined text-green-700">fact_check</span>
        <h2 class="font-bold text-green-900">Clinical reality check</h2>
        <span class="text-xs text-green-700 ml-auto" id="crc-source"></span>
      </div>
      <div class="p-6">
        <p class="text-stone-600 text-sm mb-5">We cross-reference every AI hypothesis against <a href="https://clinicaltrials.gov" target="_blank" rel="noopener noreferrer" class="text-amber-700 underline">ClinicalTrials.gov</a>, real trials, not model output. This shows which ideas already have clinical momentum versus which are pure speculation.</p>
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-6 text-center">
          <div class="bg-green-50 rounded-xl p-4"><div class="text-3xl font-extrabold text-green-700" id="crc-hd">–</div><div class="text-xs text-stone-600 mt-1">in real HD trials</div></div>
          <div class="bg-amber-50 rounded-xl p-4"><div class="text-3xl font-extrabold text-amber-700" id="crc-other">–</div><div class="text-xs text-stone-600 mt-1">in trials for other diseases<br/>(repurposing-ready)</div></div>
          <div class="bg-stone-50 rounded-xl p-4"><div class="text-3xl font-extrabold text-stone-500" id="crc-none">–</div><div class="text-xs text-stone-600 mt-1">no trials yet<br/>(speculative)</div></div>
        </div>
        <div id="crc-hd-list" class="space-y-2"></div>
      </div>
    </div>
  </section>

  <!-- Score legend -->
  <div class="flex flex-wrap gap-4 mb-10 text-sm">
    <div class="flex items-center gap-2"><span class="inline-block w-3 h-3 rounded-full bg-amber-500"></span><span class="text-stone-600">85–100 Strong signal</span></div>
    <div class="flex items-center gap-2"><span class="inline-block w-3 h-3 rounded-full bg-yellow-400"></span><span class="text-stone-600">70–84 Promising</span></div>
    <div class="flex items-center gap-2"><span class="inline-block w-3 h-3 rounded-full bg-stone-300"></span><span class="text-stone-600">&lt;70 Early exploration</span></div>
  </div>

  <!-- Search box -->
  <div class="relative mb-6 max-w-md">
    <span class="material-symbols-outlined absolute left-3 top-1/2 -translate-y-1/2 text-stone-400 text-lg">search</span>
    <input type="text" id="hyp-search" oninput="filterSearch(this.value)" placeholder="Search by drug, target, or gene..." class="w-full pl-10 pr-4 py-2.5 rounded-lg border border-stone-200 bg-white text-sm text-stone-800 placeholder-stone-400 focus:outline-none focus:ring-2 focus:ring-amber-400" autocomplete="off"/>
  </div>

  <!-- Status filter tabs -->
  <div class="flex flex-wrap gap-2 mb-8" id="filters">
    {filters_html}
  </div>

  <!-- Hypotheses list -->
  <div class="space-y-4" id="hypotheses-list">
{cards_html}
  </div>
  <p id="hyp-empty" class="hidden text-center text-stone-400 text-sm py-12">No hypotheses match your search.</p>

  <!-- Disclaimer -->
  <section class="border-t border-stone-200 pt-8 mt-12">
    <p class="text-sm text-stone-400 leading-relaxed">AI-generated hypotheses for educational purposes only. Not clinical advice. Scores reflect mechanistic plausibility based on published literature, not clinical trial evidence. Sources: research experiments, PubMed, ClinicalTrials.gov. <a href="chat.html" class="text-amber-600 hover:underline">Ask the chatbot</a> about any of these candidates.</p>
  </section>

</main>

<script>
var hypCurrentStatus = 'all';
var hypSearchQuery = '';

function applyHypFilters() {{
  var visibleCount = 0;
  document.querySelectorAll('.hyp-card').forEach(card => {{
    const matchesStatus = hypCurrentStatus === 'all' || card.dataset.status === hypCurrentStatus;
    const matchesSearch = hypSearchQuery === '' || (card.dataset.search || '').includes(hypSearchQuery);
    const visible = matchesStatus && matchesSearch;
    card.style.display = visible ? '' : 'none';
    if (visible) visibleCount++;
  }});
  const empty = document.getElementById('hyp-empty');
  if (empty) empty.classList.toggle('hidden', visibleCount !== 0);
}}

function filterStatus(status) {{
  hypCurrentStatus = status;
  document.querySelectorAll('.stage-btn').forEach(btn => {{
    const isActive = btn.dataset.status === status;
    btn.className = isActive
      ? 'stage-btn active px-4 py-1.5 rounded-full text-sm font-semibold bg-amber-700 text-white'
      : 'stage-btn px-4 py-1.5 rounded-full text-sm font-semibold bg-stone-100 text-stone-600 hover:bg-stone-200';
  }});
  applyHypFilters();
}}

function filterSearch(value) {{
  hypSearchQuery = (value || '').toLowerCase().trim();
  applyHypFilters();
}}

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
        header.textContent = 'Already in Huntington’s trials';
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
<script src="shared.js"></script>
</body></html>'''

    with open(HYPOTHESES_PAGE_FILE, "w") as f:
        f.write(html)
    print(f"Generated {HYPOTHESES_PAGE_FILE} ({len(hypotheses)} hypotheses)")


def _relative_time(iso_or_ts):
    """Return a short relative string like 'today at 09:41 UTC' or '12 days ago'."""
    try:
        if isinstance(iso_or_ts, (int, float)):
            dt = datetime.fromtimestamp(iso_or_ts)
        else:
            iso_str = str(iso_or_ts).replace("Z", "+00:00")
            dt = datetime.fromisoformat(iso_str)
            if dt.tzinfo is not None:
                dt = dt.replace(tzinfo=None)
    except Exception:
        return text(str(iso_or_ts))
    now = datetime.now()
    delta = now - dt
    days = delta.days
    if days <= 0 and dt.date() == now.date():
        return f"today at {dt.strftime('%H:%M')} UTC"
    if days == 1:
        return "yesterday"
    if days < 14:
        return f"{days} days ago"
    return dt.strftime("%b %-d")


def _load_json_safe(path):
    try:
        with open(path) as f:
            return json.load(f)
    except Exception:
        return None


def _parse_experiment_report(md_path):
    """Defensively parse an experiment markdown report.

    Returns a dict: { 'title', 'date', 'model', 'headline' }.
    Falls back to a minimal stub if the file is missing or unparseable.
    """
    result = {"title": "", "date": "", "model": "", "headline": ""}
    try:
        with open(md_path) as f:
            text_blob = f.read()
    except Exception:
        return result

    lines = text_blob.splitlines()
    # First H1
    for line in lines:
        s = line.strip()
        if s.startswith("# ") and not s.startswith("## "):
            result["title"] = s[2:].strip()
            break

    # Metadata: **Date:** ... and **Model:** ...
    for line in lines[:30]:
        low = line.lower()
        if "*date:*" in low or "**date:**" in low:
            result["date"] = line.split("**Date:**")[-1].split("*Date:*")[-1].strip().rstrip("*").strip()
        if "**model:**" in low or "*model:*" in low:
            result["model"] = line.split("**Model:**")[-1].split("*Model:*")[-1].strip().rstrip("*").strip()
        # Experiment #1 puts date inline: "*HD Research Hub — Experiment #1 | March 27, 2026*"
        if not result["date"] and "experiment #" in low and "|" in line:
            part = line.split("|")[-1].strip().rstrip("*").strip()
            if part:
                result["date"] = part

    # Headline: prefer first quotable bullet under a findings-style header.
    headline_sections = [
        "## Top Findings",
        "## Key Findings",
        "## Key Result",
    ]
    headline = ""

    def _clean(s):
        # Strip leading bullet/number markers and surrounding markdown emphasis.
        s = s.lstrip("-*0123456789. ").strip()
        # Drop markdown bold/italic markers without losing inner text.
        for marker in ("**", "__", "`"):
            s = s.replace(marker, "")
        # Collapse inline math/escaped LaTeX leftovers.
        s = s.replace("$\\text{", "").replace("}$", "")
        # Strip leading "Foo:" callouts ("Two-Track Pathology Model: ...")
        if ":" in s and len(s.split(":", 1)[0]) < 60 and not s.startswith("http"):
            head, rest = s.split(":", 1)
            if rest.strip():
                s = (head + ": " + rest.strip()).strip()
        return s.strip()

    def _is_quotable(s):
        if not s:
            return False
        if s.startswith("|") or s.startswith("#") or s.startswith("$"):
            return False
        # Reject "X out of Y papers were successfully analyzed" meta lines.
        meta_signals = (
            "papers were successfully",
            "out of ", "papers analyzed", "papers read",
            "total characters", "total sections",
        )
        low = s.lower()
        if any(sig in low for sig in meta_signals):
            return False
        return True

    for header in headline_sections:
        idx = text_blob.find(header)
        if idx < 0:
            continue
        rest = text_blob[idx + len(header):]
        next_h = rest.find("\n## ")
        section = rest[:next_h] if next_h > 0 else rest
        for raw in section.splitlines():
            cleaned = _clean(raw)
            if _is_quotable(cleaned):
                headline = cleaned
                break
        if headline:
            break

    # Cap length so cards stay tidy
    if headline and len(headline) > 260:
        headline = headline[:257].rstrip() + "..."
    result["headline"] = headline
    return result


def _experiment_cards():
    """Canonical list of shipped, carded experiments.

    Single source of truth for both the "Experiments shipped" section and
    the live-activity feed's recent-experiment events, so publish dates
    come from this hand-set `date_display`, never from a report file's
    filesystem mtime — mtime resets to checkout time on every git clone
    (including every Vercel deploy), which would otherwise make old
    experiments look "published today".
    """
    return [
        {
            "id": "EXP-001",
            "date_display": "Mar 27, 2026",
            "model": "llama3.1:8b",
            "md": ROOT / "data" / "experiment_001_report.md",
            "page": "experiment-1.html",
            "override_title": "First-look LLM triage: 22 HD abstracts on Llama 3.1",
            "fallback_title": "First-look LLM triage: 22 HD abstracts on Llama 3.1",
            "fallback_headline": "Post-translational modifications of huntingtin (phosphorylation, SUMOylation, O-GlcNAcylation) are getting significant research attention as potential drug targets.",
        },
        {
            "id": "EXP-002",
            "date_display": "Mar 30, 2026",
            "model": "llama3.1:8b",
            "md": ROOT / "data" / "experiment_002_report.md",
            "page": "experiment-2.html",
            "override_title": "Full-text deep read: 16 HD papers on Llama 3.1",
            "fallback_title": "Full-text deep read: 16 HD papers on Llama 3.1",
            "fallback_headline": "The K845N variant of LIG1 confers enhanced substrate discrimination and increased repair fidelity, suppressing somatic CAG expansion in mice.",
        },
        {
            "id": "EXP-003",
            "date_display": "Apr 02, 2026",
            "model": "qwen3.5:27b",
            "md": ROOT / "data" / "experiment_003_report.md",
            "page": "experiment-3.html",
            "override_title": "Model comparison: qwen3.5 vs Llama 3.1 on the EXP-002 corpus",
            "fallback_title": "Model comparison: qwen3.5 vs Llama 3.1 on the EXP-002 corpus",
            "fallback_headline": "A model-comparison run: re-analyzed the Experiment #2 corpus with qwen3.5:27b. Writeup available with the raw results and reproducibility notes.",
        },
        {
            "id": "EXP-003-GEMMA",
            "date_display": "Apr 02, 2026",
            "model": "gemma4:latest",
            "md": ROOT / "data" / "experiment_003_gemma4_report.md",
            "page": None,  # no dedicated HTML page → falls back to GitHub
            "override_title": "Gemma 4 finds what Llama missed: multi-mechanism HD pathology",
            "fallback_title": "Gemma 4 finds what Llama missed: multi-mechanism HD pathology",
            "fallback_headline": "Neurodegeneration results from a complex pathogenic network: protein misfolding, mitochondrial dysfunction, neuroinflammation, metabolic dysregulation, and gut dysbiosis.",
        },
        {
            "id": "EXP-004",
            "date_display": "Apr 07, 2026",
            "model": "gemma4:latest",
            "md": ROOT / "data" / "experiment_004_somatic_cag_report.md",
            "page": "experiment-4.html",
            "override_title": "Somatic CAG expansion drug screen (75-paper sweep)",
            "fallback_title": "Somatic CAG expansion drug screen (75-paper sweep)",
            "fallback_headline": "Screened 75 papers across MSH3, FAN1, PMS1, MLH1, LIG1, the MutSbeta to MutLgamma to LIG1 pathway now driving HD drug development at LoQus23, Harness, Skyhawk, and Rgenta.",
        },
        {
            "id": "EXP-005",
            "date_display": "Apr 19, 2026",
            "model": "gemma4:latest",
            "md": ROOT / "data" / "experiment_005_report.md",
            "page": None,  # experiment-5.html does not exist yet (stretch)
            "override_title": "Expanded corpus: the two-track HD pathology model",
            "fallback_title": "Expanded corpus: the two-track HD pathology model",
            "fallback_headline": "HD is increasingly seen as a confluence of two distinct processes: primary genetic damage to HTT, and secondary metabolic and immune failure. Copper dysregulation links them.",
        },
        {
            "id": "EXP-006",
            "date_display": "Jun 27, 2026",
            "model": "gemma4:latest",
            "md": ROOT / "data" / "experiment_006_june2026_report.md",
            "page": None,  # falls back to GitHub markdown
            "override_title": "June 2026 fresh papers: mHTT hijacks neuronal lipid rafts",
            "fallback_title": "June 2026 fresh papers: mHTT hijacks neuronal lipid rafts",
            "fallback_headline": "28 papers, 713K characters. Top new signal: mutant huntingtin hijacks neuronal lipid rafts (95/100 hypothesis). New candidate: anle138b. UCHL3 proteostasis failure precedes neuronal decline.",
        },
        {
            "id": "EXP-007",
            "date_display": "Jun 27, 2026",
            "model": "gemma4:latest",
            "md": ROOT / "data" / "experiment_007_lipid_proteostasis_report.md",
            "page": "experiment-7.html",
            "override_title": "The lipid-proteostasis cascade: what breaks first in HD?",
            "fallback_title": "The lipid-proteostasis cascade: what breaks first in HD?",
            "fallback_headline": "30 papers analyzed. Verdict: lipid raft disruption comes FIRST (85% confidence), driving downstream mitochondrial stress and proteostasis collapse. Best intervention window is early, via CYP46A1 activation.",
        },
        {
            "id": "EXP-008",
            "date_display": "Jun 29, 2026",
            "model": "gemma4:latest",
            "md": ROOT / "data" / "experiment_008_epigenetic_tet1_report.md",
            "page": "experiment-8.html",
            "override_title": "Does HD's damage start in the epigenome, before symptoms?",
            "fallback_title": "Does HD's damage start in the epigenome, before symptoms?",
            "fallback_headline": "34 papers, 2M characters. TET1 (DNA-demethylation) suppression is an early, pre-symptomatic hit running parallel to lipid disruption. Ascorbate (Vitamin C), a direct TET cofactor, scores 90/100 as a low-risk candidate.",
        },
        {
            "id": "EXP-009",
            "date_display": "Jun 29, 2026",
            "model": "gemma4:latest",
            "md": ROOT / "data" / "experiment_009_gut_brain_axis_report.md",
            "page": "experiment-9.html",
            "override_title": "Does Huntington's start in the gut?",
            "fallback_title": "Does Huntington's start in the gut?",
            "fallback_headline": "35 papers, 2.4M characters. Strong evidence (90%) that the gut-brain axis is the upstream trigger feeding the lipid (Exp 7) and epigenetic (Exp 8) cascades. Butyrate and rifaximin emerge as gut-targeted early-intervention candidates.",
        },
        {
            "id": "EXP-010",
            "date_display": "Jul 02, 2026",
            "model": "gemma4:latest",
            "md": ROOT / "data" / "experiment_010_nad_metabolic_report.md",
            "page": "experiment-10.html",
            "override_title": "The NAD+ bottleneck: an energy crisis before symptoms",
            "fallback_title": "The NAD+ bottleneck: an energy crisis before symptoms",
            "fallback_headline": "81 papers analyzed. Impaired DNA repair over-activates PARP1, which burns NAD+ and starves mitochondria. Nicotinamide Riboside scores 95/100 — and is already in a Phase 2 HD trial (NCT06853743).",
        },
        {
            "id": "EXP-011",
            "date_display": "Jul 15, 2026",
            "model": "design study",
            "md": ROOT / "data" / "experiment_011_chorea_footwear_report.md",
            "page": "experiment-11.html",
            "override_title": "A footwear concept for chorea-related instability",
            "fallback_title": "A footwear concept for chorea-related instability",
            "fallback_headline": "An AI-assisted design study, not a device. A margin-of-stability model (Hof 2005) computes a flared outsole could raise the recoverable sudden-movement velocity ~83% (15 to 27 cm/s); a trade-off model finds a patient-specific optimal flare; and a grounded-moonshot map shows real partners (Adidas 4D/Carbon, New Balance, Enroll-HD/CHDI) who could build and test it. Falsifiable, disclaimed, unbuilt.",
        },
        {
            "id": "EXP-104",
            "date_display": "Aug 04, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_104_crispr_base_editing_report.md",
            "page": "",
            "override_title": "ABE8e base editors: the first tracked strategy to block mHTT's RAN-translation toxicity directly, but still confined to dual-AAV delivery in mice",
            "fallback_title": "ABE8e base editors: the first tracked strategy to block mHTT's RAN-translation toxicity directly, but still confined to dual-AAV delivery in mice",
            "fallback_headline": "Score: 81.0/100. CRISPR adenine base editing (ABE8e) converting CAG→CAA in HTT exon 1 cut allele-selective mHTT 40–65% in HD mouse striatum with zero detected double-strand breaks — the only tracked approach that blocks RAN-translation toxicity rather than lowering mHTT mRNA or degrading protein — but dual-AAV split-intein delivery stays complex and no strategy has left the preclinical stage.",
        },
        {
            "id": "EXP-105",
            "date_display": "Aug 05, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_105_nox_nadph_oxidase_report.md",
            "page": "",
            "override_title": "Setanaxib: the first oxidative-stress hypothesis to block ROS at its NOX1/NOX4 source instead of mopping it up downstream, but its own Phase 2 trial missed its primary endpoint",
            "fallback_title": "Setanaxib: the first oxidative-stress hypothesis to block ROS at its NOX1/NOX4 source instead of mopping it up downstream, but its own Phase 2 trial missed its primary endpoint",
            "fallback_headline": "Score: 84.0/100. Setanaxib (GKT137831) dual-inhibits NOX1/NOX4, the enzyme complex generating HD striatal superoxide upstream of every scavenger, mitochondria-targeted, and NRF2-inducing antioxidant already tracked — with confirmed CSF penetration (Kp ~0.3) from a completed Phase 2 safety study — but that same trial missed its primary endpoint in a different indication, and its R6/2 mouse data comes from one lab only.",
        },
        {
            "id": "EXP-106",
            "date_display": "Aug 05, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_106_btk_microglial_report.md",
            "page": "",
            "override_title": "Tolebrutinib: an EMA-approved MS drug that blocks microglial BTK upstream of every neuroinflammation hypothesis already tracked, but never tested in an HD model",
            "fallback_title": "Tolebrutinib: an EMA-approved MS drug that blocks microglial BTK upstream of every neuroinflammation hypothesis already tracked, but never tested in an HD model",
            "fallback_headline": "Score: 79.3/100. Tolebrutinib is the only BTK inhibitor shown to exceed its target IC90 in NHP cerebrospinal fluid, giving it a plausible route to blocking the TLR4/FcγR-BTK-NF-κB cascade one step upstream of the NLRP3, complement, and cGAS-STING neuroinflammation hypotheses already tracked — but no BTK inhibitor has been dosed in an R6/2 or zQ175 HD mouse, so the case rests on multiple sclerosis and human microglial cell data rather than a disease model.",
        },
        {
            "id": "EXP-107",
            "date_display": "Aug 06, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_107_lrrk2_rab_report.md",
            "page": "",
            "override_title": "BIIB122: a Parkinson's drug with the best brain exposure in its class for HD's lysosomal Rab GTPase pathway, but no LRRK2 inhibitor has ever entered an HD trial",
            "fallback_title": "BIIB122: a Parkinson's drug with the best brain exposure in its class for HD's lysosomal Rab GTPase pathway, but no LRRK2 inhibitor has ever entered an HD trial",
            "fallback_headline": "Score: 78.1/100. BIIB122 (DNL151) has the best CNS pharmacokinetics of any LRRK2 kinase inhibitor and a validated CSF biomarker from Phase 2 Parkinson's trials, targeting the same Rab GTPase phosphorylation axis mHTT disrupts to cause lysosomal clustering and impaired mHTT clearance — but the only LRRK2 inhibitor actually tested in an HD mouse model is MLi-2, a research tool with no oral formulation or path to the clinic.",
        },
        {
            "id": "EXP-108",
            "date_display": "Aug 7, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_108_igf1_ser421_report.md",
            "page": "",
            "override_title": "Trofinetide / IGF-1 tripeptide: phosphorylating mHTT at Ser421",
            "fallback_title": "Trofinetide / IGF-1 tripeptide: phosphorylating mHTT at Ser421",
            "fallback_headline": "3 IGF-1 pathway strategies scored. Best: Trofinetide (DAYBUE, FDA-approved Rett syndrome 2023) — oral GPE analog activates Akt → pS421-mHTT, reducing nuclear import and caspase-6 fragments. A July 2025 NHP preprint establishes pS421-HTT as a measurable CSF pharmacodynamic biomarker for clinical trials.",
        },
        {
            "id": "EXP-109",
            "date_display": "Aug 7, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_109_zfp_tf_htt_repressor_report.md",
            "page": "",
            "override_title": "Zinc finger repressors: silencing mutant HTT without cutting DNA",
            "fallback_title": "Zinc finger repressors: silencing mutant HTT without cutting DNA",
            "fallback_headline": "3 delivery strategies scored. Best: AAV-delivered ZFP-TF (Sangamo) — a single intrastriatal injection of an engineered zinc finger repressor silences mutant HTT by CAG-repeat length, sparing the healthy allele, without cutting DNA and without depending on a patient's SNP haplotype.",
        },
        {
            "id": "EXP-110",
            "date_display": "Aug 7, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_110_c9orf72_stat1_isg15_report.md",
            "page": "",
            "override_title": "A C9orf72–Stat1–Isg15 axis: a proteasome clue borrowed from ALS/FTD biology",
            "fallback_title": "A C9orf72–Stat1–Isg15 axis: a proteasome clue borrowed from ALS/FTD biology",
            "fallback_headline": "3 upstream strategies scored, honestly modest (best: 45/100). A fresh paper reports wild-type C9orf72 — not the ALS/FTD repeat-expansion form — driving proteasomal dysfunction via Stat1-Isg15 signaling in HD. No compound directly hits ISGylation yet; fludarabine and nifuroxazide are flagged only as the nearest upstream STAT1 probes.",
        },
        {
            "id": "EXP-111",
            "date_display": "Aug 9, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_111_hrn001_fan1_upregulation_report.md",
            "page": "",
            "override_title": "HRN001: an ASO that turns up FAN1, HD's strongest genetic modifier",
            "fallback_title": "HRN001: an ASO that turns up FAN1, HD's strongest genetic modifier",
            "fallback_headline": "3 strategies scored. Best: HRN001 (Harness Therapeutics, 54/100) — a microRNA site-blocking ASO nominated Feb 2026 that upregulates FAN1, the genome-wide-significant GeM-HD GWAS modifier that cleaves CAG-hairpin intermediates and counters MutS-beta-driven somatic expansion. Still preclinical; no human data yet.",
        },
        {
            "id": "EXP-112",
            "date_display": "Aug 9, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_112_pan_htt_crispr_nuclease_report.md",
            "page": "",
            "override_title": "A pan-HTT CRISPR nuclease: editing both alleles to skip SNP-typing",
            "fallback_title": "A pan-HTT CRISPR nuclease: editing both alleles to skip SNP-typing",
            "fallback_headline": "3 strategies scored. Best: pan-HTT CRISPR nuclease (52/100) — a published (Molecular Therapy, Apr 2026) AAV-delivered Cas9 that cut mutant HTT mRNA/protein 55-80% and rescued motor/anxiety/striatal phenotypes in two mouse models, by editing both alleles instead of SNP-selecting the mutant one. No off-target profiling yet published.",
        },
        {
            "id": "EXP-113",
            "date_display": "Aug 9, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_113_ig_hd01_lnp_crispr_report.md",
            "page": "",
            "override_title": "IG-HD01: skipping the virus with LNP-delivered CRISPR",
            "fallback_title": "IG-HD01: skipping the virus with LNP-delivered CRISPR",
            "fallback_headline": "3 strategies scored. IG-HD01 (Incisive Genetics) pairs allele-selective CRISPR excision with a non-viral lipid nanoparticle delivery platform, backed by a Huntington Study Group collaboration and targeting a 2027 first-in-human trial. Preclinical only — no published efficacy data yet, so it scores below the peer-reviewed pan-HTT nuclease (h178) on evidence, even though its allele-selective, non-viral design is a genuine engineering advantage.",
        },
        {
            "id": "EXP-114",
            "date_display": "Aug 10, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_114_scn4b_sodium_channel_restoration_report.md",
            "page": "",
            "override_title": "SCN4B: a sodium channel subunit that rescues HD deficits both ways",
            "fallback_title": "SCN4B: a sodium channel subunit that rescues HD deficits both ways",
            "fallback_headline": "3 strategies scored. Best: AAV9-SCN4B gene augmentation (53/100) — a fresh preprint shows Navβ4 loss alone phenocopies HD-like deficits in healthy mice, while restoring it in an HD mouse model rescues motor and cognitive phenotypes. Rare two-way causal evidence, but preclinical and single-preprint only — no small-molecule route exists yet.",
        },
        {
            "id": "EXP-115",
            "date_display": "Aug 10, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_115_dtb_acid_multitarget_report.md",
            "page": "",
            "override_title": "DTB-acid: one molecule, three HD targets — but only on a screen",
            "fallback_title": "DTB-acid: one molecule, three HD targets — but only on a screen",
            "fallback_headline": "3 strategies scored. Best: KMO inhibition (46/100) beats the new multi-target compound — DTB-acid was docked against 695,000+ natural compounds to hit KMO, Caspase-6, and GSK-3β at once, the first candidate to target Caspase-6's role in cutting mHTT directly. Purely computational so far, with no wet-lab data yet.",
        },
        {
            "id": "EXP-116",
            "date_display": "Aug 10, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_116_imidazoline_receptor_repurposing_report.md",
            "page": "",
            "override_title": "Blood pressure pills for HD? Imidazoline receptors, an untouched target",
            "fallback_title": "Blood pressure pills for HD? Imidazoline receptors, an untouched target",
            "fallback_headline": "3 strategies scored. Best: imidazoline receptor agonism (52/100) — moxonidine and rilmenidine, decades-old approved blood pressure drugs, attenuated motor and memory deficits in a preclinical HD model by engaging I1/I2 receptors, an entirely untracked receptor family that also lowers MAO-B-driven ROS production upstream. No HD-specific human trial yet, and the neuroprotective-vs-hypotensive dose window is uncharacterized.",
        },
        {
            "id": "EXP-117",
            "date_display": "Aug 11, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_117_hx127_calcineurin_bdnf_transport_report.md",
            "page": "",
            "override_title": "HX127: blocking an enzyme to get BDNF moving again in HD neurons",
            "fallback_title": "HX127: blocking an enzyme to get BDNF moving again in HD neurons",
            "fallback_headline": "3 strategies scored. Best: calcineurin inhibition (53/100) — a French biotech's oral candidate HX127 blocks the enzyme that strips a protective phosphate tag off huntingtin, restoring the neuron's ability to ferry BDNF from cortex to striatum. Builds on a 2009 mechanistic study using an older transplant drug as a stand-in; HX127 itself has no published data yet, with Phase 1 planned for 2026.",
        },
        {
            "id": "EXP-118",
            "date_display": "Aug 11, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_118_ly03015_dual_vmat2_sigma1_report.md",
            "page": "",
            "override_title": "One pill, two targets: pairing chorea control with neuroprotection",
            "fallback_title": "One pill, two targets: pairing chorea control with neuroprotection",
            "fallback_headline": "3 strategies scored. Best: dual VMAT2 + Sigma-1 agonism (58.5/100) — LY03015 combines the same VMAT2 mechanism as approved chorea drugs with the neuroprotective Sigma-1 target that pridopidine pursued alone. Phase 2 data so far comes from tardive dyskinesia, not HD, and a US HD program is only just entering PK bridging.",
        },
        {
            "id": "EXP-119",
            "date_display": "Aug 11, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_119_som3355_bevantolol_triple_monoamine_report.md",
            "page": "",
            "override_title": "Three targets, one repurposed blood pressure drug — SOM3355 heads to Phase 3",
            "fallback_title": "Three targets, one repurposed blood pressure drug — SOM3355 heads to Phase 3",
            "fallback_headline": "3 strategies scored. Best: triple VMAT2 + VMAT1 + beta1-adrenergic modulation (64.8/100) — SOM3355/Bevantolol, an AI-repositioned beta-blocker, is already in a registrational Phase 3 (SOMCT03) with EMA orphan drug status, the most clinically advanced tracked candidate without a prior experiment. Three mechanisms at once make attributing any future benefit to a single pathway harder.",
        },
        {
            "id": "EXP-120",
            "date_display": "Aug 11, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_120_hnsc01_neural_stem_cell_report.md",
            "page": "",
            "override_title": "Replacing neurons, not just protecting them: the first HD stem cell trial",
            "fallback_title": "Replacing neurons, not just protecting them: the first HD stem cell trial",
            "fallback_headline": "3 strategies scored. Best: intracranial fetal-derived NSC engraftment (58.4/100) — hNSC-01 is dosing patients in REGEN4HD, the world's first in-human HD neural stem cell trial, aiming to replace lost medium spiny neurons rather than just protect surviving ones. It's a Phase 1b/2a safety study with neurosurgical delivery, and engraftment durability is unproven in humans.",
        },
        {
            "id": "EXP-121",
            "date_display": "Aug 12, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_121_engineered_ev_exosome_delivery_report.md",
            "page": "",
            "override_title": "Could tiny cell-made bubbles solve HD's biggest delivery problem?",
            "fallback_title": "Could tiny cell-made bubbles solve HD's biggest delivery problem?",
            "fallback_headline": "3 strategies scored. Best: engineered EV/exosome delivery platform (60/100) — an active recruiting trial is testing lab-engineered extracellular vesicles that cross the blood-brain barrier naturally, a route that could free HD's gene-silencing drugs from repeat spinal injections. Cargo-loading efficiency and brain-region targeting remain unresolved, and the trial's cargo isn't yet public.",
        },
        {
            "id": "EXP-122",
            "date_display": "Aug 12, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_122_lts201_aav_mimsh3_gene_therapy_report.md",
            "page": "",
            "override_title": "Three ways to disable one gene: comparing HD's MSH3 programs",
            "fallback_title": "Three ways to disable one gene: comparing HD's MSH3 programs",
            "fallback_headline": "3 strategies scored. Best: LTS-201 AAV.DB3.miMSH3 gene therapy (54.5/100) — a single deep-brain injection knocking down MSH3, the strongest genetically validated HD onset modifier, heads toward an IND filing backed by $97M in funding. It's the most clinically advanced of three tracked MSH3-targeting approaches, but requires neurosurgery and uses a capsid never dosed in humans.",
        },
        {
            "id": "EXP-123",
            "date_display": "Aug 12, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_123_miglustat_gcs_sphingolipid_report.md",
            "page": "",
            "override_title": "An already-approved pill for a newly discovered HD lipid problem",
            "fallback_title": "An already-approved pill for a newly discovered HD lipid problem",
            "fallback_headline": "3 strategies scored. Best: miglustat GCS/UGCG inhibition (54.3/100) — a drug already approved for two other conditions, including CNS symptoms in Niemann-Pick type C, targets a newly reported sphingolipid imbalance in HD white matter. No HD mouse data exists yet, and it's unconfirmed whether the underlying lipid moved in the direction this drug would fix.",
        },
        {
            "id": "EXP-124",
            "date_display": "Aug 12, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_124_cep1347_mlk123_jnk_report.md",
            "page": "",
            "override_title": "A drug that already failed one Phase 3 trial — worth a second look for HD?",
            "fallback_title": "A drug that already failed one Phase 3 trial — worth a second look for HD?",
            "fallback_headline": "3 strategies scored. Best: DLK/MAP3K12 selective inhibition (53/100) — CEP-1347 has the deepest human safety record of three upstream JNK-blocking strategies (a completed 806-patient Phase 3 in Parkinson's), but it missed that trial's efficacy goal and has zero HD mouse data, so a DLK inhibitor with actual R6/2 evidence edges it out here.",
        },
        {
            "id": "EXP-125",
            "date_display": "Aug 13, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_125_riluzole_glutamate_excitotoxicity_report.md",
            "page": "",
            "override_title": "HD already ran this trial once — what riluzole's negative result actually tells us",
            "fallback_title": "HD already ran this trial once — what riluzole's negative result actually tells us",
            "fallback_headline": "3 strategies scored. Best: riluzole presynaptic glutamate release inhibition (49.6/100) — the only uncovered candidate with a completed, adequately powered HD-specific trial (EHDN, 537 patients, 3 years), yet its primary endpoint failed. Memantine and ceftriaxone target the same excitotoxicity cascade at other nodes but lack trial data of comparable depth in HD.",
        },
        {
            "id": "EXP-126",
            "date_display": "Aug 13, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_126_fenofibrate_plasmalogen_myelin_report.md",
            "page": "",
            "override_title": "Three ways to fix HD's newly discovered myelin lipid problem",
            "fallback_title": "Three ways to fix HD's newly discovered myelin lipid problem",
            "fallback_headline": "3 strategies scored. Best: clemastine/benztropine new-myelin remyelination (55.3/100) — an antihistamine already shown to remyelinate in a positive MS trial edges out fenofibrate, the only uncovered candidate built on a fully-approved drug, and miglustat, its Experiment #123 sibling from the same lipid finding. None has been tested in an HD model yet.",
        },
        {
            "id": "EXP-127",
            "date_display": "Aug 13, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_127_lm11a31_p75ntr_neurotrophin_report.md",
            "page": "",
            "override_title": "A dual-mechanism HD candidate with the wrong disease's human trial",
            "fallback_title": "A dual-mechanism HD candidate with the wrong disease's human trial",
            "fallback_headline": "3 strategies scored. Best: pridopidine sigma-1 receptor agonism (51.6/100) — its completed HD Phase 3 trial (PRIDE-HD, 437 patients) narrowly edges out LM11A-31, an uncovered candidate with the most direct mHTT-clearance mechanism of the three but human safety data only from an Alzheimer's trial. Direct TrkB activators trail with no human trial data at all.",
        },
        {
            "id": "EXP-128",
            "date_display": "Aug 13, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_128_pkc_ab1_enzastaurin_report.md",
            "page": "",
            "override_title": "A kinase that physically binds huntingtin — but its human data comes from cancer trials",
            "fallback_title": "A kinase that physically binds huntingtin — but its human data comes from cancer trials",
            "fallback_headline": "3 strategies scored. Best: BTK inhibitors / Tolebrutinib (55.2/100) — its EMA approval for a CNS neurodegenerative disease (PPMS) edges out PKC-α/β1 inhibitors, the uncovered candidate with the strongest direct evidence of physically binding huntingtin itself, but whose only human data comes from a failed Phase 3 cancer trial. CaMKIIθ inhibitors trail with no human trial data at all.",
        },
        {
            "id": "EXP-129",
            "date_display": "Aug 14, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_129_shh_smo_gli_darpp32_report.md",
            "page": "",
            "override_title": "Restoring the gene program behind DARPP-32, not just the protein",
            "fallback_title": "Restoring the gene program behind DARPP-32, not just the protein",
            "fallback_headline": "3 strategies scored. Best: PDE10A inhibitors (48.1/100) — their PET-validated early biomarker and human safety data edge out SHH/SMO agonists, the uncovered candidate that restores the entire DARPP-32/Enkephalin/Drd1/Drd2 gene program at once but has zero human dosing data. AB-1001's AAV DARPP-32 gene therapy, already in a first-in-human trial, trails narrowly.",
        },
        {
            "id": "EXP-130",
            "date_display": "Aug 16, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_130_flavonoid_cdkn1a_p21_msn_report.md",
            "page": "",
            "override_title": "Three ways to switch on HD's newly found MSN survival gene",
            "fallback_title": "Three ways to switch on HD's newly found MSN survival gene",
            "fallback_headline": "3 strategies scored in a near-tie. Best: quercetin/luteolin flavonoids (49.8/100) — the only p53-independent route to inducing the neuroprotective gene CDKN1A/p21 edges out CDK4/6 inhibitors (47.4), an FDA-approved CNS-penetrant drug that only stabilizes existing p21 protein, and MDM2 inhibitors (47.0), whose induction depends on p53 signaling HD pathology may itself compromise.",
        },
        {
            "id": "EXP-131",
            "date_display": "Aug 16, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_131_pms1_pold1_polb_gapfill_report.md",
            "page": "",
            "override_title": "The DNA repair step that actually locks in HD's CAG expansion",
            "fallback_title": "The DNA repair step that actually locks in HD's CAG expansion",
            "fallback_headline": "3 strategies scored. Best: RGT-0474060, an oral PMS1-depleting drug (54.7/100) — the only one of three DNA-repair strategies with in vivo dosing data, edging out Polβ/BER inhibitors (44.3) and POLD1/MutLβ disruptors (40.5), which carries the largest human-genetics effect size in the tracker but no drug candidate at all.",
        },
        {
            "id": "EXP-132",
            "date_display": "Aug 16, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_132_cdk8_crebbp_lsd1_derepression_report.md",
            "page": "",
            "override_title": "Three ways to switch a silenced gene program back on",
            "fallback_title": "Three ways to switch a silenced gene program back on",
            "fallback_headline": "3 strategies scored in a near-tie. Best: CDK8/Mediator kinase inhibitors (52.5/100) — the newest and most novel of three approaches to reversing silenced striatal gene programs edges out LSD1/KDM1A inhibitors (51.6) and CREBBP/CBP activators (51.5), which has the deepest evidence base of the three but 25 years without a clinical candidate reaching HD trials.",
        },
        {
            "id": "EXP-133",
            "date_display": "Aug 17, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_133_atf6_upr_third_arm_report.md",
            "page": "",
            "override_title": "Completing the unfolded protein response triad",
            "fallback_title": "Completing the unfolded protein response triad",
            "fallback_headline": "3 strategies scored in a near-tie. Best: ATF6alpha activators (50.4/100) — the only strategy that expands ER chaperone capacity directly rather than modulating translation, edging out ISRIB/eIF2B restoration (49.8) and PERK inhibition (48.8), which has the strongest HD brain evidence of the three but carries a pancreatic-toxicity liability.",
        },
        {
            "id": "EXP-134",
            "date_display": "Aug 17, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_134_hdac4_class2a_striatal_selectivity_report.md",
            "page": "",
            "override_title": "Completing the striatal HDAC selectivity spectrum",
            "fallback_title": "Completing the striatal HDAC selectivity spectrum",
            "fallback_headline": "3 strategies scored in a near-tie. Best: HDAC3 direct catalytic inhibition (50.9/100) — its strong YAC128 transcriptional-rescue data narrowly edges out HDAC4 Class IIa scaffold displacement (50.2), the uncovered candidate with the single strongest genetic-rescue result in the HD mouse literature, and pan-HDAC inhibition (47.6), which has the most human safety data but the least isoform selectivity.",
        },
        {
            "id": "EXP-135",
            "date_display": "Aug 17, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_135_hip14_palmitoylation_n17_triad_report.md",
            "page": "",
            "override_title": "Completing the N17-domain PTM triad on huntingtin",
            "fallback_title": "Completing the N17-domain PTM triad on huntingtin",
            "fallback_headline": "3 strategies scored. Best: CK2-mediated N17 phosphorylation blockade (67.1/100) — the only strategy with both a direct phospho-null genetic rescue and a clinical-stage inhibitor, decisively ahead of OGA-mediated O-GlcNAcylation restoration (60.9) and HIP14/ZDHHC17 palmitoylation restoration (49.0), whose 2002-era genetic evidence is the field's oldest huntingtin-PTM finding but has no pharmacological activator of any kind.",
        },
        {
            "id": "EXP-136",
            "date_display": "Aug 17, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_136_cp2_mitohormesis_complex1_triad_report.md",
            "page": "",
            "override_title": "Three ways to fix HD's broken mitochondria",
            "fallback_title": "Three ways to fix HD's broken mitochondria",
            "fallback_headline": "3 strategies scored. Best: Methylene Blue electron-bypass shuttling (64.7/100) — its established human safety record and direct striatal-cell HD evidence edge out direct AMPK beta-subunit activation (57.4), backed by the strongest human patient-cell data of the three, and CP2 mitohormetic Complex I inhibition (49.7), the most novel mechanism but the thinnest HD-specific evidence.",
        },
        {
            "id": "EXP-137",
            "date_display": "Aug 18, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_137_mrtf_srf_actin_axis_triad_report.md",
            "page": "",
            "override_title": "Three ways to fix HD's broken actin cytoskeleton",
            "fallback_title": "Three ways to fix HD's broken actin cytoskeleton",
            "fallback_headline": "3 strategies scored. Best: ROCK1/2 inhibition (62.8/100) — its approved human safety record edges out MKL2/MRTFB-SRF transcriptional restoration (51.5), the most novel angle but with a bacterial-toxin delivery problem, and WASH/Arp2/3 endosomal actin nucleation (46.8), a clean but pharmacologically unaddressed mechanism.",
        },
        {
            "id": "EXP-138",
            "date_display": "Aug 18, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_138_ps_scramblase_complement_phagoptosis_triad_report.md",
            "page": "",
            "override_title": "Three ways to stop HD's premature neuron eat-signal",
            "fallback_title": "Three ways to stop HD's premature neuron eat-signal",
            "fallback_headline": "3 strategies scored. Best: TMEM16F/XKR8 scramblase inhibition (65.4/100) — two FDA-approved oral repurposing candidates edge out classical complement pathway inhibition (62.5), backed by the deepest causal HD mouse evidence, and PS masking/TAM receptor blockade (56.8), the only strategy with direct in vivo HD rescue data but an unproven CNS delivery route.",
        },
        {
            "id": "EXP-139",
            "date_display": "Aug 18, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_139_wwox_atm_ddr_axis_triad_report.md",
            "page": "",
            "override_title": "Three points to intervene on HD's DNA-damage cascade",
            "fallback_title": "Three points to intervene on HD's DNA-damage cascade",
            "fallback_headline": "3 strategies scored. Best: PARP1/2 inhibition (64.0/100) — its direct R6/2 mouse survival data and three FDA-approved candidates edge out somatic CRISPR editing of Msh3 (51.0), backed by the strongest human genetic causality, and WWOX-ATM damage-response stabilization (48.1), the most novel angle but with an unresolved drug direction.",
        },
        {
            "id": "EXP-140",
            "date_display": "Aug 18, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_140_cortistatin_neuroinflam_mito_triad_report.md",
            "page": "",
            "override_title": "Three ways to break HD's inflammation-mitochondria loop",
            "fallback_title": "Three ways to break HD's inflammation-mitochondria loop",
            "fallback_headline": "3 strategies scored. Best: NLRP3 inflammasome inhibition (64.7/100) — its broad cross-disease neuroprotective precedent narrowly edges out mitochondria-targeted antioxidants (63.2), backed by direct R6/2 mouse survival data, and cortistatin dual-axis modulation (48.3), the only strategy addressing both convergent drivers at once but with no oral delivery path yet.",
        },
        {
            "id": "EXP-141",
            "date_display": "Aug 19, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_141_kinase_signaling_triad_report.md",
            "page": "",
            "override_title": "Three kinase targets for HD's broken phosphorylation signaling",
            "fallback_title": "Three kinase targets for HD's broken phosphorylation signaling",
            "fallback_headline": "3 strategies scored. Best: GSK3beta inhibition (57.6/100) — its FDA-approved lithium candidate edges out DYRK1A inhibition (53.2), backed by selective preclinical tool compounds, and HD-phosphoproteome-matched kinase inhibition (44.5), the most novel angle but still searching for its target kinase.",
        },
        {
            "id": "EXP-066",
            "date_display": "Aug 19, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_066_gsk3b_wnt_msn_report.md",
            "page": "",
            "override_title": "Lithium and GSK3β: a 7-paper case for HD's most repurposable candidate",
            "fallback_title": "Lithium and GSK3β: a 7-paper case for HD's most repurposable candidate",
            "fallback_headline": "Score: 57.6/100. Lithium carbonate's TALI-HD Phase 2 trial confirmed HD-specific safety but missed its efficacy endpoint — the honest ceiling on the field's most immediately repurposable GSK3β candidate, with more selective compounds like Tideglusib still lacking any HD-specific human trial.",
        },
        {
            "id": "EXP-142",
            "date_display": "Sep 2, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_142_mlh3_mutlgamma_nick_endonuclease_report.md",
            "page": "",
            "override_title": "The missing node: scoring MLH3's role in HD's CAG-expansion pathway",
            "fallback_title": "The missing node: scoring MLH3's role in HD's CAG-expansion pathway",
            "fallback_headline": "Score: 45.5/100. MLH3/MutLγ nick-endonuclease inhibition closes the last uncovered gap in the tracker's five-hypothesis somatic-CAG-expansion family — a real chemical probe series (NTRC) but evidence this run could not independently re-verify without PubMed access, landing it between h067's strong genetics/zero compound and h072's IND-enabling program.",
        },
        {
            "id": "EXP-143",
            "date_display": "Sep 3, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_143_lifu_pallidal_neuromodulation_report.md",
            "page": "",
            "override_title": "Beyond drugs: scoring HD's first non-pharmacological hypothesis",
            "fallback_title": "Beyond drugs: scoring HD's first non-pharmacological hypothesis",
            "fallback_headline": "Score: 53.0/100. Low-intensity focused ultrasound (LIFU) pallidal neuromodulation is the tracker's only device-based, non-drug hypothesis among 177 — an FDA-cleared platform already recruiting for HD (NCT07513844), but still parameter-optimization only, with no HD-specific efficacy data yet.",
        },
        {
            "id": "EXP-144",
            "date_display": "Sep 3, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_144_kynurenine_pathway_h038_report.md",
            "page": "",
            "override_title": "The kynurenine pathway's first dedicated score: KMO and IDO1 in HD",
            "fallback_title": "The kynurenine pathway's first dedicated score: KMO and IDO1 in HD",
            "fallback_headline": "Score: 48.4/100. Kynurenine pathway modulation combines a validated CHDI tool compound, replicating human post-mortem tissue biochemistry, and oncology-stage IDO1 inhibitors with real human safety data — but zero of it is HD-specific clinical evidence, its first dedicated review after only appearing as a comparator in Experiment #115.",
        },
        {
            "id": "EXP-145",
            "date_display": "Sep 4, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_145_cholinergic_ache_h042_report.md",
            "page": "",
            "override_title": "Repurposing Alzheimer's drugs for HD cognition, not disease progression",
            "fallback_title": "Repurposing Alzheimer's drugs for HD cognition, not disease progression",
            "fallback_headline": "Score: 59.0/100. Donepezil, galantamine, and rivastigmine bring the tracker's strongest feasibility profile — decades of FDA-approved safety data — to a purely symptomatic target: HD's relatively preserved striatal cholinergic interneurons, with no disease-modifying claim and no HD-specific trial yet.",
        },
        {
            "id": "EXP-146",
            "date_display": "Sep 5, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_146_mfn_fusion_h137_report.md",
            "page": "",
            "override_title": "Mitofusin activation: the fusion half of HD's fission/fusion imbalance finally gets scored",
            "fallback_title": "Mitofusin activation: the fusion half of HD's fission/fusion imbalance finally gets scored",
            "fallback_headline": "Score: 43.2/100. h137's tracker score of 60 was an unexecuted LLM fallback default — this dedicated review finds real cross-model genetic evidence for MFN1/MFN2 loss in HD, but every pharmacological fusion-rescue data point is either unattributable (resveratrol) or borrowed from a different disease (MiM1 in CMT2A).",
        },
        {
            "id": "EXP-147",
            "date_display": "Sep 6, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_147_mitoq_antioxidants_h138_report.md",
            "page": "",
            "override_title": "Mitochondria-targeted antioxidants: MitoQ, SS-31 and SkQ1 get their first dedicated score",
            "fallback_title": "Mitochondria-targeted antioxidants: MitoQ, SS-31 and SkQ1 get their first dedicated score",
            "fallback_headline": "Score: 64.0/100. h138's tracker score of 64 was an unexecuted LLM fallback default — this dedicated review finds three drug candidates each rescuing a distinct HD-relevant model, but a large HD clinical trial of the untargeted parent compound (CoQ10) already failed, and no targeted candidate has yet been tested in human HD.",
        },
        {
            "id": "EXP-148",
            "date_display": "Sep 6, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_148_ang1_tie2_pericyte_bbb_h139_report.md",
            "page": "",
            "override_title": "The BBB's own scaffolding: pericyte loss and the ANG1/TIE2 axis get HD's first vascular-structural score",
            "fallback_title": "The BBB's own scaffolding: pericyte loss and the ANG1/TIE2 axis get HD's first vascular-structural score",
            "fallback_headline": "Score: 54.6/100. h139's tracker score of 58 was an unexecuted regex-parse fallback default — this dedicated review finds converging (partly unpublished) evidence for early pericyte and TIE2 loss in HD, but zero pharmacological rescue data exists in any HD model, and its two clinical-stage candidates have an unresolved CNS-delivery mismatch.",
        },
        {
            "id": "EXP-149",
            "date_display": "Sep 6, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_149_gabab_pam_h140_report.md",
            "page": "",
            "override_title": "GABA-B receptor restoration: baclofen and next-gen PAMs get HD's first direct GABAergic circuit score",
            "fallback_title": "GABA-B receptor restoration: baclofen and next-gen PAMs get HD's first direct GABAergic circuit score",
            "fallback_headline": "Score: 57.9/100. h140's tracker score of 62 was already genuine, not a fallback default — this dedicated review finds GABBR1/GABBR2 downregulation replicated across two independent HD cohorts plus a direct R6/2 mouse rescue, but the animal result is unreplicated single-lab work and GABA-B agonism's sedation risk compounds deficits HD patients already have.",
        },
        {
            "id": "EXP-150",
            "date_display": "Sep 7, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_150_dlk_map3k12_h141_report.md",
            "page": "",
            "override_title": "DLK/MAP3K12 inhibitors: HD's broadest animal-model evidence base gets its first dedicated score",
            "fallback_title": "DLK/MAP3K12 inhibitors: HD's broadest animal-model evidence base gets its first dedicated score",
            "fallback_headline": "Score: 59.9/100. h141's tracker score of 65 was already genuine, not a fallback default — this dedicated review finds a genetic knockout rescue plus two independent pharmacological rescues across two HD mouse lines, but DLK's own dual role in neuronal death versus axon regeneration is an unresolved safety concern unique to this hypothesis.",
        },
        {
            "id": "EXP-151",
            "date_display": "Sep 7, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_151_tmem16f_scramblase_h142_report.md",
            "page": "",
            "override_title": "TMEM16F/XKR8 scramblase inhibition: blocking HD's premature 'eat-me' signal gets its own standalone score",
            "fallback_title": "TMEM16F/XKR8 scramblase inhibition: blocking HD's premature 'eat-me' signal gets its own standalone score",
            "fallback_headline": "Score: 65.4/100. h142's tracker score of 62 was already genuine, not a fallback default — this report also corrects an earlier report's false claim that a standalone write-up already existed. Niclosamide and Benzbromarone give this the deepest bench of approved repurposing candidates in HD's phagoptosis pathway, but zero in vivo HD-model efficacy data exists and both candidates carry demonstrated off-target risk (bleeding, hepatotoxicity).",
        },
        {
            "id": "EXP-152",
            "date_display": "Sep 8, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_152_csf1r_microglial_depletion_h143_report.md",
            "page": "",
            "override_title": "CSF1R inhibition: depleting HD's chronically activated microglia gets its own standalone score",
            "fallback_title": "CSF1R inhibition: depleting HD's chronically activated microglia gets its own standalone score",
            "fallback_headline": "Score: 65.0/100. h143's tracker score of 61 was already genuine, not a fallback default — pexidartinib and PLX5622 produced the broadest single-model endpoint coverage of any hypothesis in this backlog sweep, but both R6/2 results are single-lab and the strategy directly conflicts with the tracker's own TREM2-agonism hypothesis (h111), which activates rather than depletes the same microglia.",
        },
        {
            "id": "EXP-153",
            "date_display": "Sep 8, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_153_g9a_ehmt2_h144_report.md",
            "page": "",
            "override_title": "G9a/GLP epigenetic inhibitors: reversing HD's REST-complex gene silencing gets its own standalone score",
            "fallback_title": "G9a/GLP epigenetic inhibitors: reversing HD's REST-complex gene silencing gets its own standalone score",
            "fallback_headline": "Score: 54.5/100. h144's tracker score of 67 was already genuine, not a fallback default — a direct mHTT-G9a-RCOR1 interaction and two cellular rescue systems restore HD's most depleted REST target genes, but zero in vivo HD animal efficacy data exists and no G9a inhibitor has ever reached human trials for any indication.",
        },
        {
            "id": "EXP-154",
            "date_display": "Sep 9, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_154_ptp1b_ptpn1_h145_report.md",
            "page": "",
            "override_title": "PTP1B inhibitors: removing HD's TrkB phosphatase brake gets its own standalone score",
            "fallback_title": "PTP1B inhibitors: removing HD's TrkB phosphatase brake gets its own standalone score",
            "fallback_headline": "Score: 63.0/100. h145's tracker score of 62 was already genuine, not a fallback default — MSI-1436 (trodusquemine) is already in a human Phase 2 ALS trial with FDA Orphan designation, the strongest feasibility position in this backlog sweep, but zero in vivo HD-model data exists and the trial is for a different disease.",
        },
        {
            "id": "EXP-155",
            "date_display": "Sep 10, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_155_anle138b_mhtt_oligomer_h009_report.md",
            "page": "",
            "override_title": "Anle138b: intercepting HD's toxic soluble mHTT oligomers gets its own standalone score",
            "fallback_title": "Anle138b: intercepting HD's toxic soluble mHTT oligomers gets its own standalone score",
            "fallback_headline": "Score: 65.3/100. h009's tracker score of 66 was already genuine, not a fallback default — a direct R6/2 in vivo rescue plus HD patient fibroblast data give this the strongest HD-specific evidence base in this backlog sweep, but it rests on a single 2025 publication and h009 is the only hypothesis reviewed so far whose tracker evidence_against field was never populated.",
        },
        {
            "id": "EXP-156",
            "date_display": "Sep 10, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_156_perk_eif2ak3_h147_report.md",
            "page": "",
            "override_title": "PERK (EIF2AK3) inhibitors: blocking HD's upstream ER-stress kinase gets its own standalone score",
            "fallback_title": "PERK (EIF2AK3) inhibitors: blocking HD's upstream ER-stress kinase gets its own standalone score",
            "fallback_headline": "Score: 58.2/100. h147's tracker score of 63 was already genuine, not a fallback default — two independent human HD brain datasets confirm chronic pathway activation, but no PERK inhibitor has ever been tested in an HD model and the target's pancreatic-toxicity liability is the hardest chronic-dosing constraint in this backlog sweep.",
        },
        {
            "id": "EXP-157",
            "date_display": "Sep 10, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_157_ripk1_necroptosis_h148_report.md",
            "page": "",
            "override_title": "RIPK1 necroptosis inhibitors: blocking HD's caspase-independent MSN death pathway gets its own standalone score",
            "fallback_title": "RIPK1 necroptosis inhibitors: blocking HD's caspase-independent MSN death pathway gets its own standalone score",
            "fallback_headline": "Score: 65.7/100. h148's tracker score of 65 was already genuine, not a fallback default — two independent whole-animal rescues in real HD models (R6/2, 3-NP) give this the strongest direct HD-model evidence base in this backlog sweep, but no clinical-stage RIPK1 inhibitor has yet been tested in any HD model.",
        },
        {
            "id": "EXP-158",
            "date_display": "Sep 11, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_158_gba1_gcase_h149_report.md",
            "page": "",
            "override_title": "GBA1/GCase pharmacological chaperones: restoring HD's lysosomal clearance enzyme gets its own standalone score",
            "fallback_title": "GBA1/GCase pharmacological chaperones: restoring HD's lysosomal clearance enzyme gets its own standalone score",
            "fallback_headline": "Score: 70.1/100. h149's tracker score of 66 was already genuine, not a fallback default — ambroxol is an FDA-approved, oral, BBB-penetrant drug with human CNS proof-of-concept data, the strongest feasibility base in this backlog sweep, but that data is from Parkinson's disease and no drug in this hypothesis has ever been tested in an HD model.",
        },
        {
            "id": "EXP-159",
            "date_display": "Sep 11, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_159_adenosine_a2a_h050_report.md",
            "page": "",
            "override_title": "Adenosine A2A receptor antagonism: restoring cAMP tone in HD's most vulnerable striatal neurons gets its own standalone score",
            "fallback_title": "Adenosine A2A receptor antagonism: restoring cAMP tone in HD's most vulnerable striatal neurons gets its own standalone score",
            "fallback_headline": "Score: 65.2/100. h050's tracker score of 69 was already genuine, not a fallback default — istradefylline is FDA-approved with an established CNS safety record, but this hypothesis's strongest evidence claim (a direct R6/2 mouse rescue) carries no specific citation in the tracker and needs independent verification.",
        },
        {
            "id": "EXP-160",
            "date_display": "Sep 12, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_160_oral_splice_modifier_h087_report.md",
            "page": "",
            "override_title": "Oral pseudoexon-NMD splice modification: PTC518's HD-specific Phase 1b biomarker signal gets its own standalone score",
            "fallback_title": "Oral pseudoexon-NMD splice modification: PTC518's HD-specific Phase 1b biomarker signal gets its own standalone score",
            "fallback_headline": "Score: 70.1/100. h087's tracker score of 73 was already genuine, not a fallback default — PIVOT-HD is the strongest HD-specific clinical biomarker evidence reviewed in this entire backlog sweep, but the non-allele-selective mechanism carries the same wtHTT depletion risk as tominersen, with no PTC518-specific off-target splicing dataset to rule out a branaplam-like signal.",
        },
        {
            "id": "EXP-161",
            "date_display": "Sep 12, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_161_mlh1_ctd_s2_fan1_peptide_h183_report.md",
            "page": "",
            "override_title": "MLH1 CTD S2 PPI-competition peptidomimetics: an oncology paper's FAN1-derived decoy peptide gets its own standalone score",
            "fallback_title": "MLH1 CTD S2 PPI-competition peptidomimetics: an oncology paper's FAN1-derived decoy peptide gets its own standalone score",
            "fallback_headline": "Score: 51.6/100. h183's tracker score of 56 was already genuine, not a fallback default — the tracker's only MLH1 docking-surface PPI-competition mechanism on an HD GWAS-validated MMR pathway, but the source paper is oncology-only with zero HD data, no named drug candidate, and an unaddressed risk of displacing protective FAN1 alongside pathological MSH3/EXO1.",
        },
        {
            "id": "EXP-162",
            "date_display": "Sep 13, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_162_glyn122_mhtt_polyq_h153_report.md",
            "page": "",
            "override_title": "GLYN122: a first-in-class direct mHTT polyQ surface binder gets its own standalone score",
            "fallback_title": "GLYN122: a first-in-class direct mHTT polyQ surface binder gets its own standalone score",
            "fallback_headline": "Score: 58.7/100. h153's tracker score of 58 was already genuine, not a fallback default — its experiment_script pointer named a file that never existed, so this is the first standalone report GLYN122 has ever had, backed by real R6/2 in vivo mHTT reduction and motor-symptom improvement, but capped by the total absence of any development program since its 2022 publication.",
        },
        {
            "id": "EXP-163",
            "date_display": "Sep 14, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_163_ml_sa1_trpml1_tfe3_h150_report.md",
            "page": "",
            "override_title": "TRPML1 calcium-channel agonists: a GSK3B-independent route to TFE3 nuclear translocation gets its own standalone score",
            "fallback_title": "TRPML1 calcium-channel agonists: a GSK3B-independent route to TFE3 nuclear translocation gets its own standalone score",
            "fallback_headline": "Score: 57.9/100. h150's tracker score of 67 was already genuine, not a fallback default — its experiment_script pointer named a file that never existed, so this is the first standalone report ML-SA1/MK6-83/SF22 has ever had, the tracker's only calcium-channel route to TFE3 activation, but no TRPML1 agonist has ever been tested in any HD model.",
        },
        {
            "id": "EXP-164",
            "date_display": "Sep 14, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_164_dinaciclib_cdk2_cdkn1a_h123_report.md",
            "page": "",
            "override_title": "Dinaciclib/CDK2 inhibitors: a CDKN1A-mimetic route to medium spiny neuron protection gets its own standalone score",
            "fallback_title": "Dinaciclib/CDK2 inhibitors: a CDKN1A-mimetic route to medium spiny neuron protection gets its own standalone score",
            "fallback_headline": "Score: 53.1/100. h123's tracker score of 65 was already genuine, not a fallback default — its experiment_script pointer named a file that never existed, so this is the first standalone report dinaciclib/CDK2 inhibition has ever had, the tracker's most clinically advanced CDK-family compound, but no CDK2 inhibitor has ever been tested in any HD model and systemic dosing carries an unresolved immune-suppression risk.",
        },
        {
            "id": "EXP-165",
            "date_display": "Sep 14, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_165_csf1r_trem2_sequential_h184_report.md",
            "page": "",
            "override_title": "Deplete, then recruit: sequencing CSF1R depletion and TREM2 agonism resolves the tracker's own microglial strategic fork on paper, not yet in data",
            "fallback_title": "Deplete, then recruit: sequencing CSF1R depletion and TREM2 agonism resolves the tracker's own microglial strategic fork on paper, not yet in data",
            "fallback_headline": "Score: 60.5/100. The tracker's first combination/sequencing hypothesis (h184) — a CSF1R-inhibitor pulse to clear activated microglia, followed by a TREM2 agonist during the repopulation window — directly answers h111's and h143's own self-flagged weaknesses against each other, but no study has ever tested the sequence itself.",
        },
        {
            "id": "EXP-015",
            "date_display": "Sep 4, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_015_sema4d_neuroinflammation_report.md",
            "page": "",
            "override_title": "Closing a citation gap: the pepinemab report two other experiments already cited",
            "fallback_title": "Closing a citation gap: the pepinemab report two other experiments already cited",
            "fallback_headline": "Score: 70.0/100. Anti-SEMA4D antibody pepinemab met its primary imaging endpoint in a completed human Phase 2 HD trial — the tracker's strongest direct clinical signal for a neuroinflammation target — but the report backing its long-cited score never existed on disk until now.",
        },
        {
            "id": "EXP-016",
            "date_display": "Sep 4, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_016_mitochondrial_membrane_report.md",
            "page": "",
            "override_title": "Elamipretide and cardiolipin: the tracker's only membrane-structural mitochondrial fix",
            "fallback_title": "Elamipretide and cardiolipin: the tracker's only membrane-structural mitochondrial fix",
            "fallback_headline": "Score: 64.0/100. Elamipretide stabilizes the cardiolipin anchor for HD's hallmark Complex II deficit with real Phase 3 human safety data — but from Barth syndrome, not an HD trial, six comparator citations later, its own report never existed on disk until now.",
        },
        {
            "id": "EXP-017",
            "date_display": "Sep 4, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_017_pde10a_striatal_rescue_report.md",
            "page": "",
            "override_title": "PDE10A's presymptomatic biomarker: the tracker's clearest early-window rationale",
            "fallback_title": "PDE10A's presymptomatic biomarker: the tracker's clearest early-window rationale",
            "fallback_headline": "Score: 68.0/100. PDE10A decline shows up on PET scans years before HD symptoms — the tracker's clearest presymptomatic biomarker — but a failed schizophrenia Phase 2 and no dedicated HD trial capped a report three comparator citations already assumed existed.",
        },
        {
            "id": "EXP-019",
            "date_display": "Sep 5, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_019_mpc_isr_report.md",
            "page": "",
            "override_title": "Blocking pyruvate overload to calm HD's overactive stress response",
            "fallback_title": "Blocking pyruvate overload to calm HD's overactive stress response",
            "fallback_headline": "Score: 62.0/100. MPC inhibitors normalize an overactive Integrated Stress Response specifically in mHTT-expressing cells — but with no dedicated HD trial and no effect on mHTT proteostasis, six comparator citations already assumed this report existed.",
        },
        {
            "id": "EXP-020",
            "date_display": "Sep 5, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_020_ferroptosis_iron_chelation_report.md",
            "page": "",
            "override_title": "Iron, lipid peroxidation, and a distinct HD cell-death pathway",
            "fallback_title": "Iron, lipid peroxidation, and a distinct HD cell-death pathway",
            "fallback_headline": "Score: 65.0/100. Ferrostatin-1 protects HD neurons in vitro and in R6/2 mice by blocking iron-driven lipid peroxidation — but no dedicated HD trial and an unresolved overlap with an earlier antioxidant hypothesis capped a report two comparator citations already assumed existed.",
        },
        {
            "id": "EXP-021",
            "date_display": "Sep 5, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_021_cgas_sting_innate_immunity_report.md",
            "page": "",
            "override_title": "A cytosolic DNA alarm bell: cGAS-STING in HD neuroinflammation",
            "fallback_title": "A cytosolic DNA alarm bell: cGAS-STING in HD neuroinflammation",
            "fallback_headline": "Score: 62.0/100. H-151 improves motor behavior in HD mice by blocking a cell-autonomous mtDNA-sensing innate immune cascade — but no dedicated HD trial and an efficacy-negative amlexanox readout capped a report four comparator citations already assumed existed.",
        },
        {
            "id": "EXP-074",
            "date_display": "Sep 3, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_074_tak1_map3k7_nfkb_jnk_report.md",
            "page": "",
            "override_title": "TAK1 inhibition: cutting NF-kB, JNK, and p38 with one agent",
            "fallback_title": "TAK1 inhibition: cutting NF-kB, JNK, and p38 with one agent",
            "fallback_headline": "Score: 48.9/100. TAK1/MAP3K7 is the tracker's broadest single-node inflammatory kinase target — uniquely blocking NF-kB alongside JNK and p38 — but every candidate compound remains entirely preclinical, with the RIPK1-survival trade-off leaving full inhibition's safety window uncharacterized.",
        },
        {
            "id": "EXP-075",
            "date_display": "Sep 3, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_075_oga_oglcnac_mhtt_report.md",
            "page": "",
            "override_title": "OGA inhibition: restoring the sugar mark that competes with mHTT's toxic phosphorylation",
            "fallback_title": "OGA inhibition: restoring the sugar mark that competes with mHTT's toxic phosphorylation",
            "fallback_headline": "Score: 60.9/100. A brain-penetrant OGA inhibitor (MK-8719) is already in an active Phase 2 trial, but it competes for the exact same N17 residues the tracker's CK2-phosphorylation strategy targets — this is h136's first dedicated report after Experiment #135 had already scored it as a comparator.",
        },
        {
            "id": "EXP-023",
            "date_display": "Aug 19, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_023_thiamine_biotin_tca_rescue_report.md",
            "page": "",
            "override_title": "Thiamine and biotin: the vitamin trial already recruiting for HD",
            "fallback_title": "Thiamine and biotin: the vitamin trial already recruiting for HD",
            "fallback_headline": "Score: 55.0/100. A rare-disease cure — BTBGD's HD-like striatal degeneration reversed by high-dose thiamine + biotin — motivates an already-active Phase 2 HD trial (NCT04478734), the cheapest and safest candidate in the tracker even though it targets a downstream metabolic bottleneck, not mHTT itself.",
        },
        {
            "id": "EXP-024",
            "date_display": "Aug 20, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_024_allele_selective_mhtt_lowering_report.md",
            "page": "",
            "override_title": "WVE-003: the ASO that spares wildtype HTT",
            "fallback_title": "WVE-003: the ASO that spares wildtype HTT",
            "fallback_headline": "Score: 74.0/100. WVE-003's FOCUS-HD trial shows dose-dependent mHTT lowering with wildtype HTT preserved — a direct answer to the safety signal that halted tominersen's high-dose arms — though its evidence so far is company disclosures, not a peer-reviewed publication.",
        },
        {
            "id": "EXP-027",
            "date_display": "Aug 20, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_027_hdac6_axonal_transport_report.md",
            "page": "",
            "override_title": "HDAC6 inhibition: rerouting HD's broken axonal traffic",
            "fallback_title": "HDAC6 inhibition: rerouting HD's broken axonal traffic",
            "fallback_headline": "Score: 70.0/100. A 2026 paper showing mHTT misdirects axonal transport motivates HDAC6-selective inhibitors already de-risked in oncology trials — but the field's strongest in vivo HD signal used HDAC6 overexpression, not inhibition, leaving the hypothesis's core direction unresolved.",
        },
        {
            "id": "EXP-028",
            "date_display": "Aug 20, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_028_ripk1_necroptosis_report.md",
            "page": "",
            "override_title": "RIPK1 inhibition: blocking HD's inflammatory cell-death switch",
            "fallback_title": "RIPK1 inhibition: blocking HD's inflammatory cell-death switch",
            "fallback_headline": "Score: 71.0/100. Genetic RIPK3 knockout is causally neuroprotective in HD mice and phospho-MLKL is confirmed in HD patient brain, but SAR443820 — the RIPK1 inhibitor with the strongest human CNS-penetrance data — was stopped for futility in its ALS trial, leaving efficacy unproven.",
        },
        {
            "id": "EXP-025",
            "date_display": "Aug 20, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_025_crispr_htt_allele_editing_report.md",
            "page": "",
            "override_title": "CRISPR on the HTT gene itself: one-and-done, or one-and-permanent?",
            "fallback_title": "CRISPR on the HTT gene itself: one-and-done, or one-and-permanent?",
            "fallback_headline": "Score: 66.0/100. Editing the gene HD is unambiguously caused by is the most ambitious mechanism in the tracker, but no AAV-CRISPR construct has reached Phase 1 for HD — the delivery route is borrowed from AMT-130 and the allele-selectivity concept from WVE-003, leaving Cas9 immunogenicity and permanent off-target edits unaddressed.",
        },
        {
            "id": "EXP-029",
            "date_display": "Aug 21, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_029_gpr52_striatal_report.md",
            "page": "",
            "override_title": "GPR52: a striatum-only receptor for a striatum-only disease",
            "fallback_title": "GPR52: a striatum-only receptor for a striatum-only disease",
            "fallback_headline": "Score: 67.0/100. A CHDI screen independently ranks the orphan GPCR GPR52 as a top hit for clearing mHTT, and its striatal enrichment is over 100-fold — but every result so far is a cell-model readout, with no in vivo HD behavioral rescue data published for any of its three agonist tool compounds.",
        },
        {
            "id": "EXP-030",
            "date_display": "Aug 21, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_030_sigma2_receptor_report.md",
            "page": "",
            "override_title": "Sigma-2 receptor antagonism: a synergy play, not a solo act",
            "fallback_title": "Sigma-2 receptor antagonism: a synergy play, not a solo act",
            "fallback_headline": "Score: 62.0/100. FA10 protects HD primary neurons from mHTT toxicity and synergizes with pridopidine at sub-maximal doses, with CT1812 already validating CNS-penetrant sigma-2 antagonism in a Phase 2 Alzheimer trial — but every HD-specific result so far is a cell-model readout with no in vivo rescue data.",
        },
        {
            "id": "EXP-031",
            "date_display": "Aug 21, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_031_ezh2_let7_report.md",
            "page": "",
            "override_title": "EZH2/PRC2 inhibition: an FDA-approved drug for an unapproved axis",
            "fallback_title": "EZH2/PRC2 inhibition: an FDA-approved drug for an unapproved axis",
            "fallback_headline": "Score: 63.0/100. Mutant huntingtin disrupts the EZH2-Let-7 axis, silencing neurogenic and astroglial programs, and tazemetostat is already FDA-approved as an EZH2 inhibitor — but the entire HD-specific mechanism traces to a single 2026 paper with no in vivo rescue data yet.",
        },
        {
            "id": "EXP-032",
            "date_display": "Aug 21, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_032_endocannabinoid_cb1_report.md",
            "page": "",
            "override_title": "The endocannabinoid system: a target that shrinks as HD progresses",
            "fallback_title": "The endocannabinoid system: a target that shrinks as HD progresses",
            "fallback_headline": "Score: 62.0/100. Nabilone showed an anti-chorea signal in a small Phase 2 HD trial and CB1 PET gives this class a validated biomarker — but CB1 receptor density itself falls as HD advances, narrowing the therapeutic window the strategy depends on.",
        },
        {
            "id": "EXP-033",
            "date_display": "Aug 22, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_033_camkii_theta_report.md",
            "page": "",
            "override_title": "CaMKIIθ inhibition: a striatum-selective target with zero clinical precedent",
            "fallback_title": "CaMKIIθ inhibition: a striatum-selective target with zero clinical precedent",
            "fallback_headline": "Score: 66.0/100. Mutant huntingtin co-immunoprecipitates with CaMKIIθ, the dominant CaMKII isoform in HD-vulnerable striatal neurons, and KN-93 rescues spine loss in R6/2 mice — but no isoform-selective CaMKIIθ compound has ever entered a clinical trial for any indication.",
        },
        {
            "id": "EXP-034",
            "date_display": "Aug 22, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_034_jak2_stat3_report.md",
            "page": "",
            "override_title": "JAK2/STAT3 inhibition: three FDA-approved drugs, one chemical-model efficacy signal",
            "fallback_title": "JAK2/STAT3 inhibition: three FDA-approved drugs, one chemical-model efficacy signal",
            "fallback_headline": "Score: 68.0/100. Coniferaldehyde suppresses JAK2/STAT3 and rescues 3-NP HD pathology in mice, and baricitinib already has confirmed human CSF exposure — but the only HD-specific efficacy data comes from a chemical, not a genetic mHTT-expressing, model.",
        },
        {
            "id": "EXP-035",
            "date_display": "Aug 22, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_035_nrf2_keap1_report.md",
            "page": "",
            "override_title": "NRF2/KEAP1 activation: a 200-gene defense with zero HD trials behind it",
            "fallback_title": "NRF2/KEAP1 activation: a 200-gene defense with zero HD trials behind it",
            "fallback_headline": "Score: 67.0/100. Mutant huntingtin sequesters KEAP1 and sulforaphane rescues motor deficits in R6/2 mice, and DMF is already FDA-approved with confirmed CNS NRF2 activation — but no NRF2 activator has ever entered an HD-specific clinical trial, and the class's most potent compound failed Phase 3 in CKD on cardiac safety grounds.",
        },
        {
            "id": "EXP-036",
            "date_display": "Aug 22, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_036_isr_eif2b_isrib_report.md",
            "page": "",
            "override_title": "ISRIB/eIF2B stabilization: one convergence point, four upstream stress kinases",
            "fallback_title": "ISRIB/eIF2B stabilization: one convergence point, four upstream stress kinases",
            "fallback_headline": "Score: 69.0/100. ISR hyperactivation is directly confirmed in an HD cellular model and ISRIB's neuroprotective signal spans TBI, prion, and Down syndrome models with a cryo-EM-resolved binding mechanism — but no HD-specific efficacy data exists, and no compound in the class has reached even a Phase 1 trial for any indication.",
        },
        {
            "id": "EXP-037",
            "date_display": "Aug 23, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_037_s1p_receptor_report.md",
            "page": "",
            "override_title": "S1P receptor modulation: two FDA-approved MS drugs for a striatum-enriched target",
            "fallback_title": "S1P receptor modulation: two FDA-approved MS drugs for a striatum-enriched target",
            "fallback_headline": "Score: 67.0/100. Ceramide accumulation and SphK1 suppression are both directly confirmed in HD tissue, and fingolimod and siponimod already have FDA-approved CNS-penetrant safety data — but no S1P receptor modulator has HD trial data, and related ALS/PD trials haven't shown a strong clinical benefit signal.",
        },
        {
            "id": "EXP-038",
            "date_display": "Aug 23, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_038_wash_arp23_report.md",
            "page": "",
            "override_title": "WASH/Arp2/3 endosomal microautophagy: a genuinely new mHTT clearance route with no drug behind it yet",
            "fallback_title": "WASH/Arp2/3 endosomal microautophagy: a genuinely new mHTT clearance route with no drug behind it yet",
            "fallback_headline": "Score: 61.0/100. WASH is uniquely non-redundant for endosomal microautophagy and mHTT's rewired interactome converges on actin-organizing machinery — but no selective Arp2/3-at-late-endosomes activator exists, and both supporting citations are unreplicated 2026 preprints.",
        },
        {
            "id": "EXP-039",
            "date_display": "Aug 23, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_039_rock_rho_kinase_report.md",
            "page": "",
            "override_title": "ROCK1/2 inhibition: two approved drugs, zero HD trials",
            "fallback_title": "ROCK1/2 inhibition: two approved drugs, zero HD trials",
            "fallback_headline": "Score: 64.0/100. Y-27632 cuts mHTT aggregate burden ~35% in HD cell models and belumosudil/fasudil are already approved elsewhere — but neither has ever been dosed in an HD context, and the aggregate signal hasn't been shown in authentic MSNs yet.",
        },
        {
            "id": "EXP-040",
            "date_display": "Aug 23, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_040_perineuronal_nets_cspg_report.md",
            "page": "",
            "override_title": "Perineuronal nets: a genuinely new extracellular clearance route with no systemic drug behind it",
            "fallback_title": "Perineuronal nets: a genuinely new extracellular clearance route with no systemic drug behind it",
            "fallback_headline": "Score: 56.0/100. Cross-disease precedent for CSPG/HSPG trapping of aggregating proteins is strong and ChABC has a deep CNS safety record from spinal cord injury — but the HD-specific mechanism rests on a single 2026 commentary, and no candidate in the class can cross the blood-brain barrier.",
        },
        {
            "id": "EXP-041",
            "date_display": "Aug 24, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_041_kcc2_gabaergic_rescue_report.md",
            "page": "",
            "override_title": "KCC2 chloride-extrusion modulators: an oral prodrug for a mechanism no other tracked hypothesis touches",
            "fallback_title": "KCC2 chloride-extrusion modulators: an oral prodrug for a mechanism no other tracked hypothesis touches",
            "fallback_headline": "Score: 65.0/100. KCC2 loss and the resulting GABA polarity switch are directly confirmed in HD mouse striatum, and CLP290 is already an oral, BBB-penetrant prodrug — but no compound in the class has been dosed in an HD model yet.",
        },
        {
            "id": "EXP-042",
            "date_display": "Aug 24, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_042_let7_lin28_neurogenesis_report.md",
            "page": "",
            "override_title": "Let-7/Lin28 restoration: a genuinely new miRNA-processing axis, one step downstream of EZH2",
            "fallback_title": "Let-7/Lin28 restoration: a genuinely new miRNA-processing axis, one step downstream of EZH2",
            "fallback_headline": "Score: 62.0/100. mHTT directly disrupts the EZH2-Let-7 neurogenic axis in HD models and the Lin28-Let-7 switch has multiple druggable inhibitor chemotypes — but the primary paper's full text is unread, so the direction of the Let-7 change is unconfirmed and no compound in the class has HD-specific data.",
        },
        {
            "id": "EXP-043",
            "date_display": "Aug 24, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_043_hap40_rheostat_report.md",
            "page": "",
            "override_title": "HTT-HAP40 rheostat: a two-preprint mechanism with nanomolar peptides but no CNS-ready compound",
            "fallback_title": "HTT-HAP40 rheostat: a two-preprint mechanism with nanomolar peptides but no CNS-ready compound",
            "fallback_headline": "Score: 62.0/100. Two 2026 preprints describe a coherent HTT-HAP40 stoichiometric rheostat converging on ISR activation and mitochondrial MAM dysfunction, and nanomolar macrocyclic peptides already prove the interface is druggable — but every source is preprint-tier and no compound in the class is CNS-penetrant.",
        },
        {
            "id": "EXP-044",
            "date_display": "Aug 24, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_044_nestacell_hdpsc_report.md",
            "page": "",
            "override_title": "NestaCell hDPSC IV stem cell therapy: the only positive Phase II RCT among HD's stem-cell candidates",
            "fallback_title": "NestaCell hDPSC IV stem cell therapy: the only positive Phase II RCT among HD's stem-cell candidates",
            "fallback_headline": "Score: 63.0/100. A randomized, double-blind Phase II trial (n=35) showed significant motor and functional benefit from IV allogeneic dental pulp stem cells with no neurosurgery required — but how an IV, non-engrafting cell therapy reaches the CNS remains unresolved, and the trial is small.",
        },
        {
            "id": "EXP-045",
            "date_display": "Aug 25, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_045_parp1_parthanatos_report.md",
            "page": "",
            "override_title": "PARP1 inhibitors and parthanatos: three FDA-approved oncology drugs, one unresolved CSF biomarker contradiction",
            "fallback_title": "PARP1 inhibitors and parthanatos: three FDA-approved oncology drugs, one unresolved CSF biomarker contradiction",
            "fallback_headline": "Score: 66.0/100. Two independent R6/2 mouse studies show PARP1 inhibition is neuroprotective, and all three candidate drugs are already FDA-approved with human safety data — but a 2024 PNAS study found LOWER, not higher, PAR in HD patient CSF, directly complicating the mouse-derived hyperactivation rationale.",
        },
        {
            "id": "EXP-046",
            "date_display": "Aug 25, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_046_p2x7r_neuroinflammation_report.md",
            "page": "",
            "override_title": "P2X7 receptor antagonists: an upstream purinergic trigger with human Phase II safety data, but no HD efficacy proof yet",
            "fallback_title": "P2X7 receptor antagonists: an upstream purinergic trigger with human Phase II safety data, but no HD efficacy proof yet",
            "fallback_headline": "Score: 63.0/100. Genetic knockout and pharmacological antagonism both reduce neuroinflammation in R6/2 mice, and JNJ-54175446 has completed human Phase II dosing with PET-confirmed CNS target occupancy — but that trial missed its efficacy endpoint, and the mechanism overlaps with the tracker's more directly-supported NLRP3 entries.",
        },
        {
            "id": "EXP-047",
            "date_display": "Aug 25, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_047_drp1_mitochondrial_fission_report.md",
            "page": "",
            "override_title": "DRP1 fission inhibitors: two human postmortem mechanisms converge, but chronic blockade risks impairing mitophagy",
            "fallback_title": "DRP1 fission inhibitors: two human postmortem mechanisms converge, but chronic blockade risks impairing mitophagy",
            "fallback_headline": "Score: 65.0/100. Direct mHTT-DRP1 interaction and Cys644 S-nitrosylation are both documented in HD patient postmortem tissue, and Mdivi-1 rescues viability in HD-genotype cells — but no HD trial exists for any DRP1 inhibitor, and blocking fission long-term could impair the mitophagy that clears already-damaged mitochondria.",
        },
        {
            "id": "EXP-048",
            "date_display": "Aug 25, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_048_usp28_proteostasis_report.md",
            "page": "",
            "override_title": "USP28 DUB restoration: an upstream ubiquitin-recycling fix, the least evidenced of four HD proteostasis hypotheses",
            "fallback_title": "USP28 DUB restoration: an upstream ubiquitin-recycling fix, the least evidenced of four HD proteostasis hypotheses",
            "fallback_headline": "Score: 60.0/100. R6/2 mouse and STHdh Q111 cell data both show USP28 loss, a deubiquitinase that recycles the ubiquitin pool — but the finding rests on a single 2026 study with no causal rescue experiment, no delivery vector, and an open oncology safety question from USP28's c-Myc/MDM2 stabilization.",
        },
        {
            "id": "EXP-049",
            "date_display": "Aug 26, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_049_glp1r_neuroprotection_report.md",
            "page": "",
            "override_title": "GLP-1 receptor agonists for HD: fast-to-trial safety profile, later merged into h046 as a tracked duplicate",
            "fallback_title": "GLP-1 receptor agonists for HD: fast-to-trial safety profile, later merged into h046 as a tracked duplicate",
            "fallback_headline": "Score: 67.0/100 (at the time of this experiment). Semaglutide, liraglutide, and exenatide are FDA-approved with a cross-disease Parkinson's Phase 2 precedent, but this hypothesis's HD evidence was one peripherally-dosed mouse study — and this run's finding that it duplicated h046 led to the two being reconciled into a single tracker entry (h046) on 2026-09-01.",
        },
        {
            "id": "EXP-050",
            "date_display": "Aug 26, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_050_trem2_microglial_agonism_report.md",
            "page": "",
            "override_title": "TREM2 agonist antibodies: confirmed human CNS target engagement, but an unresolved synaptic-pruning risk",
            "fallback_title": "TREM2 agonist antibodies: confirmed human CNS target engagement, but an unresolved synaptic-pruning risk",
            "fallback_headline": "Score: 63.0/100. AL002c's Phase 2 trial confirmed dose-dependent CNS TREM2 engagement in humans, and HD patient caudate shows selective loss of TREM2+ homeostatic microglia — but that trial missed its cognitive endpoint in Alzheimer's, and no HD study has tested whether restoring TREM2 signaling clears mHTT aggregates or accelerates synapse pruning instead.",
        },
        {
            "id": "EXP-051",
            "date_display": "Aug 26, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_051_msh3_somatic_expansion_report.md",
            "page": "",
            "override_title": "MSH3/MutSβ inhibition: HD's strongest human genetic modifier target, orthogonal to every HTT-lowering approach",
            "fallback_title": "MSH3/MutSβ inhibition: HD's strongest human genetic modifier target, orthogonal to every HTT-lowering approach",
            "fallback_headline": "Score: 72.0/100. A 2019 GWAS of 4,082 HD gene carriers found MSH3 the single strongest modifier of onset age, and mouse studies show partial MSH3 reduction alone slows somatic CAG expansion — but no MSH3 inhibitor has reached a human HD trial, and it can only slow future expansion, not reverse mHTT already present.",
        },
        {
            "id": "EXP-052",
            "date_display": "Aug 26, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_052_laquinimod_nfkb_hd_report.md",
            "page": "",
            "override_title": "Laquinimod's NF-κB/BDNF axis: the only tracked neuroinflammation hypothesis with completed human HD trial data, but a failed primary endpoint",
            "fallback_title": "Laquinimod's NF-κB/BDNF axis: the only tracked neuroinflammation hypothesis with completed human HD trial data, but a failed primary endpoint",
            "fallback_headline": "Score: 65.0/100. LEGATO-HD's Phase 2b trial (n=398) showed laquinimod slows cortical and whole-brain MRI atrophy at 1.0mg/d, and it uniquely combines NF-κB suppression with BDNF elevation — but the trial's primary motor endpoint failed, the MRI signal is exploratory, and the HD program has not advanced since 2019.",
        },
        {
            "id": "EXP-053",
            "date_display": "Aug 27, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_053_calpain_mhtt_cleavage_report.md",
            "page": "",
            "override_title": "Calpain inhibitors: blocking the proteolytic step that makes mHTT fragments toxic, but with zero HD clinical evidence",
            "fallback_title": "Calpain inhibitors: blocking the proteolytic step that makes mHTT fragments toxic, but with zero HD clinical evidence",
            "fallback_headline": "Score: 65.0/100. Calpain-1/2 cleave mHTT into fragments that dominate human HD patient inclusion bodies, and blocking that step is mechanistically distinct from every mRNA- or protein-lowering hypothesis in the tracker — but every data point remains confined to the R6/2 mouse model, with no HD-specific clinical trial for any calpain inhibitor.",
        },
        {
            "id": "EXP-054",
            "date_display": "Aug 27, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_054_sglt2_neuroprotection_report.md",
            "page": "",
            "override_title": "SGLT2 inhibitors: one FDA-approved pill reaching five neuroprotective pathways at once, anchored by a single unreplicated preprint",
            "fallback_title": "SGLT2 inhibitors: one FDA-approved pill reaching five neuroprotective pathways at once, anchored by a single unreplicated preprint",
            "fallback_headline": "Score: 62.0/100. Empagliflozin and its class reach beta-hydroxybutyrate/NLRP3, AMPK/autophagy, and PGC-1α/mitochondrial biogenesis simultaneously with an unmatched human cardiovascular safety record — but the only HD-model data is a single non-peer-reviewed R6/2 mouse preprint, and its pathways overlap meaningfully with existing NLRP3 and AMPK hypotheses in the tracker.",
        },
        {
            "id": "EXP-055",
            "date_display": "Aug 27, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_055_sigma1r_er_chaperone_report.md",
            "page": "",
            "override_title": "Sigma-1 receptor agonists: an upstream ER-mitochondria Ca2+ gate with a fast fluvoxamine repurposing path, but one unreplicated mouse study",
            "fallback_title": "Sigma-1 receptor agonists: an upstream ER-mitochondria Ca2+ gate with a fast fluvoxamine repurposing path, but one unreplicated mouse study",
            "fallback_headline": "Score: 64.0/100. SIGMAR1 agonists gate ER-to-mitochondria Ca2+ transfer upstream of mitochondrial overload and activate a UPR branch the tracker's other ER-stress hypothesis doesn't touch, and fluvoxamine offers a fast FDA-approved repurposing path — but the only HD-genetic-model data point is a single R6/2 mouse study never independently replicated, and no Sigma-1R agonist has reached an HD trial.",
        },
        {
            "id": "EXP-056",
            "date_display": "Aug 27, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_056_fgf21_fgfr1_klb_neuroprotection_report.md",
            "page": "",
            "override_title": "FGF21 analogs: a receptor tyrosine kinase route to the same PGC-1α deficit four other hypotheses target, but co-receptor expression in HD's vulnerable neurons is unconfirmed",
            "fallback_title": "FGF21 analogs: a receptor tyrosine kinase route to the same PGC-1α deficit four other hypotheses target, but co-receptor expression in HD's vulnerable neurons is unconfirmed",
            "fallback_headline": "Score: 66.0/100. FGF21 analogs like efruxifermin (Phase 3 for NASH) reach PGC-1α rescue through a cell-surface FGFR1c/β-Klotho receptor genuinely distinct from four other tracked PGC-1α hypotheses, backed by the broadest single HD mouse study in that group — but β-Klotho expression in HD's vulnerable striatal neurons has never been confirmed, and every candidate compound carries an unresolved blood-brain-barrier penetration risk.",
        },
        {
            "id": "EXP-057",
            "date_display": "Aug 28, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_057_brd4_bet_bromodomain_report.md",
            "page": "",
            "override_title": "BET bromodomain inhibitors: the missing 'reader blocker' arm of the HD epigenetic triangle, with the strongest human brain-penetration data of its comparator group",
            "fallback_title": "BET bromodomain inhibitors: the missing 'reader blocker' arm of the HD epigenetic triangle, with the strongest human brain-penetration data of its comparator group",
            "fallback_headline": "Score: 67.0/100. JQ1 and clinical-stage relatives (molibresib, OTX015) block BRD4 from reading acetylated chromatin at neuroinflammatory super-enhancers, a mechanism genuinely distinct from four other tracked HD epigenetic hypotheses and backed by documented human CNS penetration — but the proposed mechanism has never been confirmed in human HD brain tissue, and dose-limiting hematopoietic toxicity at cancer-equivalent doses raises real doubt about years-long chronic use.",
        },
        {
            "id": "EXP-058",
            "date_display": "Aug 28, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_058_arimoclomol_hsf1_coinducer_report.md",
            "page": "",
            "override_title": "Arimoclomol: the broadest chaperone-network coverage in the tracker, replicated in two HD mouse models, but two straight human efficacy misses in other diseases",
            "fallback_title": "Arimoclomol: the broadest chaperone-network coverage in the tracker, replicated in two HD mouse models, but two straight human efficacy misses in other diseases",
            "fallback_headline": "Score: 67.9/100. Arimoclomol's stress-selective HSF1 co-activation upregulates HSP70, HSP40, GRP78, and HSP90 together, with behavioral and aggregate-burden benefit replicated across two independent HD mouse models — but the drug has now missed its primary endpoint in two separate human neurodegenerative-disease trials (NPC1, ALS), and HSF1's known age-related decline raises an open question about whether enough substrate remains to co-activate in later-stage HD.",
        },
        {
            "id": "EXP-059",
            "date_display": "Aug 28, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_059_nlrp3_inflammasome_report.md",
            "page": "",
            "override_title": "NLRP3 inflammasome inhibitors: direct human HD tissue evidence for a pyroptosis-blocking mechanism with no dedicated HD mouse study behind it yet",
            "fallback_title": "NLRP3 inflammasome inhibitors: direct human HD tissue evidence for a pyroptosis-blocking mechanism with no dedicated HD mouse study behind it yet",
            "fallback_headline": "Score: 65.2/100. MCC950 and clinical-stage relatives (dapansutrile, inzomelid) block the NLRP3 inflammasome downstream of the P2X7R trigger already tracked separately, backed by direct human HD post-mortem tissue evidence and a neuron-intrinsic pyroptotic signature in HD medium spiny neurons — but no NLRP3 inhibitor has been tested in a genetic HD mouse model, and the most clinically advanced oral candidate has no confirmed brain penetration.",
        },
        {
            "id": "EXP-060",
            "date_display": "Aug 28, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_060_clemastine_opc_remyelination_report.md",
            "page": "",
            "override_title": "Clemastine: the only tracker hypothesis with human CNS remyelination biomarker evidence, but zero HD-specific data behind the mechanism itself",
            "fallback_title": "Clemastine: the only tracker hypothesis with human CNS remyelination biomarker evidence, but zero HD-specific data behind the mechanism itself",
            "fallback_headline": "Score: 62.0/100. Clemastine blocks the CHRM1 brake that holds oligodendrocyte precursor cells undifferentiated, targeting a causally-confirmed HD white matter compartment no other tracked hypothesis addresses and backed by a positive human remyelination biomarker trial in multiple sclerosis — but the drug, the mechanism, and the clinical proof-of-concept are all borrowed from generic demyelination biology, and whether HD white matter still has a rescuable OPC pool by the time of treatment remains unknown.",
        },
        {
            "id": "EXP-061",
            "date_display": "Sep 1, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_061_pikfyve_endolysosomal_report.md",
            "page": "",
            "override_title": "PIKfyve inhibitors: two non-redundant clearance mechanisms in cell models, but no HD animal study yet and a shared toxicity risk",
            "fallback_title": "PIKfyve inhibitors: two non-redundant clearance mechanisms in cell models, but no HD animal study yet and a shared toxicity risk",
            "fallback_headline": "Score: 63.0/100. Apilimod, YM201636, ESK981, and WX8 block PIKfyve, the sole kinase generating PI(3,5)P2 on late endosomes and lysosomes, rescuing mHTT clearance through two independent routes — lysosomal exocytosis of aggregate cargo and TFEB-driven CLEAR-network biogenesis — the first hypothesis in the tracker to target this lipid-signaling axis at all — but every finding is cell-model only, and PIKfyve inhibition's best-documented class liability (endolysosomal vacuolar toxicity) shares a mechanism with its proposed benefit.",
        },
        {
            "id": "EXP-063",
            "date_display": "Aug 29, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_063_sarm1_nad_hydrolase_report.md",
            "page": "",
            "override_title": "SARM1 inhibitors: the terminal-execution-step blocker that combines with four other tracked HD axon-protection hypotheses, but untested at HD's chronic disease tempo",
            "fallback_title": "SARM1 inhibitors: the terminal-execution-step blocker that combines with four other tracked HD axon-protection hypotheses, but untested at HD's chronic disease tempo",
            "fallback_headline": "Score: 62.0/100. VMN-01, DSRM-3716, and compound 78c block SARM1's NAD+-destroying TIR domain — the terminal execution step of Wallerian axon degeneration — an orthogonal target that combines rather than competes with four other tracked mitochondrial/axonal hypotheses, backed by Eli Lilly's 2019 acquisition of the lead program — but every supporting efficacy result comes from acute injury models (axotomy, chemotherapy neuropathy), not HD's slow chronic degeneration, and no candidate has reported Phase 1 human data.",
        },
        {
            "id": "EXP-064",
            "date_display": "Aug 29, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_064_glt1_eaat2_upregulators_report.md",
            "page": "",
            "override_title": "GLT-1 upregulators: a target validated in human HD tissue itself, led by a drug that already failed its only human efficacy trial",
            "fallback_title": "GLT-1 upregulators: a target validated in human HD tissue itself, led by a drug that already failed its only human efficacy trial",
            "fallback_headline": "Score: 65.0/100. Ceftriaxone, MS-153, and LDN/OSU-0212320 restore astrocytic GLT-1 glutamate clearance — a target lesion confirmed in human HD caudate post-mortem tissue and with direct efficacy in the R6/2 HD mouse model — but ceftriaxone's only human trial (ALS Phase 3) failed its primary endpoint despite confirmed target engagement, and its oral alternatives have no human safety data at all.",
        },
        {
            "id": "EXP-065",
            "date_display": "Aug 29, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_065_mek_erk_msn_report.md",
            "page": "",
            "override_title": "MEK1/2 inhibitors: a target lesion replicated across mouse, fly, and human HD neurons, blocked by cancer-only human dosing data",
            "fallback_title": "MEK1/2 inhibitors: a target lesion replicated across mouse, fly, and human HD neurons, blocked by cancer-only human dosing data",
            "fallback_headline": "Score: 66.0/100. Trametinib, cobimetinib, binimetinib, and selumetinib normalize the RAS-RAF-MEK-ERK cascade mHTT hyperactivates in HD medium spiny neurons — a lesion independently confirmed in R6/2 mice, an HD Drosophila model, and HD patient iPSC-derived neurons, with direct spine-density and motor rescue in mice — but every candidate's human safety data comes from short-course cancer dosing, and no chronic, HD-tolerable dose has ever been tested.",
        },
        {
            "id": "EXP-067",
            "date_display": "Aug 29, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_067_complement_c1q_c3_report.md",
            "page": "",
            "override_title": "Complement C1q/C3 inhibitors: a genetic knockout directly rescues HD synapses in mice, but every drug candidate is a biologic built for the wrong organ",
            "fallback_title": "Complement C1q/C3 inhibitors: a genetic knockout directly rescues HD synapses in mice, but every drug candidate is a biologic built for the wrong organ",
            "fallback_headline": "Score: 63.0/100. ANX005, pegcetacoplan, sutimlimab, and PMX53 block the classical complement cascade mHTT reactivates to tag corticostriatal synapses for microglial removal — a mechanism a C1q genetic knockout directly confirmed in HD Q140 mice, preserving synapse density and rotarod performance before MSN death — but all four candidates are large-molecule biologics developed for peripheral complement disease, with essentially no passive CNS penetration and no published CNS or intrathecal dosing data.",
        },
        {
            "id": "EXP-068",
            "date_display": "Aug 30, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_068_p38alpha_mapk_neflamapimod_report.md",
            "page": "",
            "override_title": "p38alpha MAPK inhibitors: a lead candidate with human brain penetration and a positive Phase 2 trial, but zero data in HD itself",
            "fallback_title": "p38alpha MAPK inhibitors: a lead candidate with human brain penetration and a positive Phase 2 trial, but zero data in HD itself",
            "fallback_headline": "Score: 65.0/100. Neflamapimod, SB203580, BIRB-796, and ralimetinib block the ASK1-MKK3/6-p38alpha-MK2 stress-kinase cascade mHTT hyperactivates in striatal neurons — confirmed 2-4x elevated in human HD iPSC-derived MSNs, with two independent downstream rescue arms (HSP27 chaperone restoration, BDNF mRNA stabilization) — but neflamapimod's only human efficacy data comes from a Lewy body dementia trial, not HD, and a chemically related pan-p38 inhibitor was discontinued for chronic hepatotoxicity.",
        },
        {
            "id": "EXP-069",
            "date_display": "Aug 30, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_069_hdac3_selective_rgfp966_report.md",
            "page": "",
            "override_title": "HDAC3-selective inhibitors: two independent HD mouse models agree on the target, but no clinical-stage compound exists yet",
            "fallback_title": "HDAC3-selective inhibitors: two independent HD mouse models agree on the target, but no clinical-stage compound exists yet",
            "fallback_headline": "Score: 65.0/100. RGFP966, BRD3308, and the T247 PROTAC selectively inhibit HDAC3, the corepressor-anchored deacetylase that maintains CBP-acetylation loss at BDNF, Darpp-32, and DRD1/DRD2 promoters in HD striatal neurons — restoring transcription and motor performance in both YAC128 and R6/2 HD mice via independent pharmacological and genetic routes — but every candidate remains a research tool compound with no clinical trial history to weigh against pan-HDAC inhibitors' modest human results.",
        },
        {
            "id": "EXP-070",
            "date_display": "Aug 30, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_070_cgas_sting_neuroinflammation_report.md",
            "page": "",
            "override_title": "cGAS-STING inhibitors: a genetic knockout blocks polyQ neurodegeneration, but no antagonist has ever dosed a CNS patient",
            "fallback_title": "cGAS-STING inhibitors: a genetic knockout blocks polyQ neurodegeneration, but no antagonist has ever dosed a CNS patient",
            "fallback_headline": "Score: 63.0/100. H-151, C-178, and MSA-2 block the cGAS-STING innate immune axis that senses cytosolic dsDNA released by mHTT's disruption of nuclear pore transport and genome stability — a mechanism a C. elegans cGAS/STING knockout confirmed is required for polyQ neurodegeneration, with a target-engagement biomarker preceding motor deficits in R6/2 HD mice — but every candidate is a research tool compound with no CNS-indication clinical trial, and chronic STING blockade carries an untested antiviral immunosuppression risk.",
        },
        {
            "id": "EXP-071",
            "date_display": "Aug 31, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_071_dyrk1a_rest_nrsf_harmine_report.md",
            "page": "",
            "override_title": "DYRK1A inhibitors: three independent systems converge on one biomarker, but every candidate is still pre-IND",
            "fallback_title": "DYRK1A inhibitors: three independent systems converge on one biomarker, but every candidate is still pre-IND",
            "fallback_headline": "Score: 62.0/100. Harmine, leucettine-L41, and INDY block DYRK1A's phosphorylation of REST/NRSF, relieving transcriptional silencing of BDNF, TrkB, and PSD-95 in HD striatal neurons — a target-engagement biomarker (phospho-REST) that moves the same direction in human HD caudate tissue and two independent HD mouse models, with a genetic REST knockdown confirming the downstream node is causally sufficient for rescue — but no DYRK1A inhibitor has ever entered a CNS clinical trial, and DYRK1A's 100+ known substrates leave real on-target toxicity risk unresolved.",
        },
        {
            "id": "EXP-072",
            "date_display": "Aug 31, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_072_pde4_rolipram_roflumilast_camp_report.md",
            "page": "",
            "override_title": "PDE4 inhibitors: two FDA-approved drugs exist, but neither has HD-specific efficacy data of its own",
            "fallback_title": "PDE4 inhibitors: two FDA-approved drugs exist, but neither has HD-specific efficacy data of its own",
            "fallback_headline": "Score: 64.0/100. Roflumilast and apremilast block PDE4B/D, the dominant cAMP-hydrolyzing enzyme family in striatum, restoring the cAMP-PKA-CREB-BDNF axis mHTT disrupts in HD medium spiny neurons — a mechanism validated by PDE4B upregulation in human HD caudate tissue and a full pathway rescue (cAMP, phospho-CREB, BDNF, motor performance) in R6/2 mice — but that R6/2 rescue used rolipram, which is dose-limited by emesis, leaving both clinical-stage candidates untested in any HD model of their own.",
        },
        {
            "id": "EXP-073",
            "date_display": "Aug 31, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_073_il17a_gsk3b_tfe3_lysosomal_report.md",
            "page": "",
            "override_title": "Anti-IL-17A biologics: one HD mouse study rescues lysosomal function, but three of four candidates are large antibodies that barely cross the blood-brain barrier",
            "fallback_title": "Anti-IL-17A biologics: one HD mouse study rescues lysosomal function, but three of four candidates are large antibodies that barely cross the blood-brain barrier",
            "fallback_headline": "Score: 69.0/100. Secukinumab, ixekizumab, and bimekizumab block IL-17A, relieving GSK3B-driven TFE3 phospho-inactivation and restoring CLEAR-network lysosomal biogenesis in HD striatal neurons — a mechanism where a genetic HD mouse model showed both IL-17A knockout and secukinumab rescue TFE3 nuclear localization and reduce mHTT aggregates — but three of the four candidate drugs are full-size antibodies with ~1% CNS penetration, and Th17 cell infiltration into HD brain remains far less characterized than in multiple sclerosis.",
        },
        {
            "id": "EXP-102",
            "date_display": "Sep 01, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_102_lats12_yap1_hippo_report.md",
            "page": "",
            "override_title": "LATS1/2-YAP1 inhibitors: the first Hippo-pathway hypothesis in the tracker, but no candidate has ever been tested in an HD model",
            "fallback_title": "LATS1/2-YAP1 inhibitors: the first Hippo-pathway hypothesis in the tracker, but no candidate has ever been tested in an HD model",
            "fallback_headline": "Score: 61.0/100. TRULI, BI-4800, and dasatinib inhibit LATS1/2, relieving mHTT-driven cytoskeletal disinhibition that hyperactivates the kinase and depletes YAP1-TEAD neuroprotective transcription in HD striatal MSNs — a mechanism where a genetic YAP1 knockout alone is sufficient to cause post-mitotic neurodegeneration and TRULI restores YAP1 nuclear translocation without inducing proliferation in cardiomyocytes — but the two purpose-built candidates remain preclinical, and dasatinib's LATS1 activity is only a weak off-target effect of its approved oncology dose.",
        },
        {
            "id": "EXP-103",
            "date_display": "Sep 02, 2026",
            "model": "rule-based scoring",
            "md": ROOT / "data" / "experiment_103_ck2_n17_phospho_report.md",
            "page": "",
            "override_title": "CK2 inhibitors: the only tracked hypothesis with a published genetic phospho-null rescue directly on mHTT's N17 domain, but never tested pharmacologically in an HD animal model",
            "fallback_title": "CK2 inhibitors: the only tracked hypothesis with a published genetic phospho-null rescue directly on mHTT's N17 domain, but never tested pharmacologically in an HD animal model",
            "fallback_headline": "Score: 77/100. CX-4945 (Silmitasertib), a Phase 2-tested oral CK2 inhibitor, blocks phosphorylation of mHTT's N17 domain at Ser13/Ser16 — the same site whose genetic phospho-null mutation extends R6/2 mouse survival +18 days — and already reduces Ser16 phosphorylation in HD iPSC-derived MSNs, but CK2's >300 known substrates leave target selectivity unconfirmed, and no CK2 inhibitor has been dosed in an HD animal model.",
        },
    ]


def _parse_card_date(date_display):
    """Parse a card's hand-set 'Mon DD, YYYY' display date; None if malformed."""
    try:
        return datetime.strptime(date_display, "%b %d, %Y")
    except (TypeError, ValueError):
        return None


def build_experiments_html():
    """Build the 'Experiments we've shipped' section markup.

    Reads the six experiment_*_report.md files at build time, extracts a
    headline finding from each, and renders 6 warm cream cards. Pages that
    don't have a dedicated HTML writeup fall back to the raw markdown on
    GitHub. Never crashes the build — defensive on every parse.
    """
    GH_RAW = "https://github.com/jravinder/hd-research-agent/blob/main"

    experiments = _experiment_cards()

    cards = []
    for exp in experiments:
        try:
            parsed = _parse_experiment_report(exp["md"])
            # override_title always wins (when present) so duplicate parsed H1s
            # like "Experiment #N: Deep Full-Text Analysis…" don't collide.
            title = exp.get("override_title") or parsed.get("title") or exp["fallback_title"]
            headline = parsed.get("headline") or exp["fallback_headline"]
            # If the parsed headline is just a markdown noise line, fall back.
            if headline.startswith("|") or headline.startswith("##"):
                headline = exp["fallback_headline"]
        except Exception:
            title = exp["fallback_title"]
            headline = exp["fallback_headline"]

        # Decide link: prefer dedicated HTML page; else GitHub raw markdown.
        if exp["page"] and (ROOT / exp["page"]).exists():
            href = exp["page"]
            link_target = ""
            link_rel = ""
            link_label = "Read the writeup"
            link_icon = "arrow_forward"
        else:
            href = f"{GH_RAW}/data/{exp['md'].name}"
            link_target = ' target="_blank"'
            link_rel = ' rel="noopener noreferrer"'
            link_label = "Read on GitHub"
            link_icon = "open_in_new"

        cards.append(
            f'''      <a href="{escape(href)}"{link_target}{link_rel} class="block bg-amber-50/50 border border-amber-200/50 rounded-2xl p-5 hover:shadow-md hover:-translate-y-0.5 hover:border-amber-300 transition-all">
        <div class="flex items-center justify-between mb-3">
          <span class="text-[10px] font-bold uppercase tracking-[0.22em] text-amber-700">{escape(exp["id"])}</span>
          <span class="text-xs text-stone-500 font-medium">{escape(exp["date_display"])}</span>
        </div>
        <h3 class="text-lg font-bold text-stone-900 mb-2 leading-snug">{escape(title)}</h3>
        <p class="text-sm text-stone-700 leading-relaxed mb-4">{escape(headline)}</p>
        <div class="flex items-center justify-between pt-3 border-t border-amber-200/50">
          <span class="text-xs text-stone-600">Model: {escape(exp["model"])}</span>
          <span class="text-amber-700 text-xs font-semibold inline-flex items-center gap-1">{link_label} <span class="material-symbols-outlined text-sm">{link_icon}</span></span>
        </div>
      </a>'''
        )

    return "\n\n".join(cards)


def build_live_activity(data):
    """Build the 'Live activity' section: top-line, event cards, status pills.

    Reads:
      data/data.json (last_updated, stats)
      data/pipeline_log.json (latest deep run)
      data/hypotheses_tracker.json (last_run, total)
      data/target_rankings.json (target count)
      data/experiment_*_report.md (publication date + filename)
      git log (recent auto/data-refresh commits)
    """
    data_dir = ROOT / "data"

    # Top-line numbers — from data.json with sensible fallbacks
    stats = data.get("stats", {}) or {}
    last_updated = data.get("last_updated", "")
    papers_count = stats.get("papers_count") or len(data.get("papers", []) or [])
    trials_count = stats.get("trials_count") or len(data.get("trials", []) or [])

    targets_count = len(data.get("targets") or [])
    hdbuzz_count = stats.get("hdbuzz_count") or len(data.get("hdbuzz", []) or [])

    # Gather events
    events = []  # each: (sort_dt, icon, title, agent, time_str)

    # 1) Latest pipeline run
    pipeline = _load_json_safe(data_dir / "pipeline_log.json") or []
    if isinstance(pipeline, list) and pipeline:
        last_run = pipeline[-1]
        ts = last_run.get("timestamp")
        try:
            run_dt = datetime.fromisoformat(str(ts).replace("Z", ""))
        except Exception:
            run_dt = datetime.fromtimestamp((data_dir / "pipeline_log.json").stat().st_mtime)
        results = last_run.get("results", {}) or {}
        ok_count = sum(1 for v in results.values() if v == "ok")
        agent_count = len(results)
        new_papers = last_run.get("new_papers_found", 0)
        if new_papers:
            events.append((
                run_dt,
                "menu_book",
                f"Paper scout ingested {new_papers} papers",
                "paper_scout",
            ))
        events.append((
            run_dt,
            "graph_4",
            f"Full pipeline run · {ok_count}/{agent_count} agents ok" if agent_count else "Full pipeline run",
            "autoresearch",
        ))
        papers_analyzed = last_run.get("papers_analyzed", 0)
        if papers_analyzed:
            events.append((
                run_dt,
                "experiment",
                f"Paper analyzer scored {papers_analyzed} abstracts",
                "paper_analyzer",
            ))
        targets_tracked = last_run.get("targets_tracked", 0)
        if targets_tracked:
            events.append((
                run_dt,
                "track_changes",
                f"Target tracker re-ranked {targets_tracked} HD targets",
                "target_tracker",
            ))

    # 2a) Preprint scout (biorxiv + medrxiv)
    preprints_data = _load_json_safe(data_dir / "preprints.json") or {}
    pp_last_run = preprints_data.get("last_run")
    pp_total = preprints_data.get("total_preprints", 0)
    if pp_last_run and pp_total:
        try:
            pp_dt = datetime.fromisoformat(str(pp_last_run).replace("Z", ""))
        except Exception:
            pp_dt = datetime.fromtimestamp((data_dir / "preprints.json").stat().st_mtime)
        # Count per server for the chip text
        by_server = {}
        for p in (preprints_data.get("preprints") or {}).values():
            srv = p.get("server", "?")
            by_server[srv] = by_server.get(srv, 0) + 1
        servers_str = " + ".join(by_server.keys()) if by_server else "biorxiv + medrxiv"
        events.append((
            pp_dt,
            "draft",
            f"Preprint scout indexed {pp_total} HD preprints from {servers_str}",
            "preprint_scout",
        ))

    # 2b) Hypothesis refiner
    hypotheses_tracker = _load_json_safe(data_dir / "hypotheses_tracker.json") or {}
    hyp_last_run = hypotheses_tracker.get("last_run")
    hyp_list = hypotheses_tracker.get("hypotheses", []) or []
    if hyp_last_run:
        try:
            hyp_dt = datetime.fromisoformat(str(hyp_last_run).replace("Z", ""))
        except Exception:
            hyp_dt = datetime.fromtimestamp((data_dir / "hypotheses_tracker.json").stat().st_mtime)
        events.append((
            hyp_dt,
            "biotech",
            f"Hypothesis refiner reviewed {len(hyp_list)} drug ideas",
            "hypothesis_refiner",
        ))

    # 3) Recent experiments — from the canonical card list's authored
    # date_display, not report-file mtime (which resets on every git
    # checkout/clone and would make old reports look published today).
    exp_reports = sorted(
        data_dir.glob("experiment_*_report.md"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    dated_cards = []
    for card in _experiment_cards():
        match = re.match(r"EXP-(\d+)", card["id"])
        card_dt = _parse_card_date(card["date_display"])
        if not match or card_dt is None or not card["md"].exists():
            continue
        dated_cards.append((card_dt, int(match.group(1))))
    dated_cards.sort(key=lambda pair: pair[0], reverse=True)
    carded_numbers = set()
    for exp_dt, num in dated_cards:
        if num in carded_numbers or len(carded_numbers) >= 3:
            continue
        carded_numbers.add(num)
        events.append((
            exp_dt,
            "science",
            f"Experiment #{num:03d} published",
            "experiment_runner",
        ))

    # 4) Recent daily data-refresh commits (best effort, via git log)
    try:
        result = subprocess.run(
            [
                "git", "log",
                "--since=14 days ago",
                "--pretty=format:%H|%cI|%s",
                "main",
            ],
            cwd=str(ROOT),
            check=False,
            capture_output=True,
            text=True,
            timeout=5,
        )
        refresh_seen = 0
        for line in (result.stdout or "").splitlines():
            if "data-refresh" not in line and "data refresh" not in line:
                continue
            try:
                _, iso_dt, msg = line.split("|", 2)
                git_dt = datetime.fromisoformat(iso_dt.replace("Z", "").split("+")[0])
            except Exception:
                continue
            events.append((
                git_dt,
                "cloud_sync",
                "Daily data refresh landed on main",
                "data_fetcher",
            ))
            refresh_seen += 1
            if refresh_seen >= 3:
                break
    except Exception:
        pass

    # Fallback: if no git, use data.json mtime
    if not any(e[3] == "data_fetcher" for e in events):
        try:
            df_dt = datetime.fromtimestamp((data_dir / "data.json").stat().st_mtime)
            events.append((
                df_dt,
                "cloud_sync",
                "Daily data refresh wrote new data.json",
                "data_fetcher",
            ))
        except Exception:
            pass

    # Sort newest first, dedupe by title, cap at 7.
    # Coerce every datetime to naive so a stray timezone-aware timestamp
    # (e.g. one that kept a "+00:00" offset) can't crash the comparison.
    events.sort(key=lambda e: e[0].replace(tzinfo=None), reverse=True)
    seen_titles = set()
    deduped = []
    for ev in events:
        if ev[2] in seen_titles:
            continue
        seen_titles.add(ev[2])
        deduped.append(ev)
        if len(deduped) >= 7:
            break

    # Build chip HTML — agent name up top in mono, action below
    chip_html = []
    for dt, icon, title, agent in deduped:
        rel = _relative_time(dt)
        chip_html.append(f'''
        <article class="snap-start shrink-0 w-[280px] md:w-[300px] rounded-xl border border-amber-200/80 bg-white/85 px-4 py-3.5 flex flex-col gap-2">
          <div class="flex items-center gap-2 text-amber-700">
            <span class="material-symbols-outlined text-[20px]">{text(icon)}</span>
            <span class="text-[12px] font-bold tracking-tight text-amber-800" style="font-family: ui-monospace, SFMono-Regular, Menlo, monospace;">{text(agent)}</span>
          </div>
          <div class="text-[15px] font-semibold text-stone-900 leading-snug">{text(title)}</div>
          <div class="text-xs text-stone-500">{text(rel)}</div>
        </article>''')
    chips = "".join(chip_html) or '<div class="text-sm text-stone-500 px-2">No recent activity recorded.</div>'

    # Synthesis block — "What the agents pulled this week"
    synthesis_lines = []
    # Papers (PubMed) — most recent from corpus.json
    try:
        corpus = _load_json_safe(data_dir / "corpus.json") or {}
        cpapers = corpus.get("papers") or {}
        if isinstance(cpapers, dict):
            citems = list(cpapers.values())
        else:
            citems = list(cpapers)
        citems.sort(key=lambda p: (p.get("discovered") or p.get("date") or ""), reverse=True)
        if citems:
            top = citems[0]
            pmid = str(top.get("pmid") or "").strip()
            ptitle = (top.get("title") or "").strip()
            purl = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else "https://pubmed.ncbi.nlm.nih.gov"
            if ptitle:
                synthesis_lines.append(("Papers (PubMed)", "menu_book", ptitle, "paper_scout", purl))
    except Exception:
        pass

    # Preprints (biorxiv + medrxiv) — most recent from preprints.json
    try:
        pp = _load_json_safe(data_dir / "preprints.json") or {}
        ppd = pp.get("preprints") or {}
        if isinstance(ppd, dict):
            ppitems = list(ppd.values())
        else:
            ppitems = list(ppd)
        ppitems.sort(key=lambda p: (p.get("ingested_at") or p.get("posted_date") or ""), reverse=True)
        if ppitems:
            top = ppitems[0]
            ttitle = (top.get("title") or "").strip()
            doi = (top.get("doi") or "").strip()
            url = (top.get("url") or "").strip()
            if not url and doi:
                url = f"https://doi.org/{doi}"
            if not url:
                url = "https://www.biorxiv.org"
            if ttitle:
                synthesis_lines.append(("Preprints (biorxiv + medrxiv)", "draft", ttitle, "preprint_scout", url))
    except Exception:
        pass

    # HD news (HDBuzz) — most recent from data.json.hdbuzz
    try:
        hdbuzz_items = data.get("hdbuzz") or []
        hdbuzz_sorted = sorted(hdbuzz_items, key=_feed_dt, reverse=True)
        if hdbuzz_sorted:
            top = hdbuzz_sorted[0]
            ttitle = (top.get("title") or "").strip()
            url = (top.get("link") or top.get("url") or "https://en.hdbuzz.net").strip()
            if ttitle:
                synthesis_lines.append(("HD news (HDBuzz)", "newspaper", ttitle, "data_fetcher", url))
    except Exception:
        pass

    if synthesis_lines:
        rows_html = []
        for label, icon, title, agent, url in synthesis_lines:
            rows_html.append(f'''
        <li class="flex flex-col sm:flex-row sm:items-baseline gap-1 sm:gap-3 py-2.5">
          <div class="flex items-center gap-1.5 sm:w-[200px] shrink-0">
            <span class="material-symbols-outlined text-[16px] text-amber-700">{text(icon)}</span>
            <span class="text-[11px] font-bold uppercase tracking-[0.18em] text-amber-800">{text(label)}</span>
          </div>
          <div class="flex-1 min-w-0">
            <a href="{text(url)}" target="_blank" rel="noopener noreferrer" class="text-[14px] font-semibold text-stone-900 leading-snug hover:text-amber-700 transition-colors">{text(title)}</a>
            <span class="ml-2 text-[11px] text-stone-500 whitespace-nowrap" style="font-family: ui-monospace, SFMono-Regular, Menlo, monospace;">via {text(agent)}</span>
          </div>
        </li>''')
        synthesis_html = f'''
    <div class="mt-5 pt-4 border-t border-amber-200/60">
      <div class="text-[11px] font-bold uppercase tracking-[0.22em] text-amber-700 mb-2">What the agents pulled this week</div>
      <ul class="divide-y divide-amber-200/40">
        {"".join(rows_html)}
      </ul>
    </div>'''
    else:
        synthesis_html = ""

    # Status pills
    # A successful attempt is not evidence that every source is current now.
    statuses = data.get("source_status") or {}
    results = [
        (statuses.get(key) or {}).get("status")
        if isinstance(statuses, dict) and isinstance(statuses.get(key), dict) else None
        for key, _, _ in SOURCES
    ]
    if "error" in results:
        daily_color, daily_label = "amber", "cached sources"
    elif all(result == "ok" for result in results):
        daily_color, daily_label = "green", "last attempts succeeded"
    else:
        daily_color, daily_label = "amber", "source freshness unknown"

    # Edge pipeline: green if pipeline_log within 7 days, else amber 'paused'
    edge_dt = None
    if isinstance(pipeline, list) and pipeline:
        try:
            edge_dt = datetime.fromisoformat(str(pipeline[-1].get("timestamp", "")).replace("Z", ""))
        except Exception:
            edge_dt = None
    if edge_dt and (datetime.now() - edge_dt).days <= 7:
        edge_color, edge_label = "green", "running"
    elif edge_dt:
        edge_color, edge_label = "amber", "runs weekly"
    else:
        edge_color, edge_label = "amber", "paused"

    # Count report files, not unique numeric IDs: EXP-003 and EXP-003-GEMMA are
    # two distinct, separately-carded reports that share the "003" filename number.
    exp_count = len(exp_reports)
    # Active hypotheses: non-deprioritized
    active_hyp = sum(1 for h in hyp_list if h.get("status") not in {"deprioritized"})

    pills = [
        ("Daily refresh", daily_color, daily_label),
        ("Edge pipeline", edge_color, edge_label),
        ("Experiments shipped", "green", str(exp_count)),
        ("Active hypotheses", "green" if active_hyp else "amber", str(active_hyp)),
    ]
    pill_palette = {
        "green": ("#16a34a", "#dcfce7", "#166534"),
        "amber": ("#d97706", "#fef3c7", "#92400e"),
    }
    pill_html = []
    for label, color, value in pills:
        dot, bg, fg = pill_palette.get(color, pill_palette["amber"])
        pill_html.append(
            f'<span class="inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-semibold" '
            f'style="background:{bg};color:{fg};">'
            f'<span style="width:7px;height:7px;border-radius:9999px;background:{dot};display:inline-block;"></span>'
            f'{text(label)} · {text(value)}</span>'
        )
    pills_html = "".join(pill_html)

    topline = (
        f"Cached records · {papers_count} papers · "
        f"{trials_count} trials · {targets_count} Open Targets associations"
    )

    section = f'''
<!-- Autonomous research agents — real signals from the swarm -->
<section id="live-activity" class="px-4 md:px-6 mt-6">
  <div class="max-w-6xl mx-auto rounded-2xl border border-amber-200/70 bg-[#fffbf0] px-5 md:px-7 py-5 md:py-6">
    <div class="flex flex-wrap items-baseline justify-between gap-3 mb-4">
      <div class="flex items-center gap-2">
        <span class="inline-block w-2 h-2 rounded-full bg-amber-500 animate-pulse"></span>
        <span class="text-[10px] font-bold uppercase tracking-[0.22em] text-amber-700">Autonomous research agents</span>
      </div>
      <div class="text-xs text-stone-500">{text(topline)}</div>
    </div>
    <div class="-mx-1 overflow-x-auto" style="scroll-snap-type: x mandatory; -webkit-overflow-scrolling: touch;">
      <div class="flex gap-3 px-1 pb-2">
        {chips}
      </div>
    </div>{synthesis_html}
    <div class="mt-4 pt-3 border-t border-amber-200/60 flex flex-wrap gap-2 items-center">
      {pills_html}
    </div>
  </div>
</section>
'''
    return section


def build_page(data):
    """Generate the full index.html from data."""
    stats = data.get("stats", {})
    papers = data.get("papers", [])
    trials = data.get("trials", [])
    hdbuzz = data.get("hdbuzz", [])
    targets = data.get("targets", [])
    hypotheses = load_hypotheses()
    live_activity_html = build_live_activity(data)
    # Persona-picker + per-group value blocks. Kept OUT of the html f-string
    # below so its inline JS object literals do not collide with f-string
    # placeholder braces.
    persona_picker_html = r"""<!-- Who are you — persona picker + per-group value block -->
<section id="pillars" class="py-14 md:py-20 px-4 md:px-8 bg-[#f8f4e4]">
  <div class="max-w-4xl mx-auto">

    <!-- Picker (visible until a persona is picked, hidden once one is) -->
    <div id="persona-picker-block" class="text-center">
      <div class="text-sm font-bold text-amber-700 uppercase tracking-[0.2em] mb-3">Who are you?</div>
      <h2 class="text-3xl md:text-4xl font-bold text-stone-900 mb-3">Tell us what kind of help you want.</h2>
      <p class="text-stone-700 max-w-2xl mx-auto mb-10">Pick the lens that matches you. We will steer the chat, explainers, and suggested next steps to fit what you need.</p>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-4 md:gap-5">
        <button type="button" data-pick-persona="learner" class="persona-pick-card group bg-white border border-amber-200 rounded-3xl p-6 text-left transition-all hover:bg-amber-50 hover:border-amber-300 hover:-translate-y-0.5 focus-visible:outline-2 focus-visible:outline-amber-500">
          <div class="text-3xl mb-3" translate="no" aria-hidden="true">🌱</div>
          <div class="text-lg font-bold text-stone-900 mb-1">Just learning</div>
          <p class="text-sm text-stone-600 leading-relaxed">Curious about HD. Want the basics in plain language.</p>
        </button>

        <button type="button" data-pick-persona="patient" class="persona-pick-card group bg-white border border-amber-200 rounded-3xl p-6 text-left transition-all hover:bg-amber-50 hover:border-amber-300 hover:-translate-y-0.5 focus-visible:outline-2 focus-visible:outline-amber-500">
          <div class="text-3xl mb-3" translate="no" aria-hidden="true">💙</div>
          <div class="text-lg font-bold text-stone-900 mb-1">Patient or caregiver</div>
          <p class="text-sm text-stone-600 leading-relaxed">Navigating HD up close. Looking for trials, support, what is actually progressing.</p>
        </button>

        <button type="button" data-pick-persona="researcher" class="persona-pick-card group bg-white border border-amber-200 rounded-3xl p-6 text-left transition-all hover:bg-amber-50 hover:border-amber-300 hover:-translate-y-0.5 focus-visible:outline-2 focus-visible:outline-amber-500">
          <div class="text-3xl mb-3" translate="no" aria-hidden="true">🔬</div>
          <div class="text-lg font-bold text-stone-900 mb-1">Researcher</div>
          <p class="text-sm text-stone-600 leading-relaxed">Working in the field. Want mechanism detail, programs by name, PubMed citations.</p>
        </button>
      </div>
    </div>

    <!-- Value block (hidden until a persona is picked, revealed below) -->
    <div id="persona-value-block" class="hidden">
      <div class="text-center mb-8">
        <div class="text-xs font-bold uppercase tracking-[0.22em] text-amber-700 mb-3" id="persona-eyebrow">Reading as Just learning</div>
        <h2 class="text-3xl md:text-4xl font-bold text-stone-900" id="persona-headline">Curious about Huntington's? Start with the basics.</h2>
      </div>

      <div class="bg-white rounded-3xl border border-amber-200 p-6 md:p-8 shadow-sm">
        <div class="space-y-2" id="persona-bullets">
          <!-- bullets injected by JS -->
        </div>

        <p class="text-stone-500 text-xs mt-6 leading-relaxed" id="persona-footnote">Available in English plus 22 Indian languages.</p>

        <div class="mt-8 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <a id="persona-cta" href="chat.html" class="inline-flex items-center justify-center gap-2 bg-amber-500 hover:bg-amber-600 text-white font-bold px-6 py-3 rounded-full text-base transition-all active:scale-95 shadow-lg shadow-amber-500/20">
            Start chatting
            <span class="material-symbols-outlined text-base" translate="no">arrow_forward</span>
          </a>
          <button type="button" id="persona-switch-link" class="text-sm text-stone-600 hover:text-amber-700 underline underline-offset-2">Not quite right? Switch persona</button>
        </div>
      </div>
    </div>

  </div>
</section>

<script>
/* Persona-pick + per-group value block. Reads + writes the same
   localStorage key + dispatches the same hd:persona-changed event as
   shared.js so the rest of the site stays in sync. */
(function() {
  var STORAGE_KEY = 'hd-research-hub:persona';
  var VALID = { learner: 1, patient: 1, researcher: 1 };

  var CONTENT = {
    learner: {
      eyebrow: 'Reading as Just learning',
      headline: "Curious about Huntington's? Start with the basics.",
      bullets: [
        { q: "What is Huntington's Disease, in one sentence?", label: 'What is HD, in one sentence?' },
        { q: 'How is HD inherited? Will my kids get it?',      label: 'How is HD inherited?' },
        { q: 'What does CAG repeat mean in plain English?',    label: 'What does CAG repeat mean?' }
      ],
      footnote: 'Plain language. Available in English plus 22 Indian languages.'
    },
    patient: {
      eyebrow: 'Reading as Patient or caregiver',
      headline: 'You are not alone. Find what you need.',
      bullets: [
        { q: 'What HD trials are currently recruiting?',        label: 'What HD trials are recruiting?' },
        { q: 'What is progressing fastest in HD treatment?',    label: "What's progressing fastest in HD treatment?" },
        { q: 'Where do I find HD support like HDSA, HDBuzz, HDYO?', label: 'Where to find HD support' }
      ],
      footnote: 'Hard medical-redirect guardrail. We are a research tool, not a clinic.'
    },
    researcher: {
      eyebrow: 'Reading as Researcher',
      headline: 'Speed up your literature review.',
      bullets: [
        { q: 'Latest on AMT-130 and other HTT-lowering programs', label: 'Latest on AMT-130 and HTT-lowering' },
        { q: 'MSH3 modifier biology in HD',                       label: 'MSH3 modifier biology' },
        { q: 'Recent biorxiv preprints on huntingtin',            label: 'Recent biorxiv preprints on huntingtin' }
      ],
      footnote: 'Cites PubMed IDs. Edge inference on a Jetson AGX Orin for the daily pipeline.'
    }
  };

  function getPersona() {
    try {
      var v = window.localStorage.getItem(STORAGE_KEY);
      return VALID[v] ? v : null;
    } catch (_) { return null; }
  }
  function setPersona(p) {
    if (!VALID[p]) return;
    try { window.localStorage.setItem(STORAGE_KEY, p); } catch (_) {}
    if (window.HDPersona && typeof window.HDPersona.set === 'function') {
      // Let the shared.js module fire its own event so the rest of the
      // page (nav switcher, topic explorer) stays in sync.
      window.HDPersona.set(p, { source: 'home-picker' });
    } else {
      // Fallback when shared.js hasn't loaded yet.
      document.dispatchEvent(new CustomEvent('hd:persona-changed', { detail: { persona: p, source: 'home-picker' } }));
    }
  }

  var picker  = document.getElementById('persona-picker-block');
  var value   = document.getElementById('persona-value-block');
  var eyebrow = document.getElementById('persona-eyebrow');
  var head    = document.getElementById('persona-headline');
  var foot    = document.getElementById('persona-footnote');
  var bulletsEl = document.getElementById('persona-bullets');
  var ctaEl   = document.getElementById('persona-cta');
  var switchLink = document.getElementById('persona-switch-link');

  function escapeHtml(s) { var d=document.createElement('div'); d.textContent=s; return d.innerHTML; }

  function renderValue(p) {
    var c = CONTENT[p];
    if (!c) return;
    eyebrow.textContent = c.eyebrow;
    head.textContent    = c.headline;
    foot.textContent    = c.footnote;
    bulletsEl.innerHTML = c.bullets.map(function(b) {
      var href = 'chat.html?q=' + encodeURIComponent(b.q);
      return (
        '<a href="' + href + '" class="flex items-center justify-between gap-3 px-4 py-3 -mx-2 rounded-2xl hover:bg-amber-50 transition-all group">' +
          '<span class="text-stone-800 font-medium">' + escapeHtml(b.label) + '</span>' +
          '<span class="material-symbols-outlined text-amber-600 opacity-60 group-hover:opacity-100 group-hover:translate-x-0.5 transition-all" translate="no">arrow_forward</span>' +
        '</a>'
      );
    }).join('');
    ctaEl.setAttribute('href', 'chat.html');
    picker.classList.add('hidden');
    value.classList.remove('hidden');
  }

  function showPicker() {
    picker.classList.remove('hidden');
    value.classList.add('hidden');
  }

  // Initial state: if a persona is already chosen, jump to the value block.
  var initial = getPersona();
  if (initial) renderValue(initial);

  // Picker card clicks.
  document.querySelectorAll('[data-pick-persona]').forEach(function(btn) {
    btn.addEventListener('click', function() {
      var p = btn.getAttribute('data-pick-persona');
      setPersona(p);
      renderValue(p);
      // Smooth-scroll the value block into view if the user picked from below the fold.
      try { value.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (_) {}
    });
  });

  // "Switch persona" link.
  if (switchLink) {
    switchLink.addEventListener('click', function() {
      try { window.localStorage.removeItem(STORAGE_KEY); } catch (_) {}
      showPicker();
      picker.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }

  // Listen for persona changes from elsewhere (nav switcher, topic toggle).
  document.addEventListener('hd:persona-changed', function(e) {
    var p = e && e.detail && e.detail.persona;
    if (!p || !VALID[p]) return;
    if (e.detail.source === 'home-picker') return;  // we set this ourselves
    renderValue(p);
  });
})();
</script>
"""

    source_freshness_html = build_source_freshness(data)

    targets_html = ""
    if targets:
        targets_html = "".join(
            f'<div class="border border-stone-200 rounded-lg p-3 hover:border-purple-300 transition-colors"><span class="font-bold text-stone-900">{text(t.get("symbol", ""))}</span><div class="text-xs text-stone-600 mt-1">{text(t.get("name", "")[:35])}</div><div class="text-xs text-purple-500 font-medium mt-1">Score: {text(t.get("score", 0))}</div></div>'
            for t in targets[:16]
        )

    html = f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>HD Research Hub — AI-Powered Huntington's Disease Research</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg"/>
<meta name="description" content="Open-source AI research dashboard exploring how data science and machine learning can accelerate Huntington's Disease drug discovery."/>
<link rel="canonical" href="https://hd-research-agent.vercel.app/"/>
<!-- Open Graph / social sharing -->
<meta property="og:type" content="website"/>
<meta property="og:site_name" content="HD Research Hub"/>
<meta property="og:title" content="HD Research Hub — AI-Powered Huntington's Disease Research"/>
<meta property="og:description" content="Chat with the actual research papers, explore scored drug hypotheses grounded in real clinical trials, and read open reproducible experiments. Educational, not medical advice."/>
<meta property="og:url" content="https://hd-research-agent.vercel.app/"/>
<meta property="og:image" content="https://hd-research-agent.vercel.app/og-image.svg"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:title" content="HD Research Hub — AI for Huntington's Disease research"/>
<meta name="twitter:description" content="Chat with real HD papers, scored drug hypotheses grounded in clinical trials, open experiments. Educational, not medical advice."/>
<meta name="twitter:image" content="https://hd-research-agent.vercel.app/og-image.svg"/>
<!-- Google Analytics -->
<script src="analytics.js"></script>
<script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet"/>
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined:wght,FILL@100..700,0..1&display=swap" rel="stylesheet"/>
<link href="shared.css" rel="stylesheet"/>
<style>
  .text-shadow-hero {{ text-shadow: 0 2px 8px rgba(0,0,0,0.3); }}
  .stat-card {{ transition: transform 0.2s, box-shadow 0.2s; }}
  .stat-card:hover {{ transform: translateY(-2px); box-shadow: 0 8px 30px rgba(0,0,0,0.06); }}
  .topic-node {{ transition: transform 0.25s ease, box-shadow 0.25s ease, border-color 0.25s ease, background-color 0.25s ease; }}
  .topic-node:hover {{ transform: translateY(-3px) scale(1.01); box-shadow: 0 16px 40px rgba(146, 64, 14, 0.10); }}
  .topic-node.active {{ border-color: #d97706; background: linear-gradient(135deg, rgba(251, 191, 36, 0.18), rgba(255, 255, 255, 0.95)); box-shadow: 0 18px 48px rgba(217, 119, 6, 0.16); transform: translateY(-4px) scale(1.015); }}
  .topic-panel {{ transition: transform 0.3s ease, opacity 0.3s ease; transform-origin: top center; }}
  .topic-panel.is-swapping {{ opacity: 0.45; transform: scale(0.985); }}
  .persona-toggle {{ display: inline-flex; gap: 4px; padding: 4px; border-radius: 999px; background: #fffaf0; border: 1px solid #f5deb3; box-shadow: inset 0 1px 2px rgba(146, 64, 14, 0.05); flex-wrap: wrap; justify-content: center; }}
  .persona-btn {{ display: inline-flex; align-items: center; gap: 8px; padding: 8px 16px; border-radius: 999px; font-size: 14px; font-weight: 600; color: #57534e; background: transparent; border: 0; cursor: pointer; transition: background-color 0.2s ease, color 0.2s ease; }}
  .persona-btn:hover {{ color: #92400e; background: #fbf3df; }}
  .persona-btn.active {{ background: #f59e0b; color: #ffffff; box-shadow: 0 2px 6px rgba(217, 119, 6, 0.22); }}
  .persona-btn.active:hover {{ background: #d97706; color: #ffffff; }}
  .persona-btn .persona-emoji {{ font-size: 16px; line-height: 1; }}
  @media (max-width: 640px) {{
    .persona-toggle {{ flex-direction: column; width: 100%; max-width: 320px; }}
    .persona-btn {{ justify-content: center; width: 100%; }}
  }}
  /* Inline persona line under topic body */
  .persona-inline {{ display: flex; flex-wrap: wrap; align-items: baseline; gap: 6px 10px; font-size: 13px; color: #78716c; margin-top: 10px; }}
  .persona-inline .persona-inline-label {{ color: #78716c; font-weight: 500; }}
  .persona-inline .persona-inline-btn {{ background: transparent; border: 0; padding: 0; cursor: pointer; font-size: 13px; font-weight: 500; color: #78716c; transition: color 0.15s ease; }}
  .persona-inline .persona-inline-btn:hover {{ color: #92400e; }}
  .persona-inline .persona-inline-btn.active {{ color: #b45309; font-weight: 700; }}
  .persona-inline .persona-inline-btn:focus-visible {{ outline: 2px solid #f59e0b; outline-offset: 2px; border-radius: 4px; }}
  .persona-inline .persona-inline-sep {{ color: #d6d3d1; }}
  /* Read-more collapse for topic extras */
  .topic-extras {{ overflow: hidden; max-height: 0; transition: max-height 0.25s ease; }}
  .topic-extras.is-open {{ max-height: 2000px; }}
  .topic-readmore {{ background: transparent; border: 0; padding: 0; margin-top: 6px; color: #b45309; font-size: 14px; font-weight: 600; cursor: pointer; }}
  .topic-readmore:hover {{ color: #92400e; }}
  .topic-readmore:focus-visible {{ outline: 2px solid #f59e0b; outline-offset: 3px; border-radius: 4px; }}
  @media (max-width: 768px) {{
    .mobile-menu {{ display: none; }}
    .mobile-menu.active {{ display: flex; flex-direction: column; position: absolute; top: 64px; left: 0; right: 0; background: #fdf9e9; padding: 16px; border-bottom: 1px solid #d8c3ad; box-shadow: 0 4px 12px rgba(0,0,0,0.08); z-index: 100; }}
  }}
</style>
</head>
<body class="bg-[#fdf9e9] text-[#1c1c13] antialiased" style="font-size:18px;">

<!-- Nav -->
<nav class="bg-[#fdf9e9]/80 backdrop-blur-xl sticky top-0 z-50 shadow-sm">
  <div class="flex justify-between items-center max-w-7xl mx-auto px-4 md:px-6 h-20 gap-2">
    <div class="flex items-center gap-2 md:gap-8 min-w-0">
      <span class="text-xl md:text-2xl font-bold tracking-tighter text-amber-700 truncate">HD Research Hub</span>
      <button type="button" data-mobile-nav-toggle class="md:hidden w-11 h-11 flex items-center justify-center rounded-lg hover:bg-amber-100/60" aria-controls="mobile-nav" aria-expanded="false" aria-label="Open menu">
        <span class="material-symbols-outlined">menu</span>
      </button>
      <div id="mobile-nav" class="mobile-menu hidden md:flex items-center gap-8 text-sm font-medium">
        <a href="#pillars" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Start Here</a>
        <a href="#trials" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Trials</a>
        <a href="#experiments" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Experiments</a>
        <a href="outlook.html" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Outlook</a>
        <a href="collaborate.html" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Collaborate</a>
      </div>
    </div>
    <div class="flex items-center gap-2 md:gap-4 shrink-0">
      <div id="google_translate_element" class="hidden sm:block"></div>
      <a href="chat.html" class="bg-amber-500 text-white px-3 md:px-5 py-2.5 rounded-lg font-semibold text-xs md:text-sm hover:shadow-[0_0_15px_rgba(245,158,11,0.4)] transition-all active:scale-95 whitespace-nowrap">Ask HD Research</a>
    </div>
  </div>
</nav>
<main id="main-content">

<!-- Hero — Sunrise Hope, helping-people first -->
<section class="relative rounded-xl overflow-hidden min-h-[440px] md:min-h-[520px] flex items-center justify-center text-center p-6 md:p-10 mx-3 md:mx-6 mt-6">
  <div class="absolute inset-0 z-0">
    <img class="w-full h-full object-cover" alt="Mountain peaks at sunrise" src="https://lh3.googleusercontent.com/aida-public/AB6AXuDEYiOi0pH5LZMmy4KRxZQNonDjeLvrSzXozMeypp9TCRTCXrUapIE0udef6db-3imY_EdeTF7JDrBTgTMbqliVA1JlD1QGTK9AdmAPgkqb6VIa9zkLXJd8NQ9FX4RuNPApn9hWcN7GYMU0tacM2S0zNnRob-j1wxkEQmhqRjj6oJv3e32mpsppjqqzgMJqjxFOnZauLMK_YQMJiJhz7kVvkAROwL-_qVnTzT5i1tPWLpdsN2Hyp9bdMfak2U5fLU1Hf1rJE2o880s"/>
    <div class="absolute inset-0 bg-gradient-to-br from-amber-500/30 via-amber-900/20 to-rose-500/20 mix-blend-multiply"></div>
    <div class="absolute inset-0 bg-black/15"></div>
  </div>
  <div class="relative z-10 space-y-5 md:space-y-6 max-w-3xl">
    <div class="inline-flex items-center gap-2 rounded-full border border-white/25 bg-white/10 px-4 py-2 text-[10px] md:text-xs font-bold uppercase tracking-[0.2em] text-white/90 backdrop-blur-sm">
      A welcoming home for HD research
    </div>
    <h1 class="text-[2rem] sm:text-4xl md:text-6xl font-extrabold tracking-tighter text-white text-shadow-hero leading-[1.08]">
      Helping people make sense of Huntington's disease.
    </h1>
    <p class="text-sm sm:text-base md:text-lg text-white/95 font-medium max-w-2xl mx-auto leading-relaxed">
      An open HD research hub for families, learners, and researchers. See what is changing, understand why it matters, and ask questions against the actual papers and trials.
    </p>
    <div class="flex flex-col sm:flex-row items-center justify-center gap-3">
      <a href="#pillars" class="inline-flex items-center justify-center gap-2 rounded-full bg-amber-500 px-6 py-3 text-sm sm:text-base font-bold text-white shadow-lg shadow-amber-900/20 transition-all hover:bg-amber-600 active:scale-95">
        Start here
        <span class="material-symbols-outlined text-base" translate="no">arrow_forward</span>
      </a>
      <a href="chat.html?q=What%20is%20the%20single%20most%20important%20thing%20to%20understand%20about%20Huntington%27s%20disease%20today%3F" class="inline-flex items-center justify-center gap-2 rounded-full border border-white/35 bg-white/10 px-6 py-3 text-sm sm:text-base font-semibold text-white backdrop-blur-sm transition-all hover:bg-white/20">
        Ask a starter question
        <span class="material-symbols-outlined text-base" translate="no">chat</span>
      </a>
    </div>
    <div class="flex flex-wrap justify-center gap-2 pt-1">
      <a href="#news" class="inline-flex items-center gap-2 rounded-full border border-white/25 bg-black/15 px-3 py-1.5 text-[11px] font-semibold text-white/95 backdrop-blur-sm transition-all hover:bg-black/25">
        <span class="text-amber-300">Latest</span>
        HDBuzz + paper updates
      </a>
      <a href="#trials" class="inline-flex items-center gap-2 rounded-full border border-white/25 bg-black/15 px-3 py-1.5 text-[11px] font-semibold text-white/95 backdrop-blur-sm transition-all hover:bg-black/25">
        <span class="text-green-300">Trials</span>
        {stats.get('trials_count', 0)} active, {stats.get('recruiting_count', 0)} recruiting
      </a>
      <a href="chat.html?q=What%20is%20new%20with%20AMT-130%2C%20votoplam%2C%20and%20other%20HD%20programs%20right%20now%3F" class="inline-flex items-center gap-2 rounded-full border border-white/25 bg-black/15 px-3 py-1.5 text-[11px] font-semibold text-white/95 backdrop-blur-sm transition-all hover:bg-black/25">
        <span class="text-blue-300">Programs</span>
        AMT-130, votoplam, SKY-0515
      </a>
    </div>
    <p class="text-xs text-white/85 max-w-xl mx-auto">We are data scientists, not doctors. This is a research and education tool. For care decisions, please reach out to <a href="https://hdsa.org" target="_blank" rel="noopener noreferrer" class="underline">HDSA</a>, <a href="https://en.hdbuzz.net" target="_blank" rel="noopener noreferrer" class="underline">HDBuzz</a>, <a href="https://www.hdyo.org" target="_blank" rel="noopener noreferrer" class="underline">HDYO</a>, or your own neurologist.</p>
  </div>
</section>
<!-- Quick start -->
<section class="px-4 md:px-8 -mt-2 md:-mt-4 mb-8">
  <div class="max-w-6xl mx-auto">
    <div class="rounded-3xl border border-amber-200 bg-white/95 shadow-sm p-4 md:p-5">
      <div class="flex flex-col lg:flex-row lg:items-center gap-4 lg:gap-6">
        <div class="lg:w-64 shrink-0">
          <div class="text-xs font-bold uppercase tracking-[0.22em] text-amber-700 mb-1">Start in 30 seconds</div>
          <p class="text-sm text-stone-600">Pick the fastest path into the site, depending on what you need right now.</p>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-3 flex-1">
          <a href="#news" class="rounded-2xl border border-stone-200 bg-[#fdf9e9] p-4 transition-all hover:border-amber-300 hover:-translate-y-0.5">
            <div class="text-xs font-bold uppercase tracking-[0.18em] text-orange-700 mb-2">Need the latest</div>
            <div class="text-base font-bold text-stone-900 mb-1">See what changed this week</div>
            <p class="text-sm text-stone-600">Jump straight to the newest HD news, trial updates, and papers.</p>
          </a>
          <a href="#trials" class="rounded-2xl border border-stone-200 bg-[#fdf9e9] p-4 transition-all hover:border-amber-300 hover:-translate-y-0.5">
            <div class="text-xs font-bold uppercase tracking-[0.18em] text-green-700 mb-2">Need options</div>
            <div class="text-base font-bold text-stone-900 mb-1">Browse active clinical trials</div>
            <p class="text-sm text-stone-600">See what is recruiting now and which programs are moving.</p>
          </a>
          <a href="chat.html?q=What%20are%20the%20three%20biggest%20things%20happening%20in%20Huntington%27s%20disease%20research%20right%20now%3F" class="rounded-2xl border border-stone-200 bg-[#fdf9e9] p-4 transition-all hover:border-amber-300 hover:-translate-y-0.5">
            <div class="text-xs font-bold uppercase tracking-[0.18em] text-blue-700 mb-2">Need clarity</div>
            <div class="text-base font-bold text-stone-900 mb-1">Ask one good question</div>
            <p class="text-sm text-stone-600">Start with a guided prompt instead of guessing what to search.</p>
          </a>
        </div>
      </div>
    </div>
  </div>
</section>
{persona_picker_html}
{live_activity_html}

<!-- Experiments we've shipped — honest writeups, reproducible runs -->
<section id="experiments" class="py-16 px-4 md:px-8">
  <div class="max-w-6xl mx-auto">
    <div class="text-center mb-10">
      <div class="text-sm font-bold text-amber-700 uppercase tracking-wider mb-2">What we've learned</div>
      <h2 class="text-3xl md:text-4xl font-bold text-stone-900">Eleven experiments. Honest writeups. Reproducible.</h2>
      <p class="text-stone-700 mt-3 max-w-3xl mx-auto">Each one asks one question, runs Gemma 4 or its predecessors over real PubMed papers, and ships the result, including what didn't work.</p>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 md:gap-5">
{build_experiments_html()}
    </div>
    <div class="text-center mt-8">
      <a href="hypotheses.html" class="inline-flex items-center gap-2 px-5 py-2.5 bg-amber-700 text-white rounded-lg text-sm font-semibold hover:bg-amber-800 transition-colors">
        See all 13 drug hypotheses, scored <span class="material-symbols-outlined text-sm">arrow_forward</span>
      </a>
    </div>
  </div>
</section>

<!-- How the Hub works — guided product tour (deep dive after experiments) -->
<section id="how-it-works" class="py-16 px-4 md:px-8 bg-[#f8f4e4]">
  <div class="max-w-6xl mx-auto">
    <div class="text-center mb-10">
      <div class="text-sm font-bold text-amber-700 uppercase tracking-wider mb-2">How the Hub works</div>
      <h2 class="text-3xl md:text-4xl font-bold text-stone-900">Pick a topic. Read what it means. Then do something with it.</h2>
    </div>

    <!-- Hidden persona toggle: kept off-screen so existing renderTopic / setPersona JS keeps working.
         The visible control is the inline ".persona-inline" line under each topic's WHAT IT IS block. -->
    <div id="persona-toggle" class="sr-only" role="tablist" aria-label="Reading level" aria-hidden="true" style="position:absolute; width:1px; height:1px; padding:0; margin:-1px; overflow:hidden; clip:rect(0,0,0,0); white-space:nowrap; border:0;">
      <button type="button" class="persona-btn active" data-persona="learner" role="tab" aria-selected="true" tabindex="-1">Just learning</button>
      <button type="button" class="persona-btn" data-persona="patient" role="tab" aria-selected="false" tabindex="-1">Patient or caregiver</button>
      <button type="button" class="persona-btn" data-persona="researcher" role="tab" aria-selected="false" tabindex="-1">Researcher</button>
    </div>
    <p id="persona-hint" class="sr-only" aria-hidden="true" style="position:absolute; width:1px; height:1px; overflow:hidden; clip:rect(0,0,0,0);"></p>

    <div class="grid grid-cols-1 xl:grid-cols-[1.05fr_1.35fr] gap-6 items-start">
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <button type="button" class="topic-node block text-left rounded-3xl border border-amber-200 bg-white/90 p-5 w-full" data-topic="somatic">
          <div class="text-xs font-bold uppercase tracking-[0.2em] text-red-700 mb-3">Mechanism</div>
          <h3 class="text-xl font-bold text-stone-900 mb-2">Somatic CAG expansion</h3>
          <p class="text-sm text-stone-700">Why the CAG repeat can keep growing inside cells after birth, and why that may shape when and how symptoms appear.</p>
        </button>
        <button type="button" class="topic-node active block text-left rounded-3xl border border-amber-200 bg-white/90 p-5 w-full" data-topic="htt-lowering">
          <div class="text-xs font-bold uppercase tracking-[0.2em] text-purple-700 mb-3">Therapeutic strategy</div>
          <h3 class="text-xl font-bold text-stone-900 mb-2">Huntingtin-lowering (ASOs and gene therapy)</h3>
          <p class="text-sm text-stone-700">Programs that try to turn down the source of the trouble: the mutant huntingtin protein itself.</p>
        </button>
        <button type="button" class="topic-node block text-left rounded-3xl border border-amber-200 bg-white/90 p-5 w-full" data-topic="msh3">
          <div class="text-xs font-bold uppercase tracking-[0.2em] text-blue-700 mb-3">Target</div>
          <h3 class="text-xl font-bold text-stone-900 mb-2">MSH3 and DNA repair</h3>
          <p class="text-sm text-stone-700">A DNA repair gene that has quietly become one of the most interesting therapeutic targets in HD.</p>
        </button>
        <button type="button" class="topic-node block text-left rounded-3xl border border-amber-200 bg-white/90 p-5 w-full" data-topic="biomarkers">
          <div class="text-xs font-bold uppercase tracking-[0.2em] text-green-700 mb-3">Readout</div>
          <h3 class="text-xl font-bold text-stone-900 mb-2">Biomarkers (NfL and friends)</h3>
          <p class="text-sm text-stone-700">The measurements researchers use to tell whether a therapy is doing something real, well before symptoms change.</p>
        </button>
      </div>
      <div id="topic-panel" class="topic-panel rounded-[2rem] border border-stone-100 bg-white p-6 md:p-8" data-topic-key="htt-lowering" data-persona="learner">
        <div class="flex flex-wrap items-start justify-between gap-4 mb-5">
          <div>
            <h3 id="topic-title" class="text-2xl md:text-3xl font-bold text-stone-900 tracking-tight">Huntingtin-lowering (ASOs and gene therapy)</h3>
          </div>
          <div class="flex flex-wrap gap-2">
            <span id="topic-stage" class="px-3 py-1 rounded-full bg-amber-100 text-amber-800 text-xs font-semibold">A strategy worth watching</span>
            <span id="topic-funfact" class="px-3 py-1 rounded-full bg-stone-100 text-stone-700 text-xs font-semibold">A simple idea, big stakes</span>
          </div>
        </div>
        <p id="topic-intro" class="text-base md:text-lg text-stone-800 leading-relaxed mb-7">Picture the huntingtin protein as a faulty thermostat that someone left turned up too high. Huntingtin-lowering programs try to turn the dial back down, so the brain has less of the harmful version to deal with in the first place.</p>
        <div class="topic-blocks mb-6">
          <div class="py-4">
            <div class="text-[10px] font-bold uppercase tracking-[0.22em] text-amber-700 mb-1.5">What it is</div>
            <p id="topic-what" class="text-[15px] text-stone-800 leading-relaxed">A family of treatments that tries to make the brain produce less of the huntingtin protein. Some are repeat injections, some are a one-time gene therapy.</p>
            <!-- Inline persona line: visible control for reading level -->
            <div id="persona-inline" class="persona-inline" role="group" aria-label="Reading level">
              <span class="persona-inline-label">Read this at:</span>
              <button type="button" class="persona-inline-btn active" data-persona="learner" aria-pressed="true">Just learning</button>
              <span class="persona-inline-sep" aria-hidden="true">·</span>
              <button type="button" class="persona-inline-btn" data-persona="patient" aria-pressed="false">Patient or caregiver</button>
              <span class="persona-inline-sep" aria-hidden="true">·</span>
              <button type="button" class="persona-inline-btn" data-persona="researcher" aria-pressed="false">Researcher</button>
            </div>
            <button type="button" id="topic-readmore" class="topic-readmore" aria-expanded="false" aria-controls="topic-extras">Read more &rarr;</button>
          </div>
          <div id="topic-extras" class="topic-extras divide-y divide-stone-100" aria-hidden="true">
            <div class="py-4">
              <div class="text-[10px] font-bold uppercase tracking-[0.22em] text-orange-700 mb-1.5">Why it matters</div>
              <p id="topic-why" class="text-[15px] text-stone-800 leading-relaxed">It tries to fix the cause, not just the symptoms. If it works, the same idea could help a lot of people at once instead of treating one symptom at a time.</p>
            </div>
            <div class="py-4">
              <div class="text-[10px] font-bold uppercase tracking-[0.22em] text-amber-800 mb-1.5">What the evidence says</div>
              <p id="topic-evidence" class="text-[15px] text-stone-800 leading-relaxed">Early human results from one gene therapy program have been promising enough that the company is now talking to regulators. A few other programs are right behind them.</p>
            </div>
            <div class="py-4">
              <div class="text-[10px] font-bold uppercase tracking-[0.22em] text-stone-500 mb-1.5">Still unclear</div>
              <p id="topic-open" class="text-[15px] text-stone-500 leading-relaxed">Whether the benefits last, which people benefit most, and how to lower the bad version without also lowering the healthy one too much.</p>
            </div>
          </div>
        </div>

        <!-- Action grid -->
        <div class="rounded-3xl bg-[#fdf9e9] border border-stone-200 p-5 md:p-6">
          <div class="text-xs font-bold uppercase tracking-[0.2em] text-stone-600 mb-3">Do something with it</div>
          <div id="topic-actions" class="grid grid-cols-1 sm:grid-cols-2 gap-2 md:gap-3">
            <!-- Filled dynamically by the topic-explorer script -->
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- Stats (moved below pillars so the human story leads) -->
<section class="py-12 px-4 md:px-6">
  <div class="max-w-5xl mx-auto">
    <div class="text-center mb-6">
      <div class="text-xs font-bold uppercase tracking-[0.2em] text-stone-600">What the Hub is tracking today</div>
    </div>
    <div class="grid grid-cols-2 md:grid-cols-4 gap-3 md:gap-4">
      <div class="stat-card bg-white rounded-xl p-5 shadow-sm border border-amber-100">
        <div class="text-2xl md:text-3xl font-extrabold text-amber-600">{stats.get('papers_count', 0)}</div>
        <div class="text-xs text-stone-700 font-medium mt-1">Recent Papers</div>
      </div>
      <div class="stat-card bg-white rounded-xl p-5 shadow-sm border border-green-100">
        <div class="text-2xl md:text-3xl font-extrabold text-green-600">{stats.get('trials_count', 0)}</div>
        <div class="text-xs text-stone-700 font-medium mt-1">Active Trials</div>
      </div>
      <div class="stat-card bg-white rounded-xl p-5 shadow-sm border border-orange-100">
        <div class="text-2xl md:text-3xl font-extrabold text-orange-500">{stats.get('recruiting_count', 0)}</div>
        <div class="text-xs text-stone-700 font-medium mt-1">Recruiting Now</div>
      </div>
      <div class="stat-card bg-white rounded-xl p-5 shadow-sm border border-purple-100">
        <div class="text-2xl md:text-3xl font-extrabold text-purple-600">{len(targets)}</div>
        <div class="text-xs text-stone-700 font-medium mt-1">Open Targets associations (cached)</div>
      </div>
    </div>
    {source_freshness_html}
  </div>
</section>

<!-- HD News — combining HDBuzz + recent breakthroughs -->
<section id="news" class="py-16 px-4 md:px-8 bg-[#f8f4e4]">
  <div class="max-w-5xl mx-auto">
    <div class="flex flex-col md:flex-row md:items-end justify-between mb-8 gap-2">
      <div>
        <div class="text-sm font-bold text-orange-600 uppercase tracking-wider mb-1">What's Happening Now</div>
        <h2 class="text-2xl md:text-3xl font-bold text-stone-900">HD News + Breakthroughs</h2>
      </div>
      <a href="https://en.hdbuzz.net" target="_blank" class="text-amber-700 text-sm font-medium flex items-center gap-1">More on HDBuzz <span class="material-symbols-outlined text-sm">open_in_new</span></a>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
{build_hdbuzz_html(hdbuzz)}
    </div>
  </div>
</section>

<!-- Latest Papers -->
<section id="papers" class="py-16 px-4 md:px-8">
  <div class="max-w-5xl mx-auto">
    <div class="flex flex-col md:flex-row md:items-end justify-between mb-8 gap-2">
      <div>
        <div class="text-sm font-bold text-amber-700 uppercase tracking-wider mb-1">Fresh from PubMed</div>
        <h2 class="text-2xl md:text-3xl font-bold text-stone-900">Latest Research Papers</h2>
      </div>
      <a href="https://pubmed.ncbi.nlm.nih.gov/?term=huntington+disease+treatment" target="_blank" class="text-amber-700 text-sm font-medium flex items-center gap-1">All HD papers <span class="material-symbols-outlined text-sm">open_in_new</span></a>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
{build_papers_html(papers)}
    </div>
  </div>
</section>

<!-- Active Trials -->
<section id="trials" class="py-16 px-4 md:px-8 bg-[#f8f4e4]">
  <div class="max-w-5xl mx-auto">
    <div class="flex flex-col md:flex-row md:items-end justify-between mb-8 gap-2">
      <div>
        <div class="text-sm font-bold text-green-600 uppercase tracking-wider mb-1">Reasons for Optimism</div>
        <h2 class="text-2xl md:text-3xl font-bold text-stone-900">Active Clinical Trials</h2>
        <p class="text-stone-700 text-sm mt-1">{stats.get('trials_count', 0)} trials, {stats.get('total_enrollment', 0):,} patients enrolled, {stats.get('recruiting_count', 0)} recruiting now</p>
      </div>
      <a href="https://clinicaltrials.gov/search?cond=Huntington+Disease&aggFilters=status:rec act" target="_blank" class="text-amber-700 text-sm font-medium flex items-center gap-1">ClinicalTrials.gov <span class="material-symbols-outlined text-sm">open_in_new</span></a>
    </div>
    <div class="bg-white border border-stone-200 rounded-xl overflow-x-auto">
      <table class="w-full text-left min-w-[700px]">
        <thead>
          <tr class="bg-[#f8f4e4] border-b border-stone-200">
            <th class="py-3 px-4 md:px-6 text-xs font-bold uppercase tracking-wider text-stone-700">NCT ID</th>
            <th class="py-3 px-4 md:px-6 text-xs font-bold uppercase tracking-wider text-stone-700">Title</th>
            <th class="py-3 px-4 md:px-6 text-xs font-bold uppercase tracking-wider text-stone-700">Sponsor</th>
            <th class="py-3 px-4 md:px-6 text-xs font-bold uppercase tracking-wider text-stone-700">Phase</th>
            <th class="py-3 px-4 md:px-6 text-xs font-bold uppercase tracking-wider text-stone-700">Status</th>
            <th class="py-3 px-4 md:px-6 text-xs font-bold uppercase tracking-wider text-stone-700">Intervention</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-gray-100">
{build_trials_html(trials)}
        </tbody>
      </table>
    </div>
  </div>
</section>

<!-- Research Ideas — our published hypotheses -->
<section id="ideas" class="py-16 px-4 md:px-8">
  <div class="max-w-5xl mx-auto">
    <div class="text-center mb-10">
      <div class="text-sm font-bold text-orange-600 uppercase tracking-wider mb-2">Open Research</div>
      <h2 class="text-2xl md:text-3xl font-bold text-stone-900">Published Research Ideas</h2>
      <p class="text-stone-700 mt-2 max-w-xl mx-auto">AI-assisted repurposing ideas with explicit uncertainty. These are starting points for review, not recommendations or validated findings.</p>
      <a href="experiment-1.html" class="inline-flex items-center gap-2 mt-4 px-4 py-2 bg-amber-500 text-white rounded-lg text-sm font-medium hover:bg-amber-600 transition-colors">Read Experiment #1: Full Analysis <span class="material-symbols-outlined text-sm">arrow_forward</span></a>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
{build_hypotheses_html(hypotheses)}
    </div>
    <div class="mt-8 bg-orange-50 border border-orange-200 rounded-xl p-5 text-center">
      <p class="text-sm text-stone-800"><strong>Important:</strong> These hypotheses are triage artifacts, not evidence of efficacy. They have not been clinically validated, experimentally confirmed, or expert-reviewed unless explicitly stated.</p>
      <p class="text-sm text-stone-700 mt-2">These cards are generated from <code>data/hypotheses_tracker.json</code>, not hand-picked homepage copy. Are you an HD researcher? We'd love your feedback. <a href="https://github.com/jravinder/hd-research-agent/discussions" target="_blank" class="text-amber-700 underline font-medium">Review and discuss on GitHub</a></p>
    </div>
  </div>
</section>

<!-- No Tech Background? Start Here -->
<section class="py-12 px-4 md:px-8">
  <div class="max-w-5xl mx-auto">
    <div class="bg-gradient-to-br from-green-50 to-amber-50 border border-green-200 rounded-2xl p-6 md:p-8">
      <div class="flex flex-col md:flex-row gap-6 items-start">
        <div class="w-12 h-12 bg-green-500 rounded-xl flex items-center justify-center flex-shrink-0">
          <span class="material-symbols-outlined text-white text-2xl">waving_hand</span>
        </div>
        <div class="flex-1">
          <h2 class="text-xl font-bold text-stone-900 mb-2">Who This Is For</h2>
          <p class="text-stone-800 text-sm leading-relaxed mb-4">This is best viewed as <strong>open research infrastructure</strong>: a place where data scientists, AI engineers, bioinformaticians, and researchers can test whether agent workflows actually help with literature review, hypothesis triage, and research communication.</p>
          <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
            <div class="bg-white rounded-xl p-4 border border-stone-200">
              <div class="font-bold text-stone-900 text-sm mb-1">Data Scientists + AI/ML Engineers</div>
              <p class="text-xs text-stone-700 mb-2">Run our autonomous research agents. Fork the repo. Try different models. Add experiments. This is open-source infrastructure you can build on.</p>
            </div>
            <div class="bg-white rounded-xl p-4 border border-stone-200">
              <div class="font-bold text-stone-900 text-sm mb-1">Researchers + Domain Experts</div>
              <p class="text-xs text-stone-700 mb-2">Review our AI-generated hypotheses. Spot what's promising and what's wrong. Your expertise is what turns computational ideas into real science. <a href="https://github.com/jravinder/hd-research-agent/discussions" target="_blank" class="text-amber-700 underline">Join the discussion</a>.</p>
            </div>
            <div class="bg-white rounded-xl p-4 border border-stone-200">
              <div class="font-bold text-stone-900 text-sm mb-1">Students + Curious Builders</div>
              <p class="text-xs text-stone-700 mb-2">Want to learn how AI applies to drug discovery? Read our <a href="experiment-1.html" class="text-amber-700 underline">experiment reports</a> — we show every step, what worked, and what didn't. No PhD required to follow along.</p>
            </div>
          </div>
          <div class="bg-orange-50 border border-orange-200 rounded-lg p-3 mt-2">
            <p class="text-xs text-stone-800"><strong>For patients and families:</strong> This is not a medical resource. For support, guidance, and verified medical information, please go to <a href="https://hdsa.org" target="_blank" class="text-amber-700 underline font-medium">HDSA</a>, <a href="https://en.hdbuzz.net" target="_blank" class="text-amber-700 underline font-medium">HDBuzz</a>, or <a href="https://www.hdyo.org" target="_blank" class="text-amber-700 underline font-medium">HDYO</a>. They have doctors and scientists reviewing every word. We don't.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</section>

<!-- Resources — for people just learning or impacted -->
<section id="resources" class="py-16 px-4 md:px-8 bg-amber-50/30">
  <div class="max-w-5xl mx-auto">
    <div class="text-center mb-10">
      <div class="text-sm font-bold text-amber-700 uppercase tracking-wider mb-2">Trusted Organizations</div>
      <h2 class="text-2xl md:text-3xl font-bold text-stone-900">Resources for Patients, Families + Researchers</h2>
      <p class="text-stone-700 mt-2">These organizations are the real experts. We link to them because they do essential work.</p>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      <a href="https://hdsa.org" target="_blank" class="bg-white border border-stone-200 rounded-xl p-6 hover:shadow-md hover:border-amber-300 transition-all group">
        <div class="text-lg font-bold text-stone-900 mb-1 group-hover:text-amber-700">HDSA</div>
        <div class="text-xs text-amber-700 font-medium mb-2">Support + Advocacy</div>
        <p class="text-sm text-stone-700">Huntington's Disease Society of America. Find local support groups, social workers, Centers of Excellence. The primary advocacy organization in the US.</p>
      </a>
      <a href="https://en.hdbuzz.net" target="_blank" class="bg-white border border-stone-200 rounded-xl p-6 hover:shadow-md hover:border-amber-300 transition-all group">
        <div class="text-lg font-bold text-stone-900 mb-1 group-hover:text-amber-700">HDBuzz</div>
        <div class="text-xs text-orange-600 font-medium mb-2">Research News in Plain Language</div>
        <p class="text-sm text-stone-700">Scientists explain HD research in words everyone can understand. The best place to follow new developments without needing a PhD.</p>
      </a>
      <a href="https://www.hdyo.org" target="_blank" class="bg-white border border-stone-200 rounded-xl p-6 hover:shadow-md hover:border-amber-300 transition-all group">
        <div class="text-lg font-bold text-stone-900 mb-1 group-hover:text-amber-700">HDYO</div>
        <div class="text-xs text-green-600 font-medium mb-2">Young People</div>
        <p class="text-sm text-stone-700">Huntington's Disease Youth Organization. Resources specifically for young people affected by HD — teens, young adults, and young families.</p>
      </a>
      <a href="https://www.enroll-hd.org" target="_blank" class="bg-white border border-stone-200 rounded-xl p-6 hover:shadow-md hover:border-amber-300 transition-all group">
        <div class="text-lg font-bold text-stone-900 mb-1 group-hover:text-amber-700">Enroll-HD</div>
        <div class="text-xs text-purple-600 font-medium mb-2">Join Research</div>
        <p class="text-sm text-stone-700">The world's largest observational study for HD families. Your data helps researchers understand HD and design better clinical trials.</p>
      </a>
      <a href="https://www.euro-hd.net" target="_blank" class="bg-white border border-stone-200 rounded-xl p-6 hover:shadow-md hover:border-amber-300 transition-all group">
        <div class="text-lg font-bold text-stone-900 mb-1 group-hover:text-amber-700">European HD Network</div>
        <div class="text-xs text-blue-600 font-medium mb-2">International Research</div>
        <p class="text-sm text-stone-700">EHDN coordinates HD research across Europe. Clinical trials, registries, and working groups advancing the science globally.</p>
      </a>
      <a href="https://hdreach.org" target="_blank" class="bg-white border border-stone-200 rounded-xl p-6 hover:shadow-md hover:border-amber-300 transition-all group">
        <div class="text-lg font-bold text-stone-900 mb-1 group-hover:text-amber-700">HD Reach</div>
        <div class="text-xs text-red-600 font-medium mb-2">Rehab + Exercise</div>
        <p class="text-sm text-stone-700">Evidence-based rehabilitation exercises designed for people with HD. Physical therapy, speech therapy, and occupational therapy resources.</p>
      </a>
    </div>
  </div>
</section>

<!-- Get Involved -->
<section id="involved" class="py-16 px-4 md:px-8">
  <div class="max-w-5xl mx-auto">
    <div class="text-center mb-10">
      <div class="text-sm font-bold text-green-600 uppercase tracking-wider mb-2">Make a Difference</div>
      <h2 class="text-2xl md:text-3xl font-bold text-stone-900">Ways to Get Involved</h2>
      <p class="text-stone-700 mt-2">Whether you're a patient, family member, researcher, developer, or just someone who cares.</p>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-2 gap-5">
      <div class="border border-green-200 bg-green-50/30 rounded-2xl p-6">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-green-500 rounded-xl flex items-center justify-center">
            <span class="material-symbols-outlined text-white text-xl">volunteer_activism</span>
          </div>
          <h3 class="text-lg font-bold text-stone-900">Join a Clinical Trial</h3>
        </div>
        <p class="text-sm text-stone-700 mb-3">{stats.get('recruiting_count', 0)} HD trials are actively recruiting right now. Your participation directly accelerates the path to treatment.</p>
        <a href="https://clinicaltrials.gov/search?cond=Huntington+Disease&aggFilters=status:rec" target="_blank" class="text-green-600 text-sm font-medium inline-flex items-center gap-1">Find recruiting trials <span class="material-symbols-outlined text-sm">open_in_new</span></a>
      </div>
      <div class="border border-amber-200 bg-amber-50/30 rounded-2xl p-6">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-amber-500 rounded-xl flex items-center justify-center">
            <span class="material-symbols-outlined text-white text-xl">code</span>
          </div>
          <h3 class="text-lg font-bold text-stone-900">Contribute to Open Source</h3>
        </div>
        <p class="text-sm text-stone-700 mb-3">Our research agent, literature scanner, and drug repurposing tools are all open source. Data scientists, ML engineers, and bioinformaticians welcome.</p>
        <a href="https://github.com/jravinder/hd-research-agent" target="_blank" class="text-amber-700 text-sm font-medium inline-flex items-center gap-1">View on GitHub <span class="material-symbols-outlined text-sm">open_in_new</span></a>
      </div>
      <div class="border border-orange-200 bg-orange-50/30 rounded-2xl p-6">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-orange-500 rounded-xl flex items-center justify-center">
            <span class="material-symbols-outlined text-white text-xl">record_voice_over</span>
          </div>
          <h3 class="text-lg font-bold text-stone-900">Share Your Story</h3>
        </div>
        <p class="text-sm text-stone-700 mb-3">Patient and family stories drive awareness and funding. Share your experience with HDSA or on social media to help others feel less alone.</p>
        <a href="https://hdsa.org/get-involved/" target="_blank" class="text-orange-600 text-sm font-medium inline-flex items-center gap-1">HDSA Get Involved <span class="material-symbols-outlined text-sm">open_in_new</span></a>
      </div>
      <div class="border border-purple-200 bg-purple-50/30 rounded-2xl p-6">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-purple-500 rounded-xl flex items-center justify-center">
            <span class="material-symbols-outlined text-white text-xl">favorite</span>
          </div>
          <h3 class="text-lg font-bold text-stone-900">Donate</h3>
        </div>
        <p class="text-sm text-stone-700 mb-3">Research funding saves lives. HDSA and CHDI Foundation fund the science that makes breakthroughs like AMT-130 possible.</p>
        <a href="https://hdsa.org/donate/" target="_blank" class="text-purple-600 text-sm font-medium inline-flex items-center gap-1">Donate to HDSA <span class="material-symbols-outlined text-sm">open_in_new</span></a>
      </div>
      <div class="border border-amber-200 bg-amber-50/30 rounded-2xl p-6">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-amber-500 rounded-xl flex items-center justify-center">
            <span class="material-symbols-outlined text-white text-xl">forum</span>
          </div>
          <h3 class="text-lg font-bold text-stone-900">Share Feedback or Ideas</h3>
        </div>
        <p class="text-sm text-stone-700 mb-3">Are you an HD researcher? See something interesting in our hypotheses? Spot an error? We want to hear from you — every correction makes this better.</p>
        <a href="https://github.com/jravinder/hd-research-agent/discussions" target="_blank" class="text-amber-700 text-sm font-medium inline-flex items-center gap-1">Join the Discussion <span class="material-symbols-outlined text-sm">open_in_new</span></a>
      </div>
    </div>
  </div>
</section>

<!-- Footer -->
</main>
<footer class="bg-stone-900 text-white py-12 px-4 md:px-8">
  <div class="max-w-5xl mx-auto">
    <div class="grid grid-cols-2 md:grid-cols-4 gap-8 mb-8">
      <div>
        <p class="font-bold text-sm uppercase tracking-wider text-stone-600 mb-3">Explore</p>
        <div class="flex flex-col gap-2 text-sm">
          <a href="experiment-1.html" class="text-amber-400 hover:underline">Experiment #1</a>
          <a href="chat.html" class="text-amber-400 hover:underline">Ask HD Research</a>
          <a href="journey.html" class="text-amber-400 hover:underline">Our Journey</a>
          <a href="guide.html" class="text-amber-400 hover:underline">How to Use This</a>
        </div>
      </div>
      <div>
        <p class="font-bold text-sm uppercase tracking-wider text-stone-600 mb-3">About</p>
        <div class="flex flex-col gap-2 text-sm">
          <a href="about.html" class="text-amber-400 hover:underline">Why We Built This</a>
          <a href="https://github.com/jravinder/hd-research-agent" target="_blank" class="text-amber-400 hover:underline">GitHub (MIT License)</a>
          <a href="https://github.com/jravinder/hd-research-agent/issues" target="_blank" class="text-amber-400 hover:underline">Give Feedback</a>
        </div>
      </div>
      <div>
        <p class="font-bold text-sm uppercase tracking-wider text-stone-600 mb-3">Data Sources</p>
        <div class="flex flex-col gap-2 text-sm">
          <a href="https://pubmed.ncbi.nlm.nih.gov" target="_blank" class="text-amber-400 hover:underline">PubMed</a>
          <a href="https://clinicaltrials.gov" target="_blank" class="text-amber-400 hover:underline">ClinicalTrials.gov</a>
          <a href="https://en.hdbuzz.net" target="_blank" class="text-amber-400 hover:underline">HDBuzz</a>
          <a href="https://platform.opentargets.org" target="_blank" class="text-amber-400 hover:underline">Open Targets</a>
        </div>
      </div>
      <div>
        <p class="font-bold text-sm uppercase tracking-wider text-stone-600 mb-3">Legal</p>
        <div class="flex flex-col gap-2 text-sm">
          <a href="privacy.html" class="text-amber-400 hover:underline">Privacy Policy</a>
          <a href="terms.html" class="text-amber-400 hover:underline">Terms of Use</a>
        </div>
      </div>
    </div>
    <div class="border-t border-gray-800 pt-6 text-center">
      <p class="text-stone-700 text-xs leading-relaxed">This is a research and educational tool, not a medical product. Nothing on this site constitutes medical advice. Always consult qualified healthcare professionals. Source refreshes are scheduled daily; cached records remain available when a refresh fails. AI-generated hypotheses are exploratory and have not been clinically validated.</p>
    </div>
  </div>
</footer>

<!-- Translate: clean dropdown, no popups -->
<script>
const HD_TOPIC_EXPLORER = {{
  somatic: {{
    kicker: 'Mechanism',
    title: 'Somatic CAG expansion',
    stage: 'Field-defining idea',
    learner: {{
      funfact: 'A great rabbit hole to start with',
      intro: 'Think of the HD gene as a sentence with a stutter at one word. Everyone with HD is born with a stutter that is already a little too long. In some brain cells, that stutter keeps adding extra repeats as the years go by, and those are the cells that end up struggling the most.',
      what: 'A slow process where one stretch of the HD gene gets a bit longer over time, only in certain cells, especially in the brain.',
      why: 'If we can slow down that slow stretching, we might delay when symptoms show up, instead of only treating them once they arrive.',
      evidence: 'Studies in people and in lab models keep pointing to the same picture: the longer that stretch grows in brain cells, the more those cells suffer. This idea now sits at the center of a lot of HD research.',
      open: 'Researchers still need to show that slowing this stretching in the brain actually translates into people feeling better for longer.',
      actions: [
        {{ label: 'See research on this in plain language', href: 'chat.html?q=Explain%20somatic%20CAG%20expansion%20in%20HD%20in%20simple%20terms.', icon: 'article', kind: 'primary' }},
        {{ label: 'Latest research dashboard', href: 'research.html', icon: 'science', kind: 'secondary' }},
        {{ label: 'Fresh articles from PubMed', href: 'https://pubmed.ncbi.nlm.nih.gov/?term=huntington+somatic+expansion', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'AI ideas on this mechanism', href: 'targets.html', icon: 'lightbulb', kind: 'secondary' }},
        {{ label: 'Find clinical trials', href: '#trials', icon: 'medical_services', kind: 'secondary' }}
      ]
    }},
    patient: {{
      funfact: 'Why age of onset is not destiny',
      intro: 'Many families wonder why HD can show up at different ages even within one family. Somatic expansion is part of that answer. The CAG number you were born with is only a starting line; what happens inside certain brain cells over the years also matters. That is also part of why slowing this process is one of the most hopeful directions in HD research today.',
      what: 'A natural process where the HD-related stretch of DNA grows longer in some brain cells over time, on top of the length someone was born with.',
      why: 'If a therapy can slow this growth, it could help push back when symptoms appear or how fast they progress, giving families more good years.',
      evidence: 'Across studies in people and in lab models, slowing this expansion shows up as one of the most promising levers researchers have. It is a major reason several programs are now in clinical trials.',
      open: 'Researchers are still working out exactly how much slowing is needed and how soon in life that slowing has to start to help.',
      actions: [
        {{ label: 'Ask in plain language about somatic expansion', href: 'chat.html?q=What%20does%20somatic%20CAG%20expansion%20mean%20for%20someone%20living%20with%20HD%3F', icon: 'article', kind: 'primary' }},
        {{ label: 'Latest research dashboard', href: 'research.html', icon: 'science', kind: 'secondary' }},
        {{ label: 'Find a clinical trial', href: '#trials', icon: 'medical_services', kind: 'secondary' }},
        {{ label: 'HDSA care and support', href: 'https://hdsa.org/find-help/', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'HDBuzz family-friendly news', href: 'https://en.hdbuzz.net', icon: 'open_in_new', kind: 'external' }}
      ]
    }},
    researcher: {{
      funfact: 'GeM-HD modifiers point at DNA repair machinery',
      intro: 'Somatic instability of the HTT CAG tract, particularly in MSNs of the caudate and putamen, has emerged as a primary driver of HD pathogenesis rather than a downstream curiosity. The GeM-HD modifier studies (Lee et al., Cell 2015; 2019) implicated MSH3, FAN1, MLH1, PMS1 and other MMR components in age-of-onset variance, reframing somatic expansion as a tractable therapeutic axis upstream of mHTT toxicity.',
      what: 'Tissue- and cell-type-selective continued expansion of the HTT CAG tract beyond the inherited allele length, driven by mismatch repair components and shaped by sequence interruptions and chromatin context.',
      why: 'Modifier genetics, single-cell sequencing of striatal MSNs (e.g. Pressl et al. 2024) and animal-model data all converge on expansion-driven thresholds for neuronal vulnerability, making expansion modulation a mechanism-first strategy distinct from total HTT lowering.',
      evidence: 'Multiple programs now target MMR proteins or expansion biology directly, including PTC-518 / votoplam splice modulation data (PIVOT-HD extension, 2026), MSH3-directed ASOs, and emerging gene-editing approaches. Single-cell work continues to show that the most expanded MSN populations correlate with degeneration timing.',
      open: 'Open questions: dose-response between somatic expansion rate, mHTT proteoform burden and clinical onset; allele- and tissue-selectivity of MMR modulation; long-term safety of perturbing global mismatch repair; and reliable peripheral readouts of CNS expansion dynamics.',
      actions: [
        {{ label: 'Query the corpus on somatic expansion', href: 'chat.html?q=Summarize%20the%20mechanistic%20case%20for%20somatic%20CAG%20expansion%20as%20the%20primary%20HD%20driver%2C%20citing%20MSH3%2C%20FAN1%2C%20PMS1%20and%20MSN%20single-cell%20data.', icon: 'article', kind: 'primary' }},
        {{ label: 'Latest PubMed scrape', href: 'research.html', icon: 'science', kind: 'secondary' }},
        {{ label: 'PubMed: somatic expansion + HTT', href: 'https://pubmed.ncbi.nlm.nih.gov/?term=huntington+somatic+expansion', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'AI-generated repurposing hypotheses', href: 'targets.html', icon: 'lightbulb', kind: 'secondary' }},
        {{ label: 'Active expansion-modifying trials', href: 'https://clinicaltrials.gov/search?term=Huntington+somatic+expansion+OR+MSH3+OR+PTC-518', icon: 'open_in_new', kind: 'external' }}
      ]
    }}
  }},
  'htt-lowering': {{
    kicker: 'Therapeutic strategy',
    title: 'Huntingtin-lowering (ASOs and gene therapy)',
    stage: 'A strategy worth watching',
    learner: {{
      funfact: 'A simple idea, big stakes',
      intro: 'Picture the huntingtin protein as a faulty thermostat that someone left turned up too high. Huntingtin-lowering programs try to turn the dial back down, so the brain has less of the harmful version to deal with in the first place.',
      what: 'A family of treatments that tries to make the brain produce less of the huntingtin protein. Some are repeat injections, some are a one-time gene therapy.',
      why: 'It tries to fix the cause, not just the symptoms. If it works, the same idea could help a lot of people at once instead of treating one symptom at a time.',
      evidence: 'Early human results from one gene therapy program have been promising enough that the company is now talking to regulators. A few other programs are right behind them.',
      open: 'Whether the benefits last, which people benefit most, and how to lower the bad version without also lowering the healthy one too much.',
      actions: [
        {{ label: 'Explain HTT lowering in simple terms', href: 'chat.html?q=Explain%20what%20%22huntingtin%20lowering%22%20means%20in%20simple%20terms.', icon: 'article', kind: 'primary' }},
        {{ label: 'Explore the HD landscape', href: 'landscape.html', icon: 'explore', kind: 'secondary' }},
        {{ label: 'AI ideas worth a look', href: 'targets.html', icon: 'lightbulb', kind: 'secondary' }},
        {{ label: 'See trials in this space', href: 'https://clinicaltrials.gov/search?term=AMT-130%20OR%20tominersen%20Huntington', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'Friendly news on this from HDBuzz', href: 'https://en.hdbuzz.net/a-second-path-uniqure-plans-regulatory-filing-for-amt-130-in-the-uk/', icon: 'open_in_new', kind: 'external' }}
      ]
    }},
    patient: {{
      funfact: 'The closest the field has come to a disease-modifying option',
      intro: 'Huntingtin-lowering is the line of research most families ask about, and for good reason. It is the closest the HD field has come to a treatment aimed at the cause of the disease rather than only the symptoms. Several programs are now in human trials, and one has crossed a major milestone toward potential approval.',
      what: 'A set of treatments designed to reduce the amount of the harmful huntingtin protein in the brain, using either a one-time gene therapy or medicines given through the spine over time.',
      why: 'If these work, they could slow the disease itself, not just ease a symptom here and there. That is exactly the kind of news the HD community has been waiting for.',
      evidence: 'A gene therapy program called AMT-130 has shown encouraging early signals in people, enough that the company is now talking to regulators. Other oral and injected approaches are following close behind, so options may keep growing.',
      open: 'It is still early to say how long the benefits last, who benefits most, and how to lower just the harmful version without affecting healthy huntingtin too much.',
      actions: [
        {{ label: 'Ask the chatbot about treatment options', href: 'chat.html?q=What%20HD%20treatments%20are%20in%20trials%20right%20now%20and%20how%20do%20I%20learn%20about%20them%3F', icon: 'article', kind: 'primary' }},
        {{ label: 'Find recruiting HD trials', href: '#trials', icon: 'medical_services', kind: 'secondary' }},
        {{ label: 'HDSA: find help near you', href: 'https://hdsa.org/find-help/', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'AMT-130 update in plain language', href: 'https://en.hdbuzz.net/a-second-path-uniqure-plans-regulatory-filing-for-amt-130-in-the-uk/', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'HDYO support for young people', href: 'https://en.hdyo.org', icon: 'open_in_new', kind: 'external' }}
      ]
    }},
    researcher: {{
      funfact: 'AMT-130 long-term data has reframed the field after the GENERATION HD1 setback',
      intro: 'HTT-lowering remains the most clinically advanced disease-modifying axis in HD, despite the GENERATION HD1 tominersen Phase III pause. The current frontier spans CSF-delivered ASOs (tominersen reprised in GENERATION HD2 at lower doses, WVE-003 allele-selective), AAV5-miRNA gene therapy (uniQure AMT-130), oral splice modulators (PTC-518 / votoplam), and emerging zinc-finger and CRISPR approaches.',
      what: 'A heterogeneous portfolio of modalities reducing mHTT or total HTT expression via post-transcriptional knockdown (ASO, siRNA, AAV-miRNA), splice modulation (PTC-518), allele-selective targeting of SNP haplotypes, and one-time AAV-delivered gene-editing or RNAi.',
      why: 'Reducing the upstream proteotoxic burden is one of two mechanism-first strategies in HD (alongside expansion modulation). It allows convergent endpoints across CAG ranges and disease stages and is currently the only strategy with multi-year human evidence of clinical-trajectory effect.',
      evidence: 'uniQure announced intent to file AMT-130 in 2026 based on three-year follow-up showing dose-dependent cUHDRS slowing vs propensity-matched natural-history controls and sustained NfL reductions (uniQure Q1 2026; HDBuzz May 2026). PIVOT-HD long-term extension for votoplam reported continued motor and functional separation. WVE-003 (SNP3 allele-selective) showed mHTT lowering with preserved wtHTT.',
      open: 'Durability of AAV expression and immune response beyond five years; whether allele-selective approaches improve safety over pan-HTT lowering at meaningful knockdown; CSF mHTT and NfL as surrogate endpoints in a filing; and combinatorial logic with expansion-modulating agents.',
      actions: [
        {{ label: 'Query corpus on HTT-lowering trials', href: 'chat.html?q=Compare%20AMT-130%2C%20tominersen%2C%20WVE-003%20and%20PTC-518%20by%20mechanism%2C%20modality%2C%20latest%20clinical%20readout%20and%20biomarker%20effect.', icon: 'article', kind: 'primary' }},
        {{ label: 'Landscape view', href: 'landscape.html', icon: 'explore', kind: 'secondary' }},
        {{ label: 'AI repurposing hypotheses', href: 'targets.html', icon: 'lightbulb', kind: 'secondary' }},
        {{ label: 'CT.gov: HTT-lowering programs', href: 'https://clinicaltrials.gov/search?term=AMT-130%20OR%20tominersen%20OR%20WVE-003%20OR%20PTC-518%20Huntington', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'HDBuzz: AMT-130 UK filing intent', href: 'https://en.hdbuzz.net/a-second-path-uniqure-plans-regulatory-filing-for-amt-130-in-the-uk/', icon: 'open_in_new', kind: 'external' }}
      ]
    }}
  }},
  msh3: {{
    kicker: 'Target',
    title: 'MSH3 and DNA repair',
    stage: 'High-interest target',
    learner: {{
      funfact: 'A DNA proofreader, used as a lever',
      intro: 'Your cells have proofreading helpers that fix little errors in DNA. One of them, called MSH3, seems to also help that stuck stretch in the HD gene grow longer over time. Turning MSH3 down a notch might slow that growth, and that has become a hot research idea.',
      what: 'MSH3 is a DNA proofreader. In HD, it appears to also help the harmful stretch of the gene get longer in certain cells.',
      why: 'If we can dial MSH3 down carefully, the harmful stretch may grow more slowly, which could delay or soften how HD shows up.',
      evidence: 'Big genetic studies in people with HD keep flagging MSH3 as one of the biggest natural influences on when symptoms show up. That has put MSH3 near the top of the to-try list for drug developers.',
      open: 'The trick is to nudge MSH3 just enough to help without leaving cells unable to fix their normal everyday DNA mistakes.',
      actions: [
        {{ label: 'See research on MSH3 in simple terms', href: 'chat.html?q=What%20is%20MSH3%20and%20why%20do%20HD%20researchers%20care%20about%20it%3F%20Explain%20simply.', icon: 'article', kind: 'primary' }},
        {{ label: 'Browse 16 HD targets', href: 'targets.html', icon: 'view_list', kind: 'secondary' }},
        {{ label: 'Fresh articles from PubMed', href: 'https://pubmed.ncbi.nlm.nih.gov/?term=MSH3+Huntington+disease', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'AI ideas on DNA repair', href: 'landscape.html', icon: 'lightbulb', kind: 'secondary' }},
        {{ label: 'Find clinical trials', href: '#trials', icon: 'medical_services', kind: 'secondary' }}
      ]
    }},
    patient: {{
      funfact: 'A target that came from listening to families',
      intro: 'MSH3 is one of the most exciting names in HD research right now, and it is exciting partly because of HD families themselves. Genetic studies across thousands of people with HD revealed that MSH3 shapes when symptoms start. That insight has now turned into real drug programs aimed at this gene.',
      what: 'MSH3 is a gene that helps repair DNA. In HD, it also helps the harmful stretch in the HD gene grow over time, especially in brain cells.',
      why: 'Lowering MSH3 activity a little may slow that growth and delay the cascade of changes that lead to symptoms. That is the kind of upstream goal families have been hoping for.',
      evidence: 'Repeated studies show MSH3 is one of the strongest natural modifiers of when HD symptoms appear. That is why companies have started designing medicines aimed precisely at it.',
      open: 'Researchers are still figuring out how to fine-tune MSH3 so it helps with HD without disrupting normal DNA repair in the rest of the body.',
      actions: [
        {{ label: 'Ask the chatbot about MSH3 in plain language', href: 'chat.html?q=What%20does%20MSH3%20mean%20for%20someone%20in%20an%20HD%20family%3F', icon: 'article', kind: 'primary' }},
        {{ label: 'Find recruiting HD trials', href: '#trials', icon: 'medical_services', kind: 'secondary' }},
        {{ label: 'HDSA: find help near you', href: 'https://hdsa.org/find-help/', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'HDBuzz on modifier genes', href: 'https://en.hdbuzz.net', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'AI ideas around DNA repair', href: 'landscape.html', icon: 'lightbulb', kind: 'secondary' }}
      ]
    }},
    researcher: {{
      funfact: 'A genetics-led target with explicit MMR biology',
      intro: 'MSH3, the smaller MutSbeta partner, sits at the intersection of HD modifier genetics and somatic-expansion biology. GeM-HD GWAS hits at MSH3 (and PMS1, FAN1, MLH1) reframed mismatch repair as the dominant onset modifier. The therapeutic question has shifted from "is this a target?" to "what is the tolerable knockdown window and which modality respects it?".',
      what: 'A gene encoding the MutSbeta-partner MSH3, required for mismatch repair on insertion/deletion loops and central to (CAG)n / (CTG)n somatic instability in HD MSNs.',
      why: 'Mendelian randomization-style modifier evidence (Lee et al., Cell 2015; 2019; GeM-HD 2024 updates) and mechanistic work in HD iPSC-MSNs implicate MSH3 in driving the cell-autonomous expansion that precedes overt neurodegeneration, making it arguably the most genetically validated HD target outside HTT itself.',
      evidence: 'MSH3-directed ASOs are in active preclinical / early-clinical development; complementary FAN1 stabilization and PMS1 inhibition programs are emerging. Recent single-cell work (Pressl et al. 2024) plus zebrafish and mouse MSH3-knockdown data show clear reduction in somatic expansion rate without overt MMR-deficiency phenotypes at partial knockdown.',
      open: 'Open questions: minimal knockdown threshold for slowing expansion vs. ceiling for genome-stability risk and microsatellite instability; allele- and tissue-selectivity (CSF delivery to striatum vs. systemic exposure); biomarker for on-target MMR engagement; and translational reliability of preclinical expansion-rate endpoints.',
      actions: [
        {{ label: 'Query corpus on MSH3 vs FAN1 vs PMS1', href: 'chat.html?q=Compare%20MSH3%2C%20FAN1%20and%20PMS1%20as%20HD%20therapeutic%20targets%3A%20genetic%20evidence%2C%20mechanism%2C%20modality%2C%20and%20safety%20windows.', icon: 'article', kind: 'primary' }},
        {{ label: 'Tracked HD targets', href: 'targets.html', icon: 'view_list', kind: 'secondary' }},
        {{ label: 'PubMed: MSH3 + HD', href: 'https://pubmed.ncbi.nlm.nih.gov/?term=MSH3+Huntington+disease', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'Landscape: DNA repair axis', href: 'landscape.html', icon: 'lightbulb', kind: 'secondary' }},
        {{ label: 'CT.gov: MMR / expansion-modulating', href: 'https://clinicaltrials.gov/search?term=MSH3+OR+FAN1+OR+PMS1+Huntington', icon: 'open_in_new', kind: 'external' }}
      ]
    }}
  }},
  biomarkers: {{
    kicker: 'Readout',
    title: 'Biomarkers (NfL and friends)',
    stage: 'How researchers measure progress',
    learner: {{
      funfact: 'The dashboard, not the engine',
      intro: 'Imagine driving a car with no speedometer. You would know you are moving, but not whether you are speeding up or slowing down. Biomarkers are the speedometers and warning lights of HD research. They help researchers tell, much sooner, whether a treatment is doing something real in the brain.',
      what: 'Simple measurements, like a blood test for a protein called NfL, that can hint at how the brain is doing without waiting years for outward changes.',
      why: 'They help researchers spot promising treatments faster, and they help avoid keeping people on something that is not actually helping.',
      evidence: 'Almost every HD trial now collects biomarkers like NfL or brain scans. They are not the final word on whether a treatment works, but they help researchers steer in the right direction.',
      open: 'Researchers are still working out which biomarkers really track what people feel and live, and which ones only look interesting on paper.',
      actions: [
        {{ label: 'See research on NfL and HD in simple terms', href: 'chat.html?q=What%20is%20NfL%20and%20why%20do%20HD%20researchers%20use%20it%3F%20Explain%20simply.', icon: 'article', kind: 'primary' }},
        {{ label: 'Latest research dashboard', href: 'research.html', icon: 'science', kind: 'secondary' }},
        {{ label: 'Fresh articles from PubMed', href: 'https://pubmed.ncbi.nlm.nih.gov/?term=Huntington+disease+biomarkers', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'Trials measuring biomarkers', href: 'https://clinicaltrials.gov/search?term=biomarker+Huntington', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'AI ideas around readouts', href: 'targets.html', icon: 'lightbulb', kind: 'secondary' }}
      ]
    }},
    patient: {{
      funfact: 'Why the first signs of a working treatment may not be how you feel',
      intro: 'When a new HD treatment is being tested, the first signs that it might be helping often appear in lab measurements, well before anyone feels different. That is what biomarkers are. They are part of why the HD community can have real, evidence-based hope even before symptoms change.',
      what: 'Measurements like a protein called NfL in blood or spinal fluid, brain scans, or digital tools that track movement and thinking. They give researchers early hints about brain health.',
      why: 'For families, biomarkers mean researchers can spot promising treatments sooner and stop pursuing the ones that are not actually helping, which means trials can ask the right questions faster.',
      evidence: 'Most modern HD trials now include biomarkers like NfL and brain imaging. Recent updates from programs like AMT-130 lean on these measurements alongside clinical scores.',
      open: 'Biomarkers are very useful, but they are not a guarantee. Researchers are still learning which ones best predict the things that matter to families, like staying independent for longer.',
      actions: [
        {{ label: 'Ask the chatbot about biomarkers and HD', href: 'chat.html?q=What%20do%20biomarkers%20like%20NfL%20mean%20for%20someone%20in%20an%20HD%20family%3F', icon: 'article', kind: 'primary' }},
        {{ label: 'Find recruiting HD trials', href: '#trials', icon: 'medical_services', kind: 'secondary' }},
        {{ label: 'HDSA: find help near you', href: 'https://hdsa.org/find-help/', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'HDBuzz news on trial readouts', href: 'https://en.hdbuzz.net', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'Latest research dashboard', href: 'research.html', icon: 'science', kind: 'secondary' }}
      ]
    }},
    researcher: {{
      funfact: 'NfL is now a near-default secondary endpoint in HD trials',
      intro: 'HD biomarker work has matured from exploratory to decision-grade in the last five years. Plasma and CSF NfL have become near-default secondary endpoints, mHTT in CSF persists as a target-engagement readout, volumetric MRI (caudate, putamen, white matter) remains the structural workhorse, and digital phenotyping is finally generating signals at premanifest stages (HD-CLARITY, HDClarity-DM, Roche / CHDI digital extensions).',
      what: 'Quantitative biological and behavioral readouts, including CSF and plasma NfL, CSF mHTT and total HTT, caudate / putamen MRI volumetrics, DTI white-matter integrity, FDG-PET, smartphone-derived motor and cognitive composites, and emerging YH2AX / MMR-engagement assays.',
      why: 'In a slow-progressing genetic disease with a multi-decade premanifest phase, fit-for-purpose biomarkers are the only practical path to trials that read out in years rather than decades, especially for premanifest enrichment, dose-finding, and surrogate-endpoint conversations with regulators.',
      evidence: 'AMT-130 long-term extensions report sustained NfL reduction in higher-dose cohorts alongside cUHDRS separation (uniQure 2026). HD-ISS staging (Tabrizi et al. 2022) and HD-YAS / HD-CLARITY data continue to validate NfL trajectory differences at HD-ISS Stage 1. mHTT in CSF remains the gold-standard target-engagement biomarker for HTT-lowering modalities.',
      open: 'Open questions: regulatory acceptance of NfL as a surrogate vs. supportive endpoint; biomarker development for expansion-modifying programs (CSF expansion-product readouts, MMR-engagement PD markers); harmonization of digital endpoints across sponsors; and how to handle biomarker-clinical decoupling, as seen historically with GENERATION HD1.',
      actions: [
        {{ label: 'Query corpus on HD biomarker landscape', href: 'chat.html?q=Summarize%20the%20HD%20biomarker%20landscape%3A%20NfL%2C%20mHTT%2C%20MRI%20volumetrics%2C%20digital%20phenotyping%2C%20and%20MMR-engagement%20markers%2C%20with%20regulatory%20status.', icon: 'article', kind: 'primary' }},
        {{ label: 'Latest PubMed scrape', href: 'research.html', icon: 'science', kind: 'secondary' }},
        {{ label: 'PubMed: HD biomarkers', href: 'https://pubmed.ncbi.nlm.nih.gov/?term=Huntington+disease+biomarkers', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'CT.gov: biomarker-driven HD trials', href: 'https://clinicaltrials.gov/search?term=biomarker+Huntington', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'AI repurposing hypotheses', href: 'targets.html', icon: 'lightbulb', kind: 'secondary' }}
      ]
    }}
  }}
}};

const PERSONA_DEFAULT = 'learner';
const PERSONA_STORAGE_KEY = 'hd-research-hub:persona';
const PERSONA_HINTS = {{
  learner: 'Plain language, no biology background assumed. We will swap in analogies and skip the jargon.',
  patient: 'Short, supportive, and focused on what this means for living with HD and where to find more help.',
  researcher: 'Full domain vocabulary, mechanism-level detail, and references to real programs and recent readouts.'
}};

const TOPIC_ACTION_STYLES = {{
  primary: 'inline-flex items-center gap-2 px-4 py-3 rounded-xl bg-amber-500 text-white text-sm font-semibold hover:bg-amber-600 transition-colors',
  secondary: 'inline-flex items-center gap-2 px-4 py-3 rounded-xl bg-white border border-stone-200 text-sm font-semibold text-stone-900 hover:border-amber-300 transition-colors',
  external: 'inline-flex items-center gap-2 px-4 py-3 rounded-xl bg-white border border-stone-200 text-sm font-semibold text-stone-900 hover:border-amber-300 transition-colors'
}};

const topicPanel = document.getElementById('topic-panel');
const topicNodes = Array.from(document.querySelectorAll('.topic-node'));
const personaButtons = Array.from(document.querySelectorAll('#persona-toggle .persona-btn'));
const personaInlineButtons = Array.from(document.querySelectorAll('#persona-inline .persona-inline-btn'));
const personaHint = document.getElementById('persona-hint');
const topicExtras = document.getElementById('topic-extras');
const topicReadMoreBtn = document.getElementById('topic-readmore');
const READMORE_OPEN_LABEL = 'Show less ↑';
const READMORE_CLOSED_LABEL = 'Read more →';

function setTopicExtrasOpen(isOpen) {{
  if (!topicExtras || !topicReadMoreBtn) return;
  topicExtras.classList.toggle('is-open', isOpen);
  topicExtras.setAttribute('aria-hidden', isOpen ? 'false' : 'true');
  topicReadMoreBtn.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
  topicReadMoreBtn.textContent = isOpen ? READMORE_OPEN_LABEL : READMORE_CLOSED_LABEL;
}}

function toggleTopicExtras() {{
  if (!topicExtras) return;
  setTopicExtrasOpen(!topicExtras.classList.contains('is-open'));
}}

if (topicReadMoreBtn) {{
  topicReadMoreBtn.addEventListener('click', toggleTopicExtras);
}}

function getStoredPersona() {{
  try {{
    const stored = window.localStorage.getItem(PERSONA_STORAGE_KEY);
    if (stored && PERSONA_HINTS[stored]) return stored;
  }} catch (_) {{ /* localStorage may be unavailable */ }}
  return PERSONA_DEFAULT;
}}

function storePersona(persona) {{
  try {{
    window.localStorage.setItem(PERSONA_STORAGE_KEY, persona);
  }} catch (_) {{ /* ignore */ }}
  // Notify the rest of the app (chat.html, the shared.js nav switcher) so
  // every page that cares about reading level can react in real time.
  try {{
    document.dispatchEvent(new CustomEvent('hd:persona-changed', {{
      detail: {{ persona: persona, source: 'topic-explorer' }}
    }}));
  }} catch (_) {{ /* ignore */ }}
}}

let activePersona = getStoredPersona();
let activeTopic = (topicPanel && topicPanel.dataset.topicKey) || 'htt-lowering';

function renderTopicActions(actions) {{
  const container = document.getElementById('topic-actions');
  if (!container) return;
  container.innerHTML = '';
  (actions || []).forEach((action) => {{
    const a = document.createElement('a');
    a.href = action.href;
    a.className = TOPIC_ACTION_STYLES[action.kind] || TOPIC_ACTION_STYLES.secondary;
    if (action.kind === 'external' || /^https?:/.test(action.href)) {{
      a.target = '_blank';
      a.rel = 'noopener noreferrer';
    }}
    const labelSpan = document.createElement('span');
    labelSpan.textContent = action.label;
    a.appendChild(labelSpan);
    const icon = document.createElement('span');
    icon.className = 'material-symbols-outlined text-sm';
    icon.textContent = action.icon || 'arrow_forward';
    a.appendChild(icon);
    container.appendChild(a);
  }});
}}

function renderTopic(topicKey, personaKey) {{
  const topic = HD_TOPIC_EXPLORER[topicKey];
  if (!topic || !topicPanel) return;
  const persona = (personaKey && topic[personaKey]) ? personaKey : (topic[activePersona] ? activePersona : 'learner');
  const variant = topic[persona] || topic.learner;
  activeTopic = topicKey;
  activePersona = persona;
  topicPanel.dataset.topicKey = topicKey;
  topicPanel.dataset.persona = persona;
  topicPanel.classList.add('is-swapping');
  window.setTimeout(() => {{
    document.getElementById('topic-title').textContent = topic.title;
    document.getElementById('topic-stage').textContent = topic.stage;
    document.getElementById('topic-funfact').textContent = variant.funfact;
    document.getElementById('topic-intro').textContent = variant.intro;
    document.getElementById('topic-what').textContent = variant.what;
    document.getElementById('topic-why').textContent = variant.why;
    document.getElementById('topic-evidence').textContent = variant.evidence;
    document.getElementById('topic-open').textContent = variant.open;
    renderTopicActions(variant.actions);
    topicNodes.forEach((node) => {{
      const isActive = node.dataset.topic === topicKey;
      node.classList.toggle('active', isActive);
      node.setAttribute('aria-pressed', isActive ? 'true' : 'false');
    }});
    topicPanel.classList.remove('is-swapping');
  }}, 110);
}}

function setPersona(persona, options) {{
  if (!PERSONA_HINTS[persona]) persona = PERSONA_DEFAULT;
  activePersona = persona;
  personaButtons.forEach((btn) => {{
    const isActive = btn.dataset.persona === persona;
    btn.classList.toggle('active', isActive);
    btn.setAttribute('aria-selected', isActive ? 'true' : 'false');
  }});
  personaInlineButtons.forEach((btn) => {{
    const isActive = btn.dataset.persona === persona;
    btn.classList.toggle('active', isActive);
    btn.setAttribute('aria-pressed', isActive ? 'true' : 'false');
  }});
  if (personaHint) personaHint.textContent = PERSONA_HINTS[persona];
  if (!options || options.persist !== false) storePersona(persona);
  renderTopic(activeTopic, persona);
}}

topicNodes.forEach((node) => {{
  node.addEventListener('click', () => {{
    // Session-only: reset the read-more collapse on every topic swap.
    setTopicExtrasOpen(false);
    renderTopic(node.dataset.topic, activePersona);
  }});
}});

personaButtons.forEach((btn) => {{
  btn.addEventListener('click', () => setPersona(btn.dataset.persona));
}});

personaInlineButtons.forEach((btn) => {{
  btn.addEventListener('click', () => setPersona(btn.dataset.persona));
}});

// External persona changes (e.g. from a sibling tab, or — once we navigate
// to a subpage and back — the shared.js nav switcher writing localStorage)
// should re-sync the topic explorer without re-storing (to avoid loops).
document.addEventListener('hd:persona-changed', (e) => {{
  const p = e && e.detail && e.detail.persona;
  if (!p || p === activePersona) return;
  if (e.detail && e.detail.source === 'topic-explorer') return; // self-fired
  setPersona(p, {{ persist: false }});
}});

// Initial render: honor stored persona, default topic.
setPersona(activePersona, {{ persist: false }});
</script>
<script src="shared.js"></script>
<style>
  /* Hide Google Translate banner/popup cruft */
  .goog-te-banner-frame {{ display: none !important; }}
  body {{ top: 0 !important; }}
  .goog-te-gadget {{ font-size: 0 !important; }}
  .goog-te-gadget .goog-te-combo {{ font-size: 13px !important; padding: 4px 8px; border: 1px solid #e5e7eb; border-radius: 8px; background: white; color: #374151; outline: none; cursor: pointer; }}
  .goog-te-gadget > span {{ display: none !important; }}
  .goog-te-gadget img {{ display: none !important; }}
  #google_translate_element {{ line-height: 0; }}
  body > .skiptranslate {{ display: none !important; }}
  body {{ top: 0 !important; position: static !important; }}
</style>
</body></html>'''

    with open(INDEX_FILE, "w") as f:
        f.write(html)
    print(f"Generated {INDEX_FILE}")

    build_hypotheses_page(hypotheses)


def deploy():
    """Git commit and push to trigger Vercel auto-deploy."""
    import subprocess
    os.chdir(ROOT)
    subprocess.run(["git", "add", "data/data.json", "index.html", "hypotheses.html"], check=True)

    # Check if there are changes
    result = subprocess.run(["git", "diff", "--cached", "--quiet"])
    if result.returncode == 0:
        print("No changes to deploy.")
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    subprocess.run(["git", "commit", "-m", f"Auto-update: fresh data from all sources ({now})"], check=True)
    subprocess.run(["git", "push"], check=True)
    print("Deployed to Vercel via git push.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Build HD Research Hub site from live data")
    parser.add_argument("--no-deploy", action="store_true", help="Skip git push")
    parser.add_argument("--refresh-data", action="store_true", help="Fetch fresh data before building the site")
    args = parser.parse_args()

    if args.refresh_data:
        from data_fetcher import run as fetch_data
        data = fetch_data()
    else:
        data = load_data()
    build_page(data)

    if not args.no_deploy:
        deploy()
