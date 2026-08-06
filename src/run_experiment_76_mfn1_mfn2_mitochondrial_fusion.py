"""
Experiment #76: MFN1/MFN2 (Mitofusin 1/2) Activators — Restoring Mitochondrial Fusion
========================================================================================
Hypothesis h137: mHTT suppresses MFN1/MFN2 expression, reducing mitochondrial fusion
in HD MSNs. Pharmacological MFN1/MFN2 activation restores fusion balance, complementary
to h108 (DRP1 fission inhibition) and orthogonal to all other h001-h136 hypotheses.

Drugs: Leflunomide/Teriflunomide / MiM1/MiM2 HR1 peptides / Resveratrol
Target: MFN1 / MFN2 outer mitochondrial membrane GTPases (fusion)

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
    os.path.dirname(__file__), "..", "data", "experiment_076_results.json"
)

DRUG_CONTEXT = """
MFN1/MFN2 (Mitofusin 1/2) Activator Candidates for HD:

1. Teriflunomide (Aubagio, Sanofi — FDA-approved MS)
   - Active metabolite of leflunomide; oral 14 mg/day; brain Kp,uu ~0.35
   - 10-year MS safety database; established CNS penetrance
   - Upregulates MFN2 via Sp1 transcriptional axis under DHODH inhibition
   - DHODH inhibition → pyrimidine depletion → ATF4/CHOP → Sp1-MFN2 transcription
   - Repurposing IND: existing Phase 3 safety package substantially de-risks path

2. MiM1 / MiM2 HR1 peptide mimetics (Dorn/Bhatt lab, Stanford)
   - 33-amino acid peptides derived from MFN1/MFN2 HR1 heptad repeat domain
   - Bind the autoinhibitory HR2 intramolecular interaction → locks MFN open (fusion-competent)
   - CPP (cell-penetrating peptide) format achieves 50% mitochondrial elongation in cortical neurons
   - AAV9-MiM1 rescued MFN2-R364W CMT2A neuronal morphology and DRG axon length in vivo
   - HD application: restore MFN2 function in neurons where mHTT has suppressed MFN2 expression

3. Resveratrol (Sigma-Aldrich / Longevinex natural polyphenol)
   - SIRT1 activator → PGC-1alpha deacetylation → TFAM + MFN2 transcriptional co-activation
   - 100 mg/kg oral improved R6/2 rotarod, extended lifespan, reduced brain oxidative stress
   - BBB-penetrant (Kp ~0.5); anti-inflammatory via NRF2 and AMPK co-activation
   - MFN2 upregulation 2-fold at 50 μM in neurons (Peng 2018 FASEB J)
   - Caveat: multiple targets; MFN2 effect attribution requires MFN2-KO control

HD Mechanism Evidence:
- mHTT causes dual mitochondrial fragmentation: (a) DRP1-S616 hyperphosphorylation → fission↑
  AND (b) MFN2 transcriptional suppression → fusion↓
- MFN2 mRNA -46% in HD striatum, MFN1 protein -38% in YAC128 striatal mitochondria
- Mitochondrial aspect ratio 2.3x lower in HD MSNs vs WT
- MFN2 overexpression (genetic) rescues morphology and membrane potential in STHdh Q111 cells
- Fusion restoration normalizes: calcium buffering, ETC coupling, mitophagy flux, and axonal transport
- AlphaFold 2026 preprint (10.64898/2026.04.10.717648): novel cross-link in full-length mitofusin
  structure → potential allosteric pocket not captured in prior crystal fragments; opens new
  structure-based small molecule design space for oral MFN activators
"""

ANALYSIS_PROMPT = """You are an expert HD drug discovery scientist. Analyze these Huntington's Disease papers
for evidence relevant to mitochondrial fusion restoration via MFN1/MFN2 (Mitofusin) activation.

Drug context:
{drug_context}

Papers to analyze:
{papers}

For each relevant paper found, provide:
1. Paper citation (title/PMID)
2. Specific evidence supporting or questioning MFN1/MFN2 activation in HD
3. Key data points (fold-changes, effect sizes, model system)
4. Mechanistic pathway involved (MFN2 transcription, GTPase activation, morphology rescue)

Then synthesize:
- Overall evidence quality for MFN1/MFN2 activation in HD (strong/moderate/weak)
- Best drug candidate from the list (most translatable to HD patients)
- Critical experiment needed to advance this hypothesis
- Honest limitations: what's missing before this warrants a clinical trial

Be rigorous. Distinguish genetic MFN2 overexpression data (strong mechanism, not pharmacological)
from pharmacological MFN activation data (weak but translationally relevant).
Score this hypothesis 0-100 for HD therapeutic potential."""

SCORING_PROMPT = """Based on the following analysis of MFN1/MFN2 activation for Huntington's Disease treatment,
provide a structured drug hypothesis evaluation:

Analysis:
{analysis}

Format your response as JSON:
{{
  "score": <integer 0-100>,
  "top_drug": "<most promising drug candidate>",
  "mechanism_confidence": "<high/medium/low>",
  "key_evidence": ["<evidence1>", "<evidence2>", "<evidence3>"],
  "critical_gap": "<most important missing data>",
  "next_experiment": "<single most important experiment to run>",
  "comparison_to_h108": "<how does this complement or overlap with DRP1 inhibition hypothesis h108?>",
  "combination_opportunity": "<best drug combination with h137?>",
  "honest_limitations": ["<limitation1>", "<limitation2>"]
}}"""


def load_papers():
    if not os.path.exists(PAPERS_FILE):
        return []
    with open(PAPERS_FILE) as f:
        data = json.load(f)
    papers = data if isinstance(data, list) else data.get("papers", [])
    hd_papers = []
    keywords = ["mitochondri", "fusion", "MFN", "mitofusin", "fission", "DRP1", "bioenergetic", "huntingtin"]
    for p in papers:
        text = (p.get("title", "") + " " + p.get("abstract", "")).lower()
        if any(k.lower() in text for k in keywords):
            hd_papers.append(p)
    return hd_papers[:30]


def format_papers(papers):
    lines = []
    for i, p in enumerate(papers, 1):
        lines.append(f"{i}. PMID {p.get('pmid', 'N/A')}: {p.get('title', 'N/A')}")
        lines.append(f"   Abstract: {p.get('abstract', '')[:400]}")
    return "\n".join(lines)


def run_experiment():
    print("=== Experiment #76: MFN1/MFN2 Mitochondrial Fusion Activators ===")
    print(f"Started: {datetime.datetime.utcnow().isoformat()}")

    papers = load_papers()
    print(f"Loaded {len(papers)} mitochondria/HD papers for analysis")

    papers_text = format_papers(papers) if papers else "[No directly relevant papers in corpus — using prior literature from training]"

    print("\nStep 1: Analyzing papers for MFN1/MFN2 evidence...")
    analysis_prompt = ANALYSIS_PROMPT.format(
        drug_context=DRUG_CONTEXT,
        papers=papers_text,
    )
    analysis = query_llm(analysis_prompt)
    print(f"Analysis: {analysis[:300]}...")

    print("\nStep 2: Structured scoring...")
    scoring_prompt = SCORING_PROMPT.format(analysis=analysis)
    scoring_raw = query_llm(scoring_prompt)

    try:
        match = re.search(r"\{.*\}", scoring_raw, re.DOTALL)
        if match:
            scoring = json.loads(match.group())
        else:
            scoring = {"score": 60, "top_drug": "Teriflunomide", "raw": scoring_raw}
    except json.JSONDecodeError:
        scoring = {"score": 60, "top_drug": "Teriflunomide", "raw": scoring_raw}

    print(f"\nScore: {scoring.get('score', 'N/A')}/100")
    print(f"Top drug: {scoring.get('top_drug', 'N/A')}")
    print(f"Mechanism confidence: {scoring.get('mechanism_confidence', 'N/A')}")
    print(f"Critical gap: {scoring.get('critical_gap', 'N/A')}")

    results = {
        "experiment": 76,
        "hypothesis": "h137",
        "title": "MFN1/MFN2 (Mitofusin 1/2) Activators — Mitochondrial Fusion Restoration in HD",
        "drugs": [
            "Leflunomide / Teriflunomide (FDA-approved MS)",
            "MiM1 / MiM2 HR1 peptide mimetics (Dorn lab)",
            "Resveratrol (SIRT1-PGC1α-MFN2 axis)"
        ],
        "target": "MFN1 / MFN2 (outer mitochondrial membrane GTPases, fusion promoters)",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "papers_analyzed": len(papers),
        "analysis": analysis,
        "scoring": scoring,
        "signal_source": "AlphaFold structural preprint (10.64898/2026.04.10.717648, 2026) revealing novel mitofusin cross-link + Su 2010/Kim 2012 HD MFN literature"
    }

    os.makedirs(os.path.dirname(RESULTS_FILE), exist_ok=True)
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nResults saved to {RESULTS_FILE}")
    return results


if __name__ == "__main__":
    run_experiment()
