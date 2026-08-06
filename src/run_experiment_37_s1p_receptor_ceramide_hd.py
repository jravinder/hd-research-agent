"""
Experiment #37: S1P Receptor Modulators — Ceramide/S1P Axis in HD Striatum

Hypothesis h098: Fingolimod (FTY720) / siponimod / ozanimod
Target: S1PR1/3/4/5 — ceramide↑/S1P↓ imbalance in mHTT-expressing MSNs

Run on Jetson AGX Orin (Ollama gemma4:latest):
  HD_LLM_BACKEND=ollama python3 src/run_experiment_37_s1p_receptor_ceramide_hd.py

Questions:
  1. What is the evidence for ceramide accumulation and S1P depletion specifically in HD striatum vs cortex vs cerebellum?
  2. How does mHTT activate ASMase (SMPD1) — via IKKβ, caspase cleavage, or lysosomal leakage?
  3. Which S1P receptor subtype (S1PR1 vs S1PR3 vs S1PR5) should be prioritized for HD MSN neuroprotection?
  4. Is siponimod superior to fingolimod for HD given its S1PR1/5 selectivity and direct BDNF induction?
  5. Design an in vivo HD test: which mouse model (R6/2, zQ175, KI-140Q), dose, duration, and endpoints?
  6. What is the risk of S1PR2 activation (pro-apoptotic) being a confound or counter-signal in HD neurons?
"""

import os
import sys
import json
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call_llm

HYPOTHESIS = {
    "id": "h098",
    "drug": "Fingolimod (FTY720) / siponimod (BAF312) / ozanimod",
    "target": "S1PR1/3/4/5 — ceramide/S1P bioactive sphingolipid axis in HD striatum",
    "score": 67,
    "status": "exploring",
}

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "What is the published evidence for ceramide accumulation and sphingosine-1-phosphate (S1P) depletion "
            "in HD striatum specifically, compared to cortex and cerebellum? Which papers, cell types, and HD models "
            "(R6/2, zQ175, KI-140Q, patient postmortem) document this sphingolipid imbalance? "
            "Estimate effect sizes where reported."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "How does mutant huntingtin (mHTT) activate acid sphingomyelinase (ASMase/SMPD1) in striatal neurons? "
            "Evaluate three proposed mechanisms: (a) IKKβ-dependent SMPD1 phosphorylation, "
            "(b) caspase-7-mediated SMPD1 cleavage and activation, (c) lysosomal membrane permeabilization "
            "releasing SMPD1 into the cytosol. Which is best supported by HD-specific evidence? "
            "How does this connect to mHTT aggregate formation and proteotoxic stress?"
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Which S1P receptor subtype should be prioritized as the primary neuroprotective target in HD MSNs? "
            "Compare S1PR1 (PI3K/Akt/GSK3β), S1PR3 (anti-inflammatory microglial signaling), "
            "S1PR5 (striatum-enriched, BDNF/TrkB potentiation, OPC survival), and S1PR4 (glial modulation). "
            "Use Allen Brain Atlas expression data and HD-relevant pathway analysis. "
            "Does S1PR5's striatal enrichment make siponimod (S1PR1/5-selective) superior to fingolimod for HD?"
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Compare fingolimod (FTY720, S1PR1/3/4/5 functional agonist/downregulator) vs siponimod (S1PR1/5-selective) "
            "vs ozanimod (S1PR1/5-selective, CYP2C8 metabolism) specifically for HD application. "
            "Evaluate: CNS bioavailability, CSF penetration data, S1PR selectivity profile, BDNF upregulation capacity, "
            "mitochondrial protective effects, and cardiac safety. Which compound would you advance to an HD mouse study first, "
            "and what dose/regimen would you propose based on the MS clinical experience?"
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Design an in vivo efficacy study testing S1P receptor modulation in HD. Specify: "
            "(a) mouse model — justify R6/2 (fast/severe) vs zQ175 (slow/progressive) vs KI-140Q (most human-like); "
            "(b) compound, dose, and administration route (gavage vs drinking water vs IP); "
            "(c) treatment window (pre-symptomatic vs symptomatic onset vs late-stage); "
            "(d) primary endpoints (rotarod, grip strength, clasping, body weight) and secondary endpoints "
            "(striatal volume by MRI, mHTT aggregate burden, ceramide/S1P mass-spec lipidomics in striatum, "
            "S1PR5 phosphorylation, BDNF/TrkB levels, microglial activation IHC). "
            "What is the minimum n for 80% power based on R6/2 rotarod variance?"
        ),
    },
    {
        "id": "Q6",
        "question": (
            "S1PR2 is a pro-apoptotic S1P receptor not targeted by fingolimod or siponimod. "
            "What is S1PR2 expression in HD striatum and what evidence exists that S1PR2 signaling "
            "contributes to MSN death (via Rho/ROCK activation, ceramide sensitization, or Gi/o suppression)? "
            "Could unopposed S1PR2 signaling in HD neurons confound or reverse the benefit of S1PR1/3/4/5 agonism? "
            "Evaluate whether adding a selective S1PR2 antagonist (JTE-013) would be required, "
            "and whether fingolimod or siponimod might paradoxically worsen MSN survival via S1PR2."
        ),
    },
]

SYSTEM_PROMPT = (
    "You are a neuropharmacology expert specializing in HD drug discovery and sphingolipid biology. "
    "Evaluate each question rigorously: cite specific papers (PMID or DOI), "
    "quantify evidence strength (strong/moderate/weak), flag where evidence is indirect or absent, "
    "and explicitly state what additional experiments are needed. "
    "Be honest about uncertainty. This is a research exploration, not advocacy."
)


def run_experiment():
    results = []
    print(f"\n=== Experiment #37: S1P Receptor Modulators in HD ===")
    print(f"Hypothesis: {HYPOTHESIS['drug']}")
    print(f"Score: {HYPOTHESIS['score']}/100 | Status: {HYPOTHESIS['status']}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"\n--- {q['id']}: {q['question'][:80]}...")
        try:
            response = call_llm(
                prompt=q["question"],
                system=SYSTEM_PROMPT,
                max_tokens=1200,
            )
            results.append({"question_id": q["id"], "question": q["question"], "response": response})
            print(f"Response ({len(response)} chars): {response[:300]}...")
            time.sleep(2)
        except Exception as e:
            print(f"ERROR on {q['id']}: {e}")
            results.append({"question_id": q["id"], "question": q["question"], "error": str(e)})

    output = {
        "experiment": "Experiment #37 — S1P Receptor Modulators (h098)",
        "hypothesis": HYPOTHESIS,
        "run_date": datetime.utcnow().isoformat(),
        "results": results,
    }

    out_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data",
        "experiment_037_s1p_receptor_results.json",
    )
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\nResults saved to {out_path}")
    return output


if __name__ == "__main__":
    run_experiment()
