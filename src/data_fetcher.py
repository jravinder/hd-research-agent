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
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from pathlib import Path

import requests
from data_store import data_file_lock, replace_json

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
    "hd": 1,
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
    "somatic expansion": 3,
    "somatic instability": 3,
    "repeat instability": 3,
    "mismatch repair": 2,
    "dna repair": 1,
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


def _term_in_text(term: str, haystack: str) -> bool:
    """Whole-word match for short tokens so 'htt' does not match 'http'/'5-HTT',
    'cag' does not match 'cage', and 'hd' does not match 'phd'."""
    t = term.strip()
    if t in {"htt", "cag", "hd", "polyq"}:
        # Exclude hyphenated non-HD tokens like '5-htt'.
        return bool(re.search(r"(?<![a-z0-9-])" + re.escape(t) + r"(?![a-z0-9-])", haystack))
    return bool(re.search(r"\b" + re.escape(t), haystack))


def _xml_text(element) -> str:
    """Flatten XML element text, preserving nested tag content."""
    if element is None:
        return ""
    return "".join(element.itertext()).strip()


def _score_hd_relevance(title: str, abstract: str, journal: str, keywords: list[str]) -> tuple[int, list[str]]:
    """Score whether a paper is meaningfully related to Huntington's disease."""
    try:
        from src.hd_relevance import is_hd_paper
    except ImportError:
        from hd_relevance import is_hd_paper
    if not is_hd_paper(title, abstract):
        return 0, ["-not_hd_paper"]

    haystack = " ".join([title, abstract, journal, " ".join(keywords)]).lower()
    score = 0
    reasons = []

    for term, weight in HD_INCLUDE_TERMS.items():
        if _term_in_text(term, haystack):
            score += weight
            reasons.append(f"+{term}")

    for term, weight in HD_PRIORITY_TERMS.items():
        if _term_in_text(term, haystack):
            score += weight

    for term, weight in HD_EXCLUDE_TERMS.items():
        if _term_in_text(term, haystack):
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
        returned_pmids = {
            pmid for pmid in (
                record.findtext("./MedlineCitation/PMID", "")
                for record in root.findall("./PubmedArticle")
            ) if pmid
        }
        # PubMed may return a book record for a search hit; it is intentionally
        # excluded from paper cards, but still proves that ID was fetched.
        returned_pmids.update(
            pmid for pmid in (
                record.findtext("./BookDocument/PMID", "")
                for record in root.findall("./PubmedBookArticle")
            ) if pmid
        )
        missing_pmids = set(pmids) - returned_pmids
        if missing_pmids:
            raise ValueError(f"PubMed omitted details for {len(missing_pmids)} matched IDs")
        papers = []
        skipped = []
        for article in root.findall(".//PubmedArticle"):
            medline = article.find(".//MedlineCitation")
            art = medline.find(".//Article")
            pmid = medline.findtext(".//PMID", "")
            title = _xml_text(art.find(".//ArticleTitle"))
            abstract_parts = art.findall(".//Abstract/AbstractText")
            abstract = " ".join(_xml_text(t) for t in abstract_parts).strip()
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
                "abstract": abstract[:500],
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


def fetch_trials(condition="Huntington Disease", page_size=100, max_pages=10):
    """Fetch all active HD trials, following pagination.

    Return None on failure or if the result does not fit in max_pages (a
    partial list must not be shown as the total), [] on valid no matches.
    """
    print(f"  ClinicalTrials.gov: searching '{condition}'...")
    params = {
        "query.cond": condition,
        "filter.overallStatus": "RECRUITING,ACTIVE_NOT_RECRUITING,ENROLLING_BY_INVITATION",
        "pageSize": page_size,
        "countTotal": "true",
        "format": "json",
    }
    try:
        studies = []
        expected_total = None
        for page_index in range(max_pages):
            resp = requests.get(CT_API, params=params, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            page = data["studies"]
            if not isinstance(page, list):
                raise ValueError("ClinicalTrials.gov did not return a studies list")
            if page_index == 0:
                expected_total = data.get("totalCount")
                if (not isinstance(expected_total, int) or isinstance(expected_total, bool)
                        or expected_total < 0):
                    raise ValueError("ClinicalTrials.gov did not return a valid total count")
            studies.extend(page)
            if len(studies) > expected_total:
                raise ValueError("ClinicalTrials.gov returned more studies than its total count")
            token = data.get("nextPageToken")
            if not token:
                break
            params["pageToken"] = token
        else:
            raise ValueError(f"More than {max_pages} pages of trials; refusing a partial count")
        if len(studies) != expected_total:
            raise ValueError("ClinicalTrials.gov returned an incomplete trial list")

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
            if isinstance(enrollment_info, dict):
                enrollment = enrollment_info.get("count", 0) or 0
                enrollment_type = enrollment_info.get("type") or ""
            else:
                enrollment = 0
                enrollment_type = ""

            nct_id = ident.get("nctId", "")
            if not isinstance(nct_id, str) or not nct_id.strip():
                raise ValueError("ClinicalTrials.gov returned a study without an NCT ID")
            status = status_mod.get("overallStatus")
            if not isinstance(status, str) or not status.strip():
                raise ValueError("ClinicalTrials.gov returned a study without an overall status")
            trials.append({
                "nct_id": nct_id,
                "title": ident.get("briefTitle", ""),
                "status": status,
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
            title = (item.findtext("title") or "").strip()
            link = (item.findtext("link") or "").strip()
            if not title or not link:
                raise ValueError("HDBuzz RSS item is missing a title or link")
            articles.append({
                "title": title,
                "link": link,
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
    # Platform API now requires Pagination.index (Int!). Omitting it returns
    # a GraphQL error and has failed every refresh since 2026-09-12.
    try:
        resp = requests.post(
            "https://api.platform.opentargets.org/api/v4/graphql",
            json={"query": OPEN_TARGETS_QUERY},
            timeout=15,
        )
        try:
            resp.raise_for_status()
        except requests.HTTPError as e:
            # Surface the response body (e.g. schema validation messages)
            # instead of a bare "400 Bad Request" that hides the real cause.
            raise ValueError(f"Open Targets HTTP {resp.status_code}: {resp.text[:500]}") from e
        payload = resp.json()
        if payload.get("errors"):
            raise ValueError(f"Open Targets returned GraphQL errors: {payload['errors']}")
        rows = payload["data"]["disease"]["associatedTargets"]["rows"]
        if not isinstance(rows, list):
            raise ValueError("Open Targets did not return target rows")
        targets = []
        for r in rows:
            t = r.get("target", {})
            symbol = t.get("approvedSymbol", "")
            if not isinstance(symbol, str) or not symbol.strip():
                raise ValueError("Open Targets returned a row without a target symbol")
            targets.append({
                "symbol": symbol,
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
    fetched = {
        "papers": fetch_pubmed(),
        "trials": fetch_trials(),
        "hdbuzz": fetch_hdbuzz(),
        "targets": fetch_open_targets(),
    }

    now = datetime.now().isoformat()
    with data_file_lock(DATA_FILE):
        # Read after network requests: another refresh or Scout may have saved
        # newer data while this run was waiting on an upstream source.
        previous = _load_existing()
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
        replace_json(DATA_FILE, data)

    print(f"\n{'='*50}")
    print(f"Results saved to {DATA_FILE}")
    print(f"  Papers: {data['stats']['papers_count']}")
    print(f"  Trials: {data['stats']['trials_count']} ({data['stats']['recruiting_count']} recruiting)")
    print(f"  HDBuzz articles: {data['stats']['hdbuzz_count']}")
    print(f"  Targets: {data['stats']['targets_count']}")
    print(f"  Enrollment field sum: {data['stats']['total_enrollment']} (actual {data['stats']['actual_enrollment']}, estimated {data['stats']['anticipated_enrollment']})")
    print(f"{'='*50}\n")

    return data


def main():
    data = run()
    sources = data.get("source_status", {})
    return 0 if all(sources.get(key, {}).get("status") == "ok"
                    for key in ("papers", "trials", "hdbuzz", "targets")) else 1


if __name__ == "__main__":
    raise SystemExit(main())
