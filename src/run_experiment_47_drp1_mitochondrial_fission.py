"""
Experiment #47: DRP1 Mitochondrial Fission Inhibitors for HD
Hypothesis h108: Mdivi-1 / P110 peptide — DRP1 (DNM1L) GTPase inhibitors

Research questions:
1. What is the molecular mechanism of mHTT-DRP1 interaction and how does it drive fission?
2. What preclinical evidence supports Mdivi-1 and P110 peptide in HD models?
3. How does S-nitrosylation of DRP1 at Cys644 contribute to HD neuronal injury?
4. What is the therapeutic window (presymptomatic vs. manifest HD) for DRP1 inhibition?
5. How does DRP1 inhibition compare to or complement existing mitochondria-targeted approaches?
6. What is the clinical development path for a DRP1 inhibitor in HD?

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_47_drp1_mitochondrial_fission.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_047"
HYPOTHESIS_ID = "h108"
DRUG = "Mdivi-1 / P110 peptide (DRP1 GTPase inhibitors)"
TARGET = "DRP1 (DNM1L) — mitochondrial fission GTPase"

SYSTEM_PROMPT = """You are a computational neuroscientist and HD drug discovery researcher.
Analyze Huntington's Disease drug candidates rigorously. Be honest about evidence strength,
distinguish preclinical from clinical data, and flag speculative claims. When you don't know,
say so. Rate hypotheses 0-100 based on evidence quality and translational potential."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Explain the molecular mechanism by which mutant huntingtin (mHTT) interacts with "
            "DRP1 (Dynamin-related protein 1) to cause excessive mitochondrial fission in HD "
            "striatal neurons. Which DRP1 domains interact with mHTT? How does this interaction "
            "increase DRP1 GTPase activity and OMM recruitment? What is the downstream consequence "
            "for ATP production, calcium buffering, and cytochrome c release?"
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Review the preclinical evidence for Mdivi-1 and the P110 peptide in Huntington's Disease "
            "models. What cell models (STHdh, primary striatal neurons, iPSC-derived) and mouse models "
            "(R6/2, Q175, YAC128) have been tested? What endpoints were measured (mitochondrial "
            "morphology, ATP levels, mtROS, cell viability, rotarod, survival)? How strong is the "
            "evidence and what are its limitations?"
        ),
    },
    {
        "id": "Q3",
        "question": (
            "What is the role of S-nitrosylation of DRP1 at Cys644 in HD neuronal injury? "
            "How does NMDA receptor overactivation in HD generate excess NO? How does SNO-DRP1 "
            "promote constitutive dimerization and fission independent of GTPase activation? "
            "Does Mdivi-1 block SNO-DRP1-driven fission or only canonical GTPase-dependent fission? "
            "What evidence exists from HD patient postmortem brain tissue?"
        ),
    },
    {
        "id": "Q4",
        "question": (
            "When in the HD disease course does mitochondrial fission dysfunction emerge? "
            "Is it presymptomatic or manifest? What does this imply for the therapeutic window "
            "for DRP1 inhibition? Would intervention need to begin before striatal atrophy is "
            "detectable? What biomarkers (CSF, imaging, blood) could capture DRP1 pathway activation "
            "to guide patient selection and monitor target engagement in a clinical trial?"
        ),
    },
    {
        "id": "Q5",
        "question": (
            "How does DRP1 inhibition compare to and potentially complement other mitochondria-targeted "
            "HD approaches: (a) elamipretide (cardiolipin stabilization, h044), (b) urolithin A / "
            "mitophagy (h053), (c) MPC inhibitors (h047), (d) NAD+/NMN (h021). Is there rational "
            "basis for combination? What is the risk of chronic DRP1 blockade impairing mitophagy "
            "(fragmentation is required for PINK1-Parkin pathway activation and damaged-mito clearance)?"
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Design a realistic clinical development path for a DRP1 inhibitor (Mdivi-1 analogue or "
            "P110 peptide-inspired small molecule) in HD. What IND-enabling studies are needed? "
            "What patient population (prodromal, early, manifest)? What primary endpoints — CNS "
            "target engagement biomarker? What is the estimated probability of success vs. more "
            "advanced HD modalities (ASOs, gene therapy)? Rate this hypothesis 0-100 and justify."
        ),
    },
]


def run_experiment():
    results = []
    print(f"\n=== Experiment #47: DRP1 Mitochondrial Fission Inhibitors ===")
    print(f"Hypothesis: {HYPOTHESIS_ID} | Drug: {DRUG}")
    print(f"Target: {TARGET}\n")

    for i, rq in enumerate(RESEARCH_QUESTIONS, 1):
        print(f"[{i}/{len(RESEARCH_QUESTIONS)}] {rq['id']}: {rq['question'][:80]}...")
        prompt = (
            f"Huntington's Disease drug discovery analysis.\n\n"
            f"Hypothesis {HYPOTHESIS_ID}: {DRUG} targeting {TARGET}\n\n"
            f"Research Question {rq['id']}:\n{rq['question']}\n\n"
            f"Provide a detailed, evidence-grounded analysis. "
            f"Distinguish established facts from preclinical findings from speculation. "
            f"Be honest about what is unknown."
        )
        try:
            response = call_llm(prompt, system=SYSTEM_PROMPT)
            result = {
                "question_id": rq["id"],
                "question": rq["question"],
                "response": response,
                "status": "ok",
            }
            print(f"  -> {len(response)} chars\n")
        except Exception as e:
            result = {
                "question_id": rq["id"],
                "question": rq["question"],
                "response": f"ERROR: {e}",
                "status": "error",
            }
            print(f"  -> ERROR: {e}\n")
        results.append(result)

    output = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug": DRUG,
        "target": TARGET,
        "results": results,
    }

    out_path = Path("data/experiment_047_results.json")
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"Results saved to {out_path}")
    return output


if __name__ == "__main__":
    run_experiment()
