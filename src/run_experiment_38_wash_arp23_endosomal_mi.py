"""
Experiment #38: WASH Complex / Arp2/3-Dependent Endosomal Microautophagy in HD

Hypothesis h099: Retromer stabilizers / WASH complex activators / Arp2/3 NPF upregulators
Target: WASH complex (WASHC1-5) / Arp2/3 complex — actin-nucleation-driven e-MI at late
        endosomes / multivesicular bodies (MVBs) in HD striatal neurons

Signal sources:
  - Preprint 10.64898/2026.07.09.737473 (July 9, 2026): WASH complex uniquely required
    for physiological endosomal microautophagy (e-MI) via Arp2/3 actin nucleation
  - Preprint 10.64898/2026.07.06.736704 (July 6, 2026): HTT interactome meta-analysis —
    mHTT gains contacts with actin-cytoskeletal network (WASH context) vs wtHTT

Run on Jetson AGX Orin (Ollama gemma4:latest):
  HD_LLM_BACKEND=ollama python3 src/run_experiment_38_wash_arp23_endosomal_mi.py

Questions:
  1. What evidence exists for endosomal microautophagy (e-MI) decline in HD neurons?
  2. How does WASH complex activate Arp2/3 specifically for e-MI at late endosomes?
  3. Can mHTT polyQ aggregates be e-MI cargo delivered into MVBs / ILVs for clearance?
  4. How does retromer stabilization enhance WASH recruitment and e-MI flux?
  5. Compare e-MI with mTOR-macroautophagy and CMA for mHTT aggregate clearance
  6. What are the most tractable pharmacological entry points in the WASH/Arp2/3/e-MI axis?
"""

import os
import sys
import json
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call_llm

HYPOTHESIS = {
    "id": "h099",
    "drug": "WASH complex activators / retromer pharmacological stabilizers (VPS35-VPS29 chaperones) / Arp2/3 NPF upregulators",
    "target": "WASH complex (WASHC1-5) / Arp2/3 complex — endosomal microautophagy (e-MI) at late endosomes/MVBs",
    "score": 61,
    "status": "exploring",
}

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "What is the direct or indirect evidence for endosomal microautophagy (e-MI) decline in HD neurons? "
            "Consider: (a) MVB biogenesis defects documented in HD striatum (ESCRT pathway, VPS4, HRS/HGS); "
            "(b) late endosome / lysosome dysfunction in HD models (lysosomal pH, TFEB nuclear translocation, "
            "cathepsin activity); (c) any reported changes in WASH complex expression or retromer integrity in "
            "HD patient brain or HD mouse striatum. Quantify effect sizes where reported and rate evidence strength."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Mechanistically, how does the WASH complex (WASHC1/FAM21L, WASHC2/FAM21, WASHC3, WASHC4/KIAA1033, "
            "WASHC5/Strumpellin) activate the Arp2/3 complex specifically at late endosomal membranes for e-MI? "
            "How is WASH recruited to late endosomes by retromer (VPS35-FAM21 interaction)? "
            "What distinguishes WASH-driven Arp2/3 activity at late endosomes from Arp2/3 at the plasma membrane "
            "(N-WASP/WAVE-driven)? Why is WASH uniquely non-redundant for e-MI among NPFs (WASp, SCAR, Wash)?"
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Can mutant huntingtin (mHTT) polyQ aggregates serve as cargo for endosomal microautophagy (e-MI)? "
            "Evaluate: (a) cytosolic mHTT fragment (cp1/cp2 N-terminal cleavage products) as candidate e-MI substrate; "
            "(b) known e-MI cargo motifs (KFERQ-like motifs in Htt sequence); (c) any reports of mHTT in MVBs or "
            "exosomes from HD neurons / CSF; (d) comparison to chaperone-mediated autophagy (CMA) cargo requirements. "
            "Is mHTT a plausible e-MI substrate or would e-MI only clear secondary toxic byproducts?"
        ),
    },
    {
        "id": "Q4",
        "question": (
            "The retromer complex (VPS35-VPS29-VPS26 trimer) recruits WASH to late endosomes via VPS35-FAM21 binding. "
            "What pharmacological strategies can stabilize the retromer complex to enhance WASH recruitment and e-MI flux? "
            "Evaluate: (a) pharmacological chaperones that stabilize VPS35-VPS29 heterodimerization (retromer stabilizers "
            "developed for PD/VPS35 D620N); (b) whether HD neurons show retromer destabilization (VPS35/VPS29/VPS26 "
            "protein levels or interaction changes in HD brain); (c) the dose-response relationship between retromer "
            "stabilization, WASH endosomal localization, and e-MI flux in neurons."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Compare endosomal microautophagy (e-MI/WASH/Arp2/3) with mTOR-dependent macroautophagy (h003/h004) "
            "and chaperone-mediated autophagy (CMA, h022) as routes for clearing mHTT aggregates in HD neurons. "
            "Consider: (a) cargo size limits (e-MI can clear small oligomers vs macroautophagy handles large aggregates); "
            "(b) energy requirements and mTOR independence (e-MI does not require ULK1/Beclin-1/ATG pathway); "
            "(c) whether e-MI and macroautophagy are additive, synergistic, or competitive for mHTT cargo; "
            "(d) which pathway is most compromised in late-stage HD neurons. "
            "Would combination WASH/retromer + rapamycin be synergistic?"
        ),
    },
    {
        "id": "Q6",
        "question": (
            "What are the most pharmacologically tractable entry points in the WASH/Arp2/3/e-MI axis for HD drug discovery? "
            "Rank the following approaches by tractability and translational potential: "
            "(a) Retromer stabilizers (pharmacological chaperones of VPS35-VPS29, analogous to PD compounds); "
            "(b) WASH complex protein upregulation via gene therapy (AAV-WASHC1); "
            "(c) indirect Arp2/3 activation via N-WASP or WAVE regulatory complex modulation; "
            "(d) mTORC1-independent TFEB activators that also upregulate MVB/lysosomal machinery; "
            "(e) LRRK2 kinase inhibitors (LRRK2 phosphorylates Rab GTPases controlling retromer/WASH localization). "
            "Which approach would you recommend for a 12-month preclinical HD proof-of-concept study?"
        ),
    },
]

SYSTEM_PROMPT = (
    "You are a cell biology and neurodegeneration expert specializing in autophagy pathways, "
    "endosomal biology, and Huntington's Disease protein quality control. "
    "Evaluate each question rigorously: cite specific papers (PMID or DOI where known), "
    "quantify evidence strength (strong/moderate/weak/speculative), flag where evidence is "
    "indirect or absent in the HD-specific context, and explicitly state what experiments "
    "are needed to validate each claim. Be honest about uncertainty. This is early-stage "
    "hypothesis evaluation for a research platform, not clinical guidance."
)


def run_experiment():
    results = []
    print(f"\n=== Experiment #38: WASH/Arp2/3 Endosomal Microautophagy in HD ===")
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
        "experiment": "Experiment #38 — WASH/Arp2/3 Endosomal Microautophagy (h099)",
        "hypothesis": HYPOTHESIS,
        "run_date": datetime.utcnow().isoformat(),
        "results": results,
    }

    out_path = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        "data",
        "experiment_038_wash_arp23_results.json",
    )
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\nResults saved to {out_path}")
    return output


if __name__ == "__main__":
    run_experiment()
