"""
Experiment #34: JAK2/STAT3 Neuroinflammatory Axis in Huntington's Disease
==========================================================================
Research question: Can FDA-approved JAK2/STAT3 inhibitors (ruxolitinib, baricitinib,
fedratinib) suppress the astrocytic/microglial neuroinflammatory cascade driven by
mHTT-induced IL-6 and IFN-gamma, and rescue MSN survival in HD models?

Signal source:
  - PMC12312528 (Mol Med 2025): coniferaldehyde rescues 3-NP HD pathology via JAK2/STAT3
  - Frontiers 2026 review (fnagi.2026.1880374): JAK/STAT in neurodegeneration
  - IL-6/JAK2/STAT3 axis elevated in HD post-mortem brain and patient plasma

Run on Jetson (Ollama): HD_LLM_BACKEND=ollama python3 src/run_experiment_34_jak2_stat3_neuroinflammation.py
Run on AI Studio: HD_LLM_BACKEND=aistudio python3 src/run_experiment_34_jak2_stat3_neuroinflammation.py
"""

import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from llm import query_llm

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "What is the mechanistic evidence for JAK2/STAT3 pathway overactivation "
            "in Huntington's disease brain? Specifically: (1) which cell types show "
            "elevated JAK2 and STAT3 pY705 — neurons, astrocytes, or microglia? "
            "(2) What cytokines upstream of JAK2 are elevated in HD patient plasma "
            "and post-mortem brain? (3) Does mHTT directly activate JAK2, or is it "
            "indirect via cytokine release? Cite specific PMIDs where possible."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "PMC12312528 showed coniferaldehyde rescues 3-NP-induced HD pathology via "
            "JAK2/STAT3 inhibition. Evaluate: (1) How well does the 3-NP model "
            "represent polyQ-driven HD pathology (vs. R6/2, zQ175, BACHD)? "
            "(2) Was JAK2/STAT3 the primary mechanism or secondary to PKM2 restoration? "
            "(3) What dose and route of CFA was used? (4) What is the translational "
            "gap between CFA (natural polyphenol) and FDA-approved JAK2 inhibitors? "
            "Score confidence in JAK2/STAT3 as the operative target on a 0-100 scale."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Compare baricitinib, ruxolitinib, and fedratinib as HD drug candidates: "
            "(1) BBB penetrance and CNS distribution data in preclinical and clinical studies. "
            "(2) JAK selectivity profile — which isoforms each drug inhibits (JAK1/2/3/TYK2). "
            "(3) Baricitinib's AD neuropsychiatric signal — Phase 2a trial design, effect size. "
            "(4) Which JAK2 inhibitor is most likely to reach therapeutic CNS concentrations "
            "at doses safe for chronic CNS use in HD patients? "
            "Provide a ranked recommendation with mechanistic rationale."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "What is the dual role of STAT3 in HD neurons vs. HD glial cells? "
            "Specifically: (1) STAT3 pY705 is neuroprotective in some dopaminergic "
            "neuron survival models (BDNF-TrkB-STAT3 axis). Could JAK2 inhibition "
            "paradoxically impair neuronal STAT3 survival signaling? "
            "(2) Is the glial-specific vs. neuronal STAT3 activation ratio favorable "
            "for therapeutic intervention? (3) What dose window separates "
            "anti-inflammatory glial STAT3 suppression from neuronal STAT3 harm? "
            "Be honest about what is known and what is speculative."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Design an optimal experiment to test JAK2/STAT3 inhibition in an HD model: "
            "(1) Best HD model (R6/2, zQ175, HdhQ111 knock-in, or iPSC-MSNs)? "
            "(2) Which JAK2 inhibitor (baricitinib preferred for CNS penetrance) "
            "and what dose/route in mice? (3) Primary endpoint: STAT3 pY705 in striatum, "
            "or MSN survival, or behavioral (rotarod, open field)? "
            "(4) What controls are needed to disambiguate JAK2 from off-target effects? "
            "Output a specific, reproducible protocol summary."
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Score JAK2/STAT3 inhibitors (baricitinib as lead candidate) for HD "
            "drug repurposing on a 0-100 scale using this rubric: "
            "Target validation (0-25): Is JAK2/STAT3 causally involved in MSN death? "
            "Compound readiness (0-25): BBB penetrance, safety profile, dosing. "
            "Disease relevance (0-25): Does the mechanism address mHTT-specific pathology "
            "or general neuroinflammation? "
            "Differentiation (0-25): Is this mechanistically distinct from "
            "tocilizumab (h001) and NLRP3 inhibitors (h051)? "
            "Provide numerical scores per dimension and a final total with brief justification."
        ),
    },
]

DOMAIN_PROMPT = """You are an expert neuroscientist and drug repurposing specialist
with deep knowledge of Huntington's disease (HD) molecular pathology and JAK/STAT
inhibitor pharmacology. You have access to the most current literature through 2025-2026.

Respond with precise, evidence-grounded analysis. Cite specific PMIDs where possible.
Distinguish clearly between established facts, reasonable inferences, and speculation.
When evidence is weak or absent, say so directly — do not extrapolate beyond the data."""


def run_experiment():
    results = []
    print("=" * 70)
    print("Experiment #34: JAK2/STAT3 Inhibitors for HD Neuroinflammation")
    print("=" * 70)
    print(f"Started: {datetime.utcnow().isoformat()}")
    print(f"Backend: {os.environ.get('HD_LLM_BACKEND', 'ollama')}")
    print()

    for q in RESEARCH_QUESTIONS:
        print(f"\n--- {q['id']} ---")
        print(q["question"][:120] + "...")
        try:
            response = query_llm(
                system_prompt=DOMAIN_PROMPT,
                user_message=q["question"],
            )
            print(f"Response ({len(response)} chars): {response[:300]}...")
            results.append(
                {"question_id": q["id"], "question": q["question"], "response": response}
            )
        except Exception as e:
            print(f"ERROR on {q['id']}: {e}")
            results.append(
                {"question_id": q["id"], "question": q["question"], "error": str(e)}
            )

    output = {
        "experiment": 34,
        "title": "JAK2/STAT3 Neuroinflammatory Axis in HD",
        "hypothesis": "h095",
        "drug_candidate": "baricitinib / ruxolitinib / fedratinib (JAK2 inhibitors)",
        "run_at": datetime.utcnow().isoformat(),
        "backend": os.environ.get("HD_LLM_BACKEND", "ollama"),
        "questions": results,
    }

    out_path = os.path.join(
        os.path.dirname(__file__), "..", "data", "experiment_034_results.json"
    )
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)

    print(f"\nResults saved to {out_path}")
    print(f"Finished: {datetime.utcnow().isoformat()}")
    return output


if __name__ == "__main__":
    run_experiment()
