"""Data Fetcher — pulls fresh HD data from all public sources and writes data.json.

Sources:
  - PubMed (papers)
  - ClinicalTrials.gov (active trials)
  - HDBuzz RSS (community news)
  - HDSA pipeline page
  - Open Targets (drug-target associations)

Runs on schedule. Output: data/data.json consumed by the landing page.
"""

import json
import os
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

import requests

DATA_DIR = Path(__file__).parent.parent / "data"
DATA_FILE = DATA_DIR / "data.json"

PUBMED_SEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
CT_API = "https://clinicaltrials.gov/api/v2/studies"


OPEN_TARGETS_QUERY = """
    query {
      disease(efoId: "MONDO_0007739") {
        name
        associatedTargets(page: {index: 0, size: 20}) {
          rows {
            target { approvedSymbol approvedName }
            score
          }
        }
      }
    }
    """


def trial_enrollment_summary(trials):
    """Sum enrollment from the same trial records the page renders.

    ClinicalTrials.gov stores an enrollment count plus a type of ACTUAL or
    ANTICIPATED. Those are not interchangeable, and they are not unique patients.
    """
    studies = [row for row in (trials or []) if isinstance(row, dict)]

    def count(row):
        try:
            return int(row.get("enrollment") or 0)
        except (TypeError, ValueError):
            return 0

    actual = anticipated = untyped = 0
    for row in studies:
        value = count(row)
        kind = str(row.get("enrollment_type") or "").upper()
        if kind == "ACTUAL":
            actual += value
        elif kind in {"ANTICIPATED", "ESTIMATED"}:
            anticipated += value
        else:
            untyped += value
    return {
        "studies": len(studies),
        "recruiting": sum(1 for row in studies if row.get("status") == "RECRUITING"),
        "actual": actual,
        "anticipated": anticipated,
        "untyped": untyped,
        "total": actual + anticipated + untyped,
    }


def enrollment_blurb(summary):
    """One sentence whose figures are exactly the summary of the rendered rows.

    ClinicalTrials.gov calls a planned count ESTIMATED or ANTICIPATED. Those
    must not be labeled as patients already enrolled.
    """
    parts = [
        f"{summary['studies']} tracked studies",
        f"{summary['actual']:,} recorded as actual enrollment",
        f"{summary['anticipated']:,} recorded as estimated enrollment",
    ]
    if summary["untyped"]:
        parts.append(f"{summary['untyped']:,} enrollment counts with no type")
    parts.append(f"{summary['recruiting']} recruiting now")
    return (
        ", ".join(parts) + ". "
        "These figures are the sum of the ClinicalTrials.gov enrollment fields in this table, "
        "not a count of unique patients."
    )


HDBUZZ_RSS = "https://en.hdbuzz.net/feed"


HD_INCLUDE_TERMS = {
    "huntington disease": 6,
    "huntington's disease": 6,
    "hd ": 1,
    " hd": 1,
    "huntingtin": 5,
    "htt": 3,
    "polyglutamine": 3,
    "polyq": 3,
    "cag": 1,
    "chorea": 1,
    "striatal": 2,
    "basal ganglia": 2,
}

HD_PRIORITY_TERMS = {
    "treatment": 2,
    "therapy": 2,
    "therapeutic": 2,
    "trial": 2,
    "gene therapy": 2,
    "biomarker": 2,
    "review": 1,
    "mechanism": 1,
    "drug": 1,
    "repurpos": 2,
}

HD_EXCLUDE_TERMS = {
    "atrial fibrillation": 6,
    "cardiovascular": 4,
    "arrhythmia": 4,
    "myocard": 4,
    "cancer": 3,
    "tumor": 3,
    "diabetes": 2,
}


def _xml_text(element) -> str:
    """Flatten XML element text, preserving nested tag content."""
    if element is None:
        return ""
    return "".join(element.itertext()).strip()


def _score_hd_relevance(title: str, abstract: str, journal: str, keywords: list[str]) -> tuple[int, list[str]]:
    """Score whether a paper is meaningfully related to Huntington's disease."""
    haystack = " ".join([title, abstract, journal, " ".join(keywords)]).lower()
    score = 0
    reasons = []

    for term, weight in HD_INCLUDE_TERMS.items():
        if term in haystack:
            score += weight
            reasons.append(f"+{term}")

    for term, weight in HD_PRIORITY_TERMS.items():
        if term in haystack:
            score += weight

    for term, weight in HD_EXCLUDE_TERMS.items():
        if term in haystack:
            score -= weight
            reasons.append(f"-{term}")

    if "huntington" in title.lower():
        score += 3
    if "huntington" in abstract.lower():
        score += 2

    return score, reasons


def fetch_pubmed(
    query='("Huntington Disease"[Title/Abstract] OR "Huntington Disease"[MeSH Terms] OR huntingtin[Title/Abstract] OR HTT[Title/Abstract])',
    days=30,
    max_results=20,
):
    """Fetch recent HD papers from PubMed."""
    print(f"  PubMed: searching '{query}' (last {days} days)...")
    min_date = (datetime.now() - timedelta(days=days)).strftime("%Y/%m/%d")
    max_date = datetime.now().strftime("%Y/%m/%d")

    params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results * 3,
        "sort": "relevance",
        "datetype": "pdat",
        "mindate": min_date,
        "maxdate": max_date,
        "retmode": "json",
    }
    try:
        resp = requests.get(PUBMED_SEARCH, params=params, timeout=30)
        resp.raise_for_status()
        search_result = resp.json()
        if "esearchresult" not in search_result:
            raise ValueError("PubMed search response missing esearchresult")
        pmids = search_result["esearchresult"].get("idlist", [])
        print(f"  PubMed: found {len(pmids)} papers")

        if not pmids:
            return []

        # Fetch details
        resp2 = requests.get(PUBMED_FETCH, params={
            "db": "pubmed", "id": ",".join(pmids), "retmode": "xml"
        }, timeout=60)
        resp2.raise_for_status()

        root = ET.fromstring(resp2.text)
        articles = root.findall(".//PubmedArticle")
        if not articles:
            raise ValueError("PubMed efetch returned no parseable articles for a non-empty id list")
        papers = []
        skipped = []
        for article in articles:
            medline = article.find(".//MedlineCitation")
            art = medline.find(".//Article")
            pmid = medline.findtext(".//PMID", "")
            title = _xml_text(art.find(".//ArticleTitle"))
            abstract_parts = art.findall(".//Abstract/AbstractText")
            abstract = " ".join(_xml_text(t) for t in abstract_parts).strip()[:500]
            journal = art.findtext(".//Journal/Title", "")
            kw_list = medline.findall(".//KeywordList/Keyword")
            keywords = [_xml_text(kw) for kw in kw_list if _xml_text(kw)]

            pub_date_el = art.find(".//Journal/JournalIssue/PubDate")
            pub_date = ""
            if pub_date_el is not None:
                year = pub_date_el.findtext("Year", "")
                month = pub_date_el.findtext("Month", "")
                pub_date = f"{year} {month}".strip()

            author_list = art.findall(".//AuthorList/Author")
            authors = ", ".join(
                f"{a.findtext('LastName', '')} {a.findtext('Initials', '')}"
                for a in author_list[:3]
            )

            score, reasons = _score_hd_relevance(title, abstract, journal, keywords)
            if score < 6:
                skipped.append((pmid, title[:80], score, reasons[:3]))
                continue

            papers.append({
                "pmid": pmid,
                "title": title,
                "abstract": abstract,
                "journal": journal,
                "pub_date": pub_date,
                "authors": authors,
                "keywords": keywords[:8],
                "hd_relevance_score": score,
                "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
            })
        papers.sort(key=lambda p: (p.get("hd_relevance_score", 0), p.get("pub_date", "")), reverse=True)
        papers = papers[:max_results]
        print(f"  PubMed: kept {len(papers)} HD-relevant papers")
        if skipped:
            sample = "; ".join(f"{pmid}:{score}" for pmid, _, score, _ in skipped[:5])
            print(f"  PubMed: skipped {len(skipped)} weak matches ({sample})")
        return papers
    except Exception as e:
        print(f"  PubMed ERROR: {e}")
        return None


def fetch_trials(condition="Huntington Disease", max_results=30):
    """Fetch active HD clinical trials from ClinicalTrials.gov."""
    print(f"  ClinicalTrials.gov: searching '{condition}'...")
    params = {
        "query.cond": condition,
        "filter.overallStatus": "RECRUITING,ACTIVE_NOT_RECRUITING,ENROLLING_BY_INVITATION",
        "pageSize": max_results,
        "format": "json",
    }
    try:
        resp = requests.get(CT_API, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if "studies" not in data:
            raise ValueError("ClinicalTrials.gov response missing studies")

        trials = []
        for study in data["studies"]:
            proto = study.get("protocolSection", {})
            ident = proto.get("identificationModule", {})
            status_mod = proto.get("statusModule", {})
            design = proto.get("designModule", {})
            sponsor_mod = proto.get("sponsorCollaboratorsModule", {})
            arms = proto.get("armsInterventionsModule", {})

            interventions = arms.get("interventions", [])
            intervention_names = [i.get("name", "") for i in interventions[:3]]
            phases = design.get("phases", [])
            enrollment_info = design.get("enrollmentInfo", {})
            if isinstance(enrollment_info, dict):
                enrollment = enrollment_info.get("count", 0) or 0
                enrollment_type = enrollment_info.get("type") or ""
            else:
                enrollment = 0
                enrollment_type = ""

            nct_id = ident.get("nctId", "")
            trials.append({
                "nct_id": nct_id,
                "title": ident.get("briefTitle", ""),
                "status": status_mod.get("overallStatus", ""),
                "phase": ", ".join(phases) if phases else "N/A",
                "sponsor": sponsor_mod.get("leadSponsor", {}).get("name", ""),
                "intervention": "; ".join(intervention_names),
                "enrollment": enrollment,
                "enrollment_type": enrollment_type,
                "url": f"https://clinicaltrials.gov/study/{nct_id}",
                "start_date": status_mod.get("startDateStruct", {}).get("date", ""),
            })

        print(f"  ClinicalTrials.gov: found {len(trials)} active trials")
        return trials
    except Exception as e:
        print(f"  ClinicalTrials.gov ERROR: {e}")
        return None


def fetch_hdbuzz():
    """Fetch latest articles from HDBuzz RSS feed."""
    print("  HDBuzz: fetching RSS feed...")
    try:
        resp = requests.get(HDBUZZ_RSS, timeout=15)
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
        if root.tag != "rss" or root.find("channel") is None:
            raise ValueError("HDBuzz response is not a valid RSS feed")

        articles = []
        for item in root.findall(".//item")[:10]:
            articles.append({
                "title": item.findtext("title", ""),
                "link": item.findtext("link", ""),
                "pub_date": item.findtext("pubDate", ""),
                "description": (item.findtext("description", "") or "")[:300],
            })
        print(f"  HDBuzz: found {len(articles)} articles")
        return articles
    except Exception as e:
        print(f"  HDBuzz ERROR: {e}")
        return None


def fetch_open_targets():
    """Fetch HD-associated targets from Open Targets."""
    print("  Open Targets: fetching HD disease associations...")
    # Platform API now requires Pagination.index (Int!). Omitting it returns
    # a GraphQL error and has failed every refresh since 2026-09-12.
    try:
        resp = requests.post(
            "https://api.platform.opentargets.org/api/v4/graphql",
            json={"query": OPEN_TARGETS_QUERY},
            timeout=15,
        )
        resp.raise_for_status()
        payload = resp.json()
        if payload.get("errors"):
            raise ValueError(f"Open Targets GraphQL errors: {payload['errors']}")
        if "data" not in payload:
            raise ValueError("Open Targets response missing data")
        data = payload["data"].get("disease", {})
        rows = data.get("associatedTargets", {}).get("rows", [])
        targets = []
        for r in rows:
            t = r.get("target", {})
            targets.append({
                "symbol": t.get("approvedSymbol", ""),
                "name": t.get("approvedName", ""),
                "score": round(r.get("score", 0), 3),
            })
        print(f"  Open Targets: found {len(targets)} associated targets")
        return targets
    except Exception as e:
        print(f"  Open Targets ERROR: {e}")
        return None


def run():
    """Fetch all sources and write data.json."""
    print(f"\n{'='*50}")
    print(f"HD Data Fetcher — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}\n")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    previous = {}
    if DATA_FILE.exists():
        # A corrupt cache must not be silently discarded and overwritten —
        # surface it so a human notices, rather than quietly resetting to {}.
        with open(DATA_FILE) as f:
            previous = json.load(f)

    fetched = {
        "papers": fetch_pubmed(),
        "trials": fetch_trials(),
        "hdbuzz": fetch_hdbuzz(),
        "targets": fetch_open_targets(),
    }

    # Each fetch_* function returns None when the fetch itself failed
    # (network/proxy blocked, malformed payload) and a list — possibly empty —
    # on a genuine success. Only a None falls back to the cached values; a
    # real zero-result success must be allowed to replace old cached items.
    now_iso = datetime.now().isoformat()
    data = {}
    stale_sources = []
    for key, fresh in fetched.items():
        prev_items = previous.get(key, [])
        if fresh is None:
            data[key] = prev_items
            stale_sources.append(key)
        else:
            data[key] = fresh

    all_fresh = all(v is not None for v in fetched.values())
    data["last_updated"] = now_iso if all_fresh else previous.get("last_updated")
    if stale_sources:
        data["stale_sources"] = stale_sources
        print(f"  WARNING: {stale_sources} failed to fetch — kept cached data instead of overwriting")

    # Per-source freshness, consumed by build_site.py's build_source_freshness().
    # A source's own last_updated only advances on a run where it actually
    # returned fresh results; on failure it keeps the last successful
    # timestamp instead of resetting, so the dashboard can show "PubMed synced
    # 3 days ago, ClinicalTrials.gov synced today" rather than one aggregate
    # snapshot date that hides which individual source is stale.
    prev_source_status = previous.get("source_status") or {}
    source_status = {}
    for key, fresh in fetched.items():
        prev_status = prev_source_status.get(key) if isinstance(prev_source_status, dict) else None
        prev_last_updated = prev_status.get("last_updated") if isinstance(prev_status, dict) else None
        if prev_last_updated is None and previous.get(key):
            # No per-source history yet, but this source has cached items from
            # a prior run — that run's legacy global timestamp is the best
            # known estimate of this source's own last successful sync.
            prev_last_updated = previous.get("last_updated")
        source_status[key] = {
            "status": "ok" if fresh is not None else "error",
            "last_updated": now_iso if fresh is not None else prev_last_updated,
            "last_attempt": now_iso,
        }
    data["source_status"] = source_status

    # Summary stats
    enrollment = trial_enrollment_summary(data["trials"])
    data["stats"] = {
        "papers_count": len(data["papers"]),
        "trials_count": enrollment["studies"],
        "hdbuzz_count": len(data["hdbuzz"]),
        "targets_count": len(data["targets"]),
        "total_enrollment": enrollment["total"],
        "actual_enrollment": enrollment["actual"],
        "anticipated_enrollment": enrollment["anticipated"],
        "untyped_enrollment": enrollment["untyped"],
        "recruiting_count": enrollment["recruiting"],
    }

    # Write to a hidden temp file and atomically replace, so a write failure
    # (full disk, permissions) can never leave data.json half-written or
    # corrupted — os.replace either fully succeeds or the original is untouched.
    tmp_path = DATA_DIR / f".{DATA_FILE.name}"
    try:
        with open(tmp_path, "w") as f:
            json.dump(data, f, indent=2, default=str)
        os.replace(tmp_path, DATA_FILE)
    except OSError:
        if tmp_path.exists():
            tmp_path.unlink()
        raise

    print(f"\n{'='*50}")
    print(f"Results saved to {DATA_FILE}")
    print(f"  Papers: {data['stats']['papers_count']}")
    print(f"  Trials: {data['stats']['trials_count']} ({data['stats']['recruiting_count']} recruiting)")
    print(f"  HDBuzz articles: {data['stats']['hdbuzz_count']}")
    print(f"  Targets: {data['stats']['targets_count']}")
    print(f"  Enrollment field sum: {data['stats']['total_enrollment']} (actual {data['stats']['actual_enrollment']}, estimated {data['stats']['anticipated_enrollment']})")
    print(f"{'='*50}\n")

    return data


if __name__ == "__main__":
    run()
