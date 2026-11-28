"""
Experiment #16: Mitochondrial Membrane Stabilization in HD
===========================================================
Research questions:
1. Is Complex II (succinate dehydrogenase) loss a driver or consequence of mHTT toxicity?
2. Does cardiolipin disruption precede or follow mHTT aggregation in HD neurons?
3. What is the therapeutic window for elamipretide (SS-31) in HD striatum?
4. How does inner mitochondrial membrane (IMM) stabilization compare to NAD+ restoration (h021)?
5. Can combining IMM stabilization (elamipretide) with NAD+ precursors (NR/NMN) rescue energy failure?

Grounded in: PMID 42268521 (mitochondrial dysfunction review, HD/PD) + h044 hypothesis.

Run on Jetson AGX Orin (requires local Ollama with gemma4:latest).
Outputs: data/experiment_016_mitochondrial_membrane_report.md
         data/experiment_016_mitochondrial_membrane_results.json
"""

import os
import json
import time
import datetime
import tempfile
from pathlib import Path

# Add parent dir for imports
import sys
sys.path.insert(0, str(Path(__file__).parent))
from literature_agent import search_pubmed, fetch_paper_details
from llm import ask_llm

EXPERIMENT_ID = "EXP-016"
EXPERIMENT_NAME = "Mitochondrial Membrane Stabilization in HD"
OUTPUT_DIR = Path(__file__).parent.parent / "data"

SEARCH_QUERIES = [
    ("Complex II succinate dehydrogenase Huntington disease striatum", 10),
    ("cardiolipin inner mitochondrial membrane neurodegeneration huntingtin", 8),
    ("elamipretide SS-31 MTP-131 neuroprotection brain", 8),
    ("3-nitropropionic acid striatum mitochondrial Complex II HD model", 8),
    ("mitochondrial cristae structure huntington disease", 6),
    ("electron transport chain HD neurons ATP depletion", 8),
    ("elamipretide cardiolipin Barth syndrome Phase 3 trial", 6),
    ("NAD+ nicotinamide riboside mitochondrial bioenergetics HD comparison", 6),
]

ANALYSIS_PROMPT = """You are a computational neuroscience researcher analyzing Huntington's Disease (HD) mitochondrial biology.

Paper: {title}
Abstract: {abstract}

Focus on:
1. Does this paper support or challenge Complex II (succinate dehydrogenase) dysfunction as a driver (not consequence) of HD neurodegeneration?
2. Any evidence on cardiolipin stability or inner mitochondrial membrane structure in HD neurons?
3. Any data on elamipretide, SS-31, MTP-131, or cardiolipin-targeting approaches?
4. Comparisons between NAD+ restoration and structural membrane stabilization approaches?
5. Therapeutic window: pre-symptomatic vs. symptomatic intervention with mitochondrial targets?

Rate relevance 0-100 and provide a concise drug repurposing insight if present.
Output JSON: {{"relevance": int, "mechanism": str, "drug_insight": str, "supports_complex2_driver": bool}}"""

SYNTHESIS_PROMPT = """You are a drug repurposing researcher analyzing Huntington's Disease.

We have analyzed {n_papers} papers on mitochondrial membrane stabilization and Complex II dysfunction in HD.

Key findings:
{findings_summary}

Core hypothesis (h044): Elamipretide (SS-31/MTP-131) stabilizes cardiolipin in the inner mitochondrial membrane, directly addressing HD's hallmark Complex II dysfunction.

Compare to existing hypothesis h021 (Nicotinamide Riboside / NMN):
- h021 restores NAD+ substrate → PARP1/SIRT1 axis
- h044 stabilizes IMM structure → ETC Complex II/III architecture

Synthesize:
1. Is Complex II loss primary or secondary in HD? What's the evidence weight?
2. How strong is the elamipretide rationale for HD? Score 0-100.
3. Is IMM stabilization complementary to NAD+ restoration, or is one upstream?
4. What would be the ideal HD mitochondrial combination strategy?
5. What experiment would most decisively test the h044 hypothesis?

Output a scored analysis (JSON): {{"complex2_primary_evidence": str, "elamipretide_score": int,
"combination_rationale": str, "decisive_experiment": str, "overall_confidence": int}}"""


def run_experiment():
    print(f"\n{'='*60}")
    print(f"{EXPERIMENT_ID}: {EXPERIMENT_NAME}")
    print(f"{'='*60}")
    print(f"Started: {datetime.datetime.now().isoformat()}")

    results = {
        "experiment_id": EXPERIMENT_ID,
        "name": EXPERIMENT_NAME,
        "started": datetime.datetime.now().isoformat(),
        "papers_analyzed": [],
        "synthesis": None,
        "hypothesis": "h044",
        "drug": "Elamipretide (SS-31 / MTP-131)"
    }

    # Collect papers
    all_papers = []
    seen_pmids = set()
    for query, max_results in SEARCH_QUERIES:
        print(f"\nSearching: {query}")
        pmids = search_pubmed(query, max_results=max_results, days=3650)
        for pmid in pmids:
            if pmid not in seen_pmids:
                seen_pmids.add(pmid)
                paper = fetch_paper_details(pmid)
                if paper and paper.get("abstract"):
                    all_papers.append(paper)
                    print(f"  + PMID {pmid}: {paper.get('title', '')[:60]}")
                time.sleep(0.4)

    print(f"\nTotal papers fetched: {len(all_papers)}")
    if not all_papers:
        raise ValueError("EXP-016 has no retrieved papers; preserving published results")

    # Analyze each paper
    high_relevance = []
    valid_analyses = 0
    for i, paper in enumerate(all_papers):
        print(f"Analyzing {i+1}/{len(all_papers)}: {paper.get('title', '')[:50]}...")
        prompt = ANALYSIS_PROMPT.format(
            title=paper.get("title", ""),
            abstract=paper.get("abstract", "")[:1500]
        )
        response = ask_llm(prompt)
        try:
            # Extract JSON from response
            import re
            match = re.search(r'\{.*\}', response, re.DOTALL)
            analysis = json.loads(match.group()) if match else None
        except Exception:
            analysis = None
        if isinstance(analysis, dict) and isinstance(analysis.get("relevance"), int):
            valid_analyses += 1
        else:
            analysis = {"relevance": 0, "mechanism": "parse error", "drug_insight": "", "supports_complex2_driver": False}

        paper_result = {
            "pmid": paper.get("pmid"),
            "title": paper.get("title"),
            "analysis": analysis
        }
        results["papers_analyzed"].append(paper_result)

        if analysis.get("relevance", 0) >= 60:
            high_relevance.append(paper_result)
            print(f"  HIGH RELEVANCE [{analysis.get('relevance', 0)}]: {analysis.get('drug_insight', '')[:80]}")

    print(f"\nHigh-relevance papers: {len(high_relevance)}/{len(all_papers)}")
    if not valid_analyses:
        raise ValueError("EXP-016 has no valid paper analyses; preserving published results")

    # Synthesis
    findings_summary = "\n".join([
        f"- PMID {p['pmid']}: {p['analysis'].get('mechanism', '')} | Insight: {p['analysis'].get('drug_insight', '')}"
        for p in high_relevance[:12]
    ])

    print("\nRunning synthesis...")
    synthesis_prompt = SYNTHESIS_PROMPT.format(
        n_papers=len(all_papers),
        findings_summary=findings_summary
    )
    synthesis_response = ask_llm(synthesis_prompt)
    try:
        import re
        match = re.search(r'\{.*\}', synthesis_response, re.DOTALL)
        synthesis = json.loads(match.group()) if match else {}
    except Exception:
        raise ValueError("EXP-016 synthesis was not valid JSON; preserving published results")

    if not isinstance(synthesis, dict) or not synthesis:
        raise ValueError("EXP-016 synthesis was empty; preserving published results")

    results["synthesis"] = synthesis
    results["completed"] = datetime.datetime.now().isoformat()
    results["n_papers_total"] = len(all_papers)
    results["n_papers_high_relevance"] = len(high_relevance)

    results_path = OUTPUT_DIR / "experiment_016_mitochondrial_membrane_results.json"
    results_text = json.dumps(results, indent=2)

    # Generate report
    score = synthesis.get("elamipretide_score", synthesis.get("overall_confidence", "N/A"))
    report = f"""# Experiment #16: Mitochondrial Membrane Stabilization in HD

**Hypothesis:** h044 — Elamipretide (SS-31/MTP-131) stabilizes cardiolipin in the inner mitochondrial
membrane (IMM), directly addressing Huntington's Disease's hallmark Complex II (succinate dehydrogenase)
dysfunction in striatal neurons.

**Run date:** {results['started'][:10]}
**Papers analyzed:** {len(all_papers)} total, {len(high_relevance)} high-relevance

---

## Research Questions

1. Is Complex II loss a *driver* of HD neurodegeneration, or a downstream consequence of mHTT toxicity?
2. Does cardiolipin disruption precede or follow mHTT aggregation?
3. What is elamipretide's therapeutic window in striatal injury models?
4. How does IMM stabilization compare to NAD+ restoration (h021/NR)?
5. Can combining elamipretide + NR rescue energy failure synergistically?

---

## Core Mechanistic Rationale

HD striatum has a **hallmark, selective reduction in Complex II activity** — the basis for the
3-nitropropionic acid (3-NP) HD model. Complex II is uniquely anchored to the IMM via cardiolipin;
elamipretide directly stabilizes this cardiolipin-Complex II interaction.

**The h044 cascade:**
```
mHTT toxicity
  → cardiolipin oxidation / IMM cristae disruption
  → Complex II (and III) dysfunction in HD striatum
  → ATP deficit + ROS burst
  → striatal neuron vulnerability and death
```

**Elamipretide intervention:**
```
SS-31 peptide → IMM cardiolipin stabilization
  → Complex II structure preserved
  → ETC efficiency restored
  → Reduced ROS, improved ATP production
```

---

## Key Findings from Literature

{chr(10).join([f"- **PMID {p['pmid']}**: {p['analysis'].get('mechanism', 'N/A')} | Drug insight: {p['analysis'].get('drug_insight', 'N/A')}" for p in high_relevance[:10]])}

---

## Synthesis

**Complex II as driver (evidence weight):** {synthesis.get("complex2_primary_evidence", "See raw synthesis")}

**Elamipretide score for HD:** {score}/100

**Combination rationale (h044 + h021):** {synthesis.get("combination_rationale", "See raw synthesis")}

**Decisive experiment proposed:** {synthesis.get("decisive_experiment", "See raw synthesis")}

---

## Comparison: h044 vs h021

| Feature | h044 (Elamipretide) | h021 (NR/NMN) |
|---------|---------------------|----------------|
| Target | IMM cardiolipin structure | NAD+ substrate pool |
| Complex II | Directly stabilizes | Indirect via SIRT3 |
| PARP1/SIRT | No direct effect | Primary mechanism |
| Clinical stage | Phase 3 (Barth) | Phase 2 (HD trial) |
| Delivery | IV/SC peptide | Oral |
| Combination | Complementary | Complementary |

---

## Limitations

- No direct HD clinical trial for elamipretide
- IV/SC delivery limits CNS bioavailability vs. oral NR
- Complex II dysfunction may be secondary to mHTT proteostasis failure
- Cardiolipin stabilization hypothesis extrapolated from Barth syndrome mechanism

---

*Experiment {EXPERIMENT_ID} | Run on Jetson AGX Orin | Gemma 4 (gemma4:latest) | HD Research Hub*
"""

    report_path = OUTPUT_DIR / "experiment_016_mitochondrial_membrane_report.md"
    staged = []
    try:
        for destination, content in ((results_path, results_text), (report_path, report)):
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=OUTPUT_DIR,
                                             prefix=f".{destination.name}.", delete=False) as f:
                staged.append(Path(f.name))
                f.write(content)
                f.flush()
                os.fsync(f.fileno())
        for destination in (results_path, report_path):
            if destination.exists() and not destination.is_file():
                raise OSError(f"Cannot publish over non-file: {destination}")
        os.replace(staged[0], results_path)
        os.replace(staged[1], report_path)
    finally:
        for path in staged:
            path.unlink(missing_ok=True)
    print(f"\nSaved results: {results_path}")
    print(f"Saved report: {report_path}")

    return results


if __name__ == "__main__":
    run_experiment()
