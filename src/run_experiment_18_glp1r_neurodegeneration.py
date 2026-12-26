"""
Experiment #18: GLP-1R Agonists — Neuroprotection Repurposing for HD
======================================================================
Research questions:
1. What is the evidence for GLP-1R expression and function in HD-vulnerable circuits
   (striatum, cortex, hippocampus)?
2. Do GLP-1R agonists (exendin-4, liraglutide, semaglutide) reduce neurodegeneration
   in HD mouse models — and via which pathways?
3. How does the SPARK trial (lixisenatide in PD, Lancet 2024) de-risk the HD repurposing
   hypothesis, and what are the key translational differences?
4. What is the mechanistic overlap with existing HD hypotheses:
   h021 (NAD+/mitophagy), h037 (BDNF/CREB), h039 (neuroinflammation), h044 (mitochondria)?
5. What BBB penetrance, dosing, and biomarker challenges must an HD GLP-1R trial solve?

Grounded in: h046 hypothesis (GLP-1R agonists — multi-pathway neuroprotection).
Run on Jetson AGX Orin (requires local Ollama with gemma4:latest).
Outputs: data/experiment_018_glp1r_neurodegeneration_report.md
         data/experiment_018_glp1r_neurodegeneration_results.json
"""

import os
import json
import time
import datetime
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent))
from literature_agent import search_pubmed, fetch_paper_details
from llm import ask_llm

EXPERIMENT_ID = "EXP-018"
EXPERIMENT_NAME = "GLP-1R Agonists — Neuroprotection Repurposing for HD"
OUTPUT_DIR = Path(__file__).parent.parent / "data"

SEARCH_QUERIES = [
    ("GLP-1 receptor agonist neuroprotection Huntington disease", 10),
    ("liraglutide exendin-4 semaglutide neurodegeneration striatum", 8),
    ("GLP-1R glucagon-like peptide receptor brain striatum expression", 8),
    ("GLP-1 AMPK mitophagy neuroinflammation NF-kB CREB", 8),
    ("GLP-1 receptor agonist Parkinson's disease neuroprotection clinical", 8),
    ("lixisenatide semaglutide liraglutide Alzheimer Parkinson neurodegeneration 2024 2025", 8),
    ("GLP-1 BDNF TrkB CREB synaptic plasticity neurodegeneration", 6),
    ("GLP-1 blood-brain barrier penetrance CNS exposure pharmacokinetics", 6),
]

ANALYSIS_PROMPT = """You are a translational neuroscience researcher evaluating GLP-1R agonist repurposing for Huntington's Disease (HD).

Paper: {title}
Abstract: {abstract}

Focus on:
1. Evidence for GLP-1R expression or function in HD-vulnerable brain regions (striatum, cortex)?
2. Neuroprotective mechanisms: which pathways (AMPK, CREB, NF-kB, BDNF, mitophagy, autophagy)?
3. HD-specific preclinical findings (R6/2, N171, knock-in models) — effect on motor/cognitive endpoints?
4. Cross-indication signal from PD/AD trials — how translatable to HD?
5. BBB penetrance and CNS exposure challenges for approved GLP-1R agonists?

Be specific. Highlight mechanistic novelty, convergence with known HD biology, or gaps.
Score relevance to HD GLP-1R hypothesis (0-10) and give a one-sentence verdict."""

SYNTHESIS_PROMPT = """You are a data scientist building the HD Research Hub's drug hypothesis portfolio.

You have analyzed {n_papers} papers on GLP-1R agonists in neurodegeneration.

High-relevance findings:
{findings}

Synthesize:
1. Confidence in GLP-1R agonists as an HD drug hypothesis (0-100) with honest rationale
2. The strongest mechanistic argument FOR (2-3 sentences)
3. The strongest argument AGAINST / biggest gap (2-3 sentences)
4. Priority research questions that would most increase/decrease confidence
5. Comparison to h021 (NR/NAD+), h037 (BDNF), h039 (neuroinflammation) — complementary or redundant?

Format: structured JSON with keys: score, confidence_rationale, evidence_for, evidence_against,
research_questions (list), cross_hypothesis_analysis, trial_design_note"""


def run_experiment():
    print(f"\n{'='*60}")
    print(f"{EXPERIMENT_ID}: {EXPERIMENT_NAME}")
    print(f"{'='*60}")
    print(f"Started: {datetime.datetime.now().isoformat()}")

    results = {
        "experiment_id": EXPERIMENT_ID,
        "name": EXPERIMENT_NAME,
        "timestamp": datetime.datetime.now().isoformat(),
        "papers_analyzed": [],
        "high_relevance_findings": [],
        "synthesis": None,
    }

    # Phase 1: literature sweep
    all_papers = []
    for query, max_results in SEARCH_QUERIES:
        print(f"\nSearching: {query!r}")
        try:
            pmids = search_pubmed(query, max_results=max_results, days=730)
            if pmids:
                details = fetch_paper_details(pmids[:max_results])
                all_papers.extend(details)
                print(f"  → {len(details)} papers")
            time.sleep(0.5)
        except Exception as e:
            print(f"  Search error: {e}")

    # Deduplicate by PMID
    seen = set()
    unique_papers = []
    for p in all_papers:
        pmid = p.get("pmid") or p.get("id", "")
        if pmid not in seen:
            seen.add(pmid)
            unique_papers.append(p)
    print(f"\nUnique papers after dedup: {len(unique_papers)}")
    if not unique_papers:
        raise RuntimeError("EXP-018 literature sweep returned no papers; preserving published results")

    # Phase 2: per-paper analysis
    high_relevance = []
    for i, paper in enumerate(unique_papers):
        title = paper.get("title", "")
        abstract = paper.get("abstract", "")
        if not abstract or len(abstract) < 100:
            continue
        prompt = ANALYSIS_PROMPT.format(title=title, abstract=abstract[:1500])
        try:
            response = ask_llm(prompt)
            result_entry = {
                "pmid": paper.get("pmid", ""),
                "title": title,
                "year": paper.get("year", ""),
                "analysis": response,
            }
            results["papers_analyzed"].append(result_entry)
            # Simple relevance heuristic: keep if score ≥7 mentioned
            if any(f"/{s}" in response or f" {s}" in response for s in ["8", "9", "10"]):
                high_relevance.append(f"[{paper.get('pmid','')}] {title}: {response[:300]}")
            print(f"  [{i+1}/{len(unique_papers)}] {title[:60]}")
        except Exception as e:
            print(f"  LLM error on {title[:40]}: {e}")
        time.sleep(1)

    results["high_relevance_findings"] = high_relevance[:15]
    if not results["papers_analyzed"]:
        raise RuntimeError("EXP-018 analyzed no papers; preserving published results")
    print(f"\nHigh-relevance papers: {len(high_relevance)}")

    # Phase 3: synthesis
    findings_text = "\n".join(high_relevance[:12]) if high_relevance else "No high-relevance papers found."
    synthesis_prompt = SYNTHESIS_PROMPT.format(
        n_papers=len(results["papers_analyzed"]),
        findings=findings_text,
    )
    try:
        synthesis_raw = ask_llm(synthesis_prompt)
        results["synthesis"] = synthesis_raw
    except Exception as e:
        results["synthesis"] = f"Synthesis failed: {e}"

    # Prepare both outputs before replacing either published artifact.
    results_path = OUTPUT_DIR / "experiment_018_glp1r_neurodegeneration_results.json"
    report = _build_report(results)
    report_path = OUTPUT_DIR / "experiment_018_glp1r_neurodegeneration_report.md"
    staged = []
    try:
        for path, content in ((results_path, json.dumps(results, indent=2)),
                              (report_path, report)):
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                             prefix=f".{path.name}.", delete=False) as handle:
                staged.append(Path(handle.name))
                handle.write(content)
        for temporary, destination in zip(staged, (results_path, report_path)):
            os.replace(temporary, destination)
    finally:
        for temporary in staged:
            temporary.unlink(missing_ok=True)
    print(f"\nResults saved: {results_path}")
    print(f"Report saved:  {report_path}")
    return results


def _build_report(results):
    synthesis = results.get("synthesis", "")
    n_papers = len(results["papers_analyzed"])
    high = results["high_relevance_findings"]
    return f"""# Experiment #18: GLP-1R Agonists — Neuroprotection Repurposing for HD

**Date:** {results['timestamp'][:10]}
**Papers analyzed:** {n_papers}
**High-relevance findings:** {len(high)}

## Research Questions

1. GLP-1R expression and function in HD-vulnerable brain regions
2. Preclinical evidence in HD mouse models (mechanisms and endpoints)
3. Cross-indication translation from Parkinson's SPARK trial (Lancet 2024)
4. Mechanistic overlap with h021 (NAD+), h037 (BDNF), h039 (neuroinflammation), h044 (mitochondria)
5. BBB penetrance and trial design challenges

## Key Findings

{chr(10).join(f'- {f}' for f in high[:10]) if high else '_No high-relevance papers retrieved (API access may be limited)._'}

## Synthesis

{synthesis}

## Methodology

- PubMed search: {len(results['papers_analyzed'])} papers across {len(SEARCH_QUERIES)} targeted queries
- Analysis: Gemma 4 (Ollama, Jetson AGX Orin) per-paper + synthesis pass
- Model: `gemma4:latest` (8B Q4_K_M)

## Disclaimer

Educational research only. AI-generated hypotheses. Not clinical advice. Consult healthcare professionals.
All papers from public PubMed database.
"""


if __name__ == "__main__":
    run_experiment()
