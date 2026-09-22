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
import tempfile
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
    """Fetch recent HD papers; return None on failure, [] on valid no matches."""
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
        pmids = resp.json()["esearchresult"]["idlist"]
        if not isinstance(pmids, list):
            raise ValueError("PubMed did not return an ID list")
        print(f"  PubMed: found {len(pmids)} papers")

        if not pmids:
            return []

        # Fetch details
        resp2 = requests.get(PUBMED_FETCH, params={
            "db": "pubmed", "id": ",".join(pmids), "retmode": "xml"
        }, timeout=60)
        resp2.raise_for_status()

        root = ET.fromstring(resp2.text)
        if root.tag != "PubmedArticleSet" or not root.findall(".//PubmedArticle"):
            raise ValueError("PubMed returned no article details for matched IDs")
        papers = []
        skipped = []
        for article in root.findall(".//PubmedArticle"):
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
    """Fetch active HD trials; return None on failure, [] on valid no matches."""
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
        studies = data["studies"]
        if not isinstance(studies, list):
            raise ValueError("ClinicalTrials.gov did not return a studies list")

        trials = []
        for study in studies:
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
            enrollment = enrollment_info.get("count", 0) if isinstance(enrollment_info, dict) else 0

            nct_id = ident.get("nctId", "")
            trials.append({
                "nct_id": nct_id,
                "title": ident.get("briefTitle", ""),
                "status": status_mod.get("overallStatus", ""),
                "phase": ", ".join(phases) if phases else "N/A",
                "sponsor": sponsor_mod.get("leadSponsor", {}).get("name", ""),
                "intervention": "; ".join(intervention_names),
                "enrollment": enrollment,
                "url": f"https://clinicaltrials.gov/study/{nct_id}",
                "start_date": status_mod.get("startDateStruct", {}).get("date", ""),
            })

        print(f"  ClinicalTrials.gov: found {len(trials)} active trials")
        return trials
    except Exception as e:
        print(f"  ClinicalTrials.gov ERROR: {e}")
        return None


def fetch_hdbuzz():
    """Fetch HDBuzz RSS; return None on failure, [] for a valid empty feed."""
    print("  HDBuzz: fetching RSS feed...")
    try:
        resp = requests.get(HDBUZZ_RSS, timeout=15)
        resp.raise_for_status()
        root = ET.fromstring(resp.text)
        if root.tag != "rss" or root.find("channel") is None:
            raise ValueError("HDBuzz did not return an RSS channel")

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
    """Fetch HD targets; return None on failure, [] on valid no matches."""
    print("  Open Targets: fetching HD disease associations...")
    query = """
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
    try:
        resp = requests.post(
            "https://api.platform.opentargets.org/api/v4/graphql",
            json={"query": query},
            timeout=15,
        )
        if resp.status_code >= 400:
            # Surface the GraphQL error body (e.g. schema validation messages)
            # instead of a bare "400 Bad Request" that hides the real cause.
            raise ValueError(f"Open Targets HTTP {resp.status_code}: {resp.text[:500]}")
        payload = resp.json()
        if payload.get("errors"):
            raise ValueError(f"Open Targets returned GraphQL errors: {payload['errors']}")
        rows = payload["data"]["disease"]["associatedTargets"]["rows"]
        if not isinstance(rows, list):
            raise ValueError("Open Targets did not return target rows")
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


def _load_existing() -> dict:
    """Load the cache before fetching; do not overwrite an unreadable cache."""
    # Adapted from PR266 by Claude (175842a), without its empty == failure rule.
    if not DATA_FILE.exists():
        return {}
    with open(DATA_FILE) as f:
        previous = json.load(f)
    if not isinstance(previous, dict):
        raise ValueError("Expected a data.json object")
    return previous


def run():
    """Refresh successful sources, retaining failed sources and their freshness.

    source_status records each attempt separately from its last successful
    refresh. The legacy last_updated advances only on a complete refresh.
    """
    print(f"\n{'='*50}")
    print(f"HD Data Fetcher — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}\n")

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    previous = _load_existing()

    fetched = {
        "papers": fetch_pubmed(),
        "trials": fetch_trials(),
        "hdbuzz": fetch_hdbuzz(),
        "targets": fetch_open_targets(),
    }

    now = datetime.now().isoformat()
    data = dict(previous)
    data["source_status"] = {}
    for key, value in fetched.items():
        ok = value is not None
        prior_status = previous.get("source_status", {}).get(key, {})
        last_updated = prior_status.get(
            "last_updated", previous.get("last_updated") if key in previous else None
        )
        data[key] = value if ok else previous.get(key, [])
        data["source_status"][key] = {
            "status": "ok" if ok else "error",
            "last_attempt": now,
            "last_updated": now if ok else last_updated,
        }
        if not ok:
            print(f"  WARNING: {key} fetch failed; retaining cached data")
    data["last_updated"] = (
        now if all(value is not None for value in fetched.values())
        else previous.get("last_updated")
    )

    # Summary stats
    data["stats"] = {
        "papers_count": len(data["papers"]),
        "trials_count": len(data["trials"]),
        "hdbuzz_count": len(data["hdbuzz"]),
        "targets_count": len(data["targets"]),
        "total_enrollment": sum(t.get("enrollment", 0) for t in data["trials"]),
        "recruiting_count": sum(1 for t in data["trials"] if t.get("status") == "RECRUITING"),
    }

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=DATA_FILE.parent,
                                         prefix=".data-", suffix=".json", delete=False) as f:
            temporary = Path(f.name)
            json.dump(data, f, indent=2, default=str)
        os.replace(temporary, DATA_FILE)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

    print(f"\n{'='*50}")
    print(f"Results saved to {DATA_FILE}")
    print(f"  Papers: {data['stats']['papers_count']}")
    print(f"  Trials: {data['stats']['trials_count']} ({data['stats']['recruiting_count']} recruiting)")
    print(f"  HDBuzz articles: {data['stats']['hdbuzz_count']}")
    print(f"  Targets: {data['stats']['targets_count']}")
    print(f"  Total patients enrolled: {data['stats']['total_enrollment']}")
    print(f"{'='*50}\n")

    return data


if __name__ == "__main__":
    run()
