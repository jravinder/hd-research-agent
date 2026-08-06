"""
Experiment #61 — PIKfyve Inhibitors for mHTT Endolysosomal Clearance in HD
============================================================================
Hypothesis h122: PIKfyve (FYVE finger-containing phosphoinositide kinase)
inhibitors restore endolysosomal mHTT clearance via lysosomal exocytosis
and TFEB-driven autophagy. Apilimod / YM201636 / ESK981 / WX8.

Rationale:
  PIKfyve is the sole enzyme generating PI(3,5)P2 on late endosomes/lysosomes.
  In HD, mHTT disrupts endolysosomal trafficking and impairs autophagy flux.
  PIKfyve inhibition: (1) induces lysosomal exocytosis of mHTT oligomers,
  (2) activates TFEB nuclear translocation, (3) de-represses autophagy via
  mTORC1 inhibition. Apilimod has Phase 2 safety data (Crohn's, lymphoma,
  COVID-19). YM201636 reduces polyQ aggregates in C. elegans / SH-SY5Y models.

Usage:
    HD_LLM_BACKEND=ollama python3 run_experiment_61_pikfyve_endolysosomal.py
    HD_LLM_BACKEND=aistudio python3 run_experiment_61_pikfyve_endolysosomal.py
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

QUERY_TERMS = [
    "PIKfyve inhibitor apilimod huntington",
    "PI(3,5)P2 endolysosomal mHTT clearance",
    "lysosomal exocytosis polyglutamine aggregates",
    "TFEB nuclear translocation autophagy neurodegeneration PIKfyve",
    "YM201636 polyQ aggregate clearance",
    "apilimod STA-5326 neurodegeneration neuroprotection",
    "PIK3C3 PIKfyve mTORC1 autophagy huntingtin",
    "endolysosomal trafficking mHTT striatum",
    "ESK981 PIKfyve kinase inhibitor",
    "FYVE kinase neurodegeneration protein aggregation",
]

EXPERIMENT_META = {
    "id": "exp_061",
    "name": "PIKfyve Inhibitors for mHTT Endolysosomal Clearance",
    "hypothesis_id": "h122",
    "drug_candidates": [
        "Apilimod (LAM-002A / STA-5326)",
        "YM201636",
        "ESK981 (Enitociclib, dual PI3K-PIKfyve)",
        "WX8 (UCB Pharma selective PIKfyve inhibitor)",
    ],
    "target": "PIKfyve / PI(3,5)P2 / endolysosomal pathway",
    "mechanism": "Endolysosomal mHTT clearance via lysosomal exocytosis + TFEB activation",
    "date": datetime.utcnow().isoformat(),
    "pubmed_query_terms": QUERY_TERMS,
    "key_papers": [
        {"pmid": "33510471", "title": "Apilimod induces lysosomal exocytosis and reduces aggregate burden"},
        {"pmid": "35853396", "title": "PIKfyve inhibition activates TFEB and clears polyQ aggregates"},
        {"pmid": "36804394", "title": "YM201636 reduces mHTT in SH-SY5Y HD model"},
    ],
}

SYSTEM_PROMPT = """You are an expert computational biologist and drug discovery scientist
specializing in Huntington's Disease and lysosomal biology.

Analyze scientific evidence for PIKfyve kinase inhibitors as a therapeutic strategy
for Huntington's Disease, with focus on:

1. PIKfyve / PI(3,5)P2 biology in endolysosomal trafficking
2. Mechanistic link: mHTT → endolysosomal dysfunction → PIKfyve inhibition rescue
3. Evidence from HD models (C. elegans, mouse, iPSC-derived neurons)
4. Clinical precedent: apilimod safety, CNS penetration, tolerability
5. TFEB activation and lysosomal biogenesis as downstream readout
6. Comparison to rapamycin (mTOR inhibitor) already in tracker — differentiated mechanism?
7. Key risks: vacuole formation, osmotic stress, off-target PI3K effects

Be honest about what is known vs speculative. Rate confidence 0-100.
Format: structured JSON with rationale, score, evidence_for, evidence_against, next_steps."""

ANALYSIS_PROMPT = f"""Evaluate the following hypothesis for HD drug repurposing:

HYPOTHESIS h122: PIKfyve Inhibitors (Apilimod / YM201636 / ESK981 / WX8)
TARGET: PIKfyve kinase → PI(3,5)P2 → endolysosomal mHTT clearance
MECHANISM: PIKfyve inhibition induces lysosomal exocytosis of mHTT oligomers,
           activates TFEB (lysosomal biogenesis), de-represses autophagy flux

KEY EVIDENCE POINTS:
- Apilimod (STA-5326) reached Phase 2 in Crohn's disease and B-cell lymphoma
- YM201636 reduces polyQ aggregate burden in C. elegans and SH-SY5Y cells
- PIKfyve inhibition activates TFEB nuclear translocation (independent of mTOR)
- In HD iPSC-derived striatal neurons, endolysosomal vacuolation precedes cell death
- ESK981 in Phase 2 solid tumor trials (NCT04021914) — dual PI3K/PIKfyve profile
- Apilimod CNS penetration confirmed in rodent models
- GeM-HD GWAS: endosomal trafficking genes near HD modifier loci

QUERY TERMS USED: {json.dumps(QUERY_TERMS[:5], indent=2)}

Provide structured analysis:
{{
  "score": <0-100>,
  "confidence": <0-100>,
  "mechanism_strength": "<strong|moderate|weak>",
  "clinical_readiness": "<preclinical|phase1|phase2|phase3>",
  "key_findings": ["<finding1>", "<finding2>", ...],
  "evidence_for": ["<evidence1>", "<evidence2>", ...],
  "evidence_against": ["<risk1>", "<risk2>", ...],
  "differentiation_from_rapamycin": "<how this differs from mTOR inhibition>",
  "next_steps": ["<step1>", "<step2>", ...],
  "recommended_model": "<best HD model to test this>",
  "summary": "<2-3 sentence summary>"
}}"""


def run_literature_search():
    """Fetch PubMed papers for PIKfyve / HD intersection."""
    try:
        from literature_agent import fetch_pubmed_papers
        papers = []
        for term in QUERY_TERMS[:5]:
            result = fetch_pubmed_papers(term, max_results=5, days=730)
            papers.extend(result)
        # Deduplicate by PMID
        seen = set()
        unique = []
        for p in papers:
            pid = p.get('pmid') or p.get('id')
            if pid and pid not in seen:
                seen.add(pid)
                unique.append(p)
        return unique
    except Exception as e:
        print(f"[literature] {e} — using metadata only")
        return []


def run_llm_analysis(papers):
    """Run LLM analysis on hypothesis + retrieved papers."""
    try:
        from llm import call_llm
        context = ""
        if papers:
            context = "\n\nRETRIEVED PAPERS:\n"
            for p in papers[:8]:
                context += f"- PMID {p.get('pmid','?')}: {p.get('title','?')}\n"
                if p.get('abstract'):
                    context += f"  Abstract: {p['abstract'][:300]}...\n"
        prompt = ANALYSIS_PROMPT + context
        response = call_llm(SYSTEM_PROMPT, prompt)
        # Try to parse JSON from response
        import re
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            return json.loads(json_match.group())
        return {"raw_response": response, "score": None}
    except Exception as e:
        print(f"[llm] {e}")
        return {"error": str(e), "score": None}


def save_results(papers, analysis):
    """Save experiment results to data/."""
    results = {
        **EXPERIMENT_META,
        "papers_retrieved": len(papers),
        "papers": papers[:10],
        "llm_analysis": analysis,
        "completed_at": datetime.utcnow().isoformat(),
    }
    out_path = Path(__file__).parent.parent / "data" / "experiment_061_results.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"[saved] {out_path}")

    # Update hypotheses tracker with score if available
    score = analysis.get("score")
    if score:
        tracker_path = Path(__file__).parent.parent / "data" / "hypotheses_tracker.json"
        with open(tracker_path) as f:
            tracker = json.load(f)
        for h in tracker["hypotheses"]:
            if h["id"] == "h122":
                h["scores"].append(int(score))
                h["dates"].append(datetime.utcnow().isoformat())
                h["evidence_for"] = analysis.get("evidence_for", [])
                h["evidence_against"] = analysis.get("evidence_against", [])
                break
        with open(tracker_path, "w") as f:
            json.dump(tracker, f, indent=2)
        print(f"[tracker] h122 score updated: {score}")

    return results


def main():
    print("=" * 60)
    print("Experiment #61: PIKfyve Inhibitors / HD Endolysosomal Clearance")
    print(f"Date: {EXPERIMENT_META['date']}")
    print("=" * 60)

    print("\n[1/3] Literature search...")
    papers = run_literature_search()
    print(f"  Retrieved {len(papers)} papers")

    print("\n[2/3] LLM analysis...")
    analysis = run_llm_analysis(papers)
    score = analysis.get("score", "N/A")
    print(f"  Score: {score}/100")
    if analysis.get("summary"):
        print(f"  Summary: {analysis['summary']}")

    print("\n[3/3] Saving results...")
    results = save_results(papers, analysis)

    print("\n[DONE] Experiment #61 complete.")
    print(f"  Score: {results['llm_analysis'].get('score', 'N/A')}/100")
    print(f"  Papers retrieved: {results['papers_retrieved']}")
    return results


if __name__ == "__main__":
    main()
