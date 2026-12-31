"""Build Site — regenerates index.html with fresh data from data.json.

Pulls real numbers from data.json (written by data_fetcher.py) and
injects them into the landing page. Publication happens through a reviewed PR.
"""

import json
import math
import os
import re
import subprocess
import sys
import tempfile
from html import escape
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from publications import canonical_publications, load_publications, superseded_publications, write_workspace
from data_fetcher import enrollment_blurb, trial_enrollment_summary
from hd_relevance import is_hd_paper

ROOT = Path(__file__).parent.parent
DATA_FILE = ROOT / "data" / "data.json"
HYPOTHESES_FILE = ROOT / "data" / "hypotheses_tracker.json"
INDEX_FILE = ROOT / "index.html"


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


def clip_words(value, limit):
    """Shorten to at most ``limit`` characters without splitting a word.

    Titles were being cut mid-word. Trim back to the last space inside the
    budget and mark the cut with an ellipsis, so a shortened title reads as
    shortened rather than as a typo.
    """
    raw = str(value or "").strip()
    if len(raw) <= limit:
        return raw
    cut = raw[:limit].rstrip()
    if " " in cut:
        cut = cut[:cut.rindex(" ")].rstrip()
    cut = cut.rstrip(",;:.-")
    return (cut + "...") if cut else raw[:limit].rstrip()


SOURCES = (
    ("papers", "PubMed", "https://pubmed.ncbi.nlm.nih.gov"),
    ("trials", "ClinicalTrials.gov", "https://clinicaltrials.gov"),
    ("hdbuzz", "HDBuzz", "https://en.hdbuzz.net"),
    ("targets", "Open Targets", "https://platform.opentargets.org"),
)


def _source_timestamp(value, naive=None, note=False):
    """Normalize known offsets without inventing a timezone for legacy data.

    The refresh writes datetime.now().isoformat(), so the stored stamps carry
    no offset at all. Repeating "(timezone not recorded)" after every one of
    nine stamps says the same thing nine times, so only the stamp asked to
    carry the note (``note=True``) prints it, and naive stamps are collected in
    the optional ``naive`` list so the caller can explain it once.
    """
    try:
        stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return "Unknown"
    if stamp.tzinfo is not None:
        return stamp.astimezone(timezone.utc).strftime("%B %d, %Y at %I:%M %p UTC")
    if naive is not None:
        naive.append(value)
    shown = stamp.strftime("%B %d, %Y at %I:%M %p")
    return f"{shown} (timezone not recorded)" if note else shown


def build_source_freshness(data):
    """Keep source success distinct from attempts and legacy snapshot dates."""
    statuses = data.get("source_status") or {}
    naive = []
    rows = []
    for key, label, url in SOURCES:
        status = statuses.get(key) if isinstance(statuses, dict) else None
        if isinstance(status, dict):
            result = {"ok": "Refresh succeeded", "error": "Refresh failed; cached data"}.get(
                status.get("status"), "Source freshness unknown"
            )
            detail = (
                f"{result}. Last successful refresh: "
                f"{_source_timestamp(status.get('last_updated'), naive)}. "
                f"Last attempt: {_source_timestamp(status.get('last_attempt'), naive)}."
            )
        else:
            detail = "Source freshness unknown; per-source refresh history not recorded."
        rows.append(
            f'<p><a href="{url}" target="_blank" rel="noopener noreferrer" '
            f'class="text-amber-700 underline">{label}</a>: {text(detail)}</p>'
        )
    snapshot = _source_timestamp(data.get("last_updated"), naive, note=True)
    caveat = (
        '<p>Where a time above carries no timezone, it is the local clock of the machine '
        'that ran the refresh.</p>' if naive else ""
    )
    return (
        '<div class="text-xs text-stone-600 mt-4 space-y-2">'
        f'<p>Snapshot recorded: {text(snapshot)}. Refreshes scheduled daily; source results below.</p>'
        + "".join(rows) + caveat + "</div>"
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
        "gene therapy": "rose", "biomarker": "blue", "drug repurposing": "orange",
        "somatic expansion": "red", "neuroinflammation": "pink", "autophagy": "green",
        "AI / ML": "amber", "clinical trial": "emerald", "protein structure": "indigo",
        "TDP-43": "amber",
    }

    cards = []
    for p in papers[:6]:
        journal = text(clip_words(p.get("journal", ""), 40))
        date = text(p.get("pub_date", ""))
        title = text(clip_words(p.get("title", ""), 100))
        url = sanitize_url(p.get("url", "#"))
        abstract = text(clip_words(p.get("abstract", ""), 200))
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
        <div class="text-xs text-amber-700 font-bold uppercase mb-2">{date} · {journal}</div>
        {tags_html}
        <h3 class="text-base font-bold text-stone-900 mb-2">{title}</h3>
        <p class="text-stone-600 text-sm line-clamp-3">{abstract}</p>
        <a href="{url}" target="_blank" rel="noopener noreferrer" class="text-amber-700 text-sm font-medium mt-2 inline-flex items-center gap-1">PubMed <span class="material-symbols-outlined text-sm">open_in_new</span></a>
      </div>''')
    return "\n".join(cards)


def build_trials_html(trials):
    """Build HTML rows for every tracked trial, including the enrollment field."""
    if not trials:
        return ""
    rows = []
    for t in trials:
        phase = text(t.get("phase", "N/A"))
        status = t.get("status", "")
        status_color = "green" if status == "RECRUITING" else "amber" if "ACTIVE" in status else "gray"
        status_label = text(status.replace("_", " ").title())
        intervention = text(clip_words(t.get("intervention", ""), 40))
        title = text(clip_words(t.get("title", ""), 50))
        sponsor = text(clip_words(t.get("sponsor", ""), 25))
        nct_id = text(t.get("nct_id", ""))
        url = sanitize_url(t.get("url", "#"))
        try:
            enrollment = f"{int(t.get('enrollment') or 0):,}"
        except (TypeError, ValueError):
            enrollment = "0"
        kind = text(str(t.get("enrollment_type") or "not recorded").replace("_", " ").title())
        rows.append(f'''
          <tr class="hover:bg-amber-50/50 transition-colors">
            <td class="py-3 px-6 font-bold text-stone-900"><a href="{url}" target="_blank" rel="noopener noreferrer" class="hover:text-amber-700">{nct_id}</a></td>
            <td class="py-3 px-6 text-stone-800 text-sm">{title}</td>
            <td class="py-3 px-6 text-stone-800 text-sm">{sponsor}</td>
            <td class="py-3 px-6"><span class="px-2 py-1 bg-amber-100 text-amber-800 rounded-md text-xs font-medium">{phase}</span></td>
            <td class="py-3 px-6"><span class="px-2 py-1 bg-{status_color}-100 text-{status_color}-700 rounded-md text-xs font-medium">{status_label}</span></td>
            <td class="py-3 px-6 text-stone-700 text-sm">{enrollment}</td>
            <td class="py-3 px-6 text-stone-700 text-sm">{kind}</td>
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
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt.astimezone(timezone.utc).replace(tzinfo=None) if dt.tzinfo else dt
    except ValueError:
        pass
    try:
        dt = parsedate_to_datetime(s)
        return dt.astimezone(timezone.utc).replace(tzinfo=None) if dt and dt.tzinfo else dt or datetime.min
    except Exception:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%Y %b", "%Y %B", "%Y"):
        try:
            return datetime.strptime(s, fmt)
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

    def latest_score(hypothesis):
        scores = hypothesis.get("scores") or []
        value = scores[-1] if isinstance(scores, list) and scores else None
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value) or not 0 <= value <= 100):
            return None
        return value

    def sort_key(hypothesis):
        score = latest_score(hypothesis)
        return (score if score is not None else -1,
                hypothesis.get("dates", [""])[-1] if hypothesis.get("dates") else "")

    cards = []
    ranked = sorted(
        hypotheses,
        key=sort_key,
        reverse=True,
    )

    for h in ranked[:6]:
        score = latest_score(h)
        score_label = f"{score}/100" if score is not None else "Not scored"
        status_key = h.get("status", "exploring")
        color, status_label = status_styles.get(status_key, ("stone", text(status_key.replace("_", " ").title())))
        drug = text(h.get("drug", "Unknown"))
        target = text(h.get("target", ""))
        rationale = text(h.get("rationale", "")[:220])
        def cited_count(entries):
            return sum(isinstance(e, dict)
                       and str(e.get("pmid", "")).isascii() and str(e.get("pmid", "")).isdigit()
                       and 4 <= len(str(e.get("pmid", ""))) <= 9
                       and isinstance(e.get("finding"), str) and bool(e["finding"].strip())
                       for e in entries)

        evidence_for = cited_count(h.get("evidence_for", []))
        evidence_against = cited_count(h.get("evidence_against", []))
        unverified = (len(h.get("evidence_for", [])) + len(h.get("evidence_against", []))
                      - evidence_for - evidence_against)
        updated = ""
        if h.get("dates"):
            updated = text(str(h["dates"][-1])[:10])
        source_links = " ".join(
            f'<a href="https://pubmed.ncbi.nlm.nih.gov/{pmid}/" target="_blank" rel="noopener noreferrer" '
            f'class="text-amber-700 underline inline-flex items-center gap-0.5">PMID {pmid}'
            f'<span class="material-symbols-outlined text-xs">open_in_new</span></a>'
            for pmid in _hypothesis_pmids(h)[:3]
        )

        cards.append(f'''
      <div class="border border-{color}-200 bg-{color}-50/30 rounded-xl p-5 hover:shadow-md transition-shadow">
        <div class="flex items-center justify-between mb-3 gap-3">
          <span class="text-lg font-bold text-stone-900">{drug}</span>
          <span class="px-2 py-0.5 bg-{color}-100 text-{color}-700 rounded text-xs font-medium">{status_label}</span>
        </div>
        <div class="text-sm text-stone-800 font-medium mb-2">Target: {target}</div>
        <p class="text-sm text-stone-700">{rationale}</p>
        <div class="mt-3 flex flex-wrap gap-x-4 gap-y-1 text-xs text-stone-600">
          <span>Latest score: {score_label}</span>
          <span>Cited support: {evidence_for}</span>
          <span>Cited concerns: {evidence_against}</span>
          {f"<span>Unverified notes: {unverified}</span>" if unverified else ""}
          {f"<span>Updated: {updated}</span>" if updated else ""}
        </div>
        {f'<div class="mt-2 text-xs text-stone-600">Sources: {source_links}</div>' if source_links else ""}
      </div>''')
    return "\n".join(cards)


def _hypothesis_pmids(h):
    """PubMed IDs behind a hypothesis: source_pmids first, then any PMID cited in its evidence text."""
    pmids = []
    for value in h.get("source_pmids") or []:
        value = str(value).strip()
        if value.isdigit() and value not in pmids:
            pmids.append(value)
    if not pmids:
        cited = json.dumps([h.get("rationale", ""), h.get("evidence_for", []), h.get("evidence_against", [])])
        for value in re.findall(r"PMID[:\s#]*(\d{7,8})", cited):
            if value not in pmids:
                pmids.append(value)
    return pmids


def _activity_datetime(value):
    """Normalize activity to UTC; legacy naive activity uses UTC by convention."""
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc)
    stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.astimezone(timezone.utc)


def _activity_stamp(iso_or_ts):
    """Absolute UTC label, e.g. 'Nov 8, 15:06 UTC'.

    The page is static, so a build-time 'today' or 'yesterday' turns false
    the next day. An absolute date stays true.
    """
    try:
        dt = _activity_datetime(iso_or_ts)
    except Exception:
        return text(str(iso_or_ts))
    return dt.strftime("%b %-d, %H:%M UTC")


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

    # Cap length so cards stay tidy, on a word boundary
    if headline:
        headline = clip_words(headline, 260)
    result["headline"] = headline
    return result


def _experiment_publication_date(md_path):
    """Read the recorded date; checkout time is not a publication event."""
    recorded = _parse_experiment_report(md_path)["date"]
    for date_format in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(recorded, date_format)
        except ValueError:
            continue
    return None


def published_experiments():
    """The same explicitly published records drive every public experiment view."""
    return [row for row in load_publications(ROOT) if row["status"] == "published"]


def experiment_count():
    """Experiments that ran (or are finished design studies). Blocked write-ups are counted apart."""
    return len({row["number"] for row in published_experiments() if row.get("run_state") != "blocked"})


def blocked_experiment_count():
    """Numbers whose only published record is still blocked. A later completed version clears it."""
    rows = published_experiments()
    done = {row["number"] for row in rows if row.get("run_state") != "blocked"}
    return len({row["number"] for row in rows if row.get("run_state") == "blocked"} - done)


def blocked_experiment_note():
    count = blocked_experiment_count()
    if not count:
        return ""
    return (f'      <p class="text-sm text-stone-600 mt-2">{count} more scripts are written but have not '
            'run yet. Their pages say so.</p>\n')


def lineage_origin(exp, by_id):
    """Walk supersedes links back to the first published run of this number."""
    seen = set()
    current = exp
    while isinstance(current.get("supersedes"), str) and current["supersedes"] not in seen:
        seen.add(current.get("id"))
        parent = by_id.get(current["supersedes"])
        if not parent:
            break
        current = parent
    return current


def _clean_card_title(title):
    """Keep card titles free of em dashes."""
    return str(title or "").replace(" — ", ": ").replace("—", ": ")


def build_experiments_html(publications=None):
    """Feature the latest complete version of each experiment lineage.

    Unrun / blocked write-ups stay in the research workspace audit trail and
    are hidden from home cards by rule.
    """
    cards = []
    source = published_experiments() if publications is None else publications
    by_id = {row.get("id"): row for row in source if isinstance(row, dict)}
    records = [
        row for row in canonical_publications(source)
        if row.get("run_state") != "blocked" and (row.get("model") or "").strip().lower() != "not run"
    ]
    for exp in records:
        date_display = datetime.fromisoformat(exp["published_date"]).strftime("%b %d, %Y")
        origin = lineage_origin(exp, by_id)
        origin_date = datetime.fromisoformat(origin["published_date"]).strftime("%b %d, %Y")
        this_model = exp.get("model") or "model not recorded"
        # A lineage can start with a write-up that was never run. Saying
        # "first run <date> · not run" of such a record contradicts itself, so
        # date the write-up and date the first run that actually produced output.
        origin_never_ran = (
            origin.get("run_state") == "blocked"
            or (origin.get("model") or "").strip().lower() == "not run"
        )
        if origin.get("id") == exp.get("id"):
            first = f"First run {origin_date} · {this_model}"
        elif origin_never_ran:
            first = (f"Written {origin_date}, blocked before it ran · "
                     f"first completed run {date_display} · {this_model}")
        else:
            first = (f"First run {origin_date} · {origin.get('model') or 'model not recorded'}"
                     f" · this version {date_display} · {this_model}")
        title_clean = _clean_card_title(exp["title"])
        cards.append(
            f'''      <a href="research.html?experiment={escape(exp["id"], quote=True)}" class="block bg-white border border-stone-200 rounded-lg p-5 hover:border-amber-500 transition-colors">
        <div class="flex items-center justify-between mb-3 text-xs text-stone-600">
          <span>{escape(exp["id"])}</span><span>{escape(date_display)}</span>
        </div>
        <h3 class="text-lg font-bold text-stone-900 mb-2 leading-snug">{escape(title_clean)}</h3>
        <p class="text-sm text-stone-700 leading-relaxed mb-4">{escape(exp["summary"])}</p>
        <div class="flex flex-wrap justify-between gap-2 pt-3 border-t border-stone-200 text-xs">
          <span class="text-stone-600">{escape(first)}</span>
          <span class="text-amber-800 font-semibold inline-flex items-center gap-1">View study <span class="material-symbols-outlined text-sm">arrow_forward</span></span>
        </div>
      </a>'''
        )
    return "\n\n".join(cards)


def build_superseded_html(publications=None):
    """Audit-trail links for versions that are no longer canonical."""
    records = superseded_publications(published_experiments() if publications is None else publications)
    if not records:
        return ""
    items = []
    for row in records:
        successor = text(row.get("superseded_by") or "a later version")
        items.append(
            f'<li><a href="research.html?experiment={escape(row["id"], quote=True)}" '
            f'class="text-amber-800 underline">{escape(row["id"])}</a> '
            f'{escape(row["title"])}. Superseded by {successor}.</li>'
        )
    return (
        '<div class="mt-8 text-sm text-stone-600"><p class="font-semibold text-stone-800 mb-2">'
        'Superseded runs (kept for the audit trail, not featured)</p><ul class="space-y-1">'
        + "".join(items) + "</ul></div>"
    )


# Ended or already-tested ideas are not active work. A denylist, so statuses
# the refiner adds ("promising", "unlikely") still count.
INACTIVE_HYPOTHESIS_STATUSES = {"deprioritized", "terminated", "known_tested"}


def build_live_activity(data):
    """Build the 'Live activity' section: top-line, event cards, status pills.

    Reads:
      data/data.json (last_updated, stats)
      data/pipeline_log.json (latest deep run)
      data/hypotheses_tracker.json (last_run, total)
      data/experiment_*_report.md (publication date + filename)
      git log (recent auto/data-refresh commits)
    """
    data_dir = ROOT / "data"

    # Top-line numbers — from data.json with sensible fallbacks
    stats = data.get("stats", {}) or {}
    last_updated = data.get("last_updated", "")
    papers_count = stats.get("papers_count") or len(data.get("papers", []) or [])
    trials_count = trial_enrollment_summary(data.get("trials")).get("studies") or 0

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
            run_dt = _activity_datetime(ts)
        except Exception:
            run_dt = _activity_datetime((data_dir / "pipeline_log.json").stat().st_mtime)
        results = last_run.get("results", {}) or {}
        ok_count = sum(1 for v in results.values() if v == "ok")
        agent_count = len(results)
        mode = last_run.get("mode")
        new_papers = last_run.get("new_papers_found", 0)
        if new_papers:
            title = f"Paper scout cataloged {new_papers} new paper{'' if new_papers == 1 else 's'}"
            if mode == "discover_only":
                title += " (not analyzed; no LLM)"
            else:
                title = f"Paper scout ingested {new_papers} papers"
            events.append((run_dt, "menu_book", title, "paper_scout"))
        # A PubMed catalog pass is not the multi-agent edge pipeline.
        if mode != "discover_only":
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
                    f"Paper analyzer analyzed {papers_analyzed} new papers",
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
    pp_items = [p for p in (preprints_data.get("preprints") or {}).values()
                if is_hd_paper(p.get("title"), p.get("abstract"))]
    pp_total = len(pp_items)
    if pp_last_run and pp_total:
        try:
            pp_dt = _activity_datetime(pp_last_run)
        except Exception:
            pp_dt = _activity_datetime((data_dir / "preprints.json").stat().st_mtime)
        # Count per server for the chip text
        by_server = {}
        for p in pp_items:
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
            hyp_dt = _activity_datetime(hyp_last_run)
        except Exception:
            hyp_dt = _activity_datetime((data_dir / "hypotheses_tracker.json").stat().st_mtime)
        events.append((
            hyp_dt,
            "biotech",
            f"Hypothesis refiner reviewed {len(hyp_list)} drug ideas",
            "hypothesis_refiner",
        ))

    # Publication is explicit: saved draft reports cannot create public activity.
    publications = sorted(published_experiments(), key=lambda row: (row["published_date"], row["id"]), reverse=True)
    all_exp_numbers = {row["number"] for row in publications}
    carded_numbers = set()
    for publication in publications:
        num = publication["number"]
        if num in carded_numbers or len(carded_numbers) >= 3:
            continue
        carded_numbers.add(num)
        events.append((
            _activity_datetime(publication["published_date"]),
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
                git_dt = _activity_datetime(iso_dt)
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

    # Without Git history, only the recorded refresh timestamp is evidence.
    if not any(e[3] == "data_fetcher" for e in events):
        try:
            df_dt = _activity_datetime(last_updated)
            events.append((
                df_dt,
                "cloud_sync",
                "Daily data refreshed",
                "data_fetcher",
            ))
        except Exception:
            pass

    # Sort newest first, dedupe by title, cap at 7.
    # All activity timestamps are UTC-aware, preserving their actual order.
    events.sort(key=lambda e: e[0], reverse=True)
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
        rel = _activity_stamp(dt)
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
        citems = [p for p in citems if is_hd_paper(p.get("title"), p.get("abstract"))]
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
        ppitems = [p for p in ppitems if is_hd_paper(p.get("title"), p.get("abstract"))]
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
            <a href="{sanitize_url(url)}" target="_blank" rel="noopener noreferrer" class="text-[14px] font-semibold text-stone-900 leading-snug hover:text-amber-700 transition-colors">{text(title)}</a>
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

    # The last run's outcome takes precedence over its recency.
    edge_dt = None
    edge_results = {}
    if isinstance(pipeline, list) and pipeline:
        try:
            edge_dt = _activity_datetime(pipeline[-1].get("timestamp", ""))
        except Exception:
            edge_dt = None
        edge_results = pipeline[-1].get("results") or {}
    edge_mode = None
    if isinstance(pipeline, list) and pipeline:
        edge_mode = pipeline[-1].get("mode")
    if isinstance(edge_results, dict) and "failed" in edge_results.values():
        edge_color = "red" if all(v == "failed" for v in edge_results.values()) else "amber"
        edge_label = "failed" if edge_color == "red" else "partial"
    elif edge_dt and (datetime.now(timezone.utc) - edge_dt).days <= 7 and edge_mode != "discover_only" and edge_results:
        edge_color, edge_label = "green", "running"
    elif edge_dt and edge_mode == "discover_only":
        edge_color, edge_label = "amber", "catalog only"
    elif edge_dt:
        edge_color, edge_label = "amber", "runs weekly"
    else:
        edge_color, edge_label = "amber", "paused"

    exp_count = len({row["number"] for row in publications if row.get("run_state") != "blocked"})
    # Active hypotheses: non-deprioritized. The drug ideas page counts every
    # tracked entry, so name both numbers here rather than leave two different
    # totals on two pages looking like a contradiction.
    active_hyp = sum(1 for h in hyp_list if h.get("status") not in INACTIVE_HYPOTHESIS_STATUSES)
    hyp_value = f"{active_hyp} of {len(hyp_list)} tracked"

    pills = [
        ("Daily refresh", daily_color, daily_label),
        ("Edge pipeline", edge_color, edge_label),
        ("Experiments run", "green", str(exp_count)),
        ("Active hypotheses", "green" if active_hyp else "amber", hyp_value),
    ]
    pill_palette = {
        "green": ("#16a34a", "#dcfce7", "#166534"),
        "amber": ("#d97706", "#fef3c7", "#92400e"),
        "red": ("#dc2626", "#fee2e2", "#991b1b"),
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


def build_data_asof(last_updated):
    """Snapshot date for the hero, plus a stale notice computed in the browser.

    The page is static. Only the reader's clock can tell how old the data is
    when they read it, so the age check runs client-side.
    """
    try:
        dt = _activity_datetime(last_updated)
    except Exception:
        return ""
    iso = dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    label = dt.strftime("%b %-d, %Y")
    return (
        f'<p id="data-asof" data-updated="{iso}" class="text-xs font-semibold text-white/90">'
        f'Trial and paper data as of <time datetime="{iso}">{label}</time>.'
        '<span id="data-stale" style="display:none" class="mt-1.5 max-w-md mx-auto rounded-xl bg-amber-300 px-3 py-1 text-stone-900"></span></p>'
        '<script>(function(){var p=document.getElementById("data-asof");if(!p)return;'
        'var d=Math.floor((Date.now()-Date.parse(p.dataset.updated))/864e5);'
        'if(d>2){var s=document.getElementById("data-stale");'
        's.textContent="This data is "+d+" days old. Check ClinicalTrials.gov for current status.";'
        's.style.display="block";}})();</script>'
    )


def build_page(data):
    """Generate the full index.html from data."""
    stats = data.get("stats", {})
    papers = data.get("papers", [])
    trials = data.get("trials", [])
    hdbuzz = data.get("hdbuzz", [])
    targets = data.get("targets", [])
    enrollment_summary = trial_enrollment_summary(trials)
    enrollment_line = enrollment_blurb(enrollment_summary)
    hypotheses = load_hypotheses()
    live_activity_html = build_live_activity(data)
    data_asof_html = build_data_asof(data.get("last_updated"))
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
        <button type="button" data-pick-persona="learner" class="persona-pick-card group flex flex-col items-start w-full bg-white border border-amber-200 rounded-3xl p-6 text-left transition-all hover:bg-amber-50 hover:border-amber-300 hover:-translate-y-0.5 focus-visible:outline-2 focus-visible:outline-amber-500">
          <div class="text-3xl mb-3" translate="no" aria-hidden="true">🌱</div>
          <div class="text-lg font-bold text-stone-900 mb-1">Just learning</div>
          <p class="text-sm text-stone-600 leading-relaxed">Curious about HD. Want the basics in plain language.</p>
        </button>

        <button type="button" data-pick-persona="patient" class="persona-pick-card group flex flex-col items-start w-full bg-white border border-amber-200 rounded-3xl p-6 text-left transition-all hover:bg-amber-50 hover:border-amber-300 hover:-translate-y-0.5 focus-visible:outline-2 focus-visible:outline-amber-500">
          <div class="text-3xl mb-3" translate="no" aria-hidden="true">💙</div>
          <div class="text-lg font-bold text-stone-900 mb-1">Patient or caregiver</div>
          <p class="text-sm text-stone-600 leading-relaxed">Navigating HD up close. Looking for trials, support, what is actually progressing.</p>
        </button>

        <button type="button" data-pick-persona="researcher" class="persona-pick-card group flex flex-col items-start w-full bg-white border border-amber-200 rounded-3xl p-6 text-left transition-all hover:bg-amber-50 hover:border-amber-300 hover:-translate-y-0.5 focus-visible:outline-2 focus-visible:outline-amber-500">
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
            f'<div class="border border-stone-200 rounded-lg p-3 hover:border-amber-300 transition-colors"><span class="font-bold text-stone-900">{text(t.get("symbol", ""))}</span><div class="text-xs text-stone-600 mt-1">{text(clip_words(t.get("name", ""), 35))}</div><div class="text-xs text-amber-700 font-medium mt-1">Score: {text(t.get("score", 0))}</div></div>'
            for t in targets[:16]
        )

    html = f'''<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8"/>
<meta content="width=device-width, initial-scale=1.0" name="viewport"/>
<title>HD Research Hub: AI-Powered Huntington's Disease Research</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg"/>
<meta name="description" content="Open-source AI research dashboard exploring how data science and machine learning can accelerate Huntington's Disease drug discovery."/>
<link rel="canonical" href="https://hdresearch.xyz/"/>
<!-- Open Graph / social sharing -->
<meta property="og:type" content="website"/>
<meta property="og:site_name" content="HD Research Hub"/>
<meta property="og:title" content="HD Research Hub: AI-Powered Huntington's Disease Research"/>
<meta property="og:description" content="Chat with the actual research papers, explore scored drug hypotheses grounded in real clinical trials, and read open reproducible experiments. Educational, not medical advice."/>
<meta property="og:url" content="https://hdresearch.xyz/"/>
<meta property="og:image" content="https://hdresearch.xyz/og-image.svg"/>
<meta name="twitter:card" content="summary_large_image"/>
<meta name="twitter:title" content="HD Research Hub: AI for Huntington's Disease research"/>
<meta name="twitter:description" content="Chat with real HD papers, scored drug hypotheses grounded in clinical trials, open experiments. Educational, not medical advice."/>
<meta name="twitter:image" content="https://hdresearch.xyz/og-image.svg"/>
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
    <div class="flex items-center gap-2 md:gap-5 lg:gap-7 min-w-0">
      <span class="text-xl md:text-2xl font-bold tracking-tighter text-amber-700 truncate">HD Research Hub</span>
      <button type="button" data-mobile-nav-toggle class="md:hidden w-11 h-11 flex items-center justify-center rounded-lg hover:bg-amber-100/60" aria-controls="mobile-nav" aria-expanded="false" aria-label="Open menu">
        <span class="material-symbols-outlined">menu</span>
      </button>
      <div id="mobile-nav" class="mobile-menu hidden md:flex items-center gap-3 lg:gap-5 text-sm font-medium whitespace-nowrap">
        <a href="#pillars" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Start Here</a>
        <a href="#trials" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Trials</a>
        <a href="research.html" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Experiments</a>
        <a href="hypotheses.html" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Drug ideas</a>
        <a href="programmes.html" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Programmes</a>
        <a href="claims.html" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Claim tree</a>
        <a href="accuracy.html" class="text-stone-800 hover:text-amber-700 transition-colors py-2">Accuracy</a>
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
      <a href="start.html" class="inline-flex items-center gap-2 rounded-full border border-white bg-white px-3 py-1.5 text-[11px] font-semibold text-stone-900 transition-all hover:bg-stone-100">
        New to Huntington's? Read the hub in this order
      </a>
      <a href="map.html" class="inline-flex items-center gap-2 rounded-full border border-white bg-white px-3 py-1.5 text-[11px] font-semibold text-stone-900 transition-all hover:bg-stone-100">
        See the whole hub on one page
      </a>
      <a href="#news" class="inline-flex items-center gap-2 rounded-full border border-white/25 bg-black/15 px-3 py-1.5 text-[11px] font-semibold text-white/95 backdrop-blur-sm transition-all hover:bg-black/25">
        <span style="color:#fcd9a8">Latest</span>
        HDBuzz + paper updates
      </a>
      <a href="#trials" class="inline-flex items-center gap-2 rounded-full border border-white/25 bg-black/15 px-3 py-1.5 text-[11px] font-semibold text-white/95 backdrop-blur-sm transition-all hover:bg-black/25">
        <span class="text-green-300">Trials</span>
        {enrollment_summary['studies']} active, {enrollment_summary['recruiting']} recruiting
      </a>
      <a href="chat.html?q=What%20is%20new%20with%20AMT-130%2C%20votoplam%2C%20and%20other%20HD%20programs%20right%20now%3F" class="inline-flex items-center gap-2 rounded-full border border-white/25 bg-black/15 px-3 py-1.5 text-[11px] font-semibold text-white/95 backdrop-blur-sm transition-all hover:bg-black/25">
        <span class="text-blue-300">Programs</span>
        AMT-130, votoplam, SKY-0515
      </a>
    </div>
    {data_asof_html}
    <p class="text-xs text-white/85 max-w-xl mx-auto">We are data scientists, not doctors. This is a research and education tool. For care decisions, please reach out to <a href="https://hdsa.org" target="_blank" rel="noopener noreferrer" class="underline">HDSA</a>, <a href="https://en.hdbuzz.net" target="_blank" rel="noopener noreferrer" class="underline">HDBuzz</a>, <a href="https://www.hdyo.org" target="_blank" rel="noopener noreferrer" class="underline">HDYO</a>, or your own neurologist.</p>
  </div>
</section>
<!-- Quick start -->
<section class="px-4 md:px-8 mt-8 md:mt-10 mb-8">
  <div class="max-w-6xl mx-auto">
    <div class="rounded-3xl border border-amber-200 bg-white/95 shadow-sm p-4 md:p-5">
      <div class="flex flex-col lg:flex-row lg:items-center gap-4 lg:gap-6">
        <div class="lg:w-64 shrink-0">
          <div class="text-sm font-semibold text-amber-800 mb-1">Start in 30 seconds</div>
          <p class="text-sm text-stone-600">Pick the fastest path into the site, depending on what you need right now.</p>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-3 flex-1">
          <a href="#news" class="rounded-2xl border border-stone-200 bg-[#fdf9e9] p-4 transition-all hover:border-amber-300 hover:-translate-y-0.5">
            <div class="text-sm font-semibold text-orange-700 mb-1">Need the latest</div>
            <div class="text-base font-bold text-stone-900 mb-1">See what changed this week</div>
            <p class="text-sm text-stone-600">Jump straight to the newest HD news, trial updates, and papers.</p>
          </a>
          <a href="#trials" class="rounded-2xl border border-stone-200 bg-[#fdf9e9] p-4 transition-all hover:border-amber-300 hover:-translate-y-0.5">
            <div class="text-sm font-semibold text-green-700 mb-1">Need options</div>
            <div class="text-base font-bold text-stone-900 mb-1">Browse active clinical trials</div>
            <p class="text-sm text-stone-600">See what is recruiting now and which programs are moving.</p>
          </a>
          <a href="chat.html?q=What%20are%20the%20three%20biggest%20things%20happening%20in%20Huntington%27s%20disease%20research%20right%20now%3F" class="rounded-2xl border border-stone-200 bg-[#fdf9e9] p-4 transition-all hover:border-amber-300 hover:-translate-y-0.5">
            <div class="text-sm font-semibold text-blue-700 mb-1">Need clarity</div>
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
      <h2 class="text-3xl md:text-4xl font-bold text-stone-900">{experiment_count()} experiments run. Methods, findings and limitations.</h2>
{blocked_experiment_note()}      <p class="text-stone-700 mt-3 max-w-3xl mx-auto">Every tracked effort is an experiment: a hypothesis, a method, a result, and a published log. The cards below are the latest complete version of each one. Older runs stay in the audit trail and are marked superseded.</p>
    </div>
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 md:gap-5">
{build_experiments_html()}
    </div>
{build_superseded_html()}
    <div class="text-center mt-8">
      <a href="research.html" class="inline-flex items-center gap-2 px-5 py-2.5 bg-amber-700 text-white rounded-lg text-sm font-semibold hover:bg-amber-800 transition-colors">
        Browse experiments <span class="material-symbols-outlined text-sm">arrow_forward</span>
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
          <div class="text-xs font-bold uppercase tracking-[0.2em] text-amber-700 mb-3">Therapeutic strategy</div>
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
          <h3 class="text-xl font-bold text-stone-900 mb-2">Biomarkers: tests that show nerve damage (such as NfL)</h3>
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
              <p id="topic-evidence" class="text-[15px] text-stone-800 leading-relaxed">One gene therapy program, AMT-130, has gone furthest. uniQure filed it with the US Food and Drug Administration on 2 September 2026, the FDA accepted that filing with Priority Review, and the target decision date is 1 May 2027. A few other programs are right behind it.</p>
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
        <div class="text-2xl md:text-3xl font-extrabold text-green-600">{enrollment_summary['studies']}</div>
        <div class="text-xs text-stone-700 font-medium mt-1">Active Trials</div>
      </div>
      <div class="stat-card bg-white rounded-xl p-5 shadow-sm border border-orange-100">
        <div class="text-2xl md:text-3xl font-extrabold text-orange-500">{enrollment_summary['recruiting']}</div>
        <div class="text-xs text-stone-700 font-medium mt-1">Recruiting Now</div>
      </div>
      <div class="stat-card bg-white rounded-xl p-5 shadow-sm border border-rose-200">
        <div class="text-2xl md:text-3xl font-extrabold text-rose-700">{len(targets)}</div>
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

<!-- Selected Papers -->
<section id="papers" class="py-16 px-4 md:px-8">
  <div class="max-w-5xl mx-auto">
    <div class="flex flex-col md:flex-row md:items-end justify-between mb-8 gap-2">
      <div>
        <div class="text-sm font-bold text-amber-700 uppercase tracking-wider mb-1">From PubMed</div>
        <h2 class="text-2xl md:text-3xl font-bold text-stone-900">Selected Research Papers</h2>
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
        <p class="text-stone-700 text-sm mt-1">{enrollment_line}</p>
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
            <th class="py-3 px-4 md:px-6 text-xs font-bold uppercase tracking-wider text-stone-700">Enrollment</th>
            <th class="py-3 px-4 md:px-6 text-xs font-bold uppercase tracking-wider text-stone-700">Enrollment type</th>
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
              <p class="text-xs text-stone-700 mb-2">Want to learn how AI applies to drug discovery? Read our <a href="experiment-1.html" class="text-amber-700 underline">experiment reports</a>. We show every step, what worked, and what didn't. No PhD required to follow along.</p>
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
        <p class="text-sm text-stone-700">Huntington's Disease Youth Organization. Resources specifically for young people affected by HD: teens, young adults, and young families.</p>
      </a>
      <a href="https://www.enroll-hd.org" target="_blank" class="bg-white border border-stone-200 rounded-xl p-6 hover:shadow-md hover:border-amber-300 transition-all group">
        <div class="text-lg font-bold text-stone-900 mb-1 group-hover:text-amber-700">Enroll-HD</div>
        <div class="text-xs text-rose-700 font-medium mb-2">Join Research</div>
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
      <a href="https://chdifoundation.org" target="_blank" rel="noopener noreferrer" class="bg-white border border-stone-200 rounded-xl p-6 hover:shadow-md hover:border-amber-300 transition-all group">
        <div class="text-lg font-bold text-stone-900 mb-1 group-hover:text-amber-700">CHDI Foundation</div>
        <div class="text-xs text-indigo-600 font-medium mb-2">Research Funding + Coordination</div>
        <p class="text-sm text-stone-700">A nonprofit biomedical research organization dedicated to funding and coordinating HD drug discovery. HDSA and CHDI fund much of the HD drug discovery pipeline.</p>
      </a>
      <a href="https://www.hdfoundation.org" target="_blank" rel="noopener noreferrer" class="bg-white border border-stone-200 rounded-xl p-6 hover:shadow-md hover:border-amber-300 transition-all group">
        <div class="text-lg font-bold text-stone-900 mb-1 group-hover:text-amber-700">Hereditary Disease Foundation</div>
        <div class="text-xs text-pink-600 font-medium mb-2">Research Funding</div>
        <p class="text-sm text-stone-700">Funded the collaborative work that found the HD gene in 1993. Continues to fund early-stage HD research grants and fellowships worldwide.</p>
      </a>
      <a href="https://huntingtonstudygroup.org" target="_blank" rel="noopener noreferrer" class="bg-white border border-stone-200 rounded-xl p-6 hover:shadow-md hover:border-amber-300 transition-all group">
        <div class="text-lg font-bold text-stone-900 mb-1 group-hover:text-amber-700">Huntington Study Group</div>
        <div class="text-xs text-amber-700 font-medium mb-2">Clinical Trial Network</div>
        <p class="text-sm text-stone-700">A network of clinician-scientists across North America who design and run HD clinical trials. Many trials tracked on this site run through HSG sites.</p>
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
        <p class="text-sm text-stone-700 mb-3">{enrollment_summary['recruiting']} HD studies are recruiting now. Some test treatments; others only collect samples or data. Ask your neurologist or HDSA which ones fit your situation.</p>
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
      <div class="border border-rose-200 bg-rose-50/30 rounded-2xl p-6">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-rose-500 rounded-xl flex items-center justify-center">
            <span class="material-symbols-outlined text-white text-xl">favorite</span>
          </div>
          <h3 class="text-lg font-bold text-stone-900">Donate</h3>
        </div>
        <p class="text-sm text-stone-700 mb-3">Research funding moves studies forward. HDSA and CHDI Foundation fund much of the science behind programs like AMT-130.</p>
        <a href="https://hdsa.org/donate/" target="_blank" class="text-rose-700 text-sm font-medium inline-flex items-center gap-1">Donate to HDSA <span class="material-symbols-outlined text-sm">open_in_new</span></a>
      </div>
      <div class="border border-amber-200 bg-amber-50/30 rounded-2xl p-6">
        <div class="flex items-center gap-3 mb-3">
          <div class="w-10 h-10 bg-amber-500 rounded-xl flex items-center justify-center">
            <span class="material-symbols-outlined text-white text-xl">forum</span>
          </div>
          <h3 class="text-lg font-bold text-stone-900">Share Feedback or Ideas</h3>
        </div>
        <p class="text-sm text-stone-700 mb-3">Are you an HD researcher? See something interesting in our hypotheses? Spot an error? We want to hear from you. Every correction makes this better.</p>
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
          <a href="start.html" class="text-amber-400 hover:underline">New here? Read in this order</a>
          <a href="map.html" class="text-amber-400 hover:underline">Map of the hub</a>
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
      evidence: 'One gene therapy program, AMT-130, has gone furthest. uniQure filed it with the US Food and Drug Administration on 2 September 2026, the FDA accepted that filing with Priority Review, and the target decision date is 1 May 2027. A few other programs are right behind it.',
      open: 'Whether the benefits last, which people benefit most, and how to lower the bad version without also lowering the healthy one too much.',
      actions: [
        {{ label: 'Explain HTT lowering in simple terms', href: 'chat.html?q=Explain%20what%20%22huntingtin%20lowering%22%20means%20in%20simple%20terms.', icon: 'article', kind: 'primary' }},
        {{ label: 'Explore the HD landscape', href: 'landscape.html', icon: 'explore', kind: 'secondary' }},
        {{ label: 'AI ideas worth a look', href: 'targets.html', icon: 'lightbulb', kind: 'secondary' }},
        {{ label: 'See trials in this space', href: 'https://clinicaltrials.gov/search?term=AMT-130%20OR%20tominersen%20Huntington', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'Source: FDA grants Priority Review (NeurologyLive)', href: 'https://www.neurologylive.com/view/fda-grants-priority-review-to-huntington-disease-gene-therapy-bla', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'Friendly news on this from HDBuzz', href: 'https://en.hdbuzz.net/a-second-path-uniqure-plans-regulatory-filing-for-amt-130-in-the-uk/', icon: 'open_in_new', kind: 'external' }}
      ]
    }},
    patient: {{
      funfact: 'The closest the field has come to a disease-modifying option',
      intro: 'Huntingtin-lowering is the line of research most families ask about, and for good reason. It is the closest the HD field has come to a treatment aimed at the cause of the disease rather than only the symptoms. Several programs are now in human trials, and one has crossed a major milestone toward potential approval.',
      what: 'A set of treatments designed to reduce the amount of the harmful huntingtin protein in the brain, using either a one-time gene therapy or medicines given through the spine over time.',
      why: 'If these work, they could slow the disease itself, not just ease a symptom here and there. That is exactly the kind of news the HD community has been waiting for.',
      evidence: 'A gene therapy program called AMT-130 has shown encouraging early signals in people. uniQure filed it with the US Food and Drug Administration on 2 September 2026, the FDA accepted that filing with Priority Review, and the target decision date is 1 May 2027. An advisory committee meeting is planned but has not been scheduled. Other oral and injected approaches are following close behind, so options may keep growing.',
      open: 'It is still early to say how long the benefits last, who benefits most, and how to lower just the harmful version without affecting healthy huntingtin too much.',
      actions: [
        {{ label: 'Ask the chatbot about treatment options', href: 'chat.html?q=What%20HD%20treatments%20are%20in%20trials%20right%20now%20and%20how%20do%20I%20learn%20about%20them%3F', icon: 'article', kind: 'primary' }},
        {{ label: 'Find recruiting HD trials', href: '#trials', icon: 'medical_services', kind: 'secondary' }},
        {{ label: 'HDSA: find help near you', href: 'https://hdsa.org/find-help/', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'Source: FDA grants Priority Review (NeurologyLive)', href: 'https://www.neurologylive.com/view/fda-grants-priority-review-to-huntington-disease-gene-therapy-bla', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'AMT-130 update in plain language', href: 'https://en.hdbuzz.net/a-second-path-uniqure-plans-regulatory-filing-for-amt-130-in-the-uk/', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'HDYO support for young people', href: 'https://en.hdyo.org', icon: 'open_in_new', kind: 'external' }}
      ]
    }},
    researcher: {{
      funfact: 'AMT-130 long-term data has reframed the field after the GENERATION HD1 setback',
      intro: 'HTT-lowering remains the most clinically advanced disease-modifying axis in HD, despite the GENERATION HD1 tominersen Phase III pause. The current frontier spans CSF-delivered ASOs (WVE-003, allele-selective), AAV5-miRNA gene therapy (uniQure AMT-130), oral splice modulators (PTC-518 / votoplam), and emerging zinc-finger and CRISPR approaches. Roche ended the tominersen program in July 2026, and GENERATION HD2 (NCT05686551) is now completed.',
      what: 'A heterogeneous portfolio of modalities reducing mHTT or total HTT expression via post-transcriptional knockdown (ASO, siRNA, AAV-miRNA), splice modulation (PTC-518), allele-selective targeting of SNP haplotypes, and one-time AAV-delivered gene-editing or RNAi.',
      why: 'Reducing the upstream proteotoxic burden is one of two mechanism-first strategies in HD (alongside expansion modulation). It allows convergent endpoints across CAG ranges and disease stages and is currently the only strategy with multi-year human evidence of clinical-trajectory effect.',
      evidence: 'uniQure submitted the AMT-130 BLA to the FDA on 2 September 2026, with an MAA to the UK MHRA the same day, on three-year follow-up showing dose-dependent cUHDRS slowing vs propensity-matched natural-history controls and sustained NfL reductions. The FDA accepted the BLA with Priority Review and set a target action date of 1 May 2027; an advisory committee meeting is tentatively planned but not scheduled (NeurologyLive, 2 Nov 2026). PIVOT-HD long-term extension for votoplam reported continued motor and functional separation. WVE-003 (SNP3 allele-selective) showed mHTT lowering with preserved wtHTT.',
      open: 'Durability of AAV expression and immune response beyond five years; whether allele-selective approaches improve safety over pan-HTT lowering at meaningful knockdown; CSF mHTT and NfL as surrogate endpoints in a filing; and combinatorial logic with expansion-modulating agents.',
      actions: [
        {{ label: 'Query corpus on HTT-lowering trials', href: 'chat.html?q=Compare%20AMT-130%2C%20tominersen%2C%20WVE-003%20and%20PTC-518%20by%20mechanism%2C%20modality%2C%20latest%20clinical%20readout%20and%20biomarker%20effect.', icon: 'article', kind: 'primary' }},
        {{ label: 'Landscape view', href: 'landscape.html', icon: 'explore', kind: 'secondary' }},
        {{ label: 'AI repurposing hypotheses', href: 'targets.html', icon: 'lightbulb', kind: 'secondary' }},
        {{ label: 'CT.gov: HTT-lowering programs', href: 'https://clinicaltrials.gov/search?term=AMT-130%20OR%20tominersen%20OR%20WVE-003%20OR%20PTC-518%20Huntington', icon: 'open_in_new', kind: 'external' }},
        {{ label: 'Source: FDA Priority Review and 1 May 2027 action date', href: 'https://www.neurologylive.com/view/fda-grants-priority-review-to-huntington-disease-gene-therapy-bla', icon: 'open_in_new', kind: 'external' }}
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
    title: 'Biomarkers: tests that show nerve damage (such as NfL)',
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

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=INDEX_FILE.parent,
                                         prefix=".index-", suffix=".html", delete=False) as f:
            temporary = Path(f.name)
            f.write(html)
        os.replace(temporary, INDEX_FILE)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(f"Generated {INDEX_FILE}")


def run_daily_catalog_jobs():
    """Discover papers and record blocked LLM jobs. Returns the scout status."""
    scout = subprocess.run(
        [sys.executable, str(ROOT / "src/agents/paper_scout.py"), "--discover-only"],
        cwd=str(ROOT),
    )
    # Rescoring published drug ideas is a reviewed step, not an unattended one.
    # On GitHub there is no local model, so the refiner never ran; on a machine
    # with Ollama it does, and on 2026-12-26 an unattended pass moved two
    # published scores by around 20 points. HD_SKIP_RESCORE=1 keeps a scheduled
    # refresh to data only; a person asking for a scoring pass runs the refiner
    # directly and reviews what moved.
    jobs = [[sys.executable, str(ROOT / "src/agents/hypothesis_refiner.py"), "--if-llm"]]
    if os.environ.get("HD_SKIP_RESCORE") == "1":
        print("HD_SKIP_RESCORE=1: leaving the hypothesis scores alone")
        jobs = []
    for args in (
        *jobs,
        [sys.executable, str(ROOT / "src/agents/experiment_runner.py")],
        # Live probe goes to its own file: data/hdinhd_access.json is the reviewed,
        # sha256-pinned evidence for finished experiment EXP-024 and must not change.
        [sys.executable, "-c", "import sys; sys.path.insert(0,'src'); import hdinhd; hdinhd.write_access_log(hdinhd.probe_access(), 'data/hdinhd_access_live.json')"],
    ):
        result = subprocess.run(args, cwd=str(ROOT))
        if result.returncode:
            # An Actions annotation, so a failed job shows on the run page
            # without failing the data refresh (agy r3 #4).
            job = Path(args[1]).name if str(args[1]).endswith(".py") else "HDinHD access probe"
            print(f"::warning::Daily catalog job exited {result.returncode}: {job}")
    # The workflow does not commit these files; keep their content in the run log.
    for name in ("pipeline_component_status.json", "hdinhd_access_live.json"):
        status_file = ROOT / "data" / name
        if status_file.exists():
            print(f"{name}: {status_file.read_text()[:4000]}")
    return scout.returncode


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description="Build HD Research Hub site from live data")
    parser.add_argument("--no-deploy", action="store_true", help="Deprecated: builds never deploy")
    parser.add_argument("--refresh-data", action="store_true", help="Fetch fresh data before building the site")
    args = parser.parse_args(argv)

    follow_code = 0
    if args.refresh_data:
        # The daily workflow cannot be edited with the current GitHub token
        # scope, and it already calls this flag. These steps are the catalog
        # jobs that were missing from that workflow. Scout state is mirrored
        # into data.json, which the workflow does commit.
        follow_code = run_daily_catalog_jobs()
        from data_fetcher import run as fetch_data
        data = fetch_data()
    else:
        data = load_data()
    write_workspace(ROOT)
    build_page(data)
    if follow_code:
        raise SystemExit(follow_code)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
