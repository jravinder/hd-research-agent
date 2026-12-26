"""Target Tracker Agent — Updates protein target rankings as evidence shifts.

Reads the analysis log and recalculates target scores based on:
- How many papers mention each target
- Evidence levels (clinical > preclinical > concept)
- Recency (newer papers weighted higher)
- Drug candidate proximity to trials

Outputs updated target rankings to data/target_rankings.json
"""

import json
import os
import re
import tempfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
DATA_DIR = ROOT / "data"
ANALYSIS_LOG = DATA_DIR / "analysis_log.json"
RANKINGS_FILE = DATA_DIR / "target_rankings.json"

# Known HD somatic expansion targets
KNOWN_TARGETS = {
    "msh3": {"full_name": "MutS Homolog 3", "role": "drives expansion"},
    "fan1": {"full_name": "Fanconi Anemia-Associated Nuclease 1", "role": "opposes expansion"},
    "pms1": {"full_name": "Post-Meiotic Segregation 1", "role": "enables expansion"},
    "mlh1": {"full_name": "MutL Homolog 1", "role": "drives expansion"},
    "lig1": {"full_name": "DNA Ligase 1", "role": "locks in expansion"},
    "htt": {"full_name": "Huntingtin", "role": "primary disease gene"},
    "bdnf": {"full_name": "Brain-Derived Neurotrophic Factor", "role": "neuroprotection"},
    "hdac": {"full_name": "Histone Deacetylases", "role": "epigenetic regulation"},
    "mtor": {"full_name": "mTOR pathway", "role": "autophagy regulation"},
    "nlrp3": {"full_name": "NLRP3 Inflammasome", "role": "neuroinflammation"},
}

# Model output is free text. Only curated molecular targets belong in this
# ranking; organs, delivery sites and disease outcomes are not targets.
TARGET_ALIASES = {
    "huntingtin protein (htt)": "htt",
    "htt (huntingtin protein)": "htt",
    "huntington gene (htt)": "htt",
    "htt gene": "htt",
    "htt pre-mrna": "htt",
    "huntingtin protein (mhtt)": "htt",
    "lig1 (dna ligase i)": "lig1",
}

def canonical_target(label: str):
    """Curated target named by a free-text label, or None. Whole-word symbols
    count ("Huntingtin gene (HTT)", "mutant huntingtin (mHTT) aggregation");
    organs, delivery sites and outcomes name no curated symbol."""
    key = TARGET_ALIASES.get(label, label)
    if key in KNOWN_TARGETS:
        return key
    words = set(re.findall(r"[a-z0-9]+", key))
    if words & {"htt", "mhtt", "huntingtin"}:
        return "htt"
    hits = [symbol for symbol in KNOWN_TARGETS if symbol in words]
    return hits[0] if len(hits) == 1 else None


EVIDENCE_WEIGHTS = {
    "clinical": 5,
    "preclinical": 3,
    "concept": 1,
}


def run():
    print(f"\n{'='*50}")
    print(f"  Target Tracker Agent")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*50}\n")

    if not ANALYSIS_LOG.exists():
        print("  No analysis log found. Run paper_analyzer first.")
        return

    with open(ANALYSIS_LOG) as f:
        log = json.load(f)

    analyzed = log.get("analyzed", {})
    print(f"  Papers in analysis log: {len(analyzed)}")

    # Count target mentions and evidence
    target_data = defaultdict(lambda: {
        "mentions": 0,
        "papers": [],
        "evidence_levels": [],
        "score": 0,
    })

    for pmid, entry in analyzed.items():
        if not isinstance(entry, dict):
            continue
        analysis = entry.get("analysis", {})
        if not isinstance(analysis, dict) or "error" in analysis:
            continue
        if any(not isinstance(analysis.get(field, []), list)
               or any(not isinstance(v, str) for v in analysis.get(field, []))
               for field in ("targets", "compounds")):
            continue

        targets = analysis.get("targets", [])
        readiness = analysis.get("clinical_readiness", "concept")
        if not isinstance(readiness, str) or readiness not in EVIDENCE_WEIGHTS:
            readiness = "concept"
        relevance = analysis.get("relevance_score", 5)
        try:
            if float(relevance) < 5:
                continue
        except (TypeError, ValueError):
            continue

        # One paper is one source of evidence for a target, even if the model
        # repeats the name with different casing or whitespace.
        seen_targets = set()
        for target in targets:
            raw_key = str(target).lower().strip()
            key = canonical_target(raw_key)
            if key is None or key in seen_targets:
                continue
            seen_targets.add(key)
            target_data[key]["mentions"] += 1
            target_data[key]["papers"].append(pmid)
            target_data[key]["evidence_levels"].append(readiness)

    # Calculate scores
    for key, data in target_data.items():
        mention_score = min(data["mentions"] * 2, 20)  # Cap at 20
        evidence_score = sum(EVIDENCE_WEIGHTS.get(e, 1) for e in data["evidence_levels"])
        # The analyzer lists paper-level compounds, not target-compound pairs.
        data["score"] = mention_score + evidence_score

    # Sort by score
    ranked = sorted(target_data.items(), key=lambda x: x[1]["score"], reverse=True)
    # An empty or unusable analysis log is not evidence that previously ranked
    # targets disappeared. Fail the pipeline instead of publishing an empty set.
    if not ranked and RANKINGS_FILE.exists():
        raise ValueError("Analysis produced no ranked targets; retaining existing rankings")

    # Build output
    rankings = {
        "generated": datetime.now().isoformat(),
        "papers_analyzed": len(analyzed),
        "targets": [],
    }

    print(f"\n  Target Rankings:")
    for key, data in ranked[:20]:
        info = KNOWN_TARGETS.get(key, {})
        entry = {
            "symbol": key.upper(),
            "full_name": info.get("full_name", ""),
            "role": info.get("role", ""),
            "mentions": data["mentions"],
            "score": data["score"],
            "top_compounds": [],
            "evidence_levels": list(set(data["evidence_levels"])),
            "paper_count": len(set(data["papers"])),
        }
        rankings["targets"].append(entry)
        print(f"    {key.upper():8s}  score:{data['score']:3d}  mentions:{data['mentions']:2d}")

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=RANKINGS_FILE.parent,
                                         prefix=".target-rankings-", suffix=".json",
                                         delete=False) as f:
            temporary = Path(f.name)
            json.dump(rankings, f, indent=2, default=str)
        os.replace(temporary, RANKINGS_FILE)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

    print(f"\n  Rankings saved to {RANKINGS_FILE}")
    print(f"  Total targets tracked: {len(rankings['targets'])}")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    run()
