"""
Experiment #49: GLP-1 Receptor Agonists for HD Neuroprotection
Hypothesis h110: Semaglutide / Liraglutide / Exenatide — GLP-1R agonists repurposed for HD

Research questions:
1. What is the mechanistic basis for GLP-1R neuroprotection in Huntington's Disease striatum?
2. How strong is the preclinical evidence for GLP-1R agonists in HD genetic mouse models?
3. Does BBB penetration of semaglutide/liraglutide support HD clinical development?
4. How does GLP-1R activation address BDNF deficiency — the earliest HD molecular signature?
5. What Parkinson's trial precedent (exenatide) informs a potential HD clinical trial design?
6. What is the overall translational probability and recommended next step for GLP-1R agonists in HD?

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_49_glp1r_neuroprotection.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_049"
HYPOTHESIS_ID = "h110"
DRUG = "Semaglutide / Liraglutide / Exenatide — GLP-1 receptor agonists"
TARGET = "GLP-1R (GLP-1 Receptor) — Gs-coupled GPCR on striatal MSNs; cAMP/CREB/BDNF axis"

SYSTEM_PROMPT = """You are a computational neuroscientist and HD drug discovery researcher.
Analyze Huntington's Disease drug candidates rigorously. Be honest about evidence strength,
distinguish preclinical from clinical data, and flag speculative claims. When you don't know,
say so. Rate hypotheses 0-100 based on evidence quality and translational potential."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Explain the mechanistic basis for GLP-1 receptor agonism as a neuroprotective strategy "
            "in Huntington's Disease. HD striatal MSNs show: (a) severely reduced BDNF (~70% deficit "
            "in caudate/putamen); (b) impaired brain insulin signaling (reduced IRS-1/Akt/FOXO3 axis); "
            "(c) neuroinflammation mediated by activated microglia releasing IL-1β/TNF-α; (d) autophagy "
            "impairment. How does GLP-1R activation (Gs → cAMP → PKA → CREB → BDNF transcription) "
            "specifically address points (a) and (b)? Does GLP-1R-mediated NF-κB suppression in "
            "microglia address point (c)? How does ULK1/AMPK-mediated autophagy enhancement via "
            "GLP-1R address point (d)? Rate the mechanistic plausibility 0-100."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Critically evaluate the preclinical evidence for GLP-1R agonists in HD mouse models. "
            "Key study: PMID 31495793 (2019) — liraglutide 50 nmol/kg i.p. in R6/1 HD mice. "
            "What outcome measures were reported (rotarod, striatal volume, BDNF levels, mHTT "
            "aggregate burden)? What were the effect sizes? What are the study's limitations — "
            "single-model, peripheral dosing, confounding weight/metabolic effects? How does "
            "this compare to the preclinical evidence base for approved HD treatments "
            "(e.g., tetrabenazine) and to h106 (PARP1 inhibitors in R6/2 mice)? "
            "Rate preclinical evidence strength 0-100."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Evaluate blood-brain barrier penetration of GLP-1R agonists relevant to HD CNS therapy. "
            "Gabery et al. 2020 (JCI Insight) measured semaglutide brain concentrations in rats and "
            "NHPs following SC dosing. What brain-to-plasma ratio was reported? Is this sufficient "
            "for GLP-1R occupancy at CNS concentrations? How does liraglutide compare (smaller MW, "
            "more lipophilic)? Does exenatide (shorter peptide, different half-life) penetrate better? "
            "What is the therapeutic implication for clinical dose selection in HD trials? "
            "Could intrathecal or intranasal delivery improve CNS exposure? Rate BBB penetration "
            "adequacy for HD CNS therapeutic use: 0-100."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Analyze GLP-1R agonist rescue of BDNF deficiency in HD. BDNF is produced by cortical "
            "neurons and transported anterograde to striatal MSNs via the corticostriatal pathway; "
            "mHTT impairs BDNF vesicle transport and also silences BDNF transcription via REST/NRSF. "
            "GLP-1R activation → CREB phosphorylation → BDNF exon IV promoter transcription in "
            "neurons. Can striatal GLP-1R-expressing MSNs produce BDNF autocrine/paracrine to "
            "supplement the cortical supply? What evidence exists that GLP-1R agonists elevate "
            "brain BDNF in rodent models of other neurodegenerative diseases (Alzheimer's, "
            "Parkinson's)? Does this apply to HD? How strong is the BDNF-rescue logic? 0-100 rating."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "What does the exenatide Parkinson's disease Phase 2 trial (Aviles-Olmos 2014 J Clin Invest; "
            "Athauda 2017 Lancet — NCT01971242) tell us about GLP-1R agonists as a neurodegeneration "
            "drug class? Specifically: (a) Was the Parkinson's motor benefit durable at 14-month follow-up "
            "without drug? (b) Were there CNS biomarker changes (striatal dopamine transporter SPECT)? "
            "(c) What were the main tolerability issues at doses used? How should this precedent inform "
            "an HD clinical trial design — patient selection (premanifest vs. early manifest), dosing "
            "regimen, duration, and primary endpoint? What is the probability this class works in HD "
            "given Parkinson's results? 0-100 cross-disease translation confidence."
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Provide an integrated translational assessment of GLP-1R agonists (semaglutide / liraglutide / "
            "exenatide) for Huntington's Disease drug development. Score the hypothesis h110 on: "
            "(1) mechanistic rationale (0-100), (2) preclinical evidence quality (0-100), "
            "(3) BBB penetration and CNS target engagement (0-100), (4) clinical translatability "
            "including safety, regulatory path, and trial design (0-100), (5) differentiation from "
            "existing HD pipeline (0-100). Compute a single weighted composite score. "
            "What is the ONE most critical experiment or data gap that, if filled, would most change "
            "the composite score upward? What is the recommended immediate next step for the HD "
            "Research Hub to advance this hypothesis?"
        ),
    },
]


def run_experiment():
    results = []
    print(f"\n{'='*60}")
    print(f"Experiment #{EXPERIMENT_ID}: {DRUG}")
    print(f"Hypothesis: {HYPOTHESIS_ID} | Target: {TARGET}")
    print(f"{'='*60}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"\n--- {q['id']} ---")
        print(q["question"][:120] + "...")

        prompt = f"""Hypothesis h110: {DRUG}
Target: {TARGET}

Research Question {q['id']}:
{q['question']}

Provide a rigorous, evidence-based analysis. Cite specific studies where possible.
End with a numerical score (0-100) as requested and a one-sentence key takeaway."""

        response = call_llm(prompt, system=SYSTEM_PROMPT)
        results.append({
            "question_id": q["id"],
            "question": q["question"],
            "response": response,
        })
        print(f"\nResponse ({len(response)} chars):\n{response[:300]}...")

    output = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug": DRUG,
        "target": TARGET,
        "questions": results,
    }

    out_path = Path(__file__).parent.parent / "data" / f"{EXPERIMENT_ID}_results.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n\nResults saved to {out_path}")
    return output


if __name__ == "__main__":
    run_experiment()
