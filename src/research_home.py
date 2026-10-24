"""Static, source-backed homepage records. Browser filtering is progressive enhancement."""

import json
import re
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from publications import canonical_publications
from data_fetcher import trial_enrollment_summary, enrollment_blurb


def text(value):
    return escape(str(value or ""), quote=True)


def load_json(path, default):
    try:
        result = json.loads(Path(path).read_text(encoding="utf-8"))
        return result if isinstance(result, type(default)) else default
    except (OSError, ValueError):
        return default


def pmid(value):
    value = str(value or "").strip()
    return str(int(value)) if re.fullmatch(r"[0-9]{1,9}", value) and int(value) else None


def indexing_status(root):
    """Report saved attempt metadata without treating an attempt as new content."""
    kb = load_json(Path(root) / "data/knowledge_base.json", {})

    def timestamp(value):
        if isinstance(value, str) and len(value) <= 64:
            try:
                stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
                if stamp.tzinfo is not None:
                    return text(stamp.astimezone(timezone.utc).strftime("%B %d, %Y at %I:%M %p UTC"))
                return text(stamp.strftime("%B %d, %Y at %I:%M %p (timezone not recorded)"))
            except (ValueError, OverflowError):
                pass
        return "Not recorded"

    content = f'<p>Passage content last changed: {timestamp(kb.get("built"))}.</p>'
    attempt = kb.get("indexing")
    if not isinstance(attempt, dict) or not attempt:
        return '<p>Indexing attempt not recorded.</p>' + content
    labels = {"ok": "Completed", "partial": "Partially completed",
              "error": "Failed", "no_work": "No work needed"}
    status = attempt.get("status")
    label = labels.get(status, "Unknown") if isinstance(status, str) else "Unknown"
    counts = []
    for key, name in (("attempted_papers", "attempted"),
                      ("full_text_ingested", "full text ingested"),
                      ("abstracts_ingested", "abstracts ingested"),
                      ("failed_papers", "failed"), ("deferred_papers", "deferred")):
        value = attempt.get(key)
        count = str(value) if type(value) is int and value >= 0 else "unknown"
        counts.append(f"{name}: {count}")
    return (f'<p>Passage indexing: {text(label)}. '
            f'Last attempt: {timestamp(attempt.get("attempted_at"))}. '
            f'Papers {"; ".join(counts)}.</p>' + content)


def date_key(value):
    value = str(value or "").strip()
    for pattern in ("%Y-%m-%d", "%Y %b %d", "%Y %b", "%Y"):
        try:
            return datetime.strptime(value, pattern).date().isoformat()
        except ValueError:
            pass
    return ""


def paper_records(data, root):
    """Coverage requires real nonempty indexed passages, not metadata flags."""
    records = {}
    corpus = load_json(root / "data/corpus.json", {}).get("papers", {})
    kb = load_json(root / "data/knowledge_base.json", {})
    for collection in (kb.get("papers", {}), corpus, data.get("papers", [])):
        items = collection.items() if isinstance(collection, dict) else enumerate(collection if isinstance(collection, list) else [])
        for key, row in items:
            if not isinstance(row, dict):
                continue
            identifier = pmid(row.get("pmid")) or (pmid(key) if isinstance(collection, dict) else None)
            if not identifier:
                continue
            record = records.setdefault(identifier, {"pmid": identifier, "passages": []})
            for field in ("title", "journal", "abstract", "authors"):
                if isinstance(row.get(field), str) and row[field].strip():
                    record[field] = row[field].strip()
            if row.get("pub_date") or row.get("date"):
                record["date"] = str(row.get("pub_date") or row.get("date"))
    chunks = kb.get("chunks", [])
    for chunk in chunks if isinstance(chunks, list) else []:
        if not isinstance(chunk, dict):
            continue
        identifier = pmid(chunk.get("pmid"))
        passage = chunk.get("text")
        if not identifier or not isinstance(passage, str) or not passage.strip():
            continue
        record = records.setdefault(identifier, {"pmid": identifier, "passages": []})
        record["passages"].append(chunk)
        if not record.get("title") and chunk.get("title"):
            record["title"] = str(chunk["title"])
    for record in records.values():
        full = [chunk for chunk in record["passages"] if isinstance(chunk.get("section"), str) and chunk["section"].strip().casefold() not in ("", "abstract")]
        abstract = any(str(chunk.get("section") or "").strip().casefold() == "abstract" for chunk in record["passages"])
        record["coverage"] = "full_text" if full else "abstract" if abstract else "unknown" if record["passages"] else "discovered"
        record["preview"] = next((chunk for chunk in full if str(chunk.get("section") or "").casefold() == "results"),
                                 next(iter(full or record["passages"]), None))
    return sorted(records.values(), key=lambda row: (date_key(row.get("date")), row["pmid"]), reverse=True)


def external(url, label):
    try:
        parsed = urlsplit(str(url or ""))
    except ValueError:
        return text(label)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        return text(label)
    return f'<a href="{text(url)}" target="_blank" rel="noopener noreferrer">{text(label)} <span class="material-symbols-outlined" aria-hidden="true">open_in_new</span></a>'


def record_open(search, coverage=""):
    return f'<article class="home-record" data-home-record data-search="{text(search)}" data-coverage="{text(coverage)}">'


def paper_html(row):
    identifier = row["pmid"]
    title = row.get("title") or f"PubMed {identifier}"
    label = {"full_text": "Full-text passages", "abstract": "Abstract indexed", "unknown": "Indexed, section unknown", "discovered": "Discovered only"}[row["coverage"]]
    output = record_open(" ".join(str(row.get(key) or "") for key in ("title", "journal", "abstract", "authors", "pmid")), row["coverage"])
    output += f'<div class="record-meta"><span>{text(row.get("date") or "Date not recorded")}</span><span>{text(row.get("journal"))}</span><span class="coverage-badge">{label}</span></div>'
    output += f'<h3 class="record-title">{text(title)}</h3>'
    if row.get("abstract"):
        abstract = row["abstract"]
        output += f'<p class="record-summary">{text(abstract[:280])}{"..." if len(abstract) > 280 else ""}</p>'
    output += '<div class="record-actions">' + external(f'https://pubmed.ncbi.nlm.nih.gov/{identifier}/', f'PubMed {identifier}')
    if row["coverage"] != "discovered":
        question = f'Find PMID {identifier}: {title}. What do the indexed passages show? Cite the available sections and distinguish findings from hypotheses.'
        output += f'<a href="chat.html?{text(urlencode({"q": question}))}">Ask about this paper <span class="material-symbols-outlined" aria-hidden="true">arrow_forward</span></a>'
    output += '</div>'
    if row["preview"]:
        preview = row["preview"]
        passage = preview["text"].strip()
        output += f'<details class="passage-preview" data-pmid="{identifier}"><summary>Indexed passage: {text(preview.get("section") or "section not recorded")}</summary>'
        output += '<button type="button" data-read-passages hidden>Read saved passages</button><p role="status" class="passage-status"></p>'
        output += f'<div class="passage-controls" hidden><label for="passage-{identifier}">Saved passage</label><select id="passage-{identifier}"></select></div>'
        output += f'<blockquote>{text(passage[:700])}{"..." if len(passage) > 700 else ""}</blockquote></details>'
    return output + '</article>'


def trial_html(row):
    identifier = str(row.get("nct_id") or "")
    if not re.fullmatch(r"NCT[0-9]{8}", identifier):
        return ""
    output = record_open(" ".join(str(row.get(key) or "") for key in ("nct_id", "title", "status", "sponsor", "intervention")))
    status = str(row.get("status") or "Status not recorded").replace("_", " ").capitalize()
    output += f'<div class="record-meta"><span>{text(identifier)}</span><span>{text(status)}</span><span>{text(row.get("phase"))}</span></div><h3 class="record-title">{text(row.get("title"))}</h3>'
    output += f'<p class="record-summary">{text(row.get("sponsor"))}<br>{text(row.get("intervention"))}</p>'
    if row.get("enrollment") is not None:
        kind = str(row.get("enrollment_type") or "type not recorded").lower()
        output += f'<p class="record-meta">Enrollment: <strong>{text(row["enrollment"])}</strong> ({text(kind)})</p>'
    output += '<div class="record-actions">' + external(f'https://clinicaltrials.gov/study/{identifier}', 'ClinicalTrials.gov') + '</div>'
    return output + '</article>'


def news_html(row):
    output = record_open(str(row.get("title") or "") + " " + str(row.get("description") or ""))
    output += f'<div class="record-meta"><span>HDBuzz</span><span>{text(row.get("pub_date") or "Date not recorded")}</span></div><h3 class="record-title">{text(row.get("title"))}</h3>'
    output += f'<p class="record-summary">{text(row.get("description"))}</p><div class="record-actions">{external(row.get("link"), "Read on HDBuzz")}</div>'
    return output + '</article>'


def publication_html(row):
    output = record_open(" ".join(str(row.get(key) or "") for key in ("id", "title", "summary", "run_state")))
    output += f'<div class="record-meta"><span>{text(row["id"])}</span><span>{text(row.get("published_date"))}</span><span>{text(row.get("run_state"))}</span></div>'
    if row.get("category") == "concept" and row.get("id") == "EXP-011":
        output += '<img class="record-image" src="media/experiment-11/lab/concept-poster-v3.png" alt="Chorea footwear concept with a broad sole and adjustable straps" width="960" height="600" loading="lazy">'
    output += f'<h3 class="record-title">{text(row.get("title"))}</h3><p class="record-summary">{text(row.get("summary"))}</p>'
    output += f'<div class="record-actions"><a href="research.html?experiment={text(row["id"])}">Publication record <span class="material-symbols-outlined" aria-hidden="true">arrow_forward</span></a>'
    if re.fullmatch(r"experiment-[0-9]+\.html", str(row.get("page") or "")):
        output += f'<a href="{text(row["page"])}">Open {"concept" if row.get("category") == "concept" else "write-up"}</a>'
    return output + '</div></article>'


def render_home(data, root, publications, freshness):
    root = Path(root)
    data = data if isinstance(data, dict) else {}
    data = {**data, **{key: data.get(key) if isinstance(data.get(key), list) else [] for key in ("papers", "trials", "hdbuzz", "targets")}}
    trials = [row for row in data["trials"] if isinstance(row, dict) and re.fullmatch(r"NCT[0-9]{8}", str(row.get("nct_id") or ""))]
    papers = paper_records(data, root)
    indexed = sum(row["coverage"] != "discovered" for row in papers)
    full = sum(row["coverage"] == "full_text" for row in papers)
    records = sorted(canonical_publications(publications), key=lambda row: (date_key(row.get("published_date")), row.get("id", "")), reverse=True)
    views = [
        ("papers", "Papers", f"{indexed} papers indexed; {full} with full-text passages.", "".join(map(paper_html, papers))),
        ("trials", "Trials", enrollment_blurb(trial_enrollment_summary(trials)).replace("in this table", "in these records") + " Cached records; confirm current status and eligibility with the study team.", "".join(map(trial_html, trials))),
        ("news", "News", "Reporting from HDBuzz. This feed is not comprehensive coverage of HD news.", "".join(news_html(row) for row in data.get("hdbuzz", []) if isinstance(row, dict))),
        ("experiments", "Experiments", "Computational analyses. Completed runs are not clinical validation.", "".join(publication_html(row) for row in records if row.get("category") == "analysis")),
        ("concepts", "Concepts", "Design studies, not validated devices or treatments.", "".join(publication_html(row) for row in records if row.get("category") == "concept")),
    ]
    navigation = "".join(f'<a href="#{key}" data-view-link>{title}</a>' for key, title, _, _ in views)
    panels = "".join(f'<section id="{key}" data-home-view aria-labelledby="{key}-heading"><div class="home-view-heading"><h2 id="{key}-heading">{title}</h2><p>{text(description)}</p></div><div class="home-records">{content or "<p>No records available in this snapshot.</p>"}</div></section>' for key, title, description, content in views)
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>HD Research Hub | Papers, Evidence and Research</title>
<meta name="description" content="Explore Huntington's disease papers, inspect indexed passages, and ask research questions with source references. Educational, not medical advice.">
<link rel="canonical" href="https://hdresearch.xyz/">
<meta property="og:title" content="HD Research Hub"><meta property="og:description" content="Papers, indexed passages and source-linked research questions.">
<meta property="og:type" content="website"><meta property="og:url" content="https://hdresearch.xyz/"><meta property="og:image" content="https://hdresearch.xyz/og-image.svg">
<link rel="icon" href="favicon.svg"><script src="analytics.js"></script>
<script src="https://cdn.tailwindcss.com?plugins=forms,container-queries"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link href="https://fonts.googleapis.com/css2?family=Material+Symbols+Outlined" rel="stylesheet">
<link href="shared.css" rel="stylesheet"><link href="home-workspace.css" rel="stylesheet"></head>
<body class="research-home">
<nav aria-label="Main navigation" data-universal-nav="true" class="bg-[#fdf9e9]/80 backdrop-blur-xl sticky top-0 z-50 shadow-sm">
<div class="flex justify-between items-center max-w-7xl mx-auto px-4 md:px-6 h-20 gap-3"><div class="flex items-center gap-3 md:gap-8 min-w-0"><a href="index.html" class="text-lg md:text-2xl font-bold text-amber-700 shrink-0 whitespace-nowrap"><span class="hidden md:inline">HD Research Hub</span><span class="md:hidden">HD Hub</span></a>
<button type="button" data-mobile-nav-toggle aria-controls="mobile-nav" aria-expanded="false" aria-label="Open menu" class="md:hidden p-2"><span class="material-symbols-outlined" aria-hidden="true">menu</span></button>
<div id="mobile-nav" class="mobile-menu hidden md:flex items-center gap-4 lg:gap-6 text-sm font-medium whitespace-nowrap"><a href="index.html#papers">Papers</a><a href="#trials">Trials</a><a href="research.html">Experiments</a><a href="outlook.html">Outlook</a><a href="collaborate.html">Collaborate</a></div></div><div class="flex items-center gap-2 md:gap-4 shrink-0"><div id="hd-persona-slot" class="hidden md:block"></div><div id="google_translate_element" class="hidden sm:block"></div><a href="chat.html" class="bg-amber-500 text-white px-3 md:px-5 py-2.5 rounded-lg font-semibold text-xs md:text-sm whitespace-nowrap">Ask HD Research</a></div></div></nav>
<main id="main-content">
<div class="home-main">
<div class="home-heading" id="pillars"><div><h1>HD Research Hub</h1><p class="home-subtitle">Huntington's disease research.</p></div></div>
<form class="home-question" action="chat.html" method="get"><label for="research-question">Ask the research</label><div><input id="research-question" name="q" type="text" maxlength="1200" required placeholder="What do papers say about somatic CAG expansion?"><button type="submit">Ask <span class="material-symbols-outlined" aria-hidden="true">arrow_forward</span></button></div></form>
<p class="home-disclaimer">Educational research, not medical advice. AI answers need source checking.</p>
<nav class="home-views" aria-label="Research views">{navigation}</nav>
<div id="home-controls" hidden><div class="home-search-field"><label id="home-search-label" for="home-search">Search papers</label><input id="home-search" type="search" placeholder="Title, topic, author or PMID"></div><div id="coverage-control"><label for="home-coverage">Coverage</label><select id="home-coverage"><option value="indexed" selected>Indexed papers</option><option value="all">All records</option><option value="full_text">Full-text passages</option><option value="abstract">Abstract indexed</option><option value="unknown">Indexed, section unknown</option><option value="discovered">Discovered only</option></select></div><button id="home-reset" type="button">Reset filters</button></div>
<p id="home-result-count" role="status" aria-live="polite"></p>
{panels}
<div id="home-empty" hidden><h2>No matching records</h2><p>Try another search or reset the filters.</p></div>
<div class="home-pagination" hidden><button id="home-prev" type="button" aria-label="Previous page" title="Previous page"><span class="material-symbols-outlined" aria-hidden="true">chevron_left</span></button><span id="home-page"></span><button id="home-next" type="button" aria-label="Next page" title="Next page"><span class="material-symbols-outlined" aria-hidden="true">chevron_right</span></button></div>
<details class="home-source-status"><summary>Source refresh status</summary><p>Discovery and indexing are separate. Coverage labels require nonempty saved passages, not a successful news or paper-feed refresh.</p>{indexing_status(root)}{freshness}<p>{len(data.get("targets", []))} Open Targets associations in the cached source snapshot.</p></details>
<footer class="home-footer"><p>Research tools, not care decisions.</p><div><a href="research.html?category=project_note">Project notes</a><a href="guide.html">About HD</a>{external("https://hdsa.org", "HDSA")}{external("https://en.hdbuzz.net", "HDBuzz")}{external("https://hdyo.org", "HDYO")}{external("https://github.com/jravinder/hd-research-agent", "Source code")}<a href="privacy.html">Privacy</a><a href="terms.html">Terms</a></div></footer>
</div></main><script src="shared.js"></script><script src="home-workspace.js"></script></body></html>'''
