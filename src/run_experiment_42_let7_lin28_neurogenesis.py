"""
Experiment #42 — Let-7 miRNA Restoration / Lin28 Inhibition for Neurogenic Rescue in HD

Hypothesis h103: Let-7 miRNA mimetics / Lin28A-B inhibitors — restoring the EZH2-Let-7
neurogenic/astroglial axis disrupted by mutant huntingtin (PMID 42463580, 2026).

Pipeline: staged for Jetson AGX Orin / Ollama (gemma4:latest)
Run with: HD_LLM_BACKEND=ollama python3 src/run_experiment_42_let7_lin28_neurogenesis.py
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
            "What does PMID 42463580 (2026) reveal about how mutant huntingtin disrupts "
            "neurogenic and astroglial programs via the EZH2-Let-7 axis in HD? "
            "Is Let-7 upregulated or downregulated in HD neurons? What cell types are affected? "
            "What downstream neurogenic transcription factors does the EZH2-Let-7 axis control? "
            "How does mHTT engage EZH2 to alter Let-7 levels — is it a direct protein interaction, "
            "transcriptional effect, or chromatin remodeling event?"
        ),
        "expected_evidence_level": "strong",
    },
    {
        "id": "rq2",
        "question": (
            "Characterize the Lin28-Let-7 bistable switch as a therapeutic target in neurodegeneration. "
            "How does Lin28A/B suppress Let-7 biogenesis (GGAG motif binding, TUT4/TUT7 recruitment, "
            "3' uridylation, DIS3L2-mediated decay)? What is the expression pattern of Lin28A and "
            "Lin28B in adult human brain vs. HD striatum? Is Lin28 upregulated in HD models? "
            "Summarize published Lin28 inhibitor series: LI71 (cold-shock domain), TPEN "
            "(zinc-chelating), RNA aptamers — potency, selectivity, CNS penetration."
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq3",
        "question": (
            "What is the evidence that synthetic Let-7 miRNA mimetics (LNA-modified oligonucleotides "
            "modeled on miravirsen/RG-101 chemistry) can restore neuronal differentiation or provide "
            "neuroprotection in neurodegeneration models? Summarize Let-7 mimetic delivery routes "
            "(intrathecal, ICV, intranasal, conjugated NPs) and CNS biodistribution data. "
            "What are the key validated Let-7 targets in neurons: HMGA2, RAS/MAPK, c-Myc, IGF2BP1-3 — "
            "how do each of these contribute to MSN degeneration in HD?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq4",
        "question": (
            "Analyze the relationship between h103 (Let-7/Lin28) and h092 (EZH2/PRC2 inhibitors). "
            "If EZH2 is upstream of Let-7 in HD, does EZH2 inhibition (tazemetostat) rescue Let-7 "
            "levels in HD models? What is the mechanistic logic for targeting the axis downstream "
            "(Lin28/Let-7) vs. upstream (EZH2)? Could EZH2 inhibitors combined with Let-7 mimetics "
            "provide additive benefit, or would EZH2 inhibition alone be sufficient? "
            "What published co-targeting data exist for EZH2+miRNA approaches in neurological models?"
        ),
        "expected_evidence_level": "low",
    },
    {
        "id": "rq5",
        "question": (
            "What are the safety risks of broad Let-7 elevation in adult HD brain? Let-7 suppresses "
            "proliferation via RAS/MAPK and c-Myc — could this impair residual neuronal progenitor "
            "activity in HD striatum? What is the expression window of Lin28 in adult human brain "
            "(typically Lin28 is re-expressed in cancer; is it re-expressed in HD)? "
            "Summarize any adverse effects seen with Let-7 mimetics or Lin28 inhibitors in animal "
            "studies. How could a striatum-targeted delivery (convection-enhanced delivery, AAV-Let-7) "
            "mitigate systemic Lin28 off-target effects?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq6",
        "question": (
            "Propose a concrete experimental plan to test h103 in an HD mouse model. "
            "Specify: (a) which Let-7 mimetic or Lin28 inhibitor to use and why; "
            "(b) delivery route and dosing schedule (e.g., ICV LNA-Let-7c, 4 weeks); "
            "(c) primary endpoints — neurogenesis (BrdU/EdU+NeuN), striatal MSN survival, "
            "rotarod, open-field, gait; (d) which HD mouse model (R6/2, zQ175, or Q140 KI); "
            "(e) biomarkers to confirm Let-7 target engagement (HMGA2 protein, RAS-GTP levels); "
            "(f) timeline and estimated cost. Is there an existing in vitro HD iPSC model where "
            "Let-7 mimetics have been or could be rapidly tested?"
        ),
        "expected_evidence_level": "low",
    },
]

SYSTEM_PROMPT = """You are an expert HD neurobiologist and RNA therapeutics researcher.
You are analyzing whether restoring the Let-7 miRNA / Lin28 axis could rescue neurogenic
and astroglial programs disrupted by mutant huntingtin in Huntington's Disease.

Context: PMID 42463580 (2026) directly links mHTT to EZH2-Let-7 axis disruption in HD.
Let-7 miRNAs (7 family members) are master regulators of neuronal differentiation.
Lin28A/B are their principal suppressors; small-molecule Lin28 inhibitors exist.

Be precise about mechanisms, cite specific evidence, and be honest about knowledge gaps.
When evidence is limited, say so clearly and propose how to fill the gap."""


def run_question(rq: dict) -> dict:
    prompt = f"""Research question: {rq['question']}

Expected evidence level going in: {rq['expected_evidence_level']}

Please provide:
1. A direct answer to the question with supporting evidence
2. Key references (PMIDs or author/year if PMID unknown)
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
Let-7 miRNA restoration / Lin28 inhibition for Huntington's Disease (hypothesis h103):

{chr(10).join(f"Q{i+1}: {a['question'][:120]}...{chr(10)}A: {a['answer'][:400]}..." for i, a in enumerate(answers))}

Provide a structured scoring:
1. Overall hypothesis score (0-100): mechanistic support, druggability, HD-specificity, novelty
2. Top 3 evidence strengths (bullet points)
3. Top 3 critical gaps or weaknesses
4. Recommended next step (single most impactful experiment)
5. Comparison to existing h092 (EZH2 inhibitors): does h103 provide additive value?

Be concise and scientifically precise."""

    scoring = chat(summary_prompt, system=SYSTEM_PROMPT)
    return {
        "scoring_summary": scoring,
        "question_count": len(answers),
        "timestamp": datetime.utcnow().isoformat(),
    }


def main():
    print("=== Experiment #42: Let-7 miRNA / Lin28 Neurogenic Rescue in HD ===")
    print(f"Hypothesis: h103 | Questions: {len(RESEARCH_QUESTIONS)}")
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

    print("Scoring hypothesis h103...")
    scoring = score_hypothesis(answers)
    print(scoring["scoring_summary"])

    output = {
        "experiment": 42,
        "hypothesis": "h103",
        "drug": "Let-7 miRNA mimetics / Lin28A-B inhibitors",
        "target": "Let-7/Lin28 neurogenic axis (EZH2-Let-7, PMID 42463580)",
        "run_date": datetime.utcnow().isoformat(),
        "backend": os.environ.get("HD_LLM_BACKEND", "ollama"),
        "model": os.environ.get("HD_AGENT_MODEL", "gemma4:latest"),
        "questions": answers,
        "scoring": scoring,
    }

    out_path = Path(__file__).parent.parent / "data" / "experiment_042_results.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nResults saved to {out_path}")


if __name__ == "__main__":
    main()
