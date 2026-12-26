"""NIH RePORTER funding scout — where Huntington's research money is flowing.

Published papers lag the science by 1-3 years. Grant funding is a *leading*
indicator: it shows what the field is betting on right now. This pulls active
NIH-funded HD research projects, ranks them, and extracts the themes getting
funded — a research-intelligence dimension the hub didn't have.

Writes data/funding.json:
  { generated_at, source, fiscal_years, total_projects, total_award_amount,
    top_projects: [{title, fiscal_year, award_amount, organization, pi, project_num}],
    top_organizations: [{name, project_count, total_amount}] }

Pure stdlib. Free API, no key. Run: python3 src/funding_scout.py
"""

import json
import re
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from data_store import replace_json

ROOT = Path(__file__).parent.parent
OUT = ROOT / "data" / "funding.json"
API = "https://api.reporter.nih.gov/v2/projects/search"

_today = datetime.now()
_current_fy = _today.year + (_today.month >= 10)
FISCAL_YEARS = [_current_fy, _current_fy - 1]
# Require HD-specific terms in the title to drop tangential "mentions Huntington
# in the abstract" grants (e.g. general dementia projects).
HD_TITLE_RE = re.compile(r"huntington|\bHTT\b|CAG repeat|polyglutamine|striatal", re.IGNORECASE)


def _query(offset: int = 0, limit: int = 100) -> dict:
    payload = json.dumps({
        "criteria": {
            "advanced_text_search": {
                "operator": "and",
                "search_field": "projecttitle,abstracttext,terms",
                "search_text": "Huntington disease",
            },
            "fiscal_years": FISCAL_YEARS,
        },
        "include_fields": ["ProjectTitle", "FiscalYear", "AwardAmount",
                           "Organization", "PrincipalInvestigators", "ProjectNum"],
        "offset": offset, "limit": limit,
        "sort_field": "award_amount", "sort_order": "desc",
    }).encode()
    req = urllib.request.Request(API, data=payload,
                                 headers={"Content-Type": "application/json"},
                                 method="POST")
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read())


def scout() -> dict:
    projects = []
    page_size = 100
    while True:
        response = _query(offset=len(projects), limit=page_size)
        if not isinstance(response, dict) or not isinstance(response.get("results"), list):
            raise ValueError("NIH RePORTER returned an incomplete funding page")
        page = response["results"]
        if not projects and not page:
            raise ValueError("NIH RePORTER returned no funding projects")
        projects.extend(page)
        if len(page) < page_size:
            break

    org_totals = defaultdict(lambda: {"count": 0, "amount": 0})
    top = []
    total_amount = 0
    kept = 0

    for p in projects:
        title = (p.get("project_title") or "").strip()
        # HD-specificity filter — keep only clearly HD-relevant titles.
        if not HD_TITLE_RE.search(title):
            continue
        kept += 1
        amount = p.get("award_amount") or 0
        total_amount += amount
        org = ((p.get("organization") or {}).get("org_name") or "").title()
        pis = [pi.get("full_name", "") for pi in (p.get("principal_investigators") or [])]
        if org:
            org_totals[org]["count"] += 1
            org_totals[org]["amount"] += amount
        top.append({
            "title": title,
            "fiscal_year": p.get("fiscal_year"),
            "award_amount": amount,
            "organization": org,
            "pi": pis[0] if pis else "",
            "project_num": p.get("project_num", ""),
        })

    top.sort(key=lambda x: x["award_amount"], reverse=True)
    top_orgs = sorted(
        ({"name": k, "project_count": v["count"], "total_amount": v["amount"]}
         for k, v in org_totals.items()),
        key=lambda x: x["total_amount"], reverse=True,
    )

    return {
        "generated_at": datetime.now().isoformat(),
        "source": "NIH RePORTER v2",
        "fiscal_years": FISCAL_YEARS,
        "total_projects": kept,
        "total_award_amount": total_amount,
        "top_projects": top[:15],
        "top_organizations": top_orgs[:8],
        "note": ("HD-specific NIH-funded projects (title-filtered). Grant funding "
                 "is a leading indicator of research direction, complementing the "
                 "published-paper feeds. Public data, educational use."),
    }


def main():
    data = scout()
    replace_json(OUT, data)
    print(f"{'='*70}")
    print(f"HD funding scout — {data['total_projects']} HD-specific NIH projects "
          f"(FY{FISCAL_YEARS[-1]}-{FISCAL_YEARS[0]})")
    print(f"Total awarded: ${data['total_award_amount']:,}")
    print("\nTop funded HD projects:")
    for p in data["top_projects"][:6]:
        print(f"  FY{p['fiscal_year']} ${p['award_amount']:>11,} | {p['title'][:52]} | {p['pi']}")
    print("\nTop organizations:")
    for o in data["top_organizations"][:5]:
        print(f"  ${o['total_amount']:>12,} ({o['project_count']}) | {o['name'][:45]}")
    print(f"\nWrote {OUT}")
    print(f"{'='*70}")


if __name__ == "__main__":
    main()
