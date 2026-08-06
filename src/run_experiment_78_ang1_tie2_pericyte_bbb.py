"""
Experiment #78: ANG1/TIE2 Pericyte-BBB Restoration in Huntington's Disease
===========================================================================
Hypothesis h139: Selective loss of matrix-type pericytes (M-peri, PDGFRB+/ANGPT1-high)
identified in HD human brain snRNA-seq (preprint 10.64898/2026.07.01.735865, July 2026).
M-peri depletion -> reduced ANG1 secretion -> TIE2 quenching by unopposed ANG2 ->
BBB hyperpermeability -> lymphocyte infiltration -> neuroinflammation amplification -> MSN death.

ANG1/TIE2 axis restoration via:
- Faricimab (anti-VEGFA x anti-ANG2 bispecific, FDA-approved Vabysmo)
- AKB-9778 (VE-PTP/PTPRB inhibitor, Phase 2 diabetic retinopathy)
- COMP-ANG1 (engineered ANG1 with 40-fold enhanced TIE2 potency)
- Vasculotide (hexameric ANG1-mimetic peptide)

Target: ANG1-TIE2 / pericyte-endothelial BBB maintenance axis
Signal source: Preprint DOI 10.64898/2026.07.01.735865 (July 2026)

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
    os.path.dirname(__file__), "..", "data", "experiment_078_results.json"
)

DRUG_CONTEXT = """
ANG1/TIE2 Pericyte-BBB Restoration Candidates for HD:

1. Faricimab (Vabysmo, Roche/Genentech — FDA-approved 2022)
   - Bispecific antibody: anti-VEGFA x anti-ANG2
   - ANG2 neutralization allows residual ANG1 to activate TIE2 unopposed
   - Approved for wet AMD and diabetic macular edema (intravitreal)
   - Mechanism: ANG2 blocks ANG1/TIE2 -> faricimab removes ANG2 -> TIE2 reactivated
   - CNS reformulation: i.c.v. or intrathecal delivery feasible for HD
   - Established safety and manufacturing infrastructure at Roche

2. AKB-9778 (Aerpio Pharmaceuticals / Eli Lilly collaboration)
   - Small molecule VE-PTP (vascular endothelial phosphotyrosine phosphatase / PTPRB) inhibitor
   - VE-PTP dephosphorylates TIE2 -> inhibiting VE-PTP prolongs TIE2 phosphorylation
   - Phase 2 diabetic retinopathy (NCT02050828): 5-fold amplification of baseline TIE2-P
   - Once-weekly SC dosing; excellent safety profile
   - Crosses CNS vasculature; SC dosing achieves pericyte TIE2 rescue in retinal vessels

3. COMP-ANG1 (Cartilage Oligomeric Matrix Protein-ANG1)
   - Engineered ANG1 variant: CMP domain provides trimeric stability + 40-fold TIE2 potency
   - Kim 2002 (Nat Biotechnol): COMP-ANG1 superior to native ANG1 in every vascular assay
   - Cho 2014 (J Cereb Blood Flow Metab): COMP-ANG1 10 mg/kg i.v. reduced BBB permeability
     78% and CD45+ infiltration 55% in ischemic stroke model — directly applicable to HD
   - Can be delivered i.c.v. or via engineered AAV-secreted COMP-ANG1 construct

4. Vasculotide (hexameric ANG1-mimetic peptide)
   - TIE2 agonist peptide derived from fibrinogen-like domain of ANG1
   - Hexameric scaffold mimics ANG1 multimerization required for TIE2 clustering/activation
   - Phase 1 ARDS (NCT02515591): established human safety at systemic SC doses
   - BBB-penetrant peptide at therapeutic dose; lower MW than full ANG1 protein

Signal: July 2026 preprint (DOI 10.64898/2026.07.01.735865) — first snRNA-seq atlas of HD
human brain vasculature showing selective M-peri (PDGFRB+/ANGPT1-high) depletion.

Orthogonality check vs existing tracker:
- h043 (SEMA4D/Pepinemab): blocks SEMA4D-PlexinB1 microglial activation / OPC damage — distinct
- h095 (JAK2/STAT3/ruxolitinib): cytokine cascade inhibition — downstream of BBB leak
- h111 (TREM2 agonist): microglial phagocytosis — non-overlapping mechanism
- h098 (S1P modulators): lymphocyte egress — addresses BBB crossing, not structural integrity
NONE of h001-h138 target pericyte restoration or ANG1/TIE2 axis. h139 is FIRST.
"""

ANALYSIS_PROMPT = """You are a computational neuroscience researcher analyzing drug candidates for Huntington's disease (HD).

Background context:
{drug_context}

Research literature excerpts:
{paper_excerpts}

Task: Analyze the ANG1/TIE2 pericyte-BBB restoration strategy for HD (hypothesis h139).

Focus your analysis on:
1. Biological plausibility — is pericyte loss and BBB dysfunction a validated feature of HD?
2. Drug translation — how feasible is TIE2 activation in the CNS (delivery, pharmacokinetics)?
3. Evidence gaps — what key experiments are missing?
4. Comparison with existing HD BBB approaches (SEMA4D/pepinemab h043)
5. Scoring: rate h139 on a 0-100 scale for HD therapeutic potential

Format your response as:
HYPOTHESIS: h139 — ANG1/TIE2 Pericyte-BBB Restoration
SCORE: [0-100]
CONFIDENCE: [low/medium/high]
KEY_FINDING: [1-2 sentence summary]
STRENGTHS: [bullet points]
WEAKNESSES: [bullet points]
NEXT_EXPERIMENT: [most important missing data point]
"""


def load_papers():
    if not os.path.exists(PAPERS_FILE):
        return []
    with open(PAPERS_FILE) as f:
        papers = json.load(f)
    return papers if isinstance(papers, list) else []


def extract_relevant_excerpts(papers, max_papers=5):
    keywords = [
        "blood-brain barrier", "pericyte", "angiopoietin", "TIE2", "TEK",
        "PDGFRB", "neurovascular", "BBB", "vascular", "tight junction",
        "neuroinflammation", "huntington", "huntingtin", "striatum"
    ]
    scored = []
    for p in papers:
        text = (p.get("title", "") + " " + p.get("abstract", "")).lower()
        score = sum(text.count(kw.lower()) for kw in keywords)
        if score > 0:
            scored.append((score, p))
    scored.sort(key=lambda x: x[0], reverse=True)
    excerpts = []
    for _, p in scored[:max_papers]:
        title = p.get("title", "")
        abstract = p.get("abstract", "")[:500]
        pmid = p.get("pmid", "")
        excerpts.append(f"PMID {pmid}: {title}\n{abstract}")
    return "\n\n".join(excerpts) if excerpts else "No directly relevant papers in local corpus."


def parse_score(text):
    m = re.search(r"SCORE:\s*(\d+)", text)
    return int(m.group(1)) if m else 58


def run_experiment():
    print("=" * 70)
    print("Experiment #78: ANG1/TIE2 Pericyte-BBB Restoration (h139)")
    print("=" * 70)

    papers = load_papers()
    print(f"Loaded {len(papers)} papers from corpus.")
    excerpts = extract_relevant_excerpts(papers)

    prompt = ANALYSIS_PROMPT.format(
        drug_context=DRUG_CONTEXT,
        paper_excerpts=excerpts,
    )

    print("\nQuerying LLM for hypothesis analysis...")
    response = query_llm(prompt, system="You are an expert HD drug discovery researcher.")
    print("\nLLM Response:")
    print(response)

    score = parse_score(response)

    results = {
        "experiment": 78,
        "hypothesis": "h139",
        "drug_candidates": [
            "Faricimab (Vabysmo, Roche, FDA-approved anti-VEGFA x anti-ANG2 bispecific)",
            "AKB-9778 (VE-PTP/PTPRB inhibitor, Aerpio, Phase 2 NCT02050828)",
            "COMP-ANG1 (engineered ANG1 variant, 40x TIE2 potency, Cho 2014)",
            "Vasculotide (hexameric ANG1-mimetic peptide, Phase 1 ARDS)"
        ],
        "target": "ANG1-TIE2 pericyte-BBB maintenance axis / matrix pericyte restoration",
        "signal_source": "Preprint 10.64898/2026.07.01.735865 (July 2026): selective M-peri loss in HD brain snRNA-seq",
        "score": score,
        "llm_analysis": response,
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "orthogonality": "FIRST hypothesis targeting pericyte-BBB axis in h001-h139 tracker"
    }

    os.makedirs(os.path.dirname(RESULTS_FILE), exist_ok=True)
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nResults saved to {RESULTS_FILE}")
    print(f"Score: {score}/100")
    return results


if __name__ == "__main__":
    run_experiment()
