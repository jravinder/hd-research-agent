"""
Experiment #40: Perineuronal Net (PNN) / CSPG Targeting in Huntington's Disease
Hypothesis h101 — Chondroitinase ABC / ADAMTS4-5 / anti-CSPG approach

Research questions:
1. Is extracellular mHTT entrapped by perineuronal net CSPG components (aggrecan, brevican)?
2. Does ChABC treatment release ECM-bound mHTT for glymphatic clearance in HD mouse models?
3. Which PNN components are most elevated in HD-vulnerable striatum vs controls?
4. Can PNN dissolution improve ASO/antibody delivery to PNN-enwrapped MSNs?
5. What is the therapeutic window for PNN targeting (pre-symptom vs manifest HD)?
6. Does ChABC + glymphatic enhancer (h068 mechanism) produce additive mHTT clearance?

Source signal: PMID 42361862 (Trabolsi & Cicchetti, Neurobiology of Disease, June 2026)
Staged for: Jetson AGX Orin / Ollama (gemma4:latest) — do NOT use litellm
"""

import os
import json
import time
from datetime import datetime
from pathlib import Path

# Ollama endpoint — Jetson AGX Orin LAN
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://192.168.4.124:11434")
MODEL = os.environ.get("HD_AGENT_MODEL", "gemma4:latest")

RESEARCH_QUESTIONS = [
    {
        "id": "q1",
        "question": (
            "Extracellular mHTT and perineuronal nets (PNNs): Review the evidence that "
            "mutant huntingtin is present outside cells in brain tissue, CSF, and plasma. "
            "Which CSPG components of PNNs (aggrecan, brevican, neurocan, versican, "
            "hyaluronan, tenascin-R) are known to bind polyglutamine-expanded proteins or "
            "other amyloidogenic proteins (alpha-synuclein, tau, Abeta)? Score the "
            "plausibility (0-100) that mHTT is trapped by PNN components in HD striatum."
        ),
    },
    {
        "id": "q2",
        "question": (
            "ChABC in CNS: Summarize the evidence for chondroitinase ABC (ChABC) safety "
            "and efficacy in CNS models. What delivery routes are feasible? Does PNN "
            "dissolution by ChABC improve clearance of aggregating proteins in any "
            "neurodegeneration model? Score translatability to HD (0-100)."
        ),
    },
    {
        "id": "q3",
        "question": (
            "PNN composition in HD striatum: Are perineuronal nets altered in HD patient "
            "brain or HD mouse models (R6/2, zQ175, YAC128)? Is there evidence that "
            "CSPG levels are elevated or PNN density changes in the striatum during HD "
            "progression? What does this imply for mHTT-ECM trapping?"
        ),
    },
    {
        "id": "q4",
        "question": (
            "ADAMTS4 and ADAMTS5 as endogenous aggrecanases: Can these enzymes be "
            "selectively activated or delivered to the CNS to degrade aggrecan in PNNs "
            "without disrupting peripheral cartilage? What preclinical tools exist for "
            "CNS-selective ADAMTS activation? Compare vs exogenous ChABC delivery."
        ),
    },
    {
        "id": "q5",
        "question": (
            "PNN dissolution and synaptic plasticity in HD: Perineuronal nets stabilize "
            "synaptic connectivity of mature neurons. In HD, MSN dendritic spine density "
            "is already reduced. Would PNN dissolution restore plasticity in HD MSNs or "
            "further destabilize already-vulnerable synapses? What is the predicted "
            "risk/benefit ratio for PNN targeting in pre-symptomatic vs manifest HD?"
        ),
    },
    {
        "id": "q6",
        "question": (
            "Synergy between PNN dissolution (h101) and glymphatic enhancement (h068): "
            "The glymphatic system clears mHTT via AQP4-dependent interstitial fluid flow. "
            "Would ECM/CSPG degradation by ChABC improve interstitial fluid conductance "
            "and thus amplify glymphatic mHTT clearance? Design a combined ChABC + "
            "glymphatic enhancer (e.g. taurine, AQP4 upregulator) experiment protocol."
        ),
    },
]


def call_ollama(prompt: str, max_tokens: int = 1200) -> str:
    import urllib.request
    payload = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "options": {"num_predict": max_tokens, "temperature": 0.3},
    }).encode()
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read())
    return data["message"]["content"]


def run_experiment():
    results = []
    print(f"\n=== Experiment #40: Perineuronal Net / CSPG Targeting in HD ===")
    print(f"Model: {MODEL}  |  Ollama: {OLLAMA_URL}")
    print(f"Started: {datetime.utcnow().isoformat()}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"--- {q['id']}: {q['question'][:80]}...")
        try:
            answer = call_ollama(q["question"])
            results.append({"id": q["id"], "question": q["question"], "answer": answer})
            print(f"    [OK] {len(answer)} chars")
        except Exception as e:
            results.append({"id": q["id"], "question": q["question"], "error": str(e)})
            print(f"    [ERR] {e}")
        time.sleep(1)

    output = {
        "experiment": 40,
        "hypothesis": "h101",
        "title": "Perineuronal Net / CSPG Targeting in Huntington's Disease",
        "drug_target": "Chondroitinase ABC / ADAMTS4-5 / perineuronal net CSPG lattice",
        "source_paper": "PMID42361862 — Trabolsi & Cicchetti, Neurobiology of Disease, June 2026",
        "timestamp": datetime.utcnow().isoformat(),
        "results": results,
    }

    out_path = Path(__file__).parent.parent / "data" / "experiment_040_results.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nResults saved to {out_path}")
    return output


if __name__ == "__main__":
    run_experiment()
