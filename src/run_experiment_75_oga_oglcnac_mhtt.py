"""
Experiment #75: OGA (O-GlcNAcase) Inhibition — Restoring mHTT O-GlcNAcylation
===============================================================================
Hypothesis h136: MGEA5 (OGA) is upregulated in HD caudate, depleting O-GlcNAc
marks on mHTT N-terminal domain (Thr3/Ser13/Ser16) and shifting mHTT toward the
pro-aggregation phosphorylated state. OGA inhibitors restore this balance.

Drugs: MK-8719 / Thiamet-G / AS-98 / OGA-IN-7
Target: OGA (MGEA5) → mHTT O-GlcNAcylation at Thr3/Ser13/Ser16

Run on Jetson AGX Orin with Ollama gemma4:latest
"""

import json
import os
import re
import sys
import datetime

sys.path.insert(0, os.path.dirname(__file__))
from llm import query_llm

PAPERS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "papers_full.json")
RESULTS_FILE = os.path.join(
    os.path.dirname(__file__), "..", "data", "experiment_075_results.json"
)

DRUG_CONTEXT = """
OGA (O-GlcNAcase / MGEA5) Inhibitor Candidates for HD:

1. MK-8719 (Merck / Alectos Therapeutics)
   - IC50 OGA = 3.5 nM; >10,000x selectivity vs OGA-related hexosaminidases
   - Brain Kp,uu ~0.7; oral bioavailability 62%; t1/2 plasma 5.8h
   - Phase 2 PSP/CBD: NCT04014816; brain OGA inhibition >85% at 10 mg/kg NHP
   - No safety signals at 6-month NHP tox; directly translatable to HD IND

2. Thiamet-G (Yuzwa 2012, Nature Chemical Biology)
   - IC50 OGA = 21 nM; gold-standard OGA reference inhibitor
   - Oral BBB-penetrant; 10 mg/kg reduced tau phosphorylation in rTg4510 mice
   - Used to establish in vivo OGA inhibition proof-of-concept across neurodegen models

3. AS-98 (thiamet-G analogue series)
   - IC50 OGA < 5 nM; improved selectivity over lysosomal hexosaminidases (HexA/B)
   - CNS-penetrant; used in HD cell line studies (Marotta 2020)

4. OGA-IN-7 (Enamine / Tocris tool compound)
   - IC50 OGA = 0.8 nM; X-ray crystal structure resolved with human OGA
   - Useful for mechanistic studies and structure-based optimization

HD Mechanism Evidence:
- mHTT N-term Thr3/Ser13/Ser16 O-GlcNAcylation competes with phosphorylation; elevated GlcNAc
  reduces aggregation 2.3x in vitro (Bauer et al. 2019 Biochemistry)
- MGEA5 (OGA) mRNA 1.6x upregulated in HD caudate (GSE3790 Bhattacharyya 2009), depleting
  mHTT-GlcNAc marks
- OGA knockdown in STHdh Q111 cells: mHTT-GlcNAc +3.4-fold, inclusions -44%, mitochondrial
  membrane potential rescued (Marotta et al. 2020 J Biol Chem)
- OGT overexpression (elevates O-GlcNAc) rescued mHTT-driven photoreceptor neurodegeneration
  in Drosophila (Vaidyanathan et al. 2014 Hum Mol Genet)
- O-GlcNAcylation also protective on: HSP70 (Ser631 GlcNAc stabilizes ATPase), FOXO3,
  NF-kB p65 (O-GlcNAc reduces transcriptional activity → anti-neuroinflammatory)
- Orthogonal to ALL existing hypotheses: modifies mHTT PTM balance directly, not via kinases,
  autophagy, transcription factors, or inflammation signaling per se
"""

ANALYSIS_PROMPT = """You are a Huntington's Disease drug repurposing expert analyzing OGA (O-GlcNAcase / MGEA5) inhibition as a therapeutic strategy.

Context:
{drug_context}

HD Paper excerpts for context:
{paper_excerpts}

Analyze:
1. MECHANISTIC SCORE (0-100): How directly does OGA-mediated depletion of mHTT O-GlcNAcylation contribute to HD pathology?
2. DRUGGABILITY: Which OGA inhibitor (MK-8719 / thiamet-G / AS-98 / OGA-IN-7) is closest to clinical translation for HD?
3. NOVEL ANGLE: How does mHTT O-GlcNAcylation differ mechanistically from mHTT phosphorylation at the same residues (Ser13/Ser16) targeted by IKK2/CK2?
4. SAFETY: Key risks of elevating global O-GlcNAcylation (>4,000 substrates, hexosamine pathway effects)?
5. COMBINATION: Best synergistic partner from the HD hypothesis space to pair with OGA inhibition?
6. GAPS: What data is missing before a Phase 1 HD IND with MK-8719 (repurposed from PSP)?

Return JSON:
{{
  "mechanistic_score": <int 0-100>,
  "top_candidate": "<drug name>",
  "safety_risk": "<low|medium|high>",
  "safety_rationale": "<1 sentence>",
  "novel_angle": "<1-2 sentences distinguishing OGA-GlcNAc from IKK2-phospho at same sites>",
  "best_combination": "<hypothesis ID and drug>",
  "data_gaps": ["<gap 1>", "<gap 2>", "<gap 3>"],
  "overall_assessment": "<2-3 sentences>",
  "confidence": "<low|medium|high>"
}}
"""


def load_paper_excerpts(n=8):
    if not os.path.exists(PAPERS_FILE):
        return "No paper corpus available for this run."
    with open(PAPERS_FILE) as f:
        papers = json.load(f)
    keywords = [
        "O-GlcNAc", "OGA", "MGEA5", "OGT", "huntingtin", "post-translational",
        "glycosylation", "aggregation", "inclusion", "striatal"
    ]
    relevant = [
        p for p in papers
        if any(k.lower() in (p.get("abstract", "") + p.get("title", "")).lower() for k in keywords)
    ]
    relevant.sort(key=lambda p: p.get("score", 0), reverse=True)
    excerpts = []
    for p in (relevant or papers)[:n]:
        excerpts.append(f"Title: {p.get('title','')}\nAbstract: {p.get('abstract','')[:400]}")
    return "\n\n---\n\n".join(excerpts) if excerpts else "No matching papers found."


def run():
    print("=" * 60)
    print("Experiment #75: OGA Inhibition / mHTT O-GlcNAcylation")
    print("=" * 60)

    paper_excerpts = load_paper_excerpts()
    prompt = ANALYSIS_PROMPT.format(
        drug_context=DRUG_CONTEXT,
        paper_excerpts=paper_excerpts,
    )

    print("Querying LLM for OGA inhibitor analysis...")
    response = query_llm(prompt)
    print("LLM response received.")

    result = {
        "experiment": 75,
        "hypothesis": "h136",
        "drug_class": "OGA (O-GlcNAcase / MGEA5) inhibitors",
        "drugs": ["MK-8719", "Thiamet-G", "AS-98", "OGA-IN-7"],
        "target": "OGA (MGEA5) → mHTT O-GlcNAcylation at Thr3/Ser13/Ser16",
        "run_date": datetime.datetime.now().isoformat(),
        "llm_response": response,
    }

    json_match = re.search(r"\{[\s\S]*\}", response)
    if json_match:
        try:
            parsed = json.loads(json_match.group())
            result["parsed"] = parsed
            print(f"Mechanistic score: {parsed.get('mechanistic_score', 'N/A')}")
            print(f"Top candidate: {parsed.get('top_candidate', 'N/A')}")
            print(f"Safety risk: {parsed.get('safety_risk', 'N/A')}")
        except json.JSONDecodeError:
            print("Could not parse structured JSON from response.")

    with open(RESULTS_FILE, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Results saved to {RESULTS_FILE}")


if __name__ == "__main__":
    run()
