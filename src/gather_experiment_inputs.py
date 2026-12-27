"""Collect an experiment's papers from PubMed without calling any model.

Each experiment script in src/ does two things: it gathers papers, then it
asks a model to read them. This runs only the first half, so the reading can
be done by a person or by an agent elsewhere.

It takes nothing from the experiment but its list of searches. The twelve
scripts fetch through five different code paths that return five different
shapes, several of which ask PubMed only for the last thirty days and so find
almost nothing now. One fetch here, one shape out, the whole literature.

    python src/gather_experiment_inputs.py src/run_experiment_12_kynurenine_pathway.py
    python src/gather_experiment_inputs.py --all
"""

import argparse
import importlib.util
import json
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

SEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
FETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

# PubMed allows three requests a second without a key. A third of a second
# between calls stays under that; a run without any pause was refused with
# HTTP 429 part way through and quietly lost a whole search.
PAUSE_SECONDS = 0.4
RETRIES = 4

QUERY_LIST_NAMES = ("SEARCH_QUERIES", "QUERIES", "PUBMED_QUERIES")

# Some experiments ask PubMed for a long chain of words joined with AND, and
# get back a handful of papers or none, however large the real literature is.
# This file holds looser searches for those, keeping each experiment's
# question and only joining the two or three concepts that matter. The
# script's own strings are still written to the results file.
OVERRIDES_FILE = ROOT / "data" / "experiment_search_overrides.json"


def load(script_path: Path):
    spec = importlib.util.spec_from_file_location("experiment", script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def overrides_for(script_name):
    if not OVERRIDES_FILE.exists():
        return None
    return json.loads(OVERRIDES_FILE.read_text()).get(script_name)


def queries_of(module):
    """Each experiment's searches. Experiment 16 pairs each with a count."""
    for name in QUERY_LIST_NAMES:
        found = getattr(module, name, None)
        if found:
            return [q[0] if isinstance(q, (tuple, list)) else q for q in found]
    return []


def results_path(script_path: Path) -> Path:
    match = re.search(r'(experiment_\d+[a-z0-9_]*_results\.json)',
                      script_path.read_text())
    if not match:
        raise SystemExit(f"{script_path.name} does not name a results file")
    return ROOT / "data" / match.group(1)


def get(url, params, what):
    for attempt in range(1, RETRIES + 1):
        time.sleep(PAUSE_SECONDS)
        try:
            response = requests.get(url, params=params, timeout=60)
            response.raise_for_status()
            return response
        except Exception as exc:
            if attempt == RETRIES:
                print(f"  ! gave up on {what}: {exc}")
                return None
            wait = 2 ** attempt
            print(f"  . {what} failed ({exc}); trying again in {wait}s")
            time.sleep(wait)
    return None


def search(query, how_many):
    response = get(SEARCH_URL, {"db": "pubmed", "term": query,
                                "retmax": how_many, "sort": "relevance",
                                "retmode": "json"}, "search")
    if response is None:
        return []
    return response.json().get("esearchresult", {}).get("idlist", [])


def fetch(pmids):
    """Title, abstract, journal and year for each PMID."""
    if not pmids:
        return []
    response = get(FETCH_URL, {"db": "pubmed", "id": ",".join(pmids),
                               "rettype": "abstract", "retmode": "xml"},
                   "abstracts")
    if response is None:
        return []
    papers = []
    for article in ET.fromstring(response.content).findall(".//PubmedArticle"):
        pmid = article.find(".//PMID")
        title = article.find(".//ArticleTitle")
        journal = article.find(".//Journal/Title")
        # An element with no children is falsy, so these need "is None".
        year = article.find(".//PubDate/Year")
        if year is None:
            year = article.find(".//PubDate/MedlineDate")
        if year is None:
            year = article.find(".//ArticleDate/Year")
        # An abstract can come in several labelled parts.
        parts = ["".join(part.itertext())
                 for part in article.findall(".//Abstract/AbstractText")]
        if title is None or pmid is None:
            continue
        found = re.search(r"(1[89]\d\d|20\d\d)",
                          year.text if year is not None and year.text else "")
        papers.append({
            "pmid": pmid.text,
            "title": "".join(title.itertext()),
            "abstract": " ".join(p.strip() for p in parts if p).strip(),
            "journal": journal.text if journal is not None else "",
            "year": found.group(1) if found else "",
        })
    return papers


def gather(script_path: Path, per_query: int):
    module = load(script_path)
    original = queries_of(module)
    if not original:
        print(f"  ! {script_path.name} has no list of searches")
        return None
    loosened = overrides_for(script_path.name)
    queries = loosened or original
    out = results_path(script_path)
    if loosened:
        print(f"  (using {len(loosened)} looser searches in place of the "
              f"script's {len(original)})")

    print(f"{script_path.name}: {len(queries)} searches, "
          f"up to {per_query} papers each")
    papers, seen = [], set()
    for number, query in enumerate(queries, 1):
        pmids = [p for p in search(query, per_query) if p not in seen]
        fetched = fetch(pmids)
        for paper in fetched:
            if paper["pmid"] in seen:
                continue
            seen.add(paper["pmid"])
            paper["found_by_query"] = number
            papers.append(paper)
        print(f"  [{number}/{len(queries)}] +{len(fetched)} "
              f"(total {len(papers)})  {query[:60]}")

    years = sorted(p["year"] for p in papers if p["year"])
    span = f"{years[0]}-{years[-1]}" if years else "unknown"
    with_abstract = sum(1 for p in papers if len(p["abstract"]) > 100)
    results = {
        "experiment_id": getattr(module, "EXP_ID", script_path.stem),
        "timestamp": datetime.now().isoformat(),
        "stage": "inputs_gathered",
        "model": None,
        "analysis_note": "Papers only. No model has read these, so there are "
                         "no scores and no hypotheses yet.",
        "source": "PubMed",
        "queries": queries,
        "original_queries": original,
        "searches_loosened": bool(loosened),
        "loosening_note": (
            "The script's own searches were long chains of words joined with "
            "AND, which PubMed resolved to a handful of papers or none. The "
            "searches actually run are in queries; the script's are in "
            "original_queries. The question is unchanged."
        ) if loosened else "",
        "total_papers": len(papers),
        "papers_with_abstract": with_abstract,
        "year_range": span,
        "papers": papers,
        "hypotheses": [],
    }
    out.write_text(json.dumps(results, indent=2) + "\n")
    print(f"  -> {len(papers)} papers ({with_abstract} with an abstract), "
          f"{span}\n  -> {out.name}\n")
    return {"script": script_path.name, "file": out.name,
            "papers": len(papers), "with_abstract": with_abstract,
            "years": span}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("script", nargs="?", help="an experiment script in src/")
    parser.add_argument("--all", action="store_true",
                        help="every experiment from 12 to 23")
    parser.add_argument("--per-query", type=int, default=15)
    args = parser.parse_args()

    if args.all:
        scripts = sorted(ROOT.glob("src/run_experiment_1[2-9]*.py")) + \
                  sorted(ROOT.glob("src/run_experiment_2[0-3]*.py"))
    elif args.script:
        scripts = [Path(args.script).resolve()]
    else:
        raise SystemExit("give a script, or --all")

    done = [row for row in (gather(s, args.per_query) for s in scripts) if row]
    if len(done) > 1:
        print("=" * 60)
        for row in done:
            print(f"{row['papers']:>4} papers  {row['years']:<12} {row['file']}")


if __name__ == "__main__":
    main()
