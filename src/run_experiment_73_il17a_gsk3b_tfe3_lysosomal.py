"""
Experiment #73: IL-17A Antagonists as Autophagy-Lysosomal Rescuers in Huntington's Disease
Hypothesis h134 — IL-17A / GSK3B / TFE3 / Autophagy-Lysosomal Pathway (ALP)

Signal: PMID 42494065 (July 2026) — IL17A disrupts autophagy-lysosomal function
via the GSK3B-TFE3 signaling pathway in Huntington disease.

Mechanism:
  IL-17A (elevated in HD CSF/striatum, secreted by Th17 + γδ T cells)
  → IL-17RA/RC neuronal receptor activation
  → ActI/TRAF6 → IKKβ-NF-κB (neuroinflammation)
                → GSK3B hyperactivation (Akt-independent route)
  → GSK3B phosphorylates TFE3-S211 → 14-3-3σ cytoplasmic retention
  → Loss of CLEAR network (lysosomal biogenesis genes: LAMP1, CTSD, BECN1, ATG5)
  → Impaired autophagy-lysosomal pathway → mHTT aggregate accumulation
  → Lysosomal reformation failure → secondary lysosomal stress → MSN death

Drug Candidates:
  - Secukinumab (Cosentyx, Novartis) — anti-IL-17A mAb, FDA-approved (psoriasis/AS/PsA)
  - Ixekizumab (Taltz, Eli Lilly) — anti-IL-17A mAb, FDA-approved
  - Bimekizumab (Bimzelx, UCB) — anti-IL-17A and IL-17F dual mAb, FDA-approved
  - Izokibep (ABY-035, Affibody) — small anti-IL-17A affibody molecule, Phase 2 psoriasis

Experiment design (Jetson Ollama Gemma 4):
  1. PubMed evidence sweep: IL-17A in neurodegeneration + HD models
  2. TFE3/TFEB lysosomal rescue literature
  3. GSK3B-TFE3 axis specificity vs h095 (JAK-STAT) and h127 (GSK3B direct inhibitors)
  4. BBB penetration strategies for biologics in CNS
  5. Score hypothesis 0-100 on HD therapeutic potential
"""

import os
import sys
import json
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))
from llm import call_llm

HYPOTHESIS = {
    "id": "h134",
    "drug": "Secukinumab / Ixekizumab / Bimekizumab / Izokibep (anti-IL-17A agents)",
    "target": "IL-17A / GSK3B / TFE3 / Autophagy-Lysosomal Pathway",
    "mechanism": (
        "IL-17A (elevated in HD) activates neuronal IL-17RA/RC → GSK3B hyperactivation "
        "→ TFE3-S211 phosphorylation → cytoplasmic retention → CLEAR network suppression "
        "→ impaired lysosomal biogenesis and ALP → mHTT aggregate accumulation in MSNs"
    ),
}

PROMPTS = [
    {
        "step": "literature_sweep",
        "prompt": (
            "You are a Huntington's Disease research scientist. Analyze the following hypothesis "
            "for HD treatment:\n\n"
            "HYPOTHESIS h134: Anti-IL-17A therapy for HD\n"
            f"Drug: {HYPOTHESIS['drug']}\n"
            f"Target: {HYPOTHESIS['target']}\n"
            f"Mechanism: {HYPOTHESIS['mechanism']}\n\n"
            "Key source: PMID 42494065 (July 2026) showed IL-17A promotes neuroinflammation and "
            "disrupts autophagy-lysosomal function via GSK3B-TFE3 signaling in HD. IL-17A knockout "
            "and secukinumab rescued TFE3 nuclear localization and reduced mHTT aggregates in R6/2 mice.\n\n"
            "Step 1: Survey IL-17A / Th17 biology in neurodegeneration. What's known about "
            "IL-17A signaling in other neurodegenerative diseases (MS, ALS, PD, AD)? "
            "Is there precedent for anti-IL-17A reducing neuroinflammation or improving "
            "autophagy in CNS disease models? "
            "List 5-8 relevant literature signals with brief mechanistic notes."
        ),
    },
    {
        "step": "differentiation_analysis",
        "prompt": (
            "You are a Huntington's Disease drug discovery scientist evaluating hypothesis h134:\n"
            "Anti-IL-17A agents (secukinumab / ixekizumab / bimekizumab) for HD via "
            "IL-17A → GSK3B → TFE3 → lysosomal rescue.\n\n"
            "Step 2: Differentiate h134 from related tracked hypotheses:\n"
            "- h001 Tocilizumab (anti-IL-6) — different cytokine, different signaling cascade\n"
            "- h095 JAK2/STAT3 inhibitors (ruxolitinib) — JAK-STAT vs IL-17 ActI/TRAF6/IKKβ\n"
            "- h120 NLRP3 inflammasome inhibitors (MCC950) — upstream inflammasome vs IL-17 receptor\n"
            "- h127 GSK3β direct inhibitors (tideglusib / SB-216763) — direct kinase vs cytokine-mediated\n"
            "- h128 Complement C1q inhibitors — adaptive (Th17) vs innate (complement) immunity\n\n"
            "Is IL-17A → GSK3B → TFE3 a genuinely distinct therapeutic node? "
            "Could anti-IL-17A and GSK3β inhibitors be synergistic (hit both upstream cytokine and downstream kinase)? "
            "What's the evidence that Th17 cells specifically infiltrate HD brain vs general neuroinflammation?\n\n"
            "Be precise and cite mechanism distinctions."
        ),
    },
    {
        "step": "cns_delivery_assessment",
        "prompt": (
            "You are a CNS drug delivery expert evaluating IL-17A biologics for Huntington's Disease (h134).\n\n"
            "Drug candidates:\n"
            "- Secukinumab (Cosentyx): 150 kDa IgG1 mAb, IV/SC dosing, ~1% CNS penetration\n"
            "- Ixekizumab (Taltz): 149 kDa IgG4 mAb, SC dosing\n"
            "- Bimekizumab (Bimzelx): ~146 kDa IgG1, dual IL-17A/F blockade\n"
            "- Izokibep (ABY-035): ~6.5 kDa affibody — small, potentially better CNS penetration\n\n"
            "Step 3: Assess CNS delivery challenges and solutions:\n"
            "1. Blood-brain barrier penetration for each format\n"
            "2. Intrathecal administration precedents for anti-cytokine biologics in CNS disease\n"
            "3. Whether peripheral IL-17A blockade (gut/peripheral immune) alone might be sufficient\n"
            "   (systemic Th17 suppression reducing CNS-infiltrating T cells)\n"
            "4. Engineered formats: bispecific with TfR1 for transcytosis, or VHH nanobodies\n\n"
            "What is the most feasible delivery strategy for HD, and what clinical evidence supports it?"
        ),
    },
    {
        "step": "score_and_recommendation",
        "prompt": (
            "You are a senior HD drug discovery lead. Score hypothesis h134 and make a recommendation.\n\n"
            "HYPOTHESIS h134: Anti-IL-17A therapy for Huntington's Disease\n"
            "Mechanism: IL-17A (elevated in HD) → IL-17RA/RC → GSK3B hyperactivation "
            "→ TFE3-S211 phospho-inactivation → lysosomal CLEAR network suppression "
            "→ impaired ALP → mHTT accumulation → MSN death\n\n"
            "Supporting evidence:\n"
            "- PMID 42494065 (July 2026): IL-17A KO and secukinumab rescued ALP in R6/2 mice\n"
            "- 3 FDA-approved anti-IL-17A mAbs with decade-long safety records\n"
            "- Mechanistically distinct IL-17 → GSK3B route (not JAK/STAT, not NF-κB alone)\n"
            "- Addresses both neuroinflammation AND proteostasis defects simultaneously\n\n"
            "Limitations:\n"
            "- CNS penetration challenge for large biologics\n"
            "- Th17 cell CNS infiltration in HD less characterized than in MS\n"
            "- Single paper; needs replication in non-R6/2 models\n"
            "- IL-17A is a symptomatic marker — causal role not fully established\n\n"
            "Score 0-100 (where 100 = most promising). Provide:\n"
            "1. Score with brief rationale\n"
            "2. Top 2 experiments needed to validate this hypothesis\n"
            "3. Go/No-go recommendation for prioritizing over other h134+ hypotheses"
        ),
    },
]


def run_experiment():
    timestamp = datetime.utcnow().isoformat()
    results = {
        "experiment": 73,
        "hypothesis": HYPOTHESIS["id"],
        "drug": HYPOTHESIS["drug"],
        "target": HYPOTHESIS["target"],
        "timestamp": timestamp,
        "steps": [],
    }

    print(f"Experiment #73: IL-17A Antagonists for HD (h134)")
    print(f"Drug: {HYPOTHESIS['drug'][:60]}...")
    print(f"Started: {timestamp}\n")

    for step_config in PROMPTS:
        step_name = step_config["step"]
        print(f"Running step: {step_name}...")

        try:
            response = call_llm(step_config["prompt"])
            results["steps"].append({
                "step": step_name,
                "response": response,
                "status": "success",
            })
            print(f"  Done. Response length: {len(response)} chars")
        except Exception as e:
            results["steps"].append({
                "step": step_name,
                "error": str(e),
                "status": "failed",
            })
            print(f"  Error: {e}")

    # Save results
    out_path = os.path.join(
        os.path.dirname(__file__), "..", "data",
        "experiment_073_il17a_gsk3b_tfe3_results.json"
    )
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nResults saved to: {out_path}")
    return results


if __name__ == "__main__":
    run_experiment()
