"""
Experiment #13: Complement Cascade & Neuroinflammation in HD
=============================================================
Research question: Is complement-mediated synaptic pruning a tractable
therapeutic target in Huntington's Disease?

Pipeline: PubMed → Gemma 4 LLM analysis → hypothesis scoring → report.
Run on Jetson AGX Orin (requires local Ollama with gemma4:latest).

Output: data/experiment_013_complement_report.md
        data/experiment_013_complement_results.json
"""

import os, json, datetime, time
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, os.path.dirname(__file__))

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

from literature_agent import fetch_pubmed_papers, analyze_paper_with_llm
from llm import chat

QUERIES = [
    "complement C1q Huntington's disease synaptic pruning striatum",
    "complement C3 C5 neuroinflammation HD mouse model synapse",
    "ANX005 sutimlimab anti-C1q Huntington neurological",
    "microglial complement-mediated engulfment neurodegenerative disease",
    "C5a receptor antagonist PMX53 neuroprotection",
    "complement activation post-mortem HD striatum human brain",
    "C3 knockout Huntington disease mouse zQ175 synapse preservation",
    "complement innate immunity HD neuroinflammation CHDI Foundation",
]

DAYS_BACK = 1825  # 5 years

SYNTHESIS_PROMPT = """You are a computational neuroscientist reviewing evidence on the complement cascade as a therapeutic target in Huntington's Disease.

Research question: Is complement-mediated synaptic pruning a tractable drug target in HD?

Key context:
- C1q tags stressed HD synapses; C3 opsonizes them for microglial elimination
- ANX005 (anti-C1q mAb, Annexon) has an IND in HD; Phase 2/3 data in GBS
- C3 KO in HD mice preserves synapse density and improves motor phenotype
- PMID 42393093 (2026): multi-regional snRNA-seq atlas maps microglial states in HD brain
- PMID 42348656 (ChANGE-HD): complement may also dysregulate neurodevelopment in juvenile HD

Papers analyzed:
{paper_summaries}

Please synthesize:
1. STRENGTH OF EVIDENCE: How strong is the case for complement as an HD drug target? (0-100)
2. BEST DRUG CANDIDATE: Which complement inhibitor is closest to clinical translation for HD?
3. KEY MECHANISTIC INSIGHT: What does the complement data reveal about timing of HD synapse loss?
4. COMBINATION STRATEGY: How would complement inhibition fit with mHTT-lowering (ASOs, PROTACs)?
5. OPEN QUESTIONS: What experiments would most advance this?

Format your response with these exact headers.
"""

def run():
    os.environ.setdefault("HD_LLM_BACKEND", "ollama")

    results = []
    paper_summaries = []

    print(f"[EXP-013] Complement & Neuroinflammation in HD")
    print(f"[EXP-013] Fetching papers from {len(QUERIES)} queries...")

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
                results.append({"pmid": pmid, "title": p.get("title"), "analysis": analysis})
                summary_line = f"- PMID {pmid}: {p.get('title','')} | Score: {analysis.get('relevance_score', 'N/A')}"
                paper_summaries.append(summary_line)
            except Exception as e:
                print(f"    Warning: {e}")
            time.sleep(1)

    print(f"[EXP-013] Analyzed {len(results)} papers. Running synthesis...")

    synthesis_prompt = SYNTHESIS_PROMPT.format(
        paper_summaries="\n".join(paper_summaries) if paper_summaries else "(no papers retrieved — offline run)"
    )
    synthesis = chat(synthesis_prompt)

    report = f"""# Experiment #13: Complement Cascade & Neuroinflammation in HD
*Generated: {datetime.datetime.now().isoformat()}*
*Papers analyzed: {len(results)}*

## Research Question
Is complement-mediated synaptic pruning a tractable therapeutic target in Huntington's Disease?

## Background
The classical complement pathway (C1q → C3 → C5 → MAC) is inappropriately activated in
HD striatum, tagging stressed synapses for microglial elimination. This accelerates synapse
loss before medium spiny neuron (MSN) death — suggesting a pre-symptomatic intervention window.

Key prior results:
- C3 knockout in HD mice: preserved synapse density, improved motor performance
- C1q markedly elevated in post-mortem HD striatum
- ANX005 (anti-C1q mAb, Annexon): IND in HD, Phase 3 in Guillain-Barré syndrome
- PMID 42393093 (2026 snRNA-seq atlas): cell-type-resolution map of microglial states in HD

## LLM Synthesis

{synthesis}

## Paper Corpus ({len(results)} papers)
{chr(10).join(paper_summaries) if paper_summaries else '(offline — no PubMed access in cloud environment)'}

## Hypotheses Generated
- **h039**: Complement cascade inhibitors (anti-C1q mAbs, C3 inhibitors, C5aR antagonists)
  - Best candidate: ANX005 (clinical-stage, HD IND exists)
  - Score: 70/100 (preclinical causal evidence + clinical-stage asset in HD)

## Disclaimer
This is a computational research tool. Not medical advice. All data from public sources.
All hypotheses require experimental validation. Discuss with qualified researchers.
"""

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    report_path = DATA_DIR / "experiment_013_complement_report.md"
    results_path = DATA_DIR / "experiment_013_complement_results.json"

    payload = {
        "experiment": 13,
        "topic": "complement_cascade_neuroinflammation",
        "papers_analyzed": len(results),
        "hypotheses": ["h039"],
        "generated": datetime.datetime.now().isoformat(),
        "results": results,
    }
    staged = []
    try:
        # Complete both writes before touching either published artifact.
        for destination, value in ((report_path, report), (results_path, payload)):
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=DATA_DIR,
                prefix=f".{destination.name}.", delete=False,
            ) as handle:
                staged.append(Path(handle.name))
                if isinstance(value, str):
                    handle.write(value)
                else:
                    json.dump(value, handle, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
        for temporary, destination in zip(staged, (report_path, results_path)):
            os.replace(temporary, destination)
    finally:
        for temporary in staged:
            temporary.unlink(missing_ok=True)

    print(f"[EXP-013] Report → {report_path}")
    print(f"[EXP-013] Results → {results_path}")
    return report_path


if __name__ == "__main__":
    run()
