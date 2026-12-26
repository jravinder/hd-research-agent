"""
Experiment #14: Cognitive Pharmacotherapy in Huntington's Disease
=================================================================
Research question: Which pharmacological approaches best target cognitive
decline in HD, and does the cholinergic system offer a tractable repurposing
opportunity?

Pipeline: PubMed → Gemma 4 LLM analysis → hypothesis scoring → report.
Run on Jetson AGX Orin (requires local Ollama with gemma4:latest).

Motivated by PMID 42162688 (2026 systematic review): "Beyond motor symptoms:
efficacy of pharmacotherapies on motor, functional, and cognitive domains in
Huntington's disease" — first comprehensive review validating cholinergic
modulators for HD cognitive decline.

Output: data/experiment_014_cognitive_pharmacotherapy_report.md
        data/experiment_014_cognitive_pharmacotherapy_results.json
"""

import os, json, datetime, time
import sys
sys.path.insert(0, os.path.dirname(__file__))

from literature_agent import fetch_pubmed_papers, analyze_paper_with_llm
from llm import chat

QUERIES = [
    "donepezil galantamine rivastigmine Huntington's disease cognitive",
    "cholinergic interneurons striatum Huntington's disease tonically active neurons",
    "acetylcholinesterase inhibitor neurodegenerative cognitive decline HD",
    "Huntington's disease cognitive symptoms pharmacotherapy treatment",
    "nicotinic acetylcholine receptor neuroprotection Huntington striatum",
    "muscarinic receptor HD cognitive neuropsychiatric",
    "cholinergic dopaminergic balance basal ganglia Huntington disease",
    "HD cognitive executive function attention pharmacological intervention",
]

DAYS_BACK = 3650  # 10 years — cholinergic HD literature spans longer timeframe

SYNTHESIS_PROMPT = """You are a clinical neuroscientist and pharmacologist reviewing evidence for
cholinergic pharmacotherapy targeting cognitive decline in Huntington's Disease.

Research question: Do acetylcholinesterase inhibitors or other cholinergic modulators
meaningfully improve cognition in HD, and what is the mechanistic basis?

Key context:
- PMID 42162688 (2026 systematic review): explicitly validates cholinergic modulators
  as a pharmacotherapy class addressing HD cognitive decline
- Striatal cholinergic interneurons (ChAT+ TANs, tonically active neurons) are
  relatively preserved in HD compared to dying SPNs
- HD cognitive decline has a subcortical pattern (executive function, attention,
  processing speed) — different from Alzheimer's cortical pattern
- Drugs in class: donepezil (AChE inhibitor), galantamine (AChE + nicotinic allosteric
  modulator), rivastigmine (AChE + BuChE inhibitor)
- Galantamine's dual mechanism may offer additional benefit via nicotinic
  α7 receptor-mediated neuroprotection

Papers analyzed:
{paper_summaries}

Please synthesize:
1. STRENGTH OF EVIDENCE: How strong is the clinical evidence for AChE inhibitors
   in HD cognitive symptoms? (0-100, with justification)
2. BEST CANDIDATE: Which cholinergic drug has the strongest HD evidence? Why?
3. MECHANISTIC FIT: How well does the preserved TAN hypothesis explain any
   observed benefits (or failures) in HD?
4. RISK/BENEFIT: Key safety concerns specific to HD patients (weight loss,
   dysphagia, motor interactions)?
5. OPEN QUESTIONS: What clinical trial design would definitively test this?
6. HYPOTHESIS SCORE: Rate h042 (cholinergic modulators for HD cognitive decline)
   from 0-100 based on the evidence.

Format your response with these exact headers.
"""


def run():
    os.environ.setdefault("HD_LLM_BACKEND", "ollama")

    results = []
    paper_summaries = []

    print("[EXP-014] Cognitive Pharmacotherapy in HD — Cholinergic Hypothesis")
    print(f"[EXP-014] Fetching papers from {len(QUERIES)} queries...")

    seen_pmids = set()
    for q in QUERIES:
        papers = fetch_pubmed_papers(q, days_back=DAYS_BACK, max_results=15)
        for p in papers:
            pmid = p.get("pmid", "")
            if pmid in seen_pmids:
                continue
            seen_pmids.add(pmid)
            print(f"  Analyzing PMID {pmid}: {p.get('title','')[:70]}")
            try:
                analysis = analyze_paper_with_llm(p)
                results.append({
                    "pmid": pmid,
                    "title": p.get("title"),
                    "analysis": analysis
                })
                summary_line = (
                    f"- PMID {pmid}: {p.get('title','')} "
                    f"| Score: {analysis.get('relevance_score', 'N/A')}"
                )
                paper_summaries.append(summary_line)
            except Exception as e:
                print(f"  [WARN] LLM analysis failed for {pmid}: {e}")

    if not results:
        raise RuntimeError("EXP-014: no papers analyzed; preserving previous report and results")

    print(f"\n[EXP-014] Analyzed {len(results)} papers. Synthesizing...")

    synthesis_input = SYNTHESIS_PROMPT.format(
        paper_summaries="\n".join(paper_summaries)
    )

    synthesis = chat(synthesis_input, system="You are an expert HD pharmacologist.")

    report_path = "data/experiment_014_cognitive_pharmacotherapy_report.md"
    results_path = "data/experiment_014_cognitive_pharmacotherapy_results.json"

    ts = datetime.datetime.now().isoformat()

    report_md = f"""# Experiment #14: Cognitive Pharmacotherapy in Huntington's Disease

**Date:** {ts[:10]}
**Pipeline:** PubMed ({len(results)} papers) → Gemma 4 LLM analysis → Synthesis
**Research Question:** Do cholinergic modulators (AChE inhibitors) offer a tractable
pharmacotherapy for HD cognitive decline?

## Motivation

PMID 42162688 (2026 systematic review, "Beyond Motor Symptoms") is the first comprehensive
review confirming pharmacotherapies across all HD symptom domains, explicitly naming
cholinergic modulators as addressing cognitive decline. This experiment examines the
evidence base for hypothesis h042.

## Papers Analyzed

{chr(10).join(paper_summaries) if paper_summaries else '_No papers retrieved — APIs unavailable in cloud environment. Script ready for Jetson run._'}

## LLM Synthesis (Gemma 4)

{synthesis}

## Disclaimer

*Educational research project. Not clinical advice. All drug candidates are experimental
in this context. Consult your neurologist for treatment decisions.*
"""

    with open(report_path, "w") as f:
        f.write(report_md)

    with open(results_path, "w") as f:
        json.dump({
            "experiment": "EXP-014",
            "timestamp": ts,
            "query_count": len(QUERIES),
            "paper_count": len(results),
            "hypothesis": "h042",
            "papers": results,
            "synthesis": synthesis,
        }, f, indent=2)

    print(f"\n[EXP-014] Done. Report: {report_path}")
    return results


if __name__ == "__main__":
    run()
