"""Clinical reality-check for AI-generated drug hypotheses.

Cross-references each drug in data/hypotheses_tracker.json against
ClinicalTrials.gov (REST API v2) to answer one grounding question:
"Is this AI hypothesis actually being tested in a real Huntington's trial?"

This is a credibility layer. The hypotheses are LLM triage artifacts; this
tags each with real-world trial evidence so readers can tell which ideas
have clinical momentum versus which are pure speculation.

Writes data/clinical_validation.json:
  { "validated_at": ISO,
    "results": { "<hyp_id>": {
        "drug": str, "search_terms": [...],
        "trials": [{nct_id, title, phase, status}],
        "hd_trial_count": int,
        "verdict": "in_hd_trials" | "drug_in_other_trials" | "no_trials_found" | "not_checked"
    }}}

No API key needed. Pure stdlib + requests.
"""

import json
import re
import time
from datetime import datetime
from pathlib import Path

import requests

try:
    from .data_store import replace_json
except ImportError:  # Direct script execution from src/.
    from data_store import replace_json

ROOT = Path(__file__).parent.parent
TRACKER = ROOT / "data" / "hypotheses_tracker.json"
OUT = ROOT / "data" / "clinical_validation.json"

CTGOV = "https://clinicaltrials.gov/api/v2/studies"

# Map messy hypothesis drug labels to clean search terms.
# A hypothesis like "Rifaximin / gut microbiome modulators (sodium butyrate...)"
# should search for the concrete drug names, not the whole descriptor.
def search_terms_for(drug_label: str) -> list[str]:
    # Take the first named agent plus alternatives separated by a spaced slash.
    # Receptor names such as CDK4/6 have no spaces and remain intact.
    terms = []
    primary = re.split(r"\s+/\s+|\(", drug_label)[0].strip()
    if primary:
        terms.append(primary)
    main_label = drug_label.split("(", 1)[0]
    for piece in re.split(r"\s+/\s+", main_label)[1:]:
        terms.append(piece.strip())
    # Pull concrete agent names out of parentheses (e.g. "efavirenz", "ascorbate, decitabine")
    for m in re.findall(r"\(([^)]*)\)", drug_label):
        for piece in re.split(r"\s+/\s+|;|(?<!\d),|,(?!\d)", m):  # keep "7,8-DHF" whole
            piece = piece.strip()
            # keep short, drug-like tokens; drop descriptive phrases
            if piece and len(piece.split()) <= 3 and not piece.lower().startswith(("e.g", "etc")):
                terms.append(piece)
    # Dedupe, drop generic words
    generic = {"modulators", "inhibitors", "activators", "agents", "probiotics"}
    generic_suffixes = (" modulators", " inhibitors", " activators", " agonists",
                        " antagonists", " therapy", " restorers", " regulators",
                        " enhancers", " stabilizers", " blockers")
    cleaned = []
    for t in terms:
        if t.lower() in generic or t.lower().endswith(generic_suffixes):
            continue
        if t and t not in cleaned:
            cleaned.append(t)
    return cleaned[:4]


def _words(text) -> str:
    return " " + re.sub(r"[^a-z0-9]+", " ", str(text).casefold()).strip() + " "


def _names_agent(name, term) -> bool:
    """True when the intervention name holds the search term as whole words.
    "Nicotinamide Riboside (NR)" names "Nicotinamide Riboside";
    "TCID50 Vaccine" does not name "Tcid"."""
    wanted = _words(term)
    return wanted.strip() != "" and wanted in _words(name)


def query_ctgov(term: str, hd_only: bool, max_pages: int | None = None):
    """Query ClinicalTrials.gov v2. Returns list of trial dicts."""
    if max_pages is None:
        max_pages = MAX_CTGOV_PAGES if hd_only else 1
    query = {
        "query.intr": term,
        "pageSize": 20,
    }
    if hd_only:
        query["query.cond"] = "Huntington"
        query["countTotal"] = "true"
    try:
        r = requests.get(CTGOV, params=query, timeout=20)
        if not r.ok:
            raise RuntimeError("ClinicalTrials.gov lookup failed")
        payload = r.json()
        studies = payload.get("studies") if isinstance(payload, dict) else None
        if not isinstance(studies, list):
            raise ValueError("ClinicalTrials.gov returned no studies list")
        expected_total = payload.get("totalCount") if hd_only else None
        if hd_only and (not isinstance(expected_total, int) or isinstance(expected_total, bool)
                        or expected_total < 0):
            raise ValueError("ClinicalTrials.gov returned no valid total count")
        out = []
        for s in _with_later_pages(studies, payload, query, max_pages=max_pages,
                                   expected_total=expected_total):
            ps = s.get("protocolSection", {})
            interventions = ps.get("armsInterventionsModule", {}).get("interventions", [])
            names = [n for i in interventions
                     for n in [i.get("name", "")] + list(i.get("otherNames") or [])]
            if not any(_names_agent(n, term) for n in names):
                continue
            idm = ps.get("identificationModule", {})
            stat = ps.get("statusModule", {})
            design = ps.get("designModule", {})
            out.append({
                "nct_id": idm.get("nctId", ""),
                "title": idm.get("briefTitle", "")[:120],
                "phase": ", ".join(design.get("phases", [])) or "N/A",
                "status": stat.get("overallStatusValue", "") or stat.get("overallStatus", ""),
            })
        return out
    except Exception as exc:
        raise RuntimeError("ClinicalTrials.gov lookup failed") from exc


MAX_CTGOV_PAGES = 20


def _with_later_pages(studies, payload, query, max_pages: int = MAX_CTGOV_PAGES,
                      expected_total: int | None = None):
    """Yield first-page studies, then follow nextPageToken. An HD trial on
    page two must count. For non-HD fallback (max_pages=1), stop after the
    first page so common drugs with >400 non-HD trials do not abort."""
    seen = set()
    pages = 1
    received = 0
    while True:
        received += len(studies)
        if expected_total is not None and received > expected_total:
            raise RuntimeError("ClinicalTrials.gov returned more studies than its total count")
        for s in studies:
            nct = s.get("protocolSection", {}).get("identificationModule", {}).get("nctId", "")
            if nct and nct in seen:
                continue
            seen.add(nct)
            yield s
        token = payload.get("nextPageToken")
        if not token:
            if expected_total is not None and received != expected_total:
                raise RuntimeError("ClinicalTrials.gov returned an incomplete study list")
            return
        if max_pages == 1:
            return
        if pages >= max_pages:
            raise RuntimeError(f"ClinicalTrials.gov results exceed {max_pages} pages")
        r = requests.get(CTGOV, params={**query, "pageToken": token}, timeout=20)
        r.raise_for_status()
        payload = r.json()
        studies = payload.get("studies")
        if not isinstance(studies, list):
            raise ValueError("ClinicalTrials.gov returned no studies list")
        pages += 1


def validate():
    with open(TRACKER) as handle:
        tracker = json.load(handle)
    results = {}

    for h in tracker.get("hypotheses", []):
        hid = h["id"]
        label = h["drug"]
        terms = search_terms_for(label)
        print(f"\n{hid}: {label[:50]}")
        print(f"  terms: {terms}")

        hd_trials = []
        any_trials = []
        for term in terms:
            hd = query_ctgov(term, hd_only=True)
            time.sleep(0.5)
            if hd:
                hd_trials.extend(hd)
            else:
                # fall back: is the drug in ANY trial (other diseases)?
                other = query_ctgov(term, hd_only=False)
                time.sleep(0.5)
                any_trials.extend(other[:3])

        # Dedupe by nct_id
        def dedupe(rows):
            seen, out = set(), []
            for r in rows:
                if r["nct_id"] and r["nct_id"] not in seen:
                    seen.add(r["nct_id"]); out.append(r)
            return out

        hd_trials = dedupe(hd_trials)
        any_trials = dedupe(any_trials)

        if not terms:
            # No ClinicalTrials.gov request ran, so absence cannot be inferred.
            verdict = "not_checked"
        elif hd_trials:
            verdict = "in_hd_trials"
        elif any_trials:
            verdict = "drug_in_other_trials"
        else:
            verdict = "no_trials_found"

        print(f"  -> {verdict} (HD trials: {len(hd_trials)})")
        results[hid] = {
            "drug": label,
            "search_terms": terms,
            "trials": hd_trials[:5],
            "other_trials": any_trials[:3],
            "hd_trial_count": len(hd_trials),
            "verdict": verdict,
        }

    payload = {
        "validated_at": datetime.now().isoformat(),
        "source": "ClinicalTrials.gov API v2",
        "results": results,
    }
    replace_json(OUT, payload)

    # Summary
    counts = {}
    for r in results.values():
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    print(f"\n{'='*50}")
    print("Clinical validation summary:")
    for v, c in counts.items():
        print(f"  {v}: {c}")
    print(f"  Written to {OUT}")
    print(f"{'='*50}")


if __name__ == "__main__":
    validate()
