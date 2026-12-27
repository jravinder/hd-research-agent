"""Collect an experiment's papers without calling any model.

Several of the experiment scripts in src/ do two separate things: they gather
papers from PubMed, then they ask a model to read them. This runs only the
first half. It reuses the experiment's own search queries and its own fetching
code, so the papers are exactly the ones that script would have read, and it
writes them to the experiment's results file with no scores and no hypotheses.

Someone, or something, else then does the reading.

    python src/gather_experiment_inputs.py src/run_experiment_12_kynurenine_pathway.py
"""

import argparse
import importlib.util
import json
import re
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

# PubMed allows three requests a second without a key. A gap of a third of a
# second keeps us under that; an earlier run without one was refused with 429
# part way through and silently lost a whole query's papers.
PAUSE_SECONDS = 0.4
RETRIES = 4


def load(script_path: Path):
    spec = importlib.util.spec_from_file_location("experiment", script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def results_path(module, script_path: Path) -> Path:
    """The results file the experiment itself writes."""
    match = re.search(r'DATA_DIR / "(experiment_[a-z0-9_]+_results\.json)"',
                      script_path.read_text())
    if not match:
        raise SystemExit(f"{script_path.name} does not name a results file")
    return ROOT / "data" / match.group(1)


def first_of(module, names):
    """The first of these names the experiment actually defines."""
    for name in names:
        value = getattr(module, name, None)
        if value:
            return value
    return None


def gatherer(module):
    """A function(query, max_results) -> papers, built from whatever this
    experiment uses. The scripts were written at different times and do not
    agree on names."""
    fetcher_class = first_of(module, ("PubMedFetcher",))
    if fetcher_class:
        fetcher = fetcher_class()
        return lambda query, n: fetcher.fetch_papers(query, max_results=n,
                                                     days=36500)

    one_call = first_of(module, ("fetch_pubmed_papers",))
    if one_call:
        return lambda query, n: one_call(query, max_results=n)

    search = first_of(module, ("search_pubmed",))
    fetch = first_of(module, ("fetch_abstracts", "fetch_paper_details"))
    if search and fetch:
        def two_calls(query, n):
            pmids = search(query, max_results=n) or []
            time.sleep(PAUSE_SECONDS)
            return fetch(pmids) if pmids else []
        return two_calls
    return None


def with_retries(call, what):
    for attempt in range(1, RETRIES + 1):
        try:
            return call()
        except Exception as exc:
            if attempt == RETRIES:
                print(f"  ! gave up on {what}: {exc}")
                return None
            wait = 2 ** attempt
            print(f"  . {what} failed ({exc}); trying again in {wait}s")
            time.sleep(wait)
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("script", help="path to an experiment script in src/")
    parser.add_argument("--per-query", type=int, default=12)
    args = parser.parse_args()

    script_path = Path(args.script).resolve()
    module = load(script_path)
    queries = first_of(module, ("SEARCH_QUERIES", "QUERIES", "PUBMED_QUERIES"))
    if not queries:
        raise SystemExit(f"{script_path.name} has no list of searches to run")
    gather = gatherer(module)
    if gather is None:
        raise SystemExit(f"{script_path.name} has no way to fetch papers "
                         "without a model")

    out = results_path(module, script_path)
    print(f"Gathering for {script_path.name}")
    print(f"{len(queries)} searches, up to {args.per_query} papers each\n")

    papers, seen = [], set()
    for number, query in enumerate(queries, 1):
        print(f"[{number}/{len(queries)}] {query[:90]}...")
        time.sleep(PAUSE_SECONDS)
        fetched = with_retries(lambda: gather(query, args.per_query),
                               f"search {number}") or []
        for paper in fetched:
            if paper["pmid"] in seen:
                continue
            seen.add(paper["pmid"])
            paper["found_by_query"] = number
            papers.append(paper)
        added = sum(1 for p in fetched if p.get("found_by_query") == number)
        print(f"  -> {added} new papers (total {len(papers)})")

    years = sorted(p["year"] for p in papers if p.get("year", "?").isdigit())
    results = {
        "experiment_id": getattr(module, "EXP_ID", script_path.stem),
        "timestamp": datetime.now().isoformat(),
        "stage": "inputs_gathered",
        "model": None,
        "analysis_note": "Papers only. No model has read these, so there are "
                         "no scores and no hypotheses yet.",
        "source": "PubMed",
        "queries": list(queries),
        "total_papers": len(papers),
        "year_range": f"{years[0]}-{years[-1]}" if years else "unknown",
        "papers": papers,
        "hypotheses": [],
    }
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(f"\n{len(papers)} papers, {results['year_range']}")
    print(f"Saved: {out}")


if __name__ == "__main__":
    main()
