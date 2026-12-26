"""Citation integrity validator — do the cited PMIDs actually exist?

Hallucinated citations are the classic LLM failure mode and the most basic
trust question for any AI research tool: are the papers it cites real? This
extracts every PMID cited across the experiment reports and the hypothesis
tracker, checks each against the live PubMed API, and reports integrity.

A clean run is a trust signal ("every citation resolves to a real paper"). A
dirty run is a genuine finding to fix. Either way it's honest instrumentation
of the pipeline's reliability.

Writes data/citation_validation.json:
  { checked_at, total_cited, resolved, unresolved, integrity_pct,
    unresolved_pmids: [...], sources_scanned: [...] }

Pure stdlib. Free PubMed API, no key. Run: python3 src/citation_validator.py
"""

import json
import re
import time
import urllib.request
from datetime import datetime
from pathlib import Path

from data_store import replace_json

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"
OUT = DATA / "citation_validation.json"

ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"

# Only citation-shaped numbers are PMIDs. Grants and sample IDs can also have
# seven or eight digits and must not count as broken citations.
PMID_RE = re.compile(r"(?<!\d)\d{7,8}(?!\d)")
CITATION_RE = re.compile(
    r"\[(\d{7,8})\]|\bPMID\s*[:#]?\s*(\d{7,8})\b|"
    r"pubmed\.ncbi\.nlm\.nih\.gov/(\d{7,8})(?:/|\b)", re.IGNORECASE,
)
PMID_LIST_RE = re.compile(r"\bPMIDs?\s+(?:attempted|used|cited)\s*:\s*([\d,\s]+)", re.IGNORECASE)
# Grouped citations "(41648569, 40730592)" / "[38267530; 40368883]" and saved
# JSON fields such as "based_on_papers": ["38267530"] (r20 review: these are
# real citations in the reports; compound IDs like CHDI-00340246 are not).
GROUP_RE = re.compile(r"[(\[]\s*(\d{7,8}(?:\s*[,;]\s*\d{7,8})*)\s*[)\]]")
FIELD_RE = re.compile(r'"(?:pmids?|based_on_papers|counter_pmids|cited_pmids)"\s*:\s*\[?([^\]\n]*)',
                      re.IGNORECASE)


def _extract_pmids(text: str) -> set[str]:
    found = {next(group for group in match.groups() if group) for match in CITATION_RE.finditer(text)}
    for pattern in (PMID_LIST_RE, GROUP_RE, FIELD_RE):
        for match in pattern.finditer(text):
            found.update(PMID_RE.findall(match.group(1)))
    return found


def collect_cited() -> tuple[set[str], list[str]]:
    pmids: set[str] = set()
    scanned: list[str] = []
    for md in sorted(DATA.glob("experiment_*_report.md")):
        pmids |= _extract_pmids(md.read_text())
        scanned.append(md.name)
    tracker = DATA / "hypotheses_tracker.json"
    if tracker.exists():
        pmids |= _extract_pmids(tracker.read_text())
        scanned.append(tracker.name)
    return pmids, scanned


def validate_pmids(pmids: list[str]) -> dict[str, bool | None]:
    """Return True for a record, False for an explicit PubMed error, else unknown."""
    resolved: dict[str, bool | None] = {}
    for i in range(0, len(pmids), 100):
        batch = pmids[i:i + 100]
        url = f"{ESUMMARY}?db=pubmed&id={','.join(batch)}&retmode=json"
        try:
            with urllib.request.urlopen(url, timeout=25) as r:
                data = json.loads(r.read())
            result = data.get("result")
            if not isinstance(result, dict):
                raise ValueError("PubMed response has no result object")
            for pid in batch:
                rec = result.get(pid)
                # A missing or malformed record is an incomplete response, not
                # evidence that the citation is invented.
                if not isinstance(rec, dict):
                    resolved[pid] = None
                elif "error" in rec:
                    resolved[pid] = False
                else:
                    resolved[pid] = True if rec.get("title") else None
        except Exception:
            # On network failure, mark unknown as None (don't falsely flag).
            for pid in batch:
                resolved.setdefault(pid, None)
        time.sleep(0.34)  # be polite to NCBI (<3 req/s)
    return resolved


def main():
    pmids, scanned = collect_cited()
    pmid_list = sorted(pmids)
    resolved = validate_pmids(pmid_list)

    real = [p for p in pmid_list if resolved.get(p) is True]
    fake = [p for p in pmid_list if resolved.get(p) is False]
    unknown = [p for p in pmid_list if resolved.get(p) is None]

    checked = len(real) + len(fake)
    integrity = round(100 * len(real) / checked, 1) if checked else None

    payload = {
        "checked_at": datetime.now().isoformat(),
        "sources_scanned": scanned,
        "total_cited": len(pmid_list),
        "resolved": len(real),
        "unresolved": len(fake),
        "network_unknown": len(unknown),
        "integrity_pct": integrity,
        "unresolved_pmids": fake,
        "note": ("Each cited PMID is checked against the live PubMed API. "
                 "integrity_pct = resolved / (resolved + unresolved). Unresolved "
                 "PMIDs are potential hallucinations or typos and should be fixed. "
                 "When no PMIDs were checked, integrity is unknown."),
    }
    replace_json(OUT, payload)

    print("=" * 68)
    print(f"Citation integrity — {len(scanned)} sources scanned")
    print(f"  Cited PMIDs:  {len(pmid_list)}")
    print(f"  Resolved:     {len(real)}")
    print(f"  Unresolved:   {len(fake)}  {fake if fake else ''}")
    if unknown:
        print(f"  Network-unknown (not counted): {len(unknown)}")
    print(f"  Integrity:    {integrity}%" if integrity is not None
          else "  Integrity:    unknown (no PMIDs checked)")
    print(f"\nWrote {OUT}")
    print("=" * 68)


if __name__ == "__main__":
    main()
