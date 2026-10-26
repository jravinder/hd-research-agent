"""Build Site — regenerates index.html with fresh data from data.json.

Pulls real numbers from data.json (written by data_fetcher.py) and
injects them into the landing page. Then commits and pushes to trigger
Vercel auto-deploy.
"""

import json
import os
import subprocess
import sys
from html import escape
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from publications import canonical_publications, load_publications, superseded_publications, write_workspace
from data_fetcher import enrollment_blurb, trial_enrollment_summary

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
    """Build HTML rows for every tracked trial, including the enrollment field."""
    if not trials:
        return ""
    rows = []
    for t in trials:
        phase = text(t.get("phase", "N/A"))
        status = t.get("status", "")
        status_color = "green" if status == "RECRUITING" else "amber" if "ACTIVE" in status else "gray"
        status_label = text(status.replace("_", " ").title())
        intervention = text(t.get("intervention", "")[:40])
        title = text(t.get("title", "")[:50])
        sponsor = text(t.get("sponsor", "")[:25])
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


def _activity_datetime(value):
    """Normalize activity to UTC; legacy naive activity uses UTC by convention."""
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc)
    stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.astimezone(timezone.utc)


def _relative_time(iso_or_ts):
    """Return a short relative string like 'today at 09:41 UTC' or '12 days ago'."""
    try:
        dt = _activity_datetime(iso_or_ts)
    except Exception:
        return text(str(iso_or_ts))
    now = datetime.now(timezone.utc)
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
    return len({row["number"] for row in published_experiments()})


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


def build_experiments_html(publications=None):
    """Feature the latest complete version of each experiment lineage."""
    cards = []
    source = published_experiments() if publications is None else publications
    by_id = {row.get("id"): row for row in source if isinstance(row, dict)}
    records = canonical_publications(source)
    for exp in records:
        date_display = datetime.fromisoformat(exp["published_date"]).strftime("%b %d, %Y")
        origin = lineage_origin(exp, by_id)
        origin_date = datetime.fromisoformat(origin["published_date"]).strftime("%b %d, %Y")
        first = f"First run {origin_date} · {origin.get('model') or 'model not recorded'}"
        if origin.get("id") != exp.get("id"):
            first += f" · this version {date_display} · {exp.get('model') or 'model not recorded'}"
        cards.append(
            f'''      <a href="research.html?experiment={escape(exp["id"], quote=True)}" class="block bg-white border border-stone-200 rounded-lg p-5 hover:border-amber-500 transition-colors">
        <div class="flex items-center justify-between mb-3 text-xs text-stone-600">
          <span>{escape(exp["id"])}</span><span>{escape(date_display)}</span>
        </div>
        <h3 class="text-lg font-bold text-stone-900 mb-2 leading-snug">{escape(exp["title"])}</h3>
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
            f'{escape(row["title"])} — superseded by {successor}.</li>'
        )
    return (
        '<div class="mt-8 text-sm text-stone-600"><p class="font-semibold text-stone-800 mb-2">'
        'Superseded runs (kept for the audit trail, not featured)</p><ul class="space-y-1">'
        + "".join(items) + "</ul></div>"
    )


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
            title = f"Paper scout cataloged {new_papers} new papers"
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
            pp_dt = _activity_datetime(pp_last_run)
        except Exception:
            pp_dt = _activity_datetime((data_dir / "preprints.json").stat().st_mtime)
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
            edge_dt = _activity_datetime(pipeline[-1].get("timestamp", ""))
        except Exception:
            edge_dt = None
    edge_mode = None
    if isinstance(pipeline, list) and pipeline:
        edge_mode = pipeline[-1].get("mode")
    if edge_dt and (datetime.now(timezone.utc) - edge_dt).days <= 7 and edge_mode != "discover_only":
        edge_color, edge_label = "green", "running"
    elif edge_dt and edge_mode == "discover_only":
        edge_color, edge_label = "amber", "catalog only"
    elif edge_dt:
        edge_color, edge_label = "amber", "runs weekly"
    else:
        edge_color, edge_label = "amber", "paused"

    exp_count = len(all_exp_numbers)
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


def render_page(data, root=None):
    """Render the research-first homepage without writing or fetching data."""
    from research_home import render_home
    root = Path(root) if root is not None else ROOT
    return render_home(data, root, load_publications(root), build_source_freshness(data))


def build_page(data):
    """Regenerate index.html from the cached records and indexed passages."""
    INDEX_FILE.write_text(render_page(data), encoding="utf-8")
    print(f"Generated {INDEX_FILE}")


def deploy():
    """Git commit and push to trigger Vercel auto-deploy."""
    import subprocess
    os.chdir(ROOT)
    subprocess.run(["git", "add", "data/data.json", "data/corpus.json",
                    "data/knowledge_base.json", "data/preprints.json",
                    "data/research_workspace.json", "index.html"], check=True)

    # Check if there are changes
    result = subprocess.run(["git", "diff", "--cached", "--quiet"])
    if result.returncode == 0:
        print("No changes to deploy.")
        return

    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    subprocess.run(["git", "commit", "-m", f"Auto-update: fresh data from all sources ({now})"], check=True)
    subprocess.run(["git", "push"], check=True)
    print("Deployed to Vercel via git push.")



def run_daily_catalog_jobs():
    """Discover and index a bounded batch; accept zero-exit partial success."""
    scout = subprocess.run(
        [sys.executable, str(ROOT / "src/agents/paper_scout.py"), "--discover-only"],
        cwd=str(ROOT),
    )
    if scout.returncode:
        return scout.returncode
    try:
        indexing = subprocess.run(
            [sys.executable, str(ROOT / "src/knowledge_base.py"), "--max-papers", "20"],
            cwd=str(ROOT), timeout=900,
        )
    except subprocess.TimeoutExpired:
        print("Knowledge base indexing timed out; aborting publication without claiming fresh coverage.")
        return 124
    if indexing.returncode:
        return indexing.returncode
    # Per-paper failures and retry metadata belong to the KB CLI. Its zero exit
    # permits publication of partial success; only a nonzero exit blocks here.
    for args in (
        [sys.executable, str(ROOT / "src/agents/hypothesis_refiner.py"), "--if-llm"],
        [sys.executable, str(ROOT / "src/agents/experiment_runner.py")],
        # Live probe goes to its own file: data/hdinhd_access.json is the reviewed,
        # sha256-pinned evidence for finished experiment EXP-024 and must not change.
        [sys.executable, "-c", "import sys; sys.path.insert(0,'src'); import hdinhd; hdinhd.write_access_log(hdinhd.probe_access(), 'data/hdinhd_access_live.json')"],
    ):
        subprocess.run(args, cwd=str(ROOT))
    return scout.returncode


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description="Build HD Research Hub site from live data")
    parser.add_argument("--no-deploy", action="store_true", help="Skip git push")
    parser.add_argument("--refresh-data", action="store_true", help="Fetch fresh data before building the site")
    args = parser.parse_args(argv)

    follow_code = 0
    if args.refresh_data:
        # Block discovery errors, indexing total failure and timeouts, not
        # zero-exit partial success reported in the KB's persisted metadata.
        follow_code = run_daily_catalog_jobs()
        if follow_code:
            return follow_code
        from data_fetcher import run as fetch_data
        data = fetch_data()
    else:
        data = load_data()
    write_workspace(ROOT)
    build_page(data)
    if not args.no_deploy:
        deploy()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
