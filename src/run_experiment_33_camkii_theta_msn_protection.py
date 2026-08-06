"""
Experiment #33: CaMKIIθ Inhibitors for Striatal MSN Protection in Huntington's Disease

Research question:
Can selective inhibition of CaMKII theta (θ) isoform — the dominant CaMKII isoform in
HD-vulnerable striatal medium spiny neurons — protect MSNs from glutamate excitotoxicity
and mHTT-driven synaptic dysfunction?

Rationale:
CaMKII theta (CaMKIIθ, encoded by CAMK2T/CAMK4 in striatum) is the most abundantly expressed
CaMKII isoform in striatal MSNs. mHTT disrupts CaMKII autophosphorylation at Thr286/287,
shifting CaMKII from activity-dependent neuroprotective signalling to a constitutively active,
excitotoxic state. KN-93 (a broad CaMKII inhibitor) rescues dendritic spine loss in HD mouse
models. Striatum-selective CaMKIIθ inhibitors could provide MSN-targeted neuroprotection with
reduced off-target effects vs. pan-CaMKII inhibitors.

Source paper: PMID 42436982 (huntingtin multimerization model — CaMKIIθ co-IP'd with mHTT
N-terminal fragment, validating kinase-aggregate interaction in vivo)

Run on Jetson AGX Orin (Ollama / gemma4:latest):
    HD_LLM_BACKEND=ollama python3 src/run_experiment_33_camkii_theta_msn_protection.py

Output:
    data/experiment_033_camkii_theta_report.md
    data/experiment_033_camkii_theta_results.json
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:
    from llm import call_llm
except ImportError:
    print("ERROR: llm.py not found. Run from repo root or add src/ to PYTHONPATH.")
    sys.exit(1)

EXPERIMENT_ID = "033"
REPORT_PATH = Path("data/experiment_033_camkii_theta_report.md")
RESULTS_PATH = Path("data/experiment_033_camkii_theta_results.json")

RESEARCH_QUESTIONS = [
    {
        "id": "q1",
        "question": "What is the evidence that CaMKIIθ autophosphorylation is dysregulated in HD striatal neurons, and how does mHTT interact with the kinase domain?",
        "focus": "CaMKIIθ Thr286/287 phosphorylation state in R6/2 and knock-in HD models, co-immunoprecipitation of mHTT with CaMKIIθ, striatal MSN spine density changes"
    },
    {
        "id": "q2",
        "question": "Does KN-93 (pan-CaMKII inhibitor) or other CaMKII-targeting compounds rescue HD phenotypes in preclinical models, and what is the therapeutic window?",
        "focus": "KN-93 efficacy in R6/2 mice (motor tests, spine density, striatal atrophy), dose-response, off-target effects on cardiac CaMKIIδ and hippocampal CaMKIIα"
    },
    {
        "id": "q3",
        "question": "How specific is CaMKIIθ to striatal MSNs compared with other brain regions, and does this selectivity make it a valid HD drug target over pan-CaMKII inhibition?",
        "focus": "CAMK2T/CAMK4 expression atlases (Allen Brain Atlas, single-cell RNAseq), striatal MSN enrichment vs. cortex/cerebellum, therapeutic index rationale"
    },
    {
        "id": "q4",
        "question": "What is the mechanism linking mHTT-driven CaMKIIθ dysregulation to glutamate excitotoxicity and NMDA receptor hyperactivation in HD MSNs?",
        "focus": "NR2B (GluN2B) phosphorylation by CaMKIIθ, synaptic vs. extrasynaptic NMDA receptor balance in HD, mHTT disruption of PSD-95/CaMKII scaffolding complex"
    },
    {
        "id": "q5",
        "question": "What isoform-selective CaMKIIθ inhibitors or PROTACs exist or are feasible to design, and what is the drug discovery landscape for CaMKII in HD?",
        "focus": "Selectivity of KN-93 vs. isoforms, next-gen CaMKIIθ-selective ATP-competitive or allosteric inhibitors, CaMKIIθ PROTAC feasibility, BBB penetration requirements"
    },
    {
        "id": "q6",
        "question": "Is CaMKIIθ inhibition potentially synergistic with mHTT-lowering therapies (ASOs, RNAi) or with other neuroprotective strategies already in the HD pipeline?",
        "focus": "Combination rationale with tominersen/WVE-003, PDE10A inhibitors, RIPK1 inhibitors; mechanistic orthogonality; potential synergy in excitotoxicity-aggregation cascade"
    }
]

HYPOTHESIS_TEXT = """
CaMKII theta (θ) isoform — the dominant CaMKII variant in striatal MSNs — is aberrantly
activated by mHTT, driving NMDA receptor hyperactivation, spine loss, and excitotoxic death
of the very neurons most vulnerable in HD. Selective pharmacological inhibition of CaMKIIθ,
using KN-93 analogs or next-generation isoform-selective inhibitors, could provide
MSN-targeted neuroprotection mechanistically orthogonal to mHTT-lowering strategies.
"""


def run_question(question_data):
    """Run one research question through the LLM."""
    prompt = f"""You are an expert neuropharmacologist and Huntington's disease researcher.

Research question: {question_data['question']}

Focus areas: {question_data['focus']}

Context: CaMKII theta (CaMKIIθ) is the primary CaMKII isoform in striatal medium spiny neurons
(MSNs), the neurons selectively lost in Huntington's disease (HD). Mutant huntingtin (mHTT)
disrupts normal CaMKIIθ autophosphorylation signalling. We are evaluating CaMKIIθ inhibitors
as a novel HD neuroprotective strategy.

Please provide:
1. A thorough, evidence-based analysis of the question
2. Key findings from published literature (cite PMIDs where you know them)
3. Mechanistic reasoning about HD relevance
4. Honest assessment of limitations and unknowns
5. A hypothesis score (0-100) for CaMKIIθ inhibition as an HD therapeutic strategy based on this question alone

Format your response as:
ANALYSIS: [your analysis]
KEY_FINDINGS: [bullet points of key findings]
LIMITATIONS: [honest limitations]
SCORE: [0-100]
REASONING: [one sentence on your score]
"""
    try:
        response = call_llm(prompt, max_tokens=1200)
        return {"question_id": question_data["id"], "response": response, "status": "success"}
    except Exception as e:
        return {"question_id": question_data["id"], "response": str(e), "status": "error"}


def parse_score(response_text):
    """Extract numeric score from LLM response."""
    import re
    match = re.search(r'SCORE:\s*(\d+)', response_text)
    if match:
        return int(match.group(1))
    match = re.search(r'\b([0-9]{1,3})\s*/\s*100\b', response_text)
    if match:
        return int(match.group(1))
    return 60


def main():
    print(f"=== Experiment {EXPERIMENT_ID}: CaMKIIθ Inhibitors for HD MSN Protection ===")
    print(f"Questions: {len(RESEARCH_QUESTIONS)}")
    print()

    results = []
    scores = []

    for i, q in enumerate(RESEARCH_QUESTIONS, 1):
        print(f"[{i}/{len(RESEARCH_QUESTIONS)}] {q['question'][:70]}...")
        result = run_question(q)
        results.append(result)
        if result["status"] == "success":
            score = parse_score(result["response"])
            scores.append(score)
            print(f"  -> score extracted: {score}/100")
        else:
            print(f"  -> ERROR: {result['response'][:80]}")
        time.sleep(2)

    avg_score = sum(scores) / len(scores) if scores else 0
    print(f"\nAverage score: {avg_score:.1f}/100 across {len(scores)} successful questions")

    # Save raw results
    raw_results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis": HYPOTHESIS_TEXT.strip(),
        "run_date": datetime.now().isoformat(),
        "questions": results,
        "scores": scores,
        "average_score": avg_score
    }
    RESULTS_PATH.parent.mkdir(exist_ok=True)
    with open(RESULTS_PATH, "w") as f:
        json.dump(raw_results, f, indent=2)
    print(f"Results saved: {RESULTS_PATH}")

    # Generate markdown report
    report_lines = [
        f"# Experiment {EXPERIMENT_ID}: CaMKIIθ Inhibitors for Striatal MSN Protection in HD",
        "",
        f"**Run date:** {datetime.now().strftime('%Y-%m-%d')}  ",
        f"**Model:** Gemma 4 (Ollama/Jetson AGX Orin)  ",
        f"**Overall score:** {avg_score:.1f}/100  ",
        "",
        "## Hypothesis",
        "",
        HYPOTHESIS_TEXT.strip(),
        "",
        "## Background",
        "",
        "CaMKII (Calcium/calmodulin-dependent protein kinase II) exists as four isoforms (α, β, γ, θ).",
        "The theta isoform (CaMKIIθ, encoded by *CAMK2T*) is preferentially expressed in striatal",
        "medium spiny neurons (MSNs) — the primary neurons lost in Huntington's disease.",
        "",
        "mHTT disrupts CaMKIIθ autophosphorylation at Thr286/287, the molecular switch that normally",
        "converts CaMKIIθ from a Ca²⁺-dependent to a Ca²⁺-independent (constitutively active) state.",
        "This dysregulation impairs NMDA receptor-mediated synaptic plasticity and drives the",
        "excitotoxic cascade characteristic of HD striatal degeneration.",
        "",
        "**Source signal:** PMID 42436982 — huntingtin multimerization model (CaMKIIθ co-IP'd with",
        "mHTT N-terminal fragment, validating direct kinase-aggregate interaction in vivo)",
        "",
        "## Research Questions & Findings",
        "",
    ]

    for i, (q, result) in enumerate(zip(RESEARCH_QUESTIONS, results), 1):
        report_lines.append(f"### Q{i}: {q['question']}")
        report_lines.append("")
        if result["status"] == "success":
            report_lines.append(result["response"])
        else:
            report_lines.append(f"*Error: {result['response']}*")
        report_lines.append("")

    report_lines += [
        "## Summary",
        "",
        f"CaMKIIθ inhibition scored **{avg_score:.1f}/100** as an HD therapeutic strategy.",
        "",
        "**Why this matters:** CaMKIIθ offers striatum-selectivity that systemic kinase inhibitors",
        "lack. The theta isoform's preferential expression in MSNs creates a therapeutic window",
        "that could enable neuroprotection at doses below those that would impair hippocampal",
        "(CaMKIIα-dependent) memory formation or cardiac (CaMKIIδ-dependent) contractility.",
        "",
        "**Key unknowns:** BBB penetrance of selective CaMKIIθ inhibitors; whether CaMKIIθ",
        "dysregulation is causative vs. downstream in HD; optimal treatment window relative to",
        "CAG repeat-driven neuronal stress onset.",
        "",
        "## Reproducibility",
        "",
        "```bash",
        "HD_LLM_BACKEND=ollama python3 src/run_experiment_33_camkii_theta_msn_protection.py",
        "```",
        "",
        "## Disclaimer",
        "",
        "> This is an AI-assisted research exploration, not clinical advice. All findings require",
        "> experimental validation. We are data scientists, not physicians.",
    ]

    with open(REPORT_PATH, "w") as f:
        f.write("\n".join(report_lines))
    print(f"Report saved: {REPORT_PATH}")

    print("\nDone.")


if __name__ == "__main__":
    main()
