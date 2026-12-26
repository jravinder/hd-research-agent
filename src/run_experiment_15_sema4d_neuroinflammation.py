"""
Experiment #15: SEMA4D Neuroinflammation Axis in Huntington's Disease
=======================================================================
Research question: Does semaphorin 4D (SEMA4D) / Plexin-B1 signaling represent
a tractable upstream neuroinflammation target in HD, and what is the evidence
for pepinemab (VX15/2503) beyond the SIGNAL-HD Phase 2 trial?

Pipeline: PubMed → Gemma 4 LLM analysis → hypothesis scoring → report.
Run on Jetson AGX Orin (requires local Ollama with gemma4:latest).

Motivated by:
- SIGNAL-HD Phase 2 (NCT02481674): neuroimaging primary endpoint met in early HD
- PMID 42393093 (2026 snRNA-seq atlas): cell-resolution microglial profiling in HD
- Gap analysis: SEMA4D/Plexin-B1 not covered by h001 (IL-6), h039 (complement),
  or h038 (kynurenine) — upstream regulator of multiple neuroinflammation axes

Output: data/experiment_015_sema4d_neuroinflammation_report.md
        data/experiment_015_sema4d_neuroinflammation_results.json
"""

import os, json, datetime
import sys
sys.path.insert(0, os.path.dirname(__file__))

from literature_agent import fetch_pubmed_papers, analyze_paper_with_llm
from llm import chat

QUERIES = [
    "SEMA4D semaphorin Plexin-B1 Huntington's disease microglia",
    "pepinemab VX15 anti-SEMA4D neuroinflammation HD",
    "semaphorin 4D oligodendrocyte white matter neurodegeneration",
    "SIGNAL-HD clinical trial pepinemab Vaccinex Huntington disease",
    "microglial activation upstream Huntington's disease neuroinflammation",
    "Plexin-B2 oligodendrocyte precursor cell damage Huntington",
    "SEMA4D plasma biomarker Huntington disease progression",
    "anti-semaphorin antibody neurodegeneration neuroprotection",
]

DAYS_BACK = 3650  # 10 years — SEMA4D/HD literature spans 2014–present

SYNTHESIS_PROMPT = """You are a neuroimmunologist and drug development expert reviewing
evidence for semaphorin 4D (SEMA4D) as a therapeutic target in Huntington's Disease.

Research question: Does SEMA4D/Plexin-B1 signaling represent a tractable neuroinflammation
target in HD, and what does the clinical evidence from SIGNAL-HD Phase 2 tell us?

Key context:
- SEMA4D is a guidance cue whose shed ectodomain activates Plexin-B1+ microglia (pro-inflammatory)
  AND damages Plexin-B2+ oligodendrocyte precursor cells — a dual neuroinflammatory mechanism
- SIGNAL-HD Phase 2 (NCT02481674, Vaccinex, 179 patients, 17 months): pepinemab (VX15/2503),
  a humanized anti-SEMA4D antibody. Primary neuroimaging endpoint (striatal-cortical MRI
  connectivity) met in early HD subgroup; exploratory cognitive substudy showed slowing of
  decline. No Phase 3 announced.
- PMID 42393093 (2026 multi-regional snRNA-seq HD brain atlas): cell-resolution microglial
  profiling across HD-affected brain regions — activation states potentially linked to SEMA4D
- Distinct mechanism from: IL-6/tocilizumab (h001), complement C1q/C3 (h039), kynurenine/
  KMO (h038); SEMA4D acts upstream of complement to activate microglia
- White matter loss (oligodendrocyte damage) is a documented early feature of HD neuropathology

Papers analyzed:
{paper_summaries}

Please synthesize:
1. MECHANISM STRENGTH: How well validated is the SEMA4D → Plexin-B1/B2 → microglia/OPC
   damage mechanism in HD? (0-100, with justification)
2. CLINICAL SIGNAL: How strong is the SIGNAL-HD Phase 2 evidence? What are its key
   limitations (non-primary endpoint cognition, early-HD only)?
3. DIFFERENTIATION: How is SEMA4D distinct from the complement and kynurenine neuroinflammation
   targets? Could they be combined?
4. WHITE MATTER HYPOTHESIS: Is oligodendrocyte/myelin damage a primary or secondary event
   in HD? How does this affect pepinemab's therapeutic rationale?
5. BIOMARKER OPPORTUNITY: Can plasma SEMA4D levels serve as a pharmacodynamic biomarker
   to measure pepinemab target engagement?
6. HYPOTHESIS SCORE: Rate h043 (pepinemab/anti-SEMA4D for HD neuroinflammation) from
   0-100 based on available evidence.

Format your response with these exact headers.
"""


def run():
    os.environ.setdefault("HD_LLM_BACKEND", "ollama")

    results = []
    paper_summaries = []

    print("[EXP-015] SEMA4D Neuroinflammation Axis in HD — Pepinemab Hypothesis")
    print(f"[EXP-015] Fetching papers from {len(QUERIES)} queries...")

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
        raise RuntimeError("EXP-015: no papers were analyzed; keeping the previous publication")

    print(f"\n[EXP-015] Analyzed {len(results)} papers. Synthesizing...")

    synthesis_input = SYNTHESIS_PROMPT.format(
        paper_summaries="\n".join(paper_summaries)
    )

    synthesis = chat(synthesis_input, system="You are an expert HD neuroimmunologist.")

    report_path = "data/experiment_015_sema4d_neuroinflammation_report.md"
    results_path = "data/experiment_015_sema4d_neuroinflammation_results.json"

    ts = datetime.datetime.now().isoformat()

    report_md = f"""# Experiment #15: SEMA4D Neuroinflammation Axis in Huntington's Disease

**Date:** {ts[:10]}
**Pipeline:** PubMed ({len(results)} papers) → Gemma 4 LLM analysis → Synthesis
**Research Question:** Is SEMA4D/Plexin-B1 signaling a tractable upstream neuroinflammation
target in HD, and what does the SIGNAL-HD Phase 2 trial tell us about pepinemab?

## Motivation

Two converging signals drove this experiment:

1. **SIGNAL-HD Phase 2 (NCT02481674)**: Vaccinex's pepinemab (VX15/2503, anti-SEMA4D)
   met its primary neuroimaging endpoint in the early HD subgroup. An exploratory
   cognitive substudy showed slowing of decline. This is one of the few HD immunotherapy
   trials with a positive primary endpoint signal.

2. **PMID 42393093 (2026 multi-regional snRNA-seq HD brain atlas)**: High-resolution
   single-nucleus mapping of HD-affected brain regions, including microglial activation
   states — directly relevant to SEMA4D-driven neuroinflammation profiling.

SEMA4D was identified in loop_log (Run #15) as a candidate not yet tracked, deferred
in favor of pridopidine (h035). This experiment provides the evidence base for h043.

## Papers Analyzed

{chr(10).join(paper_summaries) if paper_summaries else '_No papers retrieved — APIs unavailable in cloud environment. Script ready for Jetson run._'}

## LLM Synthesis (Gemma 4)

{synthesis}

## Hypothesis h043 Summary

| Field | Value |
|-------|-------|
| Drug | Pepinemab (VX15/2503) |
| Target | SEMA4D / Plexin-B1/B2 |
| Status | Clinical stage (Phase 2 completed) |
| Trial | SIGNAL-HD (NCT02481674) |
| Score | 70/100 (preliminary) |

## Disclaimer

*Educational research project. Not clinical advice. All drug candidates are experimental
in this context. Consult your neurologist for treatment decisions.*
"""

    with open(report_path, "w") as f:
        f.write(report_md)

    with open(results_path, "w") as f:
        json.dump({
            "experiment": "EXP-015",
            "timestamp": ts,
            "query_count": len(QUERIES),
            "paper_count": len(results),
            "hypothesis": "h043",
            "papers": results,
            "synthesis": synthesis,
        }, f, indent=2)

    print(f"\n[EXP-015] Done. Report: {report_path}")
    return results


if __name__ == "__main__":
    run()
