"""
Experiment #35 — NRF2/KEAP1 Axis in HD: Can dimethyl fumarate rescue the antioxidant transcriptome?

Research questions:
1. How does mHTT sequester KEAP1 and impair NRF2 nuclear translocation in HD striatal neurons?
2. Which NRF2 target genes (HO-1, NQO1, GCLM, TXNRD1, SRXN1) are most depleted in HD patient striatum?
3. What preclinical evidence supports dimethyl fumarate (DMF/Tecfidera) in HD animal models?
4. How does NRF2 activation compare to single-target antioxidants (NAC, methylene blue) in HD neurons?
5. What are the key clinical risks: DMF lymphopenia, bardoxolone cardiotoxicity, disease-stage limits?
6. Score hypothesis h096: what evidence justifies or challenges a 67/100 rating?

Run when Ollama is available:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_35_nrf2_keap1_oxidative.py

Requires: Ollama running with gemma4:latest (Jetson AGX Orin or local Mac)
Output: data/experiment_035_nrf2_keap1_report.md + data/experiment_035_results.json
"""
import os
import json
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

from llm import llm_call
from literature_agent import fetch_papers

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": "Molecular mechanism: How does the mHTT polyQ domain interact with KEAP1? Does mHTT directly sequester KEAP1 away from NRF2, or does it create a pro-oxidant environment that overwhelms KEAP1 sensing? Cite specific pull-down or co-IP studies.",
        "pubmed_query": "huntingtin KEAP1 NRF2 NFE2L2 oxidative stress mechanism",
    },
    {
        "id": "Q2",
        "question": "Transcriptomic evidence: Which NRF2 target genes are most reduced in HD patient post-mortem striatum and in R6/2 or knock-in mouse models? Rank HO-1, NQO1, GCLM, TXNRD1, SRXN1 by fold-change. Is the depletion pre-symptomatic or late-stage?",
        "pubmed_query": "huntington disease NRF2 target genes striatum transcriptome HO-1 NQO1",
    },
    {
        "id": "Q3",
        "question": "Preclinical pharmacology: What did dimethyl fumarate (DMF) achieve in HD animal studies — rotarod, open field, striatal neuron survival, mHTT aggregate load, NRF2 target gene restoration? Also evaluate sulforaphane and bardoxolone methyl preclinical data.",
        "pubmed_query": "dimethyl fumarate sulforaphane huntington disease NRF2 neuroprotection preclinical",
    },
    {
        "id": "Q4",
        "question": "Comparative advantage: How does NRF2 transcriptome activation (>200 cytoprotective genes) compare mechanistically to single-target oxidative approaches h027 (NAC/GSH) and h069 (methylene blue/mitochondrial bypass)? Is the broader defense clinically superior or just additively complex?",
        "pubmed_query": "NRF2 antioxidant response element cytoprotective genes comparison NAC neurodegeneration",
    },
    {
        "id": "Q5",
        "question": "Clinical risk: DMF causes lymphopenia in MS patients; bardoxolone methyl failed Phase 3 in CKD (cardiac events). Are these risks manageable in an HD population? What CNS exposure data exist from DMF MS trials? Is there a therapeutic window for NRF2 activation without immunosuppression?",
        "pubmed_query": "dimethyl fumarate lymphopenia CNS exposure blood brain barrier neuroprotection clinical",
    },
    {
        "id": "Q6",
        "question": "Scoring critique: h096 is rated 67/100. What evidence strengthens the score above 67 (e.g., FDA-approved DMF, confirmed BBB penetrance, broad target coverage)? What evidence pushes it below 67 (e.g., no HD clinical trials, late-stage NRF2 pathway irreversibility, KEAP1-independent mHTT toxicity)? Provide a calibrated final score with justification.",
        "pubmed_query": "NRF2 activator clinical trial neurodegeneration outcome evidence",
    },
]

SYSTEM_PROMPT = """You are a rigorous HD drug discovery scientist. For each research question:
1. Synthesize the literature accurately — cite PMIDs when available
2. Distinguish confirmed findings from hypotheses
3. Flag conflicting evidence
4. Be honest about what is unknown or speculative
5. Rate confidence: HIGH / MEDIUM / LOW with 1-sentence justification

Format: start each answer with [CONFIDENCE: HIGH/MEDIUM/LOW] then your analysis."""


def run_question(q, papers):
    paper_summaries = "\n".join(
        f"- PMID {p.get('pmid','?')}: {p.get('title','?')} ({p.get('year','?')}) — {p.get('abstract','')[:300]}"
        for p in papers[:8]
    )
    prompt = f"""Research question {q['id']}: {q['question']}

Relevant papers retrieved:
{paper_summaries if paper_summaries else '(No papers retrieved — reason from general knowledge)'}

Answer concisely but completely. Be honest about gaps."""
    return llm_call(prompt, system=SYSTEM_PROMPT)


def main():
    print("=" * 60)
    print("Experiment #35 — NRF2/KEAP1 Axis in Huntington's Disease")
    print("=" * 60)

    results = []
    for q in RESEARCH_QUESTIONS:
        print(f"\n[{q['id']}] {q['question'][:80]}...")
        papers = fetch_papers(q["pubmed_query"], days=1825, max_results=8)
        print(f"  Retrieved {len(papers)} papers")
        answer = run_question(q, papers)
        results.append({"question_id": q["id"], "question": q["question"], "answer": answer, "papers_used": len(papers)})
        print(f"  Answer length: {len(answer)} chars")

    timestamp = datetime.utcnow().isoformat()
    output = {
        "experiment": "035_nrf2_keap1_oxidative",
        "hypothesis": "h096",
        "drug": "NRF2 activators (dimethyl fumarate / sulforaphane / bardoxolone methyl)",
        "timestamp": timestamp,
        "questions": results,
    }

    os.makedirs("data", exist_ok=True)
    results_path = "data/experiment_035_results.json"
    with open(results_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nResults saved: {results_path}")

    report_lines = [
        "# Experiment #35 — NRF2/KEAP1 Antioxidant Axis in HD",
        "",
        f"**Date:** {timestamp[:10]}  ",
        "**Hypothesis:** h096 — NRF2 activators (dimethyl fumarate / sulforaphane / bardoxolone methyl)  ",
        "**Model:** Gemma 4 (Ollama edge inference)  ",
        "",
        "## Background",
        "",
        "mHTT polyQ domain sequesters KEAP1, impairing NRF2's antioxidant transcriptome in HD striatum.",
        "This experiment evaluates dimethyl fumarate (FDA-approved NRF2 activator) as an HD repurposing candidate.",
        "",
        "## Research Questions & Findings",
        "",
    ]
    for r in results:
        report_lines += [
            f"### {r['question_id']}: {r['question'][:100]}...",
            "",
            r["answer"],
            "",
        ]

    report_lines += [
        "## Disclaimer",
        "",
        "_This is an AI-assisted research hypothesis, not clinical advice.",
        "We are data scientists, not doctors. Always consult qualified HD specialists._",
    ]

    report_path = "data/experiment_035_nrf2_keap1_report.md"
    with open(report_path, "w") as f:
        f.write("\n".join(report_lines))
    print(f"Report saved: {report_path}")


if __name__ == "__main__":
    main()
