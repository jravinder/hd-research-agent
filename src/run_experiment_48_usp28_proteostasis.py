"""
Experiment #48: USP28 DUB Augmentation for HD Proteostasis Rescue
Hypothesis h109: AAV9-USP28 gene augmentation / USP28 mRNA-LNP — DUB28 restoration therapy

Research questions:
1. How does USP28 deficiency impair ubiquitin-dependent proteostasis in HD striatal neurons?
2. What is the evidence linking USP28 downregulation to mHTT aggregate accumulation?
3. How does USP28 augmentation compare to other UPS-targeting approaches (PROTACs, UCHL3)?
4. What are the oncology safety considerations for USP28 upregulation (c-Myc/MDM2 substrates)?
5. What AAV or mRNA delivery strategy best achieves striatum-restricted USP28 restoration?
6. What is the translational path and probability of success for USP28-based HD therapy?

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_48_usp28_proteostasis.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_048"
HYPOTHESIS_ID = "h109"
DRUG = "AAV9-USP28 gene augmentation / USP28 mRNA-LNP"
TARGET = "USP28 (Ubiquitin-Specific Protease 28) — deubiquitinase; reduced in HD striatum"

SYSTEM_PROMPT = """You are a computational neuroscientist and HD drug discovery researcher.
Analyze Huntington's Disease drug candidates rigorously. Be honest about evidence strength,
distinguish preclinical from clinical data, and flag speculative claims. When you don't know,
say so. Rate hypotheses 0-100 based on evidence quality and translational potential."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Explain how USP28 deficiency impairs ubiquitin-dependent proteostasis in HD striatal neurons. "
            "What is USP28's normal role in maintaining the free ubiquitin pool? How does mHTT-driven "
            "aggregate formation sequester ubiquitin, and how does reduced USP28 amplify this depletion? "
            "What downstream consequences follow from ubiquitin pool exhaustion — proteasomal stalling, "
            "autophagy substrate backup, UPS capacity collapse — and how do they manifest in HD MSNs?"
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Critically evaluate the evidence from PMID 42474598 linking USP28 downregulation to impaired "
            "proteostasis in HD. What RNA-seq data in R6/2 mice supports USP28 reduction? What STHdh striatal "
            "cell data confirms this? Is the USP28 reduction causative or a secondary transcriptional effect "
            "of mHTT toxicity? What gain-of-function experiments (USP28 overexpression rescue) would be "
            "needed to establish causality? What is the current evidence quality on a 0-100 scale?"
        ),
    },
    {
        "id": "Q3",
        "question": (
            "How does USP28 augmentation compare mechanistically to existing UPS-targeting strategies in HD: "
            "(a) h010: UCHL3 inhibition (Tcid) — what is the difference in therapeutic logic between "
            "inhibiting one DUB vs. augmenting another? (b) h022: PROTACs for selective mHTT degradation — "
            "complementary or redundant? (c) h088: HDAC6 inhibition and aggresome clearance — "
            "does USP28 augmentation upstream reduce aggresome formation? What combination strategy, "
            "if any, would most potently rescue HD proteostasis?"
        ),
    },
    {
        "id": "Q4",
        "question": (
            "USP28 stabilizes c-Myc, N-Myc, and MDM2 by deubiquitination, giving it oncogenic substrate "
            "associations. Critically assess the oncology safety risk of restoring USP28 expression in "
            "HD brain: Is the risk tissue-specific (CNS vs. systemic)? What striatum-restricted delivery "
            "approaches (MeCP2 or D1R/D2R promoter-driven AAV constructs) would confine expression? "
            "Does the level of USP28 needed to restore proteostasis homeostasis overlap dangerously with "
            "oncogenic overexpression thresholds? Are there clinical or animal data on USP28 overexpression "
            "safety in CNS?"
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Design the optimal delivery strategy for USP28 restoration in HD striatum. Compare: "
            "(a) AAV9 or AAVrh10 intrathecal/ICV injection with a striatum-enriched promoter; "
            "(b) lipid nanoparticle (LNP) mRNA delivery for transient, titratable USP28 expression; "
            "(c) small-molecule transcriptional upregulators of USP28 (which transcription factors "
            "drive USP28 expression and are they druggable?). What does each approach offer in terms "
            "of safety, durability, dose control, and manufacturability for a rare neurodegenerative "
            "disease clinical program?"
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Assess the overall translational potential of USP28 gene augmentation as an HD therapeutic. "
            "What IND-enabling studies are needed? What patient population (prodromal, early, manifest)? "
            "What primary endpoints — CSF ubiquitin homeostasis biomarker? mHTT protein levels? "
            "Striatal volume on MRI? How does this compare in probability of success to current HD "
            "clinical programs (ASOs: tominersen, WVE-003; HTT-lowering gene therapies: AMT-130)? "
            "Rate the h109 hypothesis 0-100 and give a specific, justified score."
        ),
    },
]


def run_experiment():
    results = []
    print(f"\n=== Experiment #48: USP28 DUB Augmentation for HD Proteostasis ===")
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

    out_path = Path("data/experiment_048_results.json")
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"Results saved to {out_path}")
    return output


if __name__ == "__main__":
    run_experiment()
