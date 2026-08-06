"""
Experiment #43 — HTT-HAP40 Stoichiometric Rheostat as a Therapeutic Target in HD

Hypothesis h104: HTT-HAP40 complex stabilizers / HAP40-targeted macrocyclic peptides —
restoring the stoichiometric rheostat that prevents toxic apo-HAP40 (ISR/ATF4/CHOP) and
apo-HTT (SREBF1/2 cholesterol biosynthesis) in HD neurons.

Sources:
  - Preprint 10.64898/2026.06.03.729778: HTT-HAP40 complex is a bidirectional cellular rheostat
  - Preprint 10.64898/2026.06.02.729325: Macrocyclic peptide tools for huntingtin-bound HAP40
  - Preprint 10.64898/2026.07.06.736704: Huntingtin interactome meta-analysis (HAP40 core)

Pipeline: staged for Jetson AGX Orin / Ollama (gemma4:latest)
Run with: HD_LLM_BACKEND=ollama python3 src/run_experiment_43_hap40_rheostat.py
"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import chat

RESEARCH_QUESTIONS = [
    {
        "id": "rq1",
        "question": (
            "What is HAP40 (Huntingtin-Associated Protein 40 / FAM109B) and why is it conserved "
            "across eukaryotes for over a billion years? How does HAP40 bind to HTT — which domains "
            "are involved? Why is HAP40 rapidly degraded when unbound from HTT? What is the "
            "stoichiometry of the HTT-HAP40 complex in healthy vs. HD neurons? Does polyQ expansion "
            "alter HTT-HAP40 binding affinity, or does the complex remain intact (as the interactome "
            "meta-analysis 10.64898/2026.07.06.736704 suggests)?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq2",
        "question": (
            "Explain the bidirectional rheostat mechanism reported in preprint 10.64898/2026.06.03.729778. "
            "How does free (apo) HAP40 activate the Integrated Stress Response via ATF4 and DDIT3/CHOP? "
            "What is the proposed mechanism — does apo-HAP40 act as a kinase activator (HRI, GCN2, PERK, PKR)? "
            "How does apo-HTT reciprocally drive cholesterol and fatty-acid biosynthesis through SREBF1/2? "
            "What is the connection to RMDN3 (PTPIP51) at ER-mitochondria contact sites (MAMs)? "
            "How specifically does HAP40 depletion impair mitochondrial respiratory complexes II/IV?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq3",
        "question": (
            "Characterize the macrocyclic peptides developed for HAP40 (preprint 10.64898/2026.06.02.729325). "
            "What is the RaPID (Random nonstandard Peptide Integrated Discovery) platform and how were "
            "the HAP40 macrocycles identified? What binding affinities (Kd) were achieved by SPR and "
            "fluorescence polarization? What epitopes on HAP40 do they target (from HDX-MS data)? "
            "Do these macrocycles stabilize the HTT-HAP40 complex, or do they block the interaction? "
            "What evidence exists for their cell permeability? What BBB penetration strategies have "
            "been used for therapeutic macrocyclic peptides in CNS diseases?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq4",
        "question": (
            "How does h104 (HAP40 stabilizers) relate to h097 (ISRIB / eIF2B stabilizers) which also "
            "targets the ISR? If apo-HAP40 is an upstream activator of the ISR kinase cascade, does "
            "HAP40 stabilization provide distinct benefit over downstream eIF2B/ISRIB rescue? "
            "What is the evidence that ISR activation in HD is HAP40-dependent vs. other causes "
            "(mitochondrial stress, mHTT aggregation, ER stress)? Could HAP40 stabilization and "
            "ISRIB provide additive benefit by targeting the ISR at two independent nodes?"
        ),
        "expected_evidence_level": "low",
    },
    {
        "id": "rq5",
        "question": (
            "What is the evidence for MAM (mitochondria-associated ER membrane) dysfunction in HD? "
            "What is RMDN3/PTPIP51's role at MAMs and how does HAP40 interact with it? "
            "Does loss of MAM tethering reproduce HD mitochondrial phenotypes (Complex II/IV impairment, "
            "calcium buffering failure, cholesterol transport disruption)? Are MAM contacts reduced in "
            "HD striatum or HD iPSC-neurons? What other MAM-targeting strategies exist for neurodegeneration "
            "(e.g., IP3R3-VDAC1 stabilizers, sigma-1 receptor agonists) and how do they compare?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq6",
        "question": (
            "Propose a concrete experimental plan to test h104 in a cellular or animal HD model. "
            "Specify: (a) which assay to first confirm HAP40 stoichiometric imbalance in R6/2 or "
            "zQ175 HD mice (proximity ligation, FRET, native PAGE); (b) how to deliver a HAP40 "
            "complex stabilizer CNS — cyclic peptide prodrug, cell-penetrating peptide fusion, "
            "AAV-HAP40 overexpression; (c) primary endpoints — ISR markers (p-eIF2a, ATF4, CHOP), "
            "Complex II/IV activity, SREBF1/2 target genes, striatal neuron survival; (d) timeline "
            "and critical decision points. What is the fastest validation path: phenotypic rescue "
            "in HD iPSC-derived MSNs using recombinant HAP40 protein supplementation?"
        ),
        "expected_evidence_level": "low",
    },
]

SYSTEM_PROMPT = """You are an expert HD neurobiologist and structural biology researcher.
You are analyzing whether stabilizing the HTT-HAP40 stoichiometric complex could be
therapeutic in Huntington's Disease by preventing the dual toxic outputs of imbalance:
(1) apo-HAP40 activating the Integrated Stress Response via ATF4/CHOP, and
(2) apo-HTT driving SREBF1/2 cholesterol/lipid biosynthesis.

Context:
- HAP40 (FAM109B) is an obligate structural subunit of HTT, conserved >1 billion years
- Preprint 10.64898/2026.06.03.729778 establishes HTT-HAP40 as a bidirectional rheostat
- Preprint 10.64898/2026.06.02.729325 demonstrates nanomolar macrocyclic peptides for HAP40
- The interactome meta-analysis (10.64898/2026.07.06.736704) shows an intact HAP40 core in mHTT
- RMDN3/PTPIP51 at MAMs is identified as the key HAP40 interactor linking it to mitochondria

Be precise about mechanisms, acknowledge what is known vs. inferred, and identify the
most critical experimental gaps that would confirm or refute this hypothesis."""


def run_question(rq: dict) -> dict:
    prompt = f"""Research question: {rq['question']}

Expected evidence level going in: {rq['expected_evidence_level']}

Please provide:
1. A direct answer to the question with supporting evidence
2. Key references (preprint DOIs or PMIDs)
3. Evidence quality rating: strong / moderate / weak / speculative
4. The single most important unknown that future experiments should address
"""
    response = chat(prompt, system=SYSTEM_PROMPT)
    return {
        "id": rq["id"],
        "question": rq["question"],
        "answer": response,
        "expected_evidence_level": rq["expected_evidence_level"],
        "timestamp": datetime.utcnow().isoformat(),
    }


def score_hypothesis(answers: list[dict]) -> dict:
    summary_prompt = f"""Based on these {len(answers)} research question answers about
HTT-HAP40 stoichiometric rheostat stabilization for Huntington's Disease (hypothesis h104):

{chr(10).join(f"Q{i+1}: {a['question'][:120]}...{chr(10)}A: {a['answer'][:400]}..." for i, a in enumerate(answers))}

Provide a structured scoring:
1. Overall hypothesis score (0-100): mechanistic support, druggability, HD-specificity, novelty
2. Top 3 evidence strengths (bullet points)
3. Top 3 critical gaps or weaknesses
4. Recommended next step (single most impactful experiment to validate or refute)
5. How does this compare to h097 (ISRIB/ISR) and h058 (VDR/mitochondrial homeostasis)?

Be concise and scientifically precise."""

    scoring = chat(summary_prompt, system=SYSTEM_PROMPT)
    return {
        "scoring_summary": scoring,
        "question_count": len(answers),
        "timestamp": datetime.utcnow().isoformat(),
    }


def main():
    print("=== Experiment #43: HTT-HAP40 Stoichiometric Rheostat in HD ===")
    print(f"Hypothesis: h104 | Questions: {len(RESEARCH_QUESTIONS)}")
    print(f"LLM backend: {os.environ.get('HD_LLM_BACKEND', 'ollama')}")
    print()

    answers = []
    for i, rq in enumerate(RESEARCH_QUESTIONS, 1):
        print(f"[{i}/{len(RESEARCH_QUESTIONS)}] {rq['id']}: {rq['question'][:80]}...")
        result = run_question(rq)
        answers.append(result)
        print(f"  Evidence level expected: {rq['expected_evidence_level']}")
        print(f"  Answer preview: {result['answer'][:200]}...")
        print()

    print("Scoring hypothesis h104...")
    scoring = score_hypothesis(answers)
    print(scoring["scoring_summary"])

    output = {
        "experiment": 43,
        "hypothesis": "h104",
        "drug": "HTT-HAP40 complex stabilizers / HAP40-targeted macrocyclic peptides",
        "target": "HAP40 (FAM109B) / HTT-HAP40 stoichiometric rheostat / RMDN3-MAM axis",
        "run_date": datetime.utcnow().isoformat(),
        "backend": os.environ.get("HD_LLM_BACKEND", "ollama"),
        "model": os.environ.get("HD_AGENT_MODEL", "gemma4:latest"),
        "questions": answers,
        "scoring": scoring,
    }

    out_path = Path(__file__).parent.parent / "data" / "experiment_043_results.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nResults saved to {out_path}")


if __name__ == "__main__":
    main()
