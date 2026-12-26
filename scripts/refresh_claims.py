"""Fetch compact trial histories and PubMed metadata missing from the short home feeds."""
import json
import re

from datetime import datetime, timezone
from pathlib import Path

import requests

from build_claims import matches, drug_named, matched_alias

DATA = Path(__file__).resolve().parents[1] / "data"


def fetch(url, **params):
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    return response.json()


def record_status(current, previous):
    """Keep observed transitions. A registry edit alone is not a transition."""
    changes = list(previous.get("changes", []))
    if previous.get("status") and previous["status"] != current["status"]:
        changes.append(dict(date=current["updated"], old=previous["status"], new=current["status"]))
    return dict(current, changes=changes)


def trial(nct):
    record = fetch("https://clinicaltrials.gov/api/v2/studies/" + nct)["protocolSection"]
    status = record["statusModule"]
    return dict(title=record["identificationModule"]["briefTitle"],
                posted=status["studyFirstPostDateStruct"]["date"],
                updated=status["lastUpdatePostDateStruct"]["date"],
                status=status["overallStatus"])


def papers(names):
    terms = " OR ".join(f'TITLE_ABS:"{name}"' for name in names)
    query = f'({terms}) AND SRC:MED AND TITLE_ABS:huntington* AND PUB_TYPE:"Journal Article"'
    result = fetch("https://www.ebi.ac.uk/europepmc/webservices/rest/search",
                   query=query, format="json", resultType="core", pageSize=1000)
    if result["hitCount"] > 1000:
        raise ValueError("Programme exceeds single page of Europe PMC results")
    records = []
    for p in result["resultList"]["result"]:
        if not p.get("pmid") or not p.get("firstPublicationDate"):
            continue
        record = paper_record(p)
        if drug_named(names, p["title"]):
            records.append(record)
        elif alias := matched_alias(names, re.sub("<[^>]+>", " ", p.get("abstractText") or "")):
            records.append(dict(record, abstract_match=alias))
    return records


def paper_record(p):
    day = p["firstPublicationDate"]
    record = dict(pmid=p["pmid"], title=p["title"], date=day,
                  citations=p.get("citedByCount"), kind=p.get("pubType", ""))
    # Year-only entries appear as Jan 1, sometimes months before the trial.
    if day.endswith("-01-01") and p.get("firstIndexDate"):
        record.update(date=p["firstIndexDate"], indexed=True)
    return record


def main():
    programmes = json.loads((DATA / "claim_programmes.json").read_text())
    feed = json.loads((DATA / "data.json").read_text())
    cache = DATA / "claim_sources.json"
    previous = json.loads(cache.read_text()) if cache.exists() else {}
    discovered = {}
    trials, literature = {}, {}
    for p in programmes:
        key = p["origin"]
        known = [key, *p["trials"]]
        extra = set(previous.get("discovered", {}).get(key, []))
        for t in feed["trials"]:
            if re.fullmatch(r"NCT[0-9]{8}", t["nct_id"]) and matches(p, t["title"] + " " + t.get("intervention", "")):
                extra.add(t["nct_id"])
        discovered[key] = sorted(extra.difference(known))
        for nct in known + discovered[key]:
            trials[nct] = record_status(trial(nct), previous.get("trials", {}).get(nct, {}))
        literature[key] = papers(p["names"])
    snapshot = dict(checked=datetime.now(timezone.utc).date().isoformat(),
                    trials=trials, papers=literature, discovered=discovered)
    (DATA / "claim_sources.json").write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
