"""
Experiment #17: PDE10A Inhibitors — Striatal cAMP/cGMP Rescue in HD
=====================================================================
Research questions:
1. Is PDE10A loss in HD striatum a driver of MSN dysfunction or a downstream consequence?
2. Do PDE10A inhibitors restore DARPP-32/CREB/PGC-1α signaling in HD preclinical models?
3. What is the presymptomatic therapeutic window for PDE10A targeting in HD?
4. How does the cAMP/cGMP axis interact with existing hypotheses (h020 MSN excitability,
   h021 NAD+/SIRT1, h037 BDNF/TrkB)?
5. Can PDE10A PET imaging serve as a progression biomarker for HD clinical trials?

Grounded in: h045 hypothesis (PDE10A inhibitors — striatal specificity moat).
Run on Jetson AGX Orin (requires local Ollama with gemma4:latest).
Outputs: data/experiment_017_pde10a_striatal_rescue_report.md
         data/experiment_017_pde10a_striatal_rescue_results.json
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

EXPERIMENT_ID = "EXP-017"
EXPERIMENT_NAME = "PDE10A Inhibitors — Striatal cAMP/cGMP Rescue in HD"
OUTPUT_DIR = Path(__file__).parent.parent / "data"

SEARCH_QUERIES = [
    ("PDE10A phosphodiesterase Huntington disease striatum MSN", 10),
    ("PDE10A inhibitor TAK-063 MP-10 neuroprotection", 8),
    ("PDE10A PET imaging HD biomarker caudate putamen", 8),
    ("cAMP cGMP striatal medium spiny neuron Huntington disease signaling", 8),
    ("DARPP-32 phosphorylation huntingtin striatum neurodegeneration", 8),
    ("PGC-1alpha CREB transcription huntington disease striatum", 8),
    ("PDE10A loss of expression Huntington presymptomatic", 6),
    ("phosphodiesterase inhibitor HD mouse model motor cognitive", 8),
]

ANALYSIS_PROMPT = """You are a computational neuroscience researcher analyzing Huntington's Disease (HD) striatal biology.

Paper: {title}
Abstract: {abstract}

Focus on:
1. Evidence for PDE10A expression loss in HD striatum (timing, magnitude, regional specificity)?
2. Any data on cAMP or cGMP signaling deficits in HD MSNs (DARPP-32, PKA, PKG, CREB)?
3. PDE10A inhibitor effects in HD models (TAK-063, MP-10, BI 10257, papaverine)?
4. PDE10A as a PET imaging biomarker for HD progression?
5. Interaction with BDNF/TrkB, mTOR, or mitochondrial pathways?

Rate relevance 0-100 and provide a concise drug repurposing insight if present.
Output JSON: {{"relevance": int, "mechanism": str, "drug_insight": str, "pde10a_supports_hd": bool}}"""

SYNTHESIS_PROMPT = """You are a drug repurposing researcher analyzing Huntington's Disease.

We have analyzed {n_papers} papers on PDE10A and striatal cAMP/cGMP signaling in HD.

Key findings:
{findings_summary}

Core hypothesis (h045): PDE10A inhibitors (TAK-063, MP-10) restore cAMP/cGMP second-messenger
signaling in HD striatum, protecting MSNs by activating PKA/DARPP-32/CREB/PGC-1α and
opposing mHTT-driven transcriptional dysregulation.

Compare to related hypotheses:
- h020 (MSN excitability via KATP/AMPA/KV): ion channel axis vs. cAMP/cGMP axis
- h021 (NR/NMN): NAD+ substrate restoration vs. second-messenger signaling rescue
- h037 (BDNF/TrkB): neurotrophic → TrkB → Ras/ERK vs. PDE10A → cAMP → PKA/CREB

Synthesize:
1. Is PDE10A loss primary (drives MSN dysfunction) or secondary (follows from mHTT toxicity)?
2. How strong is the PDE10A inhibitor rationale for HD? Score 0-100.
3. What is the optimal therapeutic window (presymptomatic vs. early symptomatic)?
4. Does PDE10A PET imaging support use as a clinical trial biomarker?
5. What combination with existing h020/h021/h037 would be mechanistically additive?

Output a scored analysis (JSON): {{"pde10a_primary_evidence": str, "inhibitor_score": int,
"therapeutic_window": str, "biomarker_potential": str, "combination_strategy": str,
"key_experiment": str}}"""


def run_experiment():
    print(f"\n{'='*60}")
    print(f"{EXPERIMENT_ID}: {EXPERIMENT_NAME}")
    print(f"Started: {datetime.datetime.now().isoformat()}")
    print(f"{'='*60}\n")

    all_papers = []
    search_failures = 0
    for query, max_results in SEARCH_QUERIES:
        print(f"Searching: {query[:70]}...")
        try:
            pmids = search_pubmed(query, max_results=max_results, days=3650)
            papers = fetch_paper_details(pmids)
            all_papers.extend(papers)
            print(f"  Found {len(papers)} papers")
            time.sleep(0.5)
        except Exception as e:
            print(f"  Error: {e}")
            search_failures += 1

    # Deduplicate by PMID
    seen = set()
    unique_papers = []
    for p in all_papers:
        pmid = p.get("pmid", "")
        if pmid not in seen:
            seen.add(pmid)
            unique_papers.append(p)
    print(f"\nTotal unique papers: {len(unique_papers)}")
    if search_failures or not unique_papers:
        raise RuntimeError("EXP-017 paper retrieval incomplete; previous results preserved")

    # Analyze each paper
    results = []
    high_relevance = []
    analyzed_count = 0
    for i, paper in enumerate(unique_papers):
        print(f"Analyzing {i+1}/{len(unique_papers)}: {paper.get('title','?')[:60]}...")
        prompt = ANALYSIS_PROMPT.format(
            title=paper.get("title", ""),
            abstract=paper.get("abstract", "")[:800],
        )
        try:
            response = ask_llm(prompt, temperature=0.1)
            # Extract JSON from response
            import re
            match = re.search(r'\{[^{}]+\}', response, re.DOTALL)
            if match:
                analysis = json.loads(match.group())
                analyzed_count += 1
            else:
                analysis = {"relevance": 0, "mechanism": "", "drug_insight": "", "pde10a_supports_hd": False}
        except Exception as e:
            print(f"  LLM error: {e}")
            analysis = {"relevance": 0, "mechanism": "", "drug_insight": "", "pde10a_supports_hd": False}

        result = {
            "pmid": paper.get("pmid", ""),
            "title": paper.get("title", ""),
            "abstract": paper.get("abstract", "")[:400],
            "pub_date": paper.get("pub_date", ""),
            **analysis,
        }
        results.append(result)
        if analysis.get("relevance", 0) >= 60:
            high_relevance.append(result)
        time.sleep(1)
    if not analyzed_count:
        raise RuntimeError("EXP-017 produced no valid paper analyses; previous results preserved")

    # Synthesize
    findings_summary = "\n".join([
        f"- [{r['pmid']}] {r['title'][:60]}: {r.get('mechanism','')[:100]}"
        for r in sorted(results, key=lambda x: x.get("relevance", 0), reverse=True)[:20]
    ])
    synth_prompt = SYNTHESIS_PROMPT.format(
        n_papers=len(results),
        findings_summary=findings_summary,
    )
    synthesis = ask_llm(synth_prompt, temperature=0.1)
    if not isinstance(synthesis, str) or not synthesis.strip():
        raise RuntimeError("EXP-017 synthesis was empty; previous results preserved")

    # Build report
    timestamp = datetime.datetime.now().isoformat()
    report = f"""# {EXPERIMENT_ID}: {EXPERIMENT_NAME}

**Date:** {timestamp}
**Papers analyzed:** {len(unique_papers)}
**High-relevance papers (≥60):** {len(high_relevance)}

## Research Questions
1. Is PDE10A loss in HD striatum primary (driver) or secondary (consequence)?
2. Do PDE10A inhibitors restore DARPP-32/CREB/PGC-1α in HD preclinical models?
3. What is the presymptomatic therapeutic window for PDE10A targeting?
4. How does the cAMP/cGMP axis interact with h020, h021, h037?
5. Can PDE10A PET imaging serve as an HD clinical trial biomarker?

## Synthesis
{synthesis}

## Top Papers (relevance ≥ 60)
"""
    for r in sorted(high_relevance, key=lambda x: x.get("relevance", 0), reverse=True)[:15]:
        report += f"""
### PMID {r['pmid']} (relevance: {r.get('relevance', '?')})
**{r['title']}**
- Mechanism: {r.get('mechanism', 'N/A')}
- Drug insight: {r.get('drug_insight', 'N/A')}
- PDE10A supports HD: {r.get('pde10a_supports_hd', 'N/A')}
"""

    report += f"""
## Hypothesis h045 Assessment
- **Drug class:** PDE10A inhibitors (TAK-063, MP-10, BI 10257)
- **Target:** Striatal cAMP/cGMP second-messenger signaling
- **Distinctive feature:** PDE10A is ~95% selectively expressed in HD's most-affected neurons
- **Status:** preclinical (human safety data from schizophrenia trials)
- **Run on:** Jetson AGX Orin / Gemma 4

## Disclaimer
AI research tool. Not medical advice. All claims require expert validation.
"""

    # Save outputs
    report_path = OUTPUT_DIR / "experiment_017_pde10a_striatal_rescue_report.md"
    results_path = OUTPUT_DIR / "experiment_017_pde10a_striatal_rescue_results.json"

    payload = {
        "experiment_id": EXPERIMENT_ID,
        "timestamp": timestamp,
        "n_papers": len(unique_papers),
        "n_high_relevance": len(high_relevance),
        "results": results,
        "synthesis": synthesis,
    }
    staged = []
    try:
        for path, value in ((report_path, report), (results_path, payload)):
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=OUTPUT_DIR,
                                             prefix=f".{path.name}.", delete=False) as handle:
                staged.append(Path(handle.name))
                if isinstance(value, str):
                    handle.write(value)
                else:
                    json.dump(value, handle, indent=2)
                handle.flush()
                os.fsync(handle.fileno())
        for path in (report_path, results_path):
            if path.exists() and not path.is_file():
                raise OSError(f"Cannot publish EXP-017 artifact: {path}")
        os.replace(staged[0], report_path)
        os.replace(staged[1], results_path)
    finally:
        for path in staged:
            path.unlink(missing_ok=True)

    print(f"\nReport saved: {report_path}")
    print(f"Results saved: {results_path}")
    return report_path, results_path


if __name__ == "__main__":
    run_experiment()
