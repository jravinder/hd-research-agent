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
        "verdict": "in_hd_trials" | "drug_in_other_trials" | "no_trials_found"
    }}}

No API key needed. Pure stdlib + requests.
"""

import json
import re
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).parent.parent
TRACKER = ROOT / "data" / "hypotheses_tracker.json"
OUT = ROOT / "data" / "clinical_validation.json"

CTGOV = "https://clinicaltrials.gov/api/v2/studies"

def _split_top_level_groups(drug_label: str) -> list[str]:
    """Split a label into its top-level 'Name (details)' groups.

    Mirrors convergence_analyzer._split_top_level_groups: many labels chain
    several distinct candidates as "Name1 (details1) / Name2 (details2) /
    Name3 (details3) — trailing rationale text" (e.g. h150: "ML-SA1 (...) /
    MK6-83 (...) / SF22 (...) — TRPML1/MCOLN1 ..."). A naive split on every
    '/' would also cut synonyms and units written *inside* a single group's
    parens (e.g. "HDAC4 ~75 nM / HDAC5 ~73 nM"), so '/' and the trailing
    rationale '—' only count as separators at paren depth 0.
    """
    groups = []
    depth = 0
    current = []
    for ch in drug_label:
        if ch == "(":
            depth += 1
            current.append(ch)
        elif ch == ")":
            depth = max(0, depth - 1)
            current.append(ch)
        elif ch == "/" and depth == 0:
            groups.append("".join(current))
            current = []
        elif ch == "—" and depth == 0:
            break  # everything after a top-level em-dash is rationale, not a candidate name
        else:
            current.append(ch)
    groups.append("".join(current))
    return groups


# Map messy hypothesis drug labels to clean search terms.
# A hypothesis like "Rifaximin / gut microbiome modulators (sodium butyrate...)"
# should search for the concrete drug names, not the whole descriptor.
def search_terms_for(drug_label: str) -> list[str]:
    # Each top-level "Name (details)" group's own name (before its own paren).
    # The label's first group keeps its full lead-in text (matches the
    # pre-fix behavior for the dominant single-candidate case, e.g. "Lithium
    # carbonate"); a later chained group is only kept as a term when it's a
    # single token, since real compound codes are always one token (MK6-83,
    # Rilmenidine) while a bare continuation phrase after a '/' with no name
    # of its own reads as multiple words and would waste a ClinicalTrials.gov
    # query on a non-specific phrase instead of a second real candidate.
    terms = []
    for i, group in enumerate(_split_top_level_groups(drug_label)):
        primary = re.split(r"[(]", group)[0].strip()
        if primary and (i == 0 or len(primary.split()) == 1):
            terms.append(primary)
    # Pull concrete agent names out of parentheses (e.g. "efavirenz", "ascorbate,
    # decitabine"), also splitting on a *spaced* '/' so an in-paren synonym
    # pair like "(RG6042 / IONIS-HTTRx)" yields two searchable names instead
    # of staying one unsearchable "RG6042 / IONIS-HTTRx" string. A tight,
    # unspaced '/' (e.g. "VX15/2503", one compound's own code) is left intact
    # rather than split into a real term plus a useless bare number — unlike
    # a local text match, a wasted term here burns a live ClinicalTrials.gov
    # API call.
    for m in re.findall(r"\(([^)]*)\)", drug_label):
        for piece in re.split(r"[,;]|\s+/\s+", m):
            piece = piece.strip()
            # keep short, drug-like tokens; drop descriptive phrases
            if piece and len(piece.split()) <= 3 and not piece.lower().startswith(("e.g", "etc")):
                terms.append(piece)
    # Dedupe, drop generic words and any fragment too short to be a real
    # search term (e.g. a bare "20" split out of "20(S)-hydroxycholesterol",
    # where the paren is part of the compound's own stereochemistry notation
    # rather than a "details" wrapper around it).
    generic = {"modulators", "inhibitors", "activators", "agents", "probiotics"}
    cleaned = []
    for t in terms:
        # A bare citation year (e.g. "... PMID 42527584, 2026") isn't a drug
        # name — h162's label is the confirmed live case (Run #287's note).
        if t.lower() in generic or len(t) < 3 or re.fullmatch(r"(19|20)\d{2}", t):
            continue
        if t not in cleaned:
            cleaned.append(t)
    return cleaned[:4]


def query_ctgov(term: str, hd_only: bool):
    """Query ClinicalTrials.gov v2. Returns list of trial dicts."""
    query = {
        "query.intr": term,
        "pageSize": 20,
        "fields": "NCTId,BriefTitle,Phase,OverallStatus,Condition",
    }
    if hd_only:
        query["query.cond"] = "Huntington"
    try:
        r = requests.get(CTGOV, params=query, timeout=20)
        if not r.ok:
            return []
        studies = r.json().get("studies", [])
        out = []
        for s in studies:
            ps = s.get("protocolSection", {})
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
    except Exception:
        return []


def validate():
    tracker = json.load(open(TRACKER))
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

        if hd_trials:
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
    json.dump(payload, open(OUT, "w"), indent=2)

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
