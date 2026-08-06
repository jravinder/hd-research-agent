"""
Experiment #45 — PARP1 Inhibitors / Parthanatos Rescue in Huntington's Disease
Hypothesis h106: Olaparib / Talazoparib / Niraparib as neuroprotective agents targeting
the PARP1 → PAR → AIF → parthanatos axis in HD striatal neurons.

Evidence base:
- PMID 33066292 (Cells 2020): olaparib extends R6/2 survival, rescues striatal neurons, reduces NLRP3
- doi:10.1371/journal.pone.0134482 (PLoS ONE 2015): PARP-1 inhibition neuroprotective in R6/2
- doi:10.1073/pnas.2318098121 (PNAS 2024): PAR signaling dysregulated in HD patient CSF

Run on Jetson AGX Orin (Ollama) or local Mac:
  HD_LLM_BACKEND=ollama python3 src/run_experiment_45_parp1_parthanatos.py
"""

import os
import sys
import json
from pathlib import Path

# Allow running from repo root or src/
sys.path.insert(0, str(Path(__file__).parent))
try:
    from llm import query_llm
except ImportError:
    sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
    from llm import query_llm

EXPERIMENT_ID = "045"
HYPOTHESIS_ID = "h106"
OUTPUT_DIR = Path(__file__).parent.parent / "data"

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "What is the molecular mechanism by which PARP1 (Poly(ADP-ribose) Polymerase 1) "
            "becomes hyperactivated in Huntington's disease striatal neurons? Describe the pathway "
            "from mHTT to DNA damage, PARP1 activation, PAR polymer synthesis, NAD+/ATP depletion, "
            "AIF mitochondrial release, nuclear translocation, and parthanatos cell death. "
            "How does this differ from apoptosis and necrosis?"
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Summarize the evidence from PMID 33066292 (Cells 2020) showing olaparib is neuroprotective "
            "in R6/2 HD mice. What were the survival outcomes, behavioral test results (open-field, rotarod), "
            "histological findings (calbindin+ neurons, astrogliosis, microglia), and inflammasome markers "
            "(NLRP3, caspase-1, gasdermin D) reported? At what doses and schedules was olaparib administered?"
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Explain why PARP1 inhibition preserves NAD+ levels in HD neurons, and how this NAD+ preservation "
            "leads to SIRT1, SIRT3, and SIRT6 deacetylase activation. What are the downstream neuroprotective "
            "targets of each sirtuin in HD? How does this complement mHTT-lowering approaches?"
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Compare the three FDA-approved PARP1/2 inhibitors — olaparib (Lynparza), talazoparib (Talzenna), "
            "and niraparib (Zejula) — for potential HD repurposing. Consider: PARP1 vs PARP2 selectivity, "
            "blood-brain barrier penetration data, half-life, known CNS side effects at cancer doses, "
            "and what neuroprotective dose might differ from oncological dosing. Which is the best "
            "repurposing candidate and why?"
        ),
    },
    {
        "id": "Q5",
        "question": (
            "The 2024 PNAS study (doi:10.1073/pnas.2318098121) found that PAR signaling is LOWER in HD patient "
            "CSF compared to controls, even from the premanifest stage. How does this finding challenge or "
            "refine the PARP1 hyperactivation hypothesis? Could lower PAR in CSF reflect (a) PARP1 being "
            "already consumed/exhausted in neurons, (b) impaired PARP1 activation as a disease feature, "
            "or (c) differential CSF vs. striatal PAR dynamics? What are the implications for drug development?"
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Design a realistic Phase 1/2 clinical trial for olaparib repurposing in early-manifest "
            "Huntington's disease. Include: patient population (CAG repeat range, TFC stage), dose selection "
            "rationale (starting from oncological 300mg BID vs lower neurological dose), primary endpoints "
            "(CSF PAR levels, NAD+ metabolomics, cUHDRS), biomarkers, safety monitoring for hematological "
            "toxicity, trial duration, and comparator. How would you demonstrate target engagement in the brain?"
        ),
    },
]

DOMAIN_PROMPT = """You are an expert in Huntington's disease neurochemistry, PARP biology, and
translational drug development. You have deep knowledge of:
- Parthanatos cell death pathway (PARP1, PAR, AIF, macrophage migration inhibitory factor MIF)
- NAD+ metabolism and sirtuins (SIRT1/SIRT3/SIRT6) in neurodegeneration
- HD mouse models (R6/2, YAC128, zQ175) and their translational fidelity
- FDA-approved PARP inhibitors (olaparib, talazoparib, niraparib, rucaparib) pharmacology
- Striatal projection neuron vulnerability in HD (calbindin, DARPP-32 markers)
- HD clinical trial design (cUHDRS, TFC, CAG-age product scores)

Provide rigorous, scientifically precise answers. Acknowledge uncertainties.
Cite specific papers, PMIDs, or DOIs when referring to published evidence.
Be honest about what is known vs. what is speculative."""


def run_experiment():
    results = []
    print(f"\n=== Experiment #{EXPERIMENT_ID}: PARP1 Inhibitors / Parthanatos in HD ===\n")

    for q in RESEARCH_QUESTIONS:
        print(f"Running {q['id']}...")
        full_prompt = f"{DOMAIN_PROMPT}\n\nResearch Question {q['id']}:\n{q['question']}"
        try:
            response = query_llm(full_prompt)
        except Exception as e:
            response = f"[ERROR: {e}]"

        result = {
            "question_id": q["id"],
            "question": q["question"],
            "response": response,
        }
        results.append(result)
        print(f"  {q['id']} complete ({len(response)} chars)")

    output = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "title": "PARP1 Inhibitors / Parthanatos Rescue in Huntington's Disease",
        "drug": "Olaparib / Talazoparib / Niraparib (FDA-approved PARP1/2 inhibitors)",
        "target": "PARP1 → PAR → AIF parthanatos axis; NAD+ / SIRT1/SIRT3/SIRT6 neuroprotection",
        "questions": results,
    }

    out_path = OUTPUT_DIR / f"experiment_{EXPERIMENT_ID}_results.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"\nResults saved to {out_path}")
    return output


if __name__ == "__main__":
    run_experiment()
