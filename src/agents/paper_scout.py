"""Paper Scout Agent — continuously discovers and analyzes new HD papers.

Runs every 6 hours. Maintains a growing corpus in data/corpus.json.
Only analyzes papers it hasn't seen before. Builds up knowledge over time.
"""

import json
import sys
import time
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import requests
from data_store import data_file_lock, replace_json
from literature_agent import search_pubmed, fetch_papers
from hd_relevance import is_hd_paper
from llm import ask_json

ROOT = Path(__file__).parent.parent.parent
CORPUS_FILE = ROOT / "data" / "corpus.json"
PIPELINE_LOG = ROOT / "data" / "pipeline_log.json"

# Diverse queries to cast a wide net
QUERIES = [
    "huntington disease treatment",
    "huntington disease gene therapy",
    "huntington somatic expansion CAG",
    "huntington drug repurposing",
    "huntington biomarker neurofilament",
    "huntington CRISPR",
    "huntington antisense oligonucleotide",
    "huntington neuroinflammation",
    "huntington autophagy mTOR",
    "huntington digital twin clinical trial",
    "huntingtin protein structure drug target",
    "MSH3 FAN1 PMS1 repeat expansion",
]

MAX_SCOUT_RESULTS_PER_QUERY = 1000


def _empty_corpus():
    return {"papers": {}, "last_run": None, "total_runs": 0}


def _data_file():
    return ROOT / "data" / "data.json"


def _embedded_corpus():
    path = _data_file()
    if not path.exists():
        return None
    try:
        with open(path) as handle:
            data = json.load(handle)
    except (OSError, json.JSONDecodeError):
        return None
    embedded = data.get("paper_scout_corpus") if isinstance(data, dict) else None
    return embedded if isinstance(embedded, dict) and isinstance(embedded.get("papers"), dict) else None


def load_corpus():
    """Prefer the copy stored in data.json when it is newer.

    The daily workflow commits data.json and index.html, not corpus.json.
    Keeping the scout corpus on data.json is what lets the next run continue.
    """
    file_corpus = None
    file_error = None
    if CORPUS_FILE.exists():
        try:
            with open(CORPUS_FILE) as handle:
                file_corpus = json.load(handle)
            if not isinstance(file_corpus, dict) or not isinstance(file_corpus.get("papers"), dict):
                raise ValueError("corpus.json has no papers object")
        except (OSError, ValueError) as exc:
            file_error = exc
            file_corpus = None
    embedded = _embedded_corpus()
    if file_error and embedded is None:
        raise file_error

    def stamp(corpus):
        if not isinstance(corpus, dict):
            return ""
        return str(corpus.get("last_run") or "")

    if stamp(embedded) > stamp(file_corpus):
        return embedded
    return file_corpus if isinstance(file_corpus, dict) else _empty_corpus()


def save_corpus(corpus):
    """Merge additive Scout results while holding the two file locks.

    Two runs may start from the same snapshot. A later save must retain papers
    and completed analyses written by the first run, including the committed
    copy embedded in data.json.
    """
    CORPUS_FILE.parent.mkdir(parents=True, exist_ok=True)
    path = _data_file()
    with ExitStack() as locks:
        locks.enter_context(data_file_lock(CORPUS_FILE))
        if path.exists():
            locks.enter_context(data_file_lock(path))
            with open(path) as handle:
                data = json.load(handle)
            if not isinstance(data, dict):
                raise ValueError("data.json must be an object")
        else:
            data = None

        saved = []
        if CORPUS_FILE.exists():
            try:
                with open(CORPUS_FILE) as handle:
                    saved.append(json.load(handle))
            except json.JSONDecodeError:
                # The embedded copy may still repair a damaged local file.
                if not isinstance(data, dict) or not isinstance(data.get("paper_scout_corpus"), dict):
                    raise
        if isinstance(data, dict) and isinstance(data.get("paper_scout_corpus"), dict):
            saved.append(data["paper_scout_corpus"])

        merged = dict(corpus)
        papers = {}
        for snapshot in [*saved, corpus]:
            if not isinstance(snapshot, dict) or not isinstance(snapshot.get("papers"), dict):
                raise ValueError("Scout corpus must contain a papers object")
            for pmid, row in snapshot["papers"].items():
                old = papers.get(pmid)
                if (isinstance(old, dict) and isinstance(row, dict)
                        and isinstance(old.get("analysis"), dict)
                        and old["analysis"].get("finding")
                        and not (isinstance(row.get("analysis"), dict)
                                 and row["analysis"].get("finding"))):
                    row = {**row, "analysis": old["analysis"]}
                papers[pmid] = row
        merged["papers"] = papers
        newest = max([*saved, corpus], key=lambda item: str(item.get("last_run") or ""))
        for field in ("last_run", "last_lookback_days", "last_mode"):
            if field in newest:
                merged[field] = newest[field]
        if any("total_runs" in s for s in [*saved, corpus]):
            merged["total_runs"] = max(int(s.get("total_runs") or 0) for s in [*saved, corpus])

        replace_json(CORPUS_FILE, merged)
        if data is not None:
            data["paper_scout_corpus"] = merged
            replace_json(path, data)


def append_pipeline_log(corpus, new_count, analyzed_count, discover_only):
    """Record this scout run without calling a discover-only pass a full pipeline."""
    entry = {
        "timestamp": corpus["last_run"],
        "mode": "discover_only" if discover_only else "analyze",
        "results": {"Paper Scout": "ok"},
        "new_papers_found": new_count,
        "papers_analyzed": analyzed_count,
    }
    log = []
    if PIPELINE_LOG.exists():
        with open(PIPELINE_LOG) as handle:
            loaded = json.load(handle)
            if isinstance(loaded, list):
                log = loaded
    log.append(entry)
    with open(PIPELINE_LOG, "w") as handle:
        json.dump(log, handle, indent=2)
        handle.write("\n")


def analyze_paper_safe(paper):
    """Analyze with LLM, return None on failure."""
    prompt = f"""Analyze this Huntington's disease research paper:

Title: {paper.title}
Abstract: {paper.abstract[:800]}

Return JSON:
{{
  "category": "gene_therapy|small_molecule|biomarker|mechanism|ai_ml|clinical_trial|crispr|aso|review|other",
  "targets": ["molecular targets or genes"],
  "compounds": ["drugs or compounds"],
  "finding": "one sentence key discovery",
  "relevance": "high|medium|low",
  "repurposing_potential": true/false,
  "novel_insight": "what is new or surprising here, or null"
}}"""
    try:
        return ask_json(prompt, system="You are a biomedical research analyst specializing in Huntington's disease.")
    except Exception as e:
        return None


def _lookback_days(corpus, override):
    """Cover the gap since the last successful scout, not only the last 60 days.

    The corpus last_run was 2026-05-05. A fixed 60-day window on 2026-10-04
    would permanently skip June and July papers.
    """
    if override:
        return override
    last = corpus.get("last_run")
    if not last:
        return 60
    try:
        previous = datetime.fromisoformat(str(last))
    except ValueError:
        return 60
    gap = (datetime.now() - previous).days + 2
    return max(60, min(gap, 400))


MAX_RETRIES_PER_RUN = 10


def retry_missing_analyses(corpus):
    """Revisit discovered papers whose Scout analysis never completed.
    At most MAX_RETRIES_PER_RUN per run, oldest first, so a paper that never
    gets a finding cannot cost a model call on every run without limit."""
    pending = [pmid for pmid, entry in corpus["papers"].items()
               if not isinstance(entry.get("analysis"), dict)
               or not entry["analysis"].get("finding")][:MAX_RETRIES_PER_RUN]
    if not pending:
        return 0
    try:
        papers = fetch_papers(pending)
    except Exception as exc:
        print(f"  Could not refetch {len(pending)} unanalyzed papers: {exc}")
        return 0
    completed = 0
    for paper in papers:
        analysis = analyze_paper_safe(paper)
        if isinstance(analysis, dict) and analysis.get("finding"):
            corpus["papers"][paper.pmid]["analysis"] = analysis
            completed += 1
        time.sleep(2)
    if completed:
        save_corpus(corpus)  # Keep the recovered analyses even if every query then fails.
    return completed


def run(discover_only=False, lookback_days=None):
    corpus = load_corpus()
    seen_pmids = set(corpus["papers"].keys())
    new_count = 0
    analyzed_count = 0 if discover_only else retry_missing_analyses(corpus)
    attempts = 0
    failures = 0
    truncated = False
    window = _lookback_days(corpus, lookback_days)

    print(f"\n{'='*50}")
    print(f"Paper Scout Agent — {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"Corpus size: {len(seen_pmids)} papers")
    print(f"Lookback: {window} days; discover_only={discover_only}")
    print(f"{'='*50}\n")

    for query in QUERIES:
        print(f"  Searching: {query}")
        attempts += 1
        try:
            pmids, hit_count = search_pubmed(
                query, days=window, max_results=MAX_SCOUT_RESULTS_PER_QUERY,
                include_count=True)
            if hit_count > len(pmids):
                # Record what came back, but keep the checkpoint (see below).
                truncated = True
                print(f"    Incomplete PubMed results: {len(pmids)} of {hit_count}; checkpoint retained")
            new_pmids = [p for p in pmids if p not in seen_pmids]

            if not new_pmids:
                print(f"    No new papers")
                continue

            print(f"    {len(new_pmids)} new papers found")
            papers = []
            for offset in range(0, len(new_pmids), 100):
                papers.extend(fetch_papers(new_pmids[offset:offset + 100]))
                time.sleep(1)  # Rate limit PubMed

            missing_pmids = set(new_pmids) - {str(paper.pmid) for paper in papers}
            if missing_pmids:
                # A partial efetch response is not a completed scan. Keep the
                # successful papers, then retry missing PMIDs next time.
                truncated = True
                print(f"    PubMed returned {len(papers)} of {len(new_pmids)} requested papers; checkpoint retained")

            for paper in papers:
                if paper.pmid in seen_pmids:
                    continue
                if not is_hd_paper(paper.title, paper.abstract):
                    print(f"    Skipped off-topic [{paper.pmid}] {paper.title[:50]}")
                    continue

                print(f"    Recording [{paper.pmid}] {paper.title[:50]}...")
                if discover_only:
                    analysis = {
                        "status": "not_analyzed",
                        "reason": "discover-only scout; LLM analysis was not requested",
                    }
                else:
                    analysis = analyze_paper_safe(paper)

                corpus["papers"][paper.pmid] = {
                    "pmid": paper.pmid,
                    "title": paper.title,
                    "abstract": paper.abstract[:500],
                    "journal": paper.journal,
                    "date": paper.pub_date,
                    "authors": paper.authors,
                    "query": query,
                    "discovered": datetime.now().isoformat(),
                    "analysis": analysis,
                }
                seen_pmids.add(paper.pmid)
                new_count += 1
                if analysis and analysis.get("finding"):
                    analyzed_count += 1
                    finding = analysis.get("finding", "")
                    print(f"      -> {finding[:80]}")

                if not discover_only:
                    time.sleep(2)  # Rate limit LLM

        except Exception as e:
            failures += 1
            print(f"    Error: {e}")
            continue

        time.sleep(1)
    if truncated:
        # Keep the papers found, but not the checkpoint, so the next run
        # searches the same window again.
        if new_count:
            save_corpus(corpus)
        print("PubMed results incomplete; corpus last_run unchanged")
        return 1

    if failures:
        # Keep the papers found so far, but not the checkpoint, so the next
        # run searches the same window again for the failed queries.
        if new_count:
            save_corpus(corpus)
        print(f"{failures} PubMed queries failed; corpus last_run unchanged")
        return 1

    corpus["last_run"] = datetime.now().isoformat()
    corpus["total_runs"] = corpus.get("total_runs", 0) + 1
    corpus["last_lookback_days"] = window
    corpus["last_mode"] = "discover_only" if discover_only else "analyze"
    save_corpus(corpus)
    append_pipeline_log(corpus, new_count, analyzed_count, discover_only)

    print(f"\n{'='*50}")
    print(f"  New papers: {new_count}")
    print(f"  Analyzed: {analyzed_count}")
    print(f"  Total corpus: {len(corpus['papers'])}")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Scout PubMed for HD papers")
    parser.add_argument("--discover-only", action="store_true",
                        help="Save new papers without calling an LLM")
    parser.add_argument("--days", type=int, default=None, help="Override lookback days")
    args = parser.parse_args()
    raise SystemExit(run(discover_only=args.discover_only, lookback_days=args.days) or 0)
