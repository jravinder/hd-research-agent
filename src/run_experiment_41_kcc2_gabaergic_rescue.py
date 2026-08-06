"""
Experiment #41 — KCC2 (SLC12A5) Positive Allosteric Modulators for GABAergic Rescue in HD

Hypothesis h102: CLP257 / CLP290 (prodrug) / SW02 — restoring K-Cl cotransporter 2
activity in HD striatal MSNs to reverse the GABA polarity switch.

Pipeline: staged for Jetson AGX Orin / Ollama (gemma4:latest)
Run with: HD_LLM_BACKEND=ollama python3 src/run_experiment_41_kcc2_gabaergic_rescue.py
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
            "What is the evidence that KCC2 (SLC12A5) is downregulated in Huntington's disease "
            "striatal neurons? Summarize mRNA/protein data from R6/2, knock-in HD mouse models, "
            "and any human post-mortem data. How does mHTT mechanistically suppress the SP/KLF9 "
            "transcriptional program that drives KCC2 expression?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq2",
        "question": (
            "Explain the GABA polarity switch in HD MSNs. How does KCC2 loss raise intracellular "
            "[Cl-] and shift the GABA-A reversal potential (E_Cl) toward depolarization? "
            "What published patch-clamp data support depolarizing GABA-A currents in HD model neurons? "
            "Quantify the expected E_Cl shift (mV) from published KCC2 reduction data."
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq3",
        "question": (
            "Characterize CLP257 and CLP290 (its orally bioavailable prodrug): mechanism of action "
            "as KCC2 positive allosteric modulators, selectivity over KCC1/NKCC1, reported EC50, "
            "CNS penetration, oral bioavailability, and efficacy in rodent models (spinal CCI pain, "
            "epilepsy). What structural features make CLP290 BBB-penetrant? Are there safety signals?"
        ),
        "expected_evidence_level": "strong",
    },
    {
        "id": "rq4",
        "question": (
            "Analyze the SPAK/WNK1-KCC2 phosphorylation axis: how does phosphorylation of KCC2 "
            "at T906 and T1007 by SPAK/OSR1 inhibit transporter activity in HD striatum? "
            "What SPAK inhibitors (closantel, ZT-1a) have been characterized, and what is the "
            "pharmacological logic for combining SPAK inhibition with KCC2 positive allosteric "
            "modulators like CLP257? Could WNK1/4 be upstream druggable targets?"
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq5",
        "question": (
            "What are the risks of broadly enhancing KCC2 in HD striatum? Consider: (1) KCC2 is "
            "also expressed in GABAergic interneurons — could broad KCC2 enhancement disrupt "
            "feedforward inhibition circuits? (2) mHTT also disrupts GABA-A receptor subunit "
            "composition (α1→α4 switch) — does correcting E_Cl help if GABA-A is also impaired? "
            "(3) What compensatory mechanisms (NKCC1 upregulation) might blunt the effect? "
            "Propose an experimental design in R6/2 mice to test CLP290 efficacy and safety."
        ),
        "expected_evidence_level": "moderate",
    },
    {
        "id": "rq6",
        "question": (
            "How does h102 (KCC2 restoration) interact with and differentiate from: "
            "h065 (memantine/NMDA antagonists), h020 (SPN excitability modulators — KATP openers, "
            "AMPA PAMs, Kv modulators), h037 (BDNF-TrkB activators, which also upregulate KCC2 "
            "expression via TrkB→PI3K→KCC2 transcription), and h051 (NLRP3 inhibitors). "
            "Propose a rational combination: CLP290 + 7,8-DHF (h037) to both allosterically "
            "activate existing KCC2 AND transcriptionally restore KCC2 expression via TrkB."
        ),
        "expected_evidence_level": "speculative",
    },
]

DOMAIN_PROMPT = """You are an HD research specialist with expertise in striatal circuit physiology,
GABAergic signaling, and ion transporter pharmacology. You reason from published data,
distinguish correlation from mechanism, and flag speculative leaps.
Respond with structured JSON only."""

ANSWER_SCHEMA = {
    "type": "object",
    "properties": {
        "question_id": {"type": "string"},
        "summary": {"type": "string"},
        "key_findings": {"type": "array", "items": {"type": "string"}},
        "evidence_quality": {"type": "string", "enum": ["strong", "moderate", "weak", "speculative"]},
        "confidence": {"type": "number", "minimum": 0, "maximum": 100},
        "caveats": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["question_id", "summary", "key_findings", "evidence_quality", "confidence"],
}


def run_question(rq: dict) -> dict:
    prompt = (
        f"Research question {rq['id']} for HD drug hypothesis h102 (KCC2 modulation):\n\n"
        f"{rq['question']}\n\n"
        f"Respond as JSON matching this schema:\n{json.dumps(ANSWER_SCHEMA, indent=2)}"
    )
    raw = chat(prompt, system=DOMAIN_PROMPT)
    try:
        start = raw.find("{")
        end = raw.rfind("}") + 1
        result = json.loads(raw[start:end])
    except Exception:
        result = {
            "question_id": rq["id"],
            "summary": raw[:500],
            "key_findings": [],
            "evidence_quality": "weak",
            "confidence": 0,
            "caveats": ["JSON parse failed"],
        }
    result["question_id"] = rq["id"]
    return result


def score_hypothesis(answers: list[dict]) -> dict:
    avg_confidence = sum(a.get("confidence", 0) for a in answers) / max(len(answers), 1)
    quality_scores = {"strong": 90, "moderate": 65, "weak": 35, "speculative": 20}
    avg_evidence = sum(quality_scores.get(a.get("evidence_quality", "weak"), 35) for a in answers) / max(len(answers), 1)
    overall = round((avg_confidence * 0.5 + avg_evidence * 0.5))
    return {
        "avg_confidence": round(avg_confidence, 1),
        "avg_evidence_score": round(avg_evidence, 1),
        "overall_score": overall,
        "recommendation": (
            "Advance to in vivo R6/2 CLP290 dosing study"
            if overall >= 65
            else "Gather more KCC2 HD-specific data before animal study"
        ),
    }


def main():
    print("=" * 70)
    print("Experiment #41 — KCC2 Positive Allosteric Modulators in HD")
    print("Hypothesis h102: CLP257/CLP290/SW02 for GABAergic rescue in MSNs")
    print(f"Started: {datetime.utcnow().isoformat()}Z")
    print("=" * 70)

    results = {"experiment_id": "exp041", "hypothesis_id": "h102", "answers": [], "score": None}

    for i, rq in enumerate(RESEARCH_QUESTIONS, 1):
        print(f"\n[{i}/{len(RESEARCH_QUESTIONS)}] {rq['id']}: {rq['question'][:80]}...")
        answer = run_question(rq)
        results["answers"].append(answer)
        print(f"  Evidence: {answer.get('evidence_quality')} | Confidence: {answer.get('confidence')}%")
        for finding in answer.get("key_findings", [])[:2]:
            print(f"  - {finding[:120]}")

    results["score"] = score_hypothesis(results["answers"])
    results["completed_at"] = datetime.utcnow().isoformat() + "Z"

    print("\n" + "=" * 70)
    print(f"Overall score: {results['score']['overall_score']}/100")
    print(f"Recommendation: {results['score']['recommendation']}")

    out_path = Path(__file__).parent.parent / "data" / "experiment_041_results.json"
    out_path.write_text(json.dumps(results, indent=2))
    print(f"\nResults written to {out_path}")
    return results


if __name__ == "__main__":
    main()
