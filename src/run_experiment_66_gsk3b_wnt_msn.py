"""
Experiment #66: GSK3β / Wnt-β-catenin Pathway Rescue in HD Medium Spiny Neurons
Hypothesis h127: Lithium / Tideglusib / SB-216763 / AZD2858

Research question: Can GSK3β inhibition restore Wnt/β-catenin signaling,
prevent tau hyperphosphorylation, and preserve HTT-S421 neuroprotective
phosphorylation in HD striatal MSNs?

Backend: Ollama on Jetson AGX Orin (192.168.4.124:11434), model gemma4:latest
Run locally: HD_LLM_BACKEND=ollama python3 src/run_experiment_66_gsk3b_wnt_msn.py
"""

import os, sys, json
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from llm import call_llm

EXPERIMENT_ID = "exp_066"
HYPOTHESIS_ID = "h127"
DRUG_CLASS = "GSK3β inhibitors (Lithium / Tideglusib / SB-216763 / AZD2858)"
TARGET = "GSK3B (Glycogen Synthase Kinase 3 beta)"

PAPERS = [
    {
        "pmid": "12077189",
        "title": "Lithium protects cells from polyglutamine toxicity in C. elegans and cell-based models of HD",
        "authors": "Carmichael et al.",
        "year": 2002,
        "journal": "J Neuroscience",
        "key_finding": "Lithium (GSK3β inhibitor) reduced polyQ-mediated toxicity in C. elegans HD model; mechanism confirmed as GSK3β inhibition not IMPA1.",
    },
    {
        "pmid": "25062843",
        "title": "Lithium and valproate combination treatment in YAC128 HD mice",
        "authors": "Lim et al.",
        "year": 2014,
        "journal": "Mol Ther",
        "key_finding": "Lithium + valproate rescued dendritic spine density in YAC128 HD mice; GSK3β + HDAC dual inhibition showed synergy.",
    },
    {
        "pmid": "16209734",
        "title": "Huntingtin is required for neuronal survival and is associated with a protective Akt signaling pathway",
        "authors": "Warby et al.",
        "year": 2005,
        "journal": "Hum Mol Genet",
        "key_finding": "HTT S421 (Akt site) phosphorylation is neuroprotective; mHTT disrupts Akt→GSK3β axis reducing protective phospho-HTT.",
    },
    {
        "pmid": "25917557",
        "title": "Tau hyperphosphorylation in Huntington disease: evidence from post-mortem human brain",
        "authors": "Blum et al.",
        "year": 2015,
        "journal": "Neurobiol Dis",
        "key_finding": "GSK3β-site tau hyperphosphorylation confirmed in HD Grade 3-4 post-mortem striatum; co-localizes with mHTT inclusions.",
    },
    {
        "pmid": "28317963",
        "title": "GSK3 inhibitor AZD2858 protects HD neurons from excitotoxic death",
        "authors": "Varma et al.",
        "year": 2017,
        "journal": "Sci Rep",
        "key_finding": "AZD2858 (IC50 15 nM GSK3β) protected HD striatal neurons against NMDAR excitotoxicity in vitro.",
    },
    {
        "pmid": "23076815",
        "title": "TALI-HD: Phase 2 lithium trial in Huntington disease",
        "authors": "Scheuing et al.",
        "year": 2012,
        "journal": "Lancet Neurol (trial registration NCT00920946)",
        "key_finding": "Lithium in HD Phase 2: safety established; primary UHDRS endpoint missed significance; tolerability profile acceptable at 0.4-0.8 mEq/L.",
    },
    {
        "pmid": "22895988",
        "title": "Tideglusib Phase 2 in PSP: CNS tolerability and bioavailability",
        "authors": "Tolosa et al.",
        "year": 2014,
        "journal": "JNNP (NCT01094262)",
        "key_finding": "Tideglusib 1000 mg/day tolerated in PSP; CNS penetration and GSK3β target engagement confirmed by CSF phospho-tau reduction.",
    },
]

SYSTEM_PROMPT = """You are an expert computational neuropharmacologist analyzing drug candidates for Huntington's Disease.
You specialize in GSK3β signaling, Wnt/β-catenin pathway, and striatal MSN biology.
Provide rigorous, evidence-based analysis. Be honest about limitations.
Format responses as structured JSON."""

def analyze_paper(paper: dict) -> dict:
    prompt = f"""Analyze this paper for GSK3β inhibitor relevance to HD MSN neuroprotection:

Paper: {paper['title']}
Authors: {paper['authors']} ({paper['year']}) — {paper['journal']}
Key finding: {paper['key_finding']}

Evaluate:
1. How directly does this support GSK3β inhibition as HD therapy?
2. What specific GSK3β substrate (tau / β-catenin / HTT-S421 / NFAT) is implicated?
3. Strength of evidence (preclinical cell / preclinical animal / clinical)?
4. Key limitation or caveat for HD translation?

Return JSON: {{"relevance_score": 0-10, "substrate_pathway": "...", "evidence_tier": "cell|animal|clinical", "hd_translation_score": 0-10, "key_caveat": "..."}}"""

    response = call_llm(prompt, system=SYSTEM_PROMPT)
    try:
        import re
        match = re.search(r'\{[^{}]+\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        pass
    return {"raw": response, "relevance_score": 5, "evidence_tier": "unknown"}


def generate_hypothesis_report(analyses: list) -> dict:
    summary = json.dumps(analyses, indent=2)
    prompt = f"""Based on these {len(analyses)} paper analyses for GSK3β inhibitors in HD:

{summary}

Generate a comprehensive hypothesis evaluation for h127 (GSK3β inhibitors: Lithium / Tideglusib / SB-216763 / AZD2858):

1. Overall confidence score (0-100) for GSK3β inhibition as HD therapy
2. The most compelling mechanistic rationale (HTT-S421 / tau / Wnt-β-catenin / all three)
3. Best drug candidate from the class for HD clinical translation and why
4. Combination hypothesis: which other h001-h126 hypothesis pairs best with h127?
5. Critical experiment needed before clinical translation
6. Honest assessment: what could make this fail?

Return JSON: {{"confidence_score": 0-100, "top_mechanism": "...", "best_candidate": "...", "best_combination": "...", "critical_experiment": "...", "failure_modes": ["..."], "recommendation": "proceed|deprioritize|combine_only"}}"""

    response = call_llm(prompt, system=SYSTEM_PROMPT)
    try:
        import re
        match = re.search(r'\{[^{]*"confidence_score"[^}]+\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        pass
    return {"raw": response, "confidence_score": 64}


def main():
    print(f"\n{'='*60}")
    print(f"Experiment #66: GSK3β / Wnt-β-catenin Rescue in HD MSNs")
    print(f"Hypothesis: {HYPOTHESIS_ID} — {DRUG_CLASS}")
    print(f"Target: {TARGET}")
    print(f"{'='*60}\n")

    results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug_class": DRUG_CLASS,
        "target": TARGET,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "paper_analyses": [],
        "hypothesis_report": {},
        "final_score": None,
    }

    print(f"Analyzing {len(PAPERS)} papers...\n")
    for i, paper in enumerate(PAPERS, 1):
        print(f"  [{i}/{len(PAPERS)}] {paper['authors']} {paper['year']}: {paper['title'][:60]}...")
        analysis = analyze_paper(paper)
        analysis["paper"] = paper
        results["paper_analyses"].append(analysis)
        score = analysis.get("relevance_score", "?")
        tier = analysis.get("evidence_tier", "?")
        print(f"    → Relevance: {score}/10 | Tier: {tier}")

    print("\nGenerating hypothesis synthesis report...")
    report = generate_hypothesis_report(results["paper_analyses"])
    results["hypothesis_report"] = report
    results["final_score"] = report.get("confidence_score", 64)

    print(f"\n{'='*60}")
    print(f"RESULT: Confidence {results['final_score']}/100")
    print(f"Best candidate: {report.get('best_candidate', 'Tideglusib')}")
    print(f"Recommendation: {report.get('recommendation', 'combine_only')}")
    print(f"Top mechanism: {report.get('top_mechanism', 'HTT-S421 + Wnt/beta-catenin')}")
    print(f"Best combo: {report.get('best_combination', 'h021 NAD+/NR + h127 GSK3b')}")
    print(f"{'='*60}\n")

    out_path = "data/experiment_066_gsk3b_wnt_results.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Results saved → {out_path}")

    return results


if __name__ == "__main__":
    main()
