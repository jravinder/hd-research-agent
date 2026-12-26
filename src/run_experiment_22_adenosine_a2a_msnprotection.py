"""
Experiment #22: Adenosine A2A Receptor Antagonism for HD MSN Protection

Research questions:
1. What is the mechanistic basis for A2A receptor overactivation in HD striatal MSNs?
2. Does istradefylline rescue HD phenotypes in R6/2 or zQ175 models?
3. What is the A2AR-cAMP-PKA-BDNF signaling cascade in MSN vulnerability?
4. How does A2A antagonism compare with or complement PDE10A inhibition?
5. Is there epidemiological evidence linking caffeine intake to delayed HD onset?
6. What is the druggability and CNS pharmacology of A2A antagonists?
7. Are there HD-specific A2A receptor expression changes in post-mortem brain?
8. What combination strategies (A2A + PDE10A, A2A + NR) might synergize?

Runs on Jetson AGX Orin (Ollama + Gemma 4). Not for cloud execution.
Generates: data/experiment_022_adenosine_a2a_report.md
"""

import json
import os
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from literature_agent import PubMedFetcher, PaperAnalyzer
from llm import get_llm_client

EXPERIMENT_ID = "EXP-022"
EXPERIMENT_NAME = "Adenosine A2A Receptor Antagonism for HD MSN Protection"
OUTPUT_REPORT = Path(__file__).parent.parent / "data" / "experiment_022_adenosine_a2a_report.md"
OUTPUT_RESULTS = Path(__file__).parent.parent / "data" / "experiment_022_results.json"

SEARCH_QUERIES = [
    ("A2A receptor HD striatum MSN", "adenosine A2A receptor huntington disease striatum medium spiny neuron"),
    ("istradefylline neuroprotection HD", "istradefylline huntington disease neuroprotection R6/2 zQ175"),
    ("adenosine A2A cAMP PKA MSN rescue", "adenosine receptor cAMP PKA signaling striatal neuron huntington"),
    ("A2A antagonist BDNF TrkB striatum", "A2A receptor BDNF TrkB signaling striatal neuron neurodegeneration"),
    ("caffeine HD onset epidemiology", "caffeine adenosine huntington disease onset CAG repeat epidemiology"),
    ("A2A receptor expression post-mortem HD brain", "adenosine A2A receptor ADORA2A huntington disease human brain expression"),
    ("PDE10A A2A combination striatal cAMP", "PDE10A inhibitor adenosine antagonist striatal cAMP combination neurodegeneration"),
    ("istradefylline Parkinson CNS pharmacology repurposing", "istradefylline pharmacology CNS blood-brain-barrier Parkinson repurposing"),
]

SYSTEM_PROMPT = """You are a neuropharmacologist analyzing evidence for adenosine A2A receptor
antagonism as a therapeutic strategy in Huntington's disease.

A2A receptors are the most highly expressed GPCRs in indirect-pathway striatal MSNs — the
exact neurons that degenerate earliest in HD. A2AR hyperactivation suppresses cAMP/PKA
signaling, reducing BDNF responsiveness and promoting vulnerability. Blocking A2A could
restore MSN cAMP tone, improving neurotrophic support and survival.

Focus on:
1. Direct A2A-HD mechanistic evidence (receptor expression, signaling changes)
2. Preclinical rescue data (R6/2, zQ175, Q175 knock-in models)
3. Istradefylline pharmacology and CNS safety (FDA-approved for PD — known safety profile)
4. Relationship to PDE10A axis (both restore MSN cAMP, different mechanisms)
5. Honest assessment: preclinical-only evidence base, no HD trial yet

Score 0-100 for HD therapeutic potential. Be rigorous about preclinical vs clinical evidence.
Flag: does the evidence support an HD-specific trial with istradefylline?"""

HYPOTHESIS_SYNTHESIS_PROMPT = """Based on the analyzed papers, synthesize findings for h050:

**Drug:** Adenosine A2A receptor antagonists (istradefylline / caffeine / SCH-58261)
**Mechanism:** A2AR blockade → released cAMP/PKA suppression → improved MSN survival and BDNF responsiveness
**Key question:** Is A2A receptor antagonism a viable HD intervention, and what is the strength of evidence?

Provide:
1. THE MECHANISM (2-3 sentences): A2AR → cAMP/PKA → MSN vulnerability pathway in HD
2. PRECLINICAL EVIDENCE: Best HD model results with A2A antagonists
3. TRANSLATIONAL READINESS: From istradefylline PD approval to HD trial — what's needed?
4. COMBINATION POTENTIAL: A2A + PDE10A (h045), A2A + BDNF (h037), A2A + NR (h021)
5. FINAL SCORE (0-100) with honest reasoning

Format as structured analysis. Be precise about what has vs. hasn't been shown in HD."""


def run_experiment():
    print(f"[{EXPERIMENT_ID}] Starting: {EXPERIMENT_NAME}")
    print(f"Started: {datetime.now().isoformat()}")

    os.environ.setdefault("HD_LLM_BACKEND", "ollama")
    fetcher = PubMedFetcher()
    analyzer = PaperAnalyzer(system_prompt=SYSTEM_PROMPT)

    all_results = []
    paper_count = 0

    for query_name, query_string in SEARCH_QUERIES:
        print(f"\n[Query] {query_name}")
        try:
            papers = fetcher.fetch_papers(query_string, max_results=8, days=365)
            print(f"  Found {len(papers)} papers")
            paper_count += len(papers)

            for paper in papers:
                analysis = analyzer.analyze_paper(paper)
                all_results.append({
                    "query": query_name,
                    "pmid": paper.get("pmid", ""),
                    "title": paper.get("title", ""),
                    "analysis": analysis,
                })
                time.sleep(0.5)
        except Exception as e:
            print(f"  Error in query {query_name}: {e}")
            continue

    print(f"\n[{EXPERIMENT_ID}] Analyzed {len(all_results)} papers from {paper_count} fetched")
    if not all_results:
        raise RuntimeError("EXP-022 has no papers analyzed; preserving existing research artifacts")

    # Synthesize hypothesis
    llm = get_llm_client()
    synthesis_context = "\n\n".join([
        f"Paper: {r['title']}\nAnalysis: {r['analysis'][:400]}"
        for r in all_results[:20]
    ])

    synthesis = llm.chat(
        HYPOTHESIS_SYNTHESIS_PROMPT + "\n\nEVIDENCE BASE:\n" + synthesis_context,
        system=SYSTEM_PROMPT
    )

    # Save results
    results_data = {
        "experiment_id": EXPERIMENT_ID,
        "name": EXPERIMENT_NAME,
        "timestamp": datetime.now().isoformat(),
        "papers_analyzed": len(all_results),
        "results": all_results,
        "synthesis": synthesis,
    }

    # Write report
    report = f"""# {EXPERIMENT_ID}: {EXPERIMENT_NAME}

**Date:** {datetime.now().strftime('%Y-%m-%d')}
**Papers analyzed:** {len(all_results)}
**Hypothesis:** h050 — Adenosine A2A receptor antagonists for HD MSN neuroprotection

---

## Background

Medium spiny neurons (MSNs) in the striatum are the most vulnerable cells in HD.
PMID 42380167 (July 2026) demonstrates that MSN-related genes show the most widespread
disruption in early HD brain, with BDNF as the primary upstream regulator. Adenosine A2A
receptors (ADORA2A) are the most highly expressed GPCRs in indirect-pathway MSNs.

A2AR hyperactivation suppresses cAMP/PKA signaling in MSNs, reducing BDNF-TrkB
responsiveness and increasing neuronal vulnerability. A2A antagonism could restore
MSN cAMP tone and improve survival through two convergent mechanisms:
1. Release Gi-mediated cAMP suppression (A2A antagonism)
2. Prevent cAMP hydrolysis (PDE10A inhibition, h045)

Istradefylline (Nourianz) is FDA-approved for Parkinson's disease as an A2A antagonist,
providing a clear repurposing path with established CNS safety data.

---

## Research Questions

{chr(10).join(f'{i+1}. {q[0]}' for i, q in enumerate(SEARCH_QUERIES))}

---

## Synthesis

{synthesis}

---

## Methods

- PubMed queries: {len(SEARCH_QUERIES)} targeted searches
- Papers analyzed: {len(all_results)}
- LLM: Gemma 4 via Ollama (local Jetson inference)
- System prompt: neuropharmacologist specializing in striatal cAMP/GPCR signaling

---

## Candidate Drug Summary

| Drug | Mechanism | Status | CNS penetrance |
|------|-----------|--------|----------------|
| Istradefylline (Nourianz) | Selective A2A antagonist | FDA-approved (PD) | Yes |
| Caffeine | Non-selective adenosine antagonist | OTC / epidemiological | Yes |
| SCH-58261 | Selective A2A antagonist | Preclinical tool | Yes (rodent) |
| Preladenant | Selective A2A antagonist | Phase 3 PD (discontinued) | Yes |

---

## Disclaimer

This analysis is generated by an AI system for educational and research exploration purposes.
It is not medical advice. All findings require validation by HD-specialized researchers
and clinicians before any clinical application.

*Generated by HD Research Hub autonomous loop — hd-research-agent.vercel.app*
"""

    # Complete both files before replacing either published artifact. A failed
    # serialization or report write must leave the prior research record intact.
    for path in (OUTPUT_RESULTS, OUTPUT_REPORT):
        if path.is_dir():
            raise IsADirectoryError(path)
    staged = []
    try:
        for path, content in ((OUTPUT_REPORT, report), (OUTPUT_RESULTS, results_data)):
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                             prefix=f".{path.name}.", delete=False) as f:
                staged.append(Path(f.name))
                if isinstance(content, str):
                    f.write(content)
                else:
                    json.dump(content, f, indent=2)
                f.flush()
                os.fsync(f.fileno())
        os.replace(staged[0], OUTPUT_REPORT)
        os.replace(staged[1], OUTPUT_RESULTS)
    finally:
        for path in staged:
            path.unlink(missing_ok=True)

    print(f"\n[{EXPERIMENT_ID}] Complete.")
    print(f"Report: {OUTPUT_REPORT}")
    print(f"Results: {OUTPUT_RESULTS}")
    return results_data


if __name__ == "__main__":
    run_experiment()
