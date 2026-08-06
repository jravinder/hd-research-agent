"""
Experiment #46 — P2X7 Receptor Antagonists / Purinergic Neuroinflammation in Huntington's Disease
Hypothesis h107: JNJ-47965567 / JNJ-54175446 / AZ11645373 as upstream blockers of the
P2X7R → NLRP3 → IL-1β → pyroptosis neuroinflammation cascade in HD.

Evidence base:
- Bhatt et al. J Neuroinflammation 2022: JNJ-47965567 reduces IL-1β/TNF-α, improves rotarod in R6/2
- Apolloni et al. J Neurosci 2013: P2X7R knockout extends R6/2 survival ~12 days, reduces astrogliosis
- NCT02929043: JNJ-54175446 Phase 2 (MDD) — human safety + >80% CNS target occupancy by PET
- 2024 HD iPSC-microglia scRNAseq (Gusella group): P2RX7 in top-20 upregulated HD microglial genes

Run on Jetson AGX Orin (Ollama) or local Mac:
  HD_LLM_BACKEND=ollama python3 src/run_experiment_46_p2x7r_neuroinflammation.py
"""

import os
import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
try:
    from llm import query_llm
except ImportError:
    sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
    from llm import query_llm

EXPERIMENT_ID = "046"
HYPOTHESIS_ID = "h107"
OUTPUT_DIR = Path(__file__).parent.parent / "data"

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Describe the complete purinergic danger-signal cascade in Huntington's disease. "
            "Explain how mHTT-induced mitochondrial dysfunction and membrane disruption leads to "
            "excess extracellular ATP release. Detail how ATP activates P2X7R (P2RX7) on microglia "
            "and astrocytes, the resulting K+ efflux and Ca2+ influx, and how this triggers NLRP3 "
            "inflammasome assembly, IL-1β/IL-18 maturation, gasdermin D (GSDMD) pore formation, "
            "and pyroptosis. How does pannexin-1 co-assembly with P2X7R amplify glutamate release "
            "and excitotoxicity in HD striatum?"
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Summarize published evidence for P2X7R (P2RX7) upregulation in HD models and human tissue. "
            "Include: (a) Apolloni et al. J Neurosci 2013 genetic knockout data in R6/2 mice — "
            "what motor, survival, and histological improvements were observed? "
            "(b) Bhatt et al. J Neuroinflammation 2022 pharmacological data with JNJ-47965567 — "
            "what inflammatory markers (IL-1β, TNF-α, IL-6), behavioral outcomes, and striatal "
            "neuropathology changes were reported? (c) What does the 2024 HD iPSC-microglia "
            "single-cell RNAseq data (Gusella group) show about P2RX7 expression in HD microglia?"
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Compare P2X7R antagonism (h107) versus direct NLRP3 inhibition (MCC950, h051) as "
            "HD neuroinflammation strategies. What are the mechanistic differences in terms of "
            "pathway breadth (pannexin-1, K+ channels, Ca2+ signaling, vs. NLRP3 complex only)? "
            "Are these synergistic or redundant? Which cell types does each approach target "
            "preferentially? In HD models, does NLRP3 activation require P2X7R upstream, or "
            "are there P2X7R-independent routes to NLRP3 assembly in HD?"
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Evaluate JNJ-54175446 as the lead repurposing candidate for HD. "
            "Summarize its Phase 2 MDD trial (NCT02929043): dosing, PK/PD, PET imaging results "
            "(>80% P2X7R CNS occupancy confirmed?), safety outcomes, and why the trial didn't "
            "meet its primary MDD endpoint. How do the established human PK/PD data de-risk a "
            "potential HD Phase 1/2 trial? What dose would be appropriate for HD given the "
            "neuroinflammation hypothesis vs. the MDD antidepressant hypothesis? Compare to "
            "AZ11645373 and JNJ-47965567 as alternatives (selectivity, oral bioavailability, half-life)."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Identify the key limitations and risks of the P2X7R antagonism strategy for HD. "
            "Consider: (1) physiological roles of P2X7R in microglial pruning and homeostasis — "
            "what are the risks of chronic blockade? (2) Does P2X7R matter more in early vs. late "
            "HD when neuroinflammation dynamics differ? (3) P2X7R is expressed on multiple cell "
            "types (microglia, astrocytes, neurons, T-cells) — how does this complicate target "
            "engagement and toxicity? (4) Could P2X7R blockade mask beneficial ATP-driven microglial "
            "phagocytosis of mHTT aggregates?"
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Design a Phase 1/2 clinical trial for JNJ-54175446 repurposing in early-manifest HD. "
            "Specify: patient population (TFC stage 1–2, CAG 40–50), dose selection from established "
            "Phase 2 MDD data, primary endpoints (CSF P2X7R-related biomarkers: IL-1β, IL-18, "
            "ATP/ADP ratio; PET P2X7R occupancy), secondary endpoints (cUHDRS, cognitive composite, "
            "CSF NfL), safety monitoring (immune surveillance), trial duration, and comparator arm. "
            "Propose a companion biomarker strategy: which plasma or CSF analytes would confirm "
            "P2X7R target engagement and downstream NLRP3 inhibition in HD patients?"
        ),
    },
]

DOMAIN_PROMPT = """You are an expert in Huntington's disease neuroinflammation, purinergic signaling,
and translational CNS drug development. You have deep knowledge of:
- P2X7 receptor (P2RX7) biology: structure, gating, pannexin-1 co-assembly, cell-type distribution
- NLRP3 inflammasome signaling: K+ efflux requirement, ASC speck formation, caspase-1 activation
- HD neuroinflammation: microglial activation stages, astrogliosis, complement-mediated synapse loss
- R6/2 and Q175 knock-in HD mouse models and their translational limitations
- Purinergic pharmacology: P2X7R antagonist selectivity profiles (JNJ-47965567, JNJ-54175446, AZ11645373)
- Clinical trial design for HD (cUHDRS, CAG-age product, TFC staging, CSF biomarkers NfL/GFAP)

Provide rigorous, scientifically precise answers grounded in published evidence.
Acknowledge mechanistic uncertainties. Cite specific papers, PMIDs, DOIs, or ClinicalTrials.gov IDs.
Be honest about gaps between preclinical and clinical data."""


def run_experiment():
    results = []
    print(f"\n=== Experiment #{EXPERIMENT_ID}: P2X7R Antagonists / Purinergic Neuroinflammation in HD ===\n")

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
        "title": "P2X7 Receptor Antagonists / Purinergic Neuroinflammation in Huntington's Disease",
        "drug": "JNJ-47965567 / JNJ-54175446 / AZ11645373 (P2X7R antagonists)",
        "target": "P2X7R (P2RX7) → NLRP3 / IL-1β / pyroptosis upstream purinergic axis",
        "questions": results,
    }

    out_path = OUTPUT_DIR / f"experiment_{EXPERIMENT_ID}_results.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"\nResults saved to {out_path}")
    return output


if __name__ == "__main__":
    run_experiment()
