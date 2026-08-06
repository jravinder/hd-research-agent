"""
Experiment #44 — NestaCell® (hDPSC) Intravenous Stem Cell Therapy for HD

Hypothesis h105: Allogeneic human dental pulp stem cells (hDPSC) delivered IV secrete
BDNF, GDNF, and VEGF, correct HD-specific transcriptional deficits via NestaExo
extracellular vesicles, and improved motor and functional outcomes in a Phase II RCT
(PMID 40770775, August 2025) — the first positive randomized trial of a stem cell
approach in Huntington's Disease.

Sources:
  - PMID 40770775: Phase II RCT (Stem Cell Research & Therapy, Aug 2025)
  - PMC12584272: Phase I open-label study, two dose levels
  - IntechOpen chapter: NestaCell MOA bioinformatics-guided analysis
  - PMC9139280-class: 3-NP rat model BDNF/DARPP-32/D2R restoration

Pipeline: staged for Jetson AGX Orin / Ollama (gemma4:latest)
Run with: HD_LLM_BACKEND=ollama python3 src/run_experiment_44_nestacell_hdpsc.py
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
            "What are human dental pulp stem cells (hDPSCs) and why are they particularly "
            "suited to neurological disease? How do they differ from iPSC-derived neural precursors "
            "(ER2001), fetal neural stem cells (hNSC-01), and mesenchymal stem cells? "
            "What is the rationale for using deciduous teeth from children aged 5–12 as the source? "
            "What percentage of the hDPSC population expresses nestin, and what does this indicate "
            "about their neural lineage potential? What neurotrophic factors do hDPSCs secrete "
            "(BDNF, GDNF, VEGF, NT-3, NT-4) and at what concentrations?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq2",
        "question": (
            "Describe the Phase II RCT of NestaCell® in Huntington's Disease (PMID 40770775, "
            "Stem Cell Research & Therapy, August 2025). What were the patient eligibility criteria? "
            "What was the dose regimen (1 vs. 2 million cells, IV, frequency)? What were the primary "
            "and secondary endpoints? What were the actual motor score improvements and total functional "
            "capacity (TFC) changes in each group vs. placebo? What was the follow-up duration? "
            "What adverse events occurred? What were the study's main limitations?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq3",
        "question": (
            "How do hDPSCs reach and affect the HD brain when delivered intravenously? "
            "Do hDPSCs cross the blood-brain barrier directly, or do they work through peripheral "
            "immunomodulation? What is the evidence for hDPSC migration to sites of neuroinflammation? "
            "How does neuroinflammation increase BBB permeability in HD, potentially enabling hDPSC CNS entry? "
            "What is NestaExo and how do hDPSC-derived extracellular vesicles reach the CNS? "
            "How do 112 of the 187 HD-downregulated genes encapsulated in NestaExo potentially correct "
            "HD transcriptional deficits? What is the evidence from the bioinformatics MOA analysis?"
        ),
        "expected_evidence_level": "low",
    },
    {
        "id": "rq4",
        "question": (
            "What is the preclinical evidence for hDPSC efficacy in HD animal models? "
            "In the 3-nitropropionic acid (3-NP) rat model of HD, what were the effects of IV hDPSC "
            "infusion on BDNF, DARPP-32, and D2R expression in the striatum? How was striatal "
            "atrophy affected? What were the neuroinflammation outcomes (microglia activation, "
            "TNF-α, IL-1β, IL-6)? How well does the 3-NP model translate to HD genetics? "
            "What are the key translational gaps between 3-NP rodent results and human HD?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq5",
        "question": (
            "Compare h105 (NestaCell hDPSC IV stem cell therapy) with other HD approaches in the "
            "research tracker. How does it compare to: "
            "(a) AMT-130 (uniQure AAV5-miHTT, h030) — efficacy, safety, delivery; "
            "(b) VO659 (Vico CAG-targeting ASO, h024) — mechanism and durability; "
            "(c) WVE-003 (allele-selective ASO, h084) — HD-specificity and precision; "
            "(d) BDNF-TrkB pathway activators (7,8-DHF / LM22A-4, h034) — overlapping mechanism. "
            "What unique advantages does IV allogeneic stem cell delivery offer over these approaches? "
            "What are its unique risks and limitations?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq6",
        "question": (
            "Design a Phase III trial for NestaCell® in HD. What sample size is needed to achieve "
            "80% power on TFC as primary endpoint? What dose (1M vs. 2M cells, monthly vs. quarterly)? "
            "What biomarkers should be co-primary (NfL, mHTT in CSF, MRI striatal volume)? "
            "How long must follow-up be to detect disease modification vs. symptomatic improvement? "
            "What immunosuppression protocol is needed for allogeneic cell delivery? "
            "Are there potential combination strategies — e.g., NestaCell + HTT-lowering ASO — "
            "that could address both causative (mHTT) and supportive (neurotrophic) axes simultaneously?"
        ),
        "expected_evidence_level": "low",
    },
]

SYSTEM_PROMPT = """You are an expert HD clinical researcher and stem cell biologist.
You are analyzing whether NestaCell® (allogeneic human dental pulp stem cells, hDPSC)
represents a genuine therapeutic advance for Huntington's Disease following a positive
Phase II randomized controlled trial (PMID 40770775, August 2025).

Context:
- NestaCell® derives from deciduous teeth of healthy children aged 5-12
- >70% of hDPSCs express nestin (neural lineage marker)
- hDPSCs secrete >1 ng/mL BDNF, plus GDNF and VEGF
- NestaExo (extracellular vesicles) carry 112 of 187 HD-downregulated genes
- Phase II RCT: statistically significant motor score and TFC improvements vs. placebo
- IV delivery (no neurosurgery) — a significant safety advantage
- This is orthogonal to genetic/mHTT-lowering approaches

Be precise about what is proven vs. hypothetical. Acknowledge the paracrine MOA uncertainty.
Flag when the mechanism is HD-specific vs. general neuroprotection."""


def run_question(rq: dict) -> dict:
    prompt = f"""Research question: {rq['question']}

Expected evidence level going in: {rq['expected_evidence_level']}

Please provide:
1. A direct answer to the question with supporting evidence
2. Key references (PMIDs or DOIs where available)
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


def score_hypothesis(answers: list) -> dict:
    summary_prompt = f"""Based on these {len(answers)} research question answers about
NestaCell® hDPSC intravenous stem cell therapy for Huntington's Disease (hypothesis h105):

{chr(10).join(f"Q{i+1}: {a['question'][:120]}...{chr(10)}A: {a['answer'][:400]}..." for i, a in enumerate(answers))}

Provide a structured scoring:
1. Overall hypothesis score (0-100): clinical evidence weight, mechanistic clarity, HD-specificity, BBB access
2. Top 3 evidence strengths (bullet points)
3. Top 3 critical gaps or weaknesses
4. Recommended next step (single most impactful Phase III design choice or mechanistic experiment)
5. How does h105 (hDPSC stem cell) compare to h034 (BDNF-TrkB activators) in addressing the
   striatal neurotrophic deficit? Could they be combined?

Be concise and scientifically precise."""

    scoring = chat(summary_prompt, system=SYSTEM_PROMPT)
    return {
        "scoring_summary": scoring,
        "question_count": len(answers),
        "timestamp": datetime.utcnow().isoformat(),
    }


def main():
    print("=== Experiment #44: NestaCell® hDPSC IV Stem Cell Therapy for HD ===")
    print(f"Hypothesis: h105 | Questions: {len(RESEARCH_QUESTIONS)}")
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

    print("Scoring hypothesis h105...")
    scoring = score_hypothesis(answers)
    print(scoring["scoring_summary"])

    output = {
        "experiment": 44,
        "hypothesis": "h105",
        "drug": "NestaCell® (allogeneic human dental pulp stem cells, hDPSC) / NestaExo",
        "target": "BDNF/TrkB; GDNF; VEGF; neuroinflammation; HD-downregulated transcriptome correction",
        "run_date": datetime.utcnow().isoformat(),
        "backend": os.environ.get("HD_LLM_BACKEND", "ollama"),
        "model": os.environ.get("HD_AGENT_MODEL", "gemma4:latest"),
        "questions": answers,
        "scoring": scoring,
    }

    out_path = Path(__file__).parent.parent / "data" / "experiment_044_results.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nResults saved to {out_path}")


if __name__ == "__main__":
    main()
