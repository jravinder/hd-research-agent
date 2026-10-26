"""Bounded registry keyword searches, not clinical or hypothesis validation.

Up to four extracted terms each retrieve one page (at most 20 records); aliases can overlap. Counts
are deduplicated observed matches, not exhaustive registry totals. Stored rows
are capped at five HD and three other-disease matches. Search hits do not verify
intervention identity, current activity, efficacy, safety or repurposing readiness.

The legacy output keys remain. Status/freshness distinguish successful empty
searches from failures; failed or server-truncated searches retain cached positive evidence and
never manufacture a no-trials verdict. validated_at is the last all-success run,
checked_at the current attempt. Per-row last_successful_at uses the same rule.
Cache reuse requires an exact candidate label and extracted search-term match;
an ID alone is not an evidence identity. Local display caps do not make a
completed registry search partial, but server pagination does.
"""

import json
import os
import re
import tempfile
import time
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).parent.parent
TRACKER = ROOT / "data" / "hypotheses_tracker.json"
OUT = ROOT / "data" / "clinical_validation.json"

CTGOV = "https://clinicaltrials.gov/api/v2/studies"

# Map messy hypothesis drug labels to clean search terms.
# A hypothesis like "Rifaximin / gut microbiome modulators (sodium butyrate...)"
# should search for the concrete drug names, not the whole descriptor.
def search_terms_for(drug_label: str) -> list[str]:
    # Take text before any "/" or "(" as the primary, plus parenthetical names.
    terms = []
    primary = re.split(r"[/(]", drug_label)[0].strip()
    if primary:
        terms.append(primary)
    # Pull concrete agent names out of parentheses (e.g. "efavirenz", "ascorbate, decitabine")
    for m in re.findall(r"\(([^)]*)\)", drug_label):
        for piece in re.split(r"[,;]", m):
            piece = piece.strip()
            # keep short, drug-like tokens; drop descriptive phrases
            if piece and len(piece.split()) <= 3 and not piece.lower().startswith(("e.g", "etc")):
                terms.append(piece)
    # Dedupe, drop generic words
    generic = {"modulators", "inhibitors", "activators", "agents", "probiotics"}
    cleaned = []
    for t in terms:
        if t.lower() in generic:
            continue
        if t not in cleaned:
            cleaned.append(t)
    return cleaned[:4]


def query_ctgov(term: str, hd_only: bool):
    """Return one validated response page, or an explicit safe error outcome."""
    result = {"term": term, "hd_only": hd_only, "status": "error", "error": None,
              "trials": [], "returned_count": 0, "total_count": None, "truncated": False}
    query = {
        "query.intr": term,
        "pageSize": 20,
        "fields": "NCTId,BriefTitle,Phase,OverallStatus,Condition",
        "countTotal": "true",
    }
    if hd_only:
        query["query.cond"] = "Huntington"
    try:
        r = requests.get(CTGOV, params=query, timeout=20)
        r.raise_for_status()
    except requests.RequestException:
        return {**result, "error": "request_failed"}
    try:
        payload = r.json()
        if not isinstance(payload, dict) or payload.get("error"):
            raise ValueError("Invalid payload")
        total = payload.get("totalCount")
        if total is not None and (type(total) is not int or total < 0):
            raise ValueError("Invalid total")
        studies = payload.get("studies", [] if total == 0 else None)
        token = payload.get("nextPageToken")
        if not isinstance(studies, list) or (token is not None and not isinstance(token, str)):
            raise ValueError("Invalid page")
        if total is not None and total < len(studies):
            raise ValueError("Inconsistent total")
        out = []
        for s in studies:
            ps = s["protocolSection"]
            idm = ps["identificationModule"]
            stat = ps.get("statusModule", {})
            design = ps.get("designModule", {})
            nct_id = idm["nctId"]
            title = idm.get("briefTitle", "")
            phases = design.get("phases", [])
            status = stat.get("overallStatusValue") or stat.get("overallStatus", "")
            if (not isinstance(nct_id, str) or not re.fullmatch(r"NCT[0-9]{8}", nct_id)
                    or not isinstance(title, str) or not isinstance(status, str)
                    or not isinstance(phases, list) or any(not isinstance(p, str) for p in phases)):
                raise ValueError("Invalid study")
            out.append({
                "nct_id": nct_id, "title": title[:120],
                "phase": ", ".join(phases) or "N/A", "status": status,
            })
        return {**result, "status": "ok", "trials": out, "returned_count": len(out),
                "total_count": total, "truncated": bool(token) or (total is not None and total > len(out))
                or (total is None and len(out) >= 20)}
    except (ValueError, KeyError, TypeError, AttributeError):
        return {**result, "error": "malformed_response"}


def _dedupe(rows):
    # Preserve the caller's display priority for each NCT identifier.
    seen, unique = set(), []
    for row in rows:
        if row["nct_id"] not in seen:
            seen.add(row["nct_id"])
            unique.append(row)
    return unique


def _retain_matches(current, cached):
    # Keep cached IDs inside the display cap, but refresh re-observed metadata.
    fresh = {row["nct_id"]: row for row in _dedupe(current)}
    return _dedupe([fresh.get(row["nct_id"], row) for row in cached] + current)


def validate():
    tracker = json.loads(TRACKER.read_text())
    previous = json.loads(OUT.read_text()) if OUT.exists() else {}
    if not isinstance(previous, dict) or not isinstance(previous.get("results", {}), dict):
        raise ValueError("Invalid cached search results")
    # Legacy snapshots recorded a run date without recording request success.
    legacy_snapshot_at = previous.get("legacy_snapshot_at")
    if "status" not in previous:
        legacy_snapshot_at = previous.get("validated_at")
    last_validated_at = previous.get("validated_at") if "status" in previous else None
    checked_at = datetime.now().isoformat()
    results = {}

    for h in tracker.get("hypotheses", []):
        hid = h["id"]
        label = h["drug"]
        terms = search_terms_for(label)
        print(f"\n{hid}: {label[:50]}")
        print(f"  terms: {terms}")

        old = previous.get("results", {}).get(hid, {})
        if old.get("drug") != label or old.get("search_terms") != terms:
            old = {}
        hd_trials, any_trials, queries = [], [], []
        for term in terms:
            hd = query_ctgov(term, hd_only=True)
            queries.append(hd)
            time.sleep(0.5)
            if hd["status"] == "ok" and hd["trials"]:
                hd_trials.extend(hd["trials"])
            elif hd["status"] == "ok" and not hd["truncated"]:
                # An HD request failure is unknown, not a reason to infer absence.
                other = query_ctgov(term, hd_only=False)
                queries.append(other)
                time.sleep(0.5)
                any_trials.extend(other["trials"])

        succeeded = sum(q["status"] == "ok" for q in queries)
        complete = succeeded == len(queries) and not any(q["truncated"] for q in queries)
        status = "error" if not succeeded else "ok" if complete else "partial"
        current_matches = bool(hd_trials or any_trials)
        retained = status != "ok" and bool(old.get("trials") or old.get("other_trials"))
        if retained:
            hd_trials = _retain_matches(hd_trials, old.get("trials", []))
            any_trials = _retain_matches(any_trials, old.get("other_trials", []))
        hd_trials, any_trials = _dedupe(hd_trials), _dedupe(any_trials)
        hd_count = max(len(hd_trials), old.get("hd_trial_count", 0) if retained else 0)
        other_count = max(len(any_trials), old.get("other_trial_count", 0) if retained else 0)
        hd_incomplete = any(q["hd_only"] and (q["status"] == "error" or q["truncated"]) for q in queries)
        other_incomplete = any(not q["hd_only"] and (q["status"] == "error" or q["truncated"]) for q in queries)

        if hd_trials:
            verdict = "in_hd_trials"
        elif any_trials:
            verdict = "drug_in_other_trials"
        elif status == "ok" and not any(q["truncated"] for q in queries):
            verdict = "no_trials_found"
        else:
            verdict = "unknown"

        print(f"  -> {verdict} (HD trials: {len(hd_trials)})")
        results[hid] = {
            "drug": label,
            "search_terms": terms,
            "trials": hd_trials[:5],
            "other_trials": any_trials[:3],
            "hd_trial_count": hd_count,
            "verdict": verdict,
            "status": status,
            "evidence_status": ("mixed" if current_matches else "retained") if retained else
                               "current" if status == "ok" or current_matches else "unavailable",
            "checked_at": checked_at,
            "last_successful_at": checked_at if status == "ok" else
                                  old.get("last_successful_at"),
            "legacy_snapshot_at": old.get("legacy_snapshot_at", legacy_snapshot_at
                                          if old and "last_successful_at" not in old else None),
            "other_trial_count": other_count,
            "hd_trial_count_is_lower_bound": hd_incomplete or retained,
            "other_trial_count_is_lower_bound": other_incomplete or retained,
            "trials_truncated": hd_count > 5 or any(q["hd_only"] and q["truncated"] for q in queries)
                                or bool(retained and old.get("trials_truncated")),
            "other_trials_truncated": other_count > 3 or any(not q["hd_only"] and q["truncated"] for q in queries)
                                      or bool(retained and old.get("other_trials_truncated")),
            "query_results": [{k: v for k, v in q.items() if k != "trials"} for q in queries],
        }

    statuses = [r["status"] for r in results.values()]
    status = ("error" if statuses and all(s == "error" for s in statuses) else
              "partial" if any(s != "ok" for s in statuses) else "ok")
    payload = {
        "validated_at": checked_at if status == "ok" else last_validated_at,
        "legacy_snapshot_at": legacy_snapshot_at,
        "checked_at": checked_at,
        "status": status,
        "source": "ClinicalTrials.gov API v2",
        "results": results,
        "coverage": {"tracked_hypotheses": len(tracker.get("hypotheses", [])),
                     "checked_hypotheses": len(results), "successful_hypotheses": statuses.count("ok"),
                     "partial_hypotheses": statuses.count("partial"), "failed_hypotheses": statuses.count("error")},
        "limits": {"max_search_terms": 4, "query_page_size": 20, "hd_rows": 5, "other_rows": 3},
        "note": "Bounded keyword search matches, not verified interventions or clinical evidence. "
                "Counts deduplicate observed matches, not all registry trials; aliases may overlap. "
                "Cached IDs take display priority on incomplete lookups; re-observed IDs use fresh metadata. "
                "Mixed counts cover observed matches, not just displayed rows; query_results describe this attempt. "
                "Legacy snapshot dates do not establish successful searches. "
                "No matches means only this bounded search.",
    }
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=OUT.parent, delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(payload, handle, indent=2)
            handle.write("\n")
        os.replace(temporary, OUT)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

    # Summary
    counts = {}
    for r in results.values():
        counts[r["verdict"]] = counts.get(r["verdict"], 0) + 1
    print(f"\n{'='*50}")
    print(f"Registry search summary ({status}):")
    for v, c in counts.items():
        print(f"  {v}: {c}")
    print(f"  Written to {OUT}")
    print(f"{'='*50}")
    return payload


if __name__ == "__main__":
    validate()
