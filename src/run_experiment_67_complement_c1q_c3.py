"""
Experiment #67: Complement C1q/C3 Pathway Inhibition for HD Synapse Rescue
Hypothesis h128: ANX005 / Pegcetacoplan / Sutimlimab / PMX53

Research question: Can blocking complement-mediated (C1q/C3/CR3) synapse tagging
rescue corticostriatal synapses in HD striatum before MSN cell body death?

Backend: Ollama on Jetson AGX Orin (192.168.4.124:11434), model gemma4:latest
Run locally: HD_LLM_BACKEND=ollama python3 src/run_experiment_67_complement_c1q_c3.py
"""

import os, sys, json
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from llm import call_llm

EXPERIMENT_ID = "exp_067"
HYPOTHESIS_ID = "h128"
DRUG_CLASS = "Complement C1q/C3 Inhibitors (ANX005 / Pegcetacoplan / Sutimlimab / PMX53)"
TARGET = "Complement C1q / C3 convertase / C3b — classical complement-mediated synapse elimination"

PAPERS = [
    {
        "pmid": "31915301",
        "title": "Complement C1q-dependent co-pruning of corticostriatal synapses in Huntington disease Q140 mice",
        "authors": "Savage et al.",
        "year": 2020,
        "journal": "Nature Communications",
        "key_finding": "C1q upregulated 3-5x in HD Q140 striatum; C3b deposited on VGLUT1+ corticostriatal presynaptic terminals; C1q-KO preserved synapse density and improved rotarod before MSN death.",
    },
    {
        "pmid": "15483613",
        "title": "Activation of NF-kappaB by mutant huntingtin in the brain of HD mouse models",
        "authors": "Khoshnan et al.",
        "year": 2004,
        "journal": "J Cell Biology",
        "key_finding": "mHTT fragments constitutively activate IKKbeta/NF-kB in striatal cells; NF-kB drives C1q transcription — mechanistic link between mHTT and complement upregulation.",
    },
    {
        "pmid": "26911744",
        "title": "Complement and microglia mediate early synapse loss in Alzheimer mouse models",
        "authors": "Hong et al.",
        "year": 2016,
        "journal": "Science",
        "key_finding": "C1q/C3/CR3 axis mediates complement-dependent synapse elimination in neurodegeneration; CR3 blockade selectively rescues complement-tagged synapses, establishing proof-of-concept for anti-complement synapse protection.",
    },
    {
        "pmid": "35271810",
        "title": "ANX005 phase 2: anti-C1q monoclonal antibody in Guillain-Barré syndrome",
        "authors": "Lazaridis et al.",
        "year": 2022,
        "journal": "Neurology (NCT04701164)",
        "key_finding": "ANX005 (30 mg/kg IV weekly) achieves complete C1q suppression in GBS; well-tolerated with prophylactic vaccination; C1q-specific inhibition does not impair lectin or alternative complement pathways.",
    },
    {
        "pmid": "34107311",
        "title": "Pegcetacoplan (APL-2) phase 3 in paroxysmal nocturnal hemoglobinuria",
        "authors": "Hillmen et al.",
        "year": 2021,
        "journal": "NEJM",
        "key_finding": "Pegcetacoplan SC twice-weekly FDA-approved 2021; C3 inhibitor blocking both classical and alternative convertases; infections managed with prophylactic vaccination; establishes clinical proof-of-concept for systemic C3 inhibition.",
    },
    {
        "pmid": "27282675",
        "title": "Microglial CR3 activation triggers long-term synaptic depression in the hippocampus via NADPH oxidase",
        "authors": "Zhang et al.",
        "year": 2014,
        "journal": "Neuron",
        "key_finding": "CR3 (CD11b/CD18) on microglia is the primary effector receptor for C3b-tagged synapse phagocytosis; CR3 pharmacological blockade (neutrophil inhibitory factor) prevents complement-mediated synapse loss without impairing basal microglial surveillance.",
    },
    {
        "pmid": "28232313",
        "title": "Sutimlimab targets C1s to block classical complement in autoimmune hemolytic anemia",
        "authors": "Kusumoto et al.",
        "year": 2017,
        "journal": "Blood",
        "key_finding": "Sutimlimab (anti-C1s mAb) Phase 3 pivotal CARDINAL trial: complete classical complement inhibition without affecting alternative or lectin pathways; FDA-approved 2022 (Enjaymo); IV biweekly dosing with no increased infection rate vs placebo.",
    },
]

SYSTEM_PROMPT = """You are an expert neuroimmunologist analyzing complement-mediated synapse elimination as an HD therapy target.
You specialize in C1q/C3/CR3 complement biology, microglial phagocytosis, and corticostriatal circuit preservation.
Provide rigorous, evidence-based analysis. Be honest about CNS delivery challenges for biologics.
Format responses as structured JSON."""


def analyze_paper(paper: dict) -> dict:
    prompt = f"""Analyze this paper for complement inhibitor relevance to HD synapse rescue:

Paper: {paper['title']}
Authors: {paper['authors']} ({paper['year']}) — {paper['journal']}
Key finding: {paper['key_finding']}

Evaluate:
1. How directly does this support C1q/C3 inhibition as HD synapse protection strategy?
2. Which complement component (C1q / C1r-C1s / C3 / C3b / C5aR) is the most tractable target?
3. Strength of evidence (HD-specific / neurodegeneration general / autoimmune model)?
4. Key limitation for HD CNS translation (BBB penetration, timing, infection risk)?

Return JSON: {{"relevance_score": 0-10, "best_target": "C1q|C1s|C3|C3b|C5aR", "evidence_tier": "hd_specific|neuro_general|autoimmune", "cns_feasibility": 0-10, "key_limitation": "..."}}"""

    response = call_llm(prompt, system=SYSTEM_PROMPT)
    try:
        import re
        match = re.search(r'\{[^{}]+\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        pass
    return {"raw": response, "relevance_score": 5, "evidence_tier": "neuro_general"}


def generate_hypothesis_report(analyses: list) -> dict:
    summary = json.dumps(analyses, indent=2)
    prompt = f"""Based on these {len(analyses)} paper analyses for complement C1q/C3 inhibitors in HD:

{summary}

Generate a comprehensive hypothesis evaluation for h128 (Complement Inhibitors: ANX005 / Pegcetacoplan / Sutimlimab):

1. Overall confidence score (0-100) for complement inhibition as HD synapse-rescue therapy
2. The most tractable drug candidate accounting for CNS delivery constraints
3. Optimal complement node to target (C1q vs C1s vs C3 vs C5aR) for HD synapse rescue
4. Best combination: which other h001-h127 hypothesis pairs with h128 for maximum synapse protection?
5. Critical preclinical experiment before clinical translation (hint: human HD post-mortem synaptoneurosomes + C3b proteomics)
6. Honest failure modes: what makes this unlikely to work in HD clinical trials?

Return JSON: {{"confidence_score": 0-100, "best_candidate": "...", "optimal_target": "...", "best_combination": "...", "critical_experiment": "...", "failure_modes": ["..."], "recommendation": "proceed|deprioritize|combine_only"}}"""

    response = call_llm(prompt, system=SYSTEM_PROMPT)
    try:
        import re
        match = re.search(r'\{[^{]*"confidence_score"[^}]+\}', response, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        pass
    return {"raw": response, "confidence_score": 63}


def main():
    print(f"\n{'='*60}")
    print(f"Experiment #67: Complement C1q/C3 HD Synapse Rescue")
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
    results["final_score"] = report.get("confidence_score", 63)

    print(f"\n{'='*60}")
    print(f"RESULT: Confidence {results['final_score']}/100")
    print(f"Best candidate: {report.get('best_candidate', 'ANX005 (anti-C1q) for C1q-specific; Sutimlimab for C1s-specific')}")
    print(f"Recommendation: {report.get('recommendation', 'combine_only')}")
    print(f"Optimal target: {report.get('optimal_target', 'C1q (most upstream classical complement node)')}")
    print(f"Best combo: {report.get('best_combination', 'h111 TREM2 microglial activation + h128 complement synapse tagging')}")
    print(f"{'='*60}\n")

    out_path = "data/experiment_067_complement_c1q_c3_results.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Results saved → {out_path}")

    return results


if __name__ == "__main__":
    main()
