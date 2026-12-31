#!/usr/bin/env python3
"""What is already known about the safety of the approved drugs on our list.

Repurposing an approved drug has one advantage over a new molecule: decades of
people have already taken it, and what happened to them is public. This reads
two openFDA datasets for every molecule on the drug ideas list that reached
approval:

* the **drug label**, for whether the FDA requires a boxed warning, the
  strongest warning a label carries, and what the drug is classed as;
* **FAERS**, the adverse event reporting system, for what people and their
  doctors actually reported while taking it.

The single most important thing about FAERS, repeated everywhere this data is
shown: **a report is not a rate and not a cause.** Anyone can file one, nobody
has to, there is no count of how many people took the drug without incident,
and the report itself does not say the drug caused what was reported. A high
count can mean a widely used drug, a well publicised worry, or a lawyer's
advertisement. What it is good for is noticing that a drug has a known pattern
of a particular problem before proposing it for a disease that already causes
that problem.

Which is why this file pays attention to one set of reactions in particular.
Huntington's already brings involuntary movement, falls, confusion, depression
and suicidal thinking. A drug whose reports are full of those is a harder
proposition in Huntington's than its raw count suggests, and a drug whose
reports are full of nausea is not.

Public API, no key, no model, so this belongs on the Jetson with the other
fetching.

Run:  python3 src/safety_signals.py            # write data/safety_signals.json
      python3 src/safety_signals.py --check    # fail if the saved file is stale
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CHEMISTRY = DATA / "drug_chemistry.json"
OUTPUT = DATA / "safety_signals.json"

LABEL = "https://api.fda.gov/drug/label.json"
EVENT = "https://api.fda.gov/drug/event.json"
TIMEOUT = 30
PAUSE = 0.4

# Reactions that matter more in Huntington's than they would elsewhere, because
# the disease itself produces them. Matched as whole words against the MedDRA
# preferred term openFDA returns, which is upper case.
HD_RELEVANT = {
    "movement": [
        "DYSKINESIA", "TARDIVE DYSKINESIA", "CHOREA", "DYSTONIA", "TREMOR",
        "MUSCLE RIGIDITY", "EXTRAPYRAMIDAL DISORDER", "AKATHISIA",
        "PARKINSONISM", "GAIT DISTURBANCE", "BALANCE DISORDER", "FALL",
        "MYOCLONUS", "BRADYKINESIA", "MUSCLE SPASMS",
    ],
    "thinking and memory": [
        "CONFUSIONAL STATE", "MEMORY IMPAIRMENT", "COGNITIVE DISORDER",
        "DISORIENTATION", "DEMENTIA", "AMNESIA", "DELIRIUM",
        "DISTURBANCE IN ATTENTION",
    ],
    "mood and behaviour": [
        "DEPRESSION", "SUICIDAL IDEATION", "SUICIDE ATTEMPT",
        "COMPLETED SUICIDE", "ANXIETY", "AGITATION", "AGGRESSION",
        "IRRITABILITY", "APATHY", "PSYCHOTIC DISORDER", "HALLUCINATION",
        "INSOMNIA",
    ],
    "swallowing and weight": [
        "DYSPHAGIA", "WEIGHT DECREASED", "ASPIRATION", "MALNUTRITION",
        "DECREASED APPETITE", "ASPIRATION PNEUMONIA",
    ],
}
HD_TERMS = {term: group for group, terms in HD_RELEVANT.items() for term in terms}

USER_AGENT = "hd-research-hub/1.0 (https://hdresearch.xyz)"


def _get(session: requests.Session, url: str, params: dict,
         attempts: int = 3) -> dict | None:
    """One GET with backoff.

    openFDA answers 404 when a search matches nothing, which is a real answer
    and comes back as None. Anything else raises once the retries are spent,
    so a service being busy is never read as a drug having no reports.
    """
    last = "no answer"
    for attempt in range(attempts):
        try:
            response = session.get(url, params=params, timeout=TIMEOUT)
            if response.status_code == 404:
                return None
            if response.status_code in (429, 500, 502, 503, 504):
                last = f"HTTP {response.status_code}"
                time.sleep(1.5 * (attempt + 1))
                continue
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as exc:
            last = type(exc).__name__
            if attempt == attempts - 1:
                break
            time.sleep(1.5 * (attempt + 1))
    raise requests.RequestException(f"openFDA answered {last}.")


def first_sentence(text: str, limit: int = 240) -> str:
    """The opening of a boxed warning, without the shouting."""
    cleaned = " ".join(str(text or "").split())
    for prefix in ("BOXED WARNING", "WARNING:", "WARNING"):
        if cleaned.upper().startswith(prefix):
            cleaned = cleaned[len(prefix):].lstrip(": ")
    if len(cleaned) <= limit:
        return cleaned
    cut = cleaned[:limit]
    stop = cut.rfind(". ")
    return (cut[:stop + 1] if stop > 80 else cut.rstrip() + "...")


def single_ingredient(openfda: dict, name: str) -> bool:
    """Is this label for the drug itself, or for a mixture containing it?

    Searching openFDA for "caffeine" returns the boxed warning on a
    butalbital, paracetamol and caffeine tablet, and on an ergotamine and
    caffeine tablet; both warnings belong to the other ingredient. Searching
    for "hyaluronidase" returns a rituximab product whose warning is
    rituximab's. A warning that belongs to another ingredient must never be
    attached to ours, so a label counts only when the drug is its sole
    ingredient. A salt or hydrate of it still counts, which is why the match
    allows a trailing word.
    """
    wanted = name.lower().strip()
    for entry in (openfda.get("generic_name") or []):
        parts = [p.strip() for chunk in str(entry).lower().split(",")
                 for p in chunk.split(" and ") if p.strip()]
        if len(parts) != 1:
            continue
        if any(part == wanted or part.startswith(wanted + " ") for part in parts):
            return True
    return False


def label_facts(name: str, session: requests.Session) -> dict:
    """Whether the label carries a boxed warning, and what it says."""
    quoted = f'"{name.lower()}"'
    payload = _get(session, LABEL, {
        "search": f"openfda.generic_name:{quoted} AND _exists_:boxed_warning",
        "limit": 20,
    })
    results = [r for r in ((payload or {}).get("results") or [])
               if single_ingredient(r.get("openfda") or {}, name)]
    if results:
        boxed = results[0].get("boxed_warning")
        text = boxed[0] if isinstance(boxed, list) and boxed else str(boxed or "")
        openfda = results[0].get("openfda") or {}
        return {
            "boxed_warning": True,
            "boxed_warning_opening": first_sentence(text),
            "drug_class": (openfda.get("pharm_class_epc") or [None])[0],
        }
    # No boxed-warning label. Check the drug is on openFDA at all, so that
    # "no boxed warning" is told apart from "not found".
    payload = _get(session, LABEL, {
        "search": f"openfda.generic_name:{quoted}", "limit": 20})
    results = [r for r in ((payload or {}).get("results") or [])
               if single_ingredient(r.get("openfda") or {}, name)]
    if not results:
        return {"boxed_warning": None, "on_label_database": False}
    openfda = results[0].get("openfda") or {}
    return {
        "boxed_warning": False,
        "on_label_database": True,
        "drug_class": (openfda.get("pharm_class_epc") or [None])[0],
    }


def event_facts(name: str, session: requests.Session, top: int = 10) -> dict:
    """What people reported while taking it, and how much of it is HD-shaped."""
    quoted = f'"{name.lower()}"'
    payload = _get(session, EVENT, {
        "search": f"patient.drug.openfda.generic_name:{quoted}",
        "count": "patient.reaction.reactionmeddrapt.exact",
        "limit": 100,
    })
    rows = (payload or {}).get("results") or []
    if not rows:
        return {"reports_found": False}

    counted = sum(int(row.get("count") or 0) for row in rows)
    relevant: dict[str, list] = {}
    for row in rows:
        term = str(row.get("term") or "").upper()
        group = HD_TERMS.get(term)
        if group:
            relevant.setdefault(group, []).append(
                {"reaction": term.title(), "reports": int(row.get("count") or 0)})
    relevant_total = sum(item["reports"] for items in relevant.values()
                         for item in items)
    return {
        "reports_found": True,
        "top_reactions": [{"reaction": str(row.get("term") or "").title(),
                           "reports": int(row.get("count") or 0)}
                          for row in rows[:top]],
        "reports_in_the_hundred_commonest_reactions": counted,
        "huntingtons_shaped": {k: sorted(v, key=lambda x: -x["reports"])
                               for k, v in sorted(relevant.items())},
        "huntingtons_shaped_reports": relevant_total,
        "huntingtons_shaped_share": (round(relevant_total / counted, 3)
                                     if counted else None),
    }


def approved_molecules(chemistry: dict) -> dict:
    """Molecules on the ideas list that reached approval, and which ideas they
    belong to. An unapproved molecule has no label and almost no reports, so
    asking about it would produce an empty record, not a reassuring one."""
    by_name: dict[str, dict] = {}
    for hid, entry in (chemistry.get("ideas") or {}).items():
        for molecule in entry.get("molecules") or []:
            phase = molecule.get("max_phase")
            try:
                approved = float(phase) >= 4
            except (TypeError, ValueError):
                approved = False
            if not approved:
                continue
            name = str(molecule.get("database_name") or "").strip()
            if not name:
                continue
            record = by_name.setdefault(name, {
                "name": name,
                "chembl_id": molecule.get("source_id"),
                "hypotheses": [],
            })
            if hid not in record["hypotheses"]:
                record["hypotheses"].append(hid)
    return by_name


def collect(session: requests.Session | None = None,
            chemistry: dict | None = None) -> dict:
    own = session is None
    session = session or requests.Session()
    if own:
        session.headers["User-Agent"] = USER_AGENT
    if chemistry is None:
        chemistry = (json.loads(CHEMISTRY.read_text())
                     if CHEMISTRY.exists() else {})

    drugs = approved_molecules(chemistry)
    errors: list[str] = []
    for name, record in drugs.items():
        for key, fetch in (("label", label_facts), ("events", event_facts)):
            try:
                record[key] = fetch(name, session)
            except Exception as exc:  # one dead lookup must not lose the rest
                errors.append(f"{name} {key}: {exc or type(exc).__name__}")
                record[key] = {"lookup_failed": True}
            time.sleep(PAUSE)

    by_hypothesis: dict[str, list[str]] = {}
    for name, record in drugs.items():
        for hid in record["hypotheses"]:
            by_hypothesis.setdefault(hid, []).append(name)

    boxed = sorted(name for name, r in drugs.items()
                   if (r.get("label") or {}).get("boxed_warning"))
    hd_shaped = sorted(
        ({"drug": name,
          "share": (r.get("events") or {}).get("huntingtons_shaped_share"),
          "hypotheses": r["hypotheses"]}
         for name, r in drugs.items()
         if ((r.get("events") or {}).get("huntingtons_shaped_share") or 0) >= 0.1),
        key=lambda x: -(x["share"] or 0))

    return {
        "what_this_is":
            "Safety already on record for the approved drugs on the drug ideas "
            "list, from the FDA's own label database and from FAERS, its "
            "adverse event reporting system.",
        "method":
            "Every molecule on the ideas list that reached approval is looked "
            "up by generic name. The label lookup asks whether any label for "
            "that drug carries a boxed warning, the strongest warning the FDA "
            "requires. The event lookup counts the commonest reported "
            "reactions, then marks the ones Huntington's itself produces: "
            "involuntary movement and falls, confusion and memory, mood and "
            "suicidal thinking, swallowing and weight loss.",
        "how_to_read_this":
            "A FAERS count is not a rate and not a cause. Reports are "
            "voluntary, there is no record of how many people took the drug "
            "without incident, and a report does not say the drug caused what "
            "was reported. A large count can simply mean a widely used drug. "
            "Read these as a pattern worth checking before proposing a drug "
            "for a disease that already produces the same problems, and "
            "nothing more than that. One trap in particular: a drug given to "
            "people who already have a movement disorder or dementia will "
            "collect reports of movement problems and confusion whatever it "
            "does, because the people taking it already had them. "
            "Tetrabenazine, valbenazine, donepezil, rivastigmine and "
            "memantine are all on this list for that reason, and their share "
            "says more about who takes them than about the drug.",
        "sources": [
            {"name": "openFDA drug label", "url": "https://open.fda.gov/apis/drug/label/",
             "licence": "public domain"},
            {"name": "openFDA FAERS adverse events",
             "url": "https://open.fda.gov/apis/drug/event/",
             "licence": "public domain"},
        ],
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "errors": errors,
        "drugs": dict(sorted(drugs.items())),
        "by_hypothesis": {k: sorted(v) for k, v in sorted(by_hypothesis.items())},
        "summary": {
            "approved_drugs_checked": len(drugs),
            "with_a_boxed_warning": boxed,
            "reports_shaped_like_huntingtons": hd_shaped,
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="fail if the saved safety data is stale")
    args = ap.parse_args()

    fresh = collect()
    for error in fresh["errors"]:
        print(f"  {error}", file=sys.stderr)

    if args.check:
        if not OUTPUT.exists():
            print("data/safety_signals.json is missing. Run src/safety_signals.py.",
                  file=sys.stderr)
            return 1
        saved = json.loads(OUTPUT.read_text())
        if saved.get("drugs") != fresh["drugs"]:
            print("Safety signals have changed. Run src/safety_signals.py.",
                  file=sys.stderr)
            return 1
        print("Safety signals are up to date.")
        return 0

    if not fresh["drugs"]:
        print("No approved molecule to look up. Keeping the saved file.",
              file=sys.stderr)
        return 1

    OUTPUT.write_text(json.dumps(fresh, indent=2, ensure_ascii=False) + "\n")
    summary = fresh["summary"]
    print(f"Wrote {OUTPUT.relative_to(ROOT)} "
          f"({summary['approved_drugs_checked']} approved drugs, "
          f"{len(summary['with_a_boxed_warning'])} with a boxed warning, "
          f"{len(summary['reports_shaped_like_huntingtons'])} whose reports "
          f"look like Huntington's)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
