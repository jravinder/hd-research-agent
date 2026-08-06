"""
Experiment #52: Laquinimod — NF-κB / BDNF Neuroprotective Axis in Huntington's Disease
Hypothesis h113: Laquinimod (ABR-215062 / TV-5600) — quinoline-3-carboxamide NF-κB p65
nuclear translocation inhibitor + BDNF activator, LEGATO-HD Phase 2b clinical trial compound.

Research questions:
1. Mechanism: how does laquinimod's NF-κB p65 block + BDNF elevation address HD pathophysiology
   orthogonally to existing h001 (IL-6R), h051 (NLRP3), h095 (JAK/STAT) hypotheses?
2. LEGATO-HD Phase 2b data interpretation: what does cortical MRI atrophy slowing mean for
   disease modification and what dose/duration is needed for a definitive Phase 3?
3. Preclinical R6/2 evidence: magnitude of BDNF elevation, rotarod improvement, striatal rescue.
4. Combination potential: can laquinimod + HTT-lowering ASO (tominersen/WVE-003) provide
   additive neuroprotection by targeting orthogonal pathways simultaneously?
5. Biomarker strategy: NfL / GFAP / volumetric MRI / CSF BDNF as endpoints for future trial.
6. Integrated translational assessment and priority score for the HD Research Hub pipeline.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_52_laquinimod_nfkb_hd.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_052"
HYPOTHESIS_ID = "h113"
DRUG = (
    "Laquinimod (ABR-215062 / TV-5600) — oral quinoline-3-carboxamide NF-κB p65 inhibitor "
    "and BDNF/Bcl-xL activator; LEGATO-HD Phase 2b compound (Teva / Active Biotech)"
)
TARGET = (
    "NF-κB p65 (RelA) nuclear translocation — primary target; "
    "TLR-MyD88-TRIF signaling suppressor; BDNF transcriptional activator; "
    "Bcl-xL up-regulator; CNS astrogliosis / microglial hyperactivation reducer"
)

SYSTEM_PROMPT = """You are a clinical neurologist and HD drug discovery researcher with
expertise in neuroinflammation and neuroprotective clinical trials. Analyze Huntington's
Disease drug candidates rigorously. Be honest about evidence strength — distinguish
preclinical from clinical data, positive from null results, and primary from secondary
endpoints. When you don't know, say so. Rate hypotheses 0-100 based on evidence quality
and translational potential."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Explain the mechanistic basis for laquinimod as a neuroprotective agent in HD "
            "and why it is orthogonal to existing hypotheses targeting neuroinflammation. "
            "Laquinimod directly inhibits nuclear translocation of NF-κB p65 (RelA) in "
            "CNS astrocytes, microglia, and neurons — suppressing transcription of IL-6, "
            "IL-1β, TNF-α, and IFN-γ. This is distinct from: "
            "(1) Tocilizumab (h001) which blocks IL-6 receptor downstream of NF-κB; "
            "(2) MCC950/NLRP3 inhibitors (h051) which block inflammasome assembly downstream "
            "of NF-κB-driven NLRP3 transcription; "
            "(3) Ruxolitinib/JAK2 inhibitors (h095) which block STAT3 phosphorylation on a "
            "parallel cytokine signaling branch. "
            "Additionally, laquinimod elevates BDNF mRNA in striatum and cortex — addressing "
            "the ~70% BDNF deficit in HD neurons — and upregulates Bcl-xL in medium spiny "
            "neurons for direct anti-apoptotic protection. "
            "What is the mechanistic hierarchy: does laquinimod primarily act via NF-κB, "
            "via BDNF, via Bcl-xL, or via some other mechanism (e.g. aryl hydrocarbon receptor "
            "modulation, as suggested by the quinoline scaffold)? "
            "How does the multi-target profile help or hurt laquinimod as an HD therapeutic? "
            "Rate the mechanistic plausibility of laquinimod for HD neuroprotection: 0-100."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Critically analyze the LEGATO-HD Phase 2b trial (Reilmann et al. 2019 JNNP) results "
            "and their implications for laquinimod in HD. "
            "LEGATO-HD enrolled 398 early HD patients (UHDRS-TMS 5-40, CAG-adjusted onset age "
            "criteria) in a 12-month randomized placebo-controlled trial with two dose arms: "
            "0.5mg/d and 1.0mg/d. Primary endpoint: UHDRS-TMS change from baseline at 12 months. "
            "Results: The 0.5mg/d arm did not meet the primary motor endpoint (p > 0.05). "
            "However, the 1.0mg/d exploratory arm showed: "
            "(a) significant reduction in cortical atrophy rate (~30% slower than placebo on "
            "volumetric MRI); "
            "(b) slower whole-brain atrophy; "
            "(c) trends toward slower caudate/putamen volume loss. "
            "Was the trial adequately powered for the 1.0mg/d arm MRI endpoints? "
            "Does cortical atrophy rate represent a valid surrogate endpoint for HD "
            "disease modification, or is striatal/caudate atrophy more relevant? "
            "What would a Phase 3 trial of laquinimod need — dose (1.0mg/d vs higher), "
            "duration (24m+ vs 12m), primary endpoint (MRI vs UHDRS), sample size? "
            "Is the LEGATO-HD signal compelling enough to justify Phase 3 investment? "
            "Rate the LEGATO-HD evidence for disease modification: 0-100."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Evaluate the preclinical evidence for laquinimod in HD mouse models. "
            "Key study: Ellrichmann et al. 2012 J Neuroimmune Pharmacol. "
            "R6/2 HD mice treated with laquinimod (25mg/kg/d) showed: improved rotarod "
            "performance and delayed onset of hindlimb clasping compared to vehicle controls; "
            "elevated BDNF protein levels in striatum and cortex; reduced astrogliosis "
            "(GFAP staining); reduced microglial activation (Iba-1 staining); "
            "reduced striatal atrophy and body weight maintenance. "
            "How robust is this R6/2 preclinical evidence — is 25mg/kg/d in mice translatable "
            "to 0.5-1.0mg/d in humans based on allometric scaling, or does the dose disconnect "
            "suggest a translational barrier? "
            "Were other HD models (e.g. YAC128, zQ175 knock-in, N171-82Q) tested? "
            "Did laquinimod affect mHTT aggregate burden directly, or only via downstream "
            "neuroprotective mechanisms? "
            "Rate the preclinical evidence strength for laquinimod in HD: 0-100."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Assess the rational combination potential of laquinimod + HTT-lowering ASOs "
            "(tominersen / WVE-003) for HD treatment. "
            "The rationale: HTT-lowering ASOs address the causative mHTT protein but do not "
            "directly counter the downstream neuroinflammatory cascade and BDNF deficit that "
            "persist and may continue even after mHTT levels drop (as seen in tominersen "
            "GENERATION HD1 where CSF neurofilament light continued rising despite HTT lowering). "
            "Laquinimod could theoretically: "
            "(1) reduce NF-κB-driven neuroinflammation that persists even after partial mHTT "
            "knockdown; (2) elevate BDNF to support MSN survival during the period of mHTT "
            "clearance; (3) reduce the astrocyte/microglial reactivity triggered by mHTT "
            "aggregate debris as ASO-mediated clearance proceeds. "
            "Is there any published evidence — animal model combination studies or mechanistic "
            "rationale — supporting this combination? "
            "What would be the clinical trial design for laquinimod + tominersen or + WVE-003? "
            "What safety signals (immune modulation + HTT lowering simultaneously) would need "
            "monitoring? "
            "Rate the combination therapy potential: 0-100."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Design a biomarker strategy for a future laquinimod HD trial that maximizes "
            "sensitivity to detect disease modification. "
            "Available HD biomarkers as of 2026: "
            "(1) Neurofilament light chain (NfL) — serum and CSF; validated as HD progression "
            "biomarker in TRACK-HD and Enroll-HD; primary endpoint-quality surrogate; "
            "(2) GFAP (glial fibrillary acidic protein) — serum/CSF; astrogliosis marker; "
            "laquinimod directly reduces astrogliosis; "
            "(3) Volumetric MRI — caudate, putamen, cortical gray matter atrophy rates; "
            "already used in LEGATO-HD; "
            "(4) CSF mHTT levels (SMFRET quantification) — to separate anti-HTT from "
            "neuroprotection effects; "
            "(5) CSF/serum BDNF — direct target engagement biomarker for laquinimod; "
            "(6) Composite UHDRS (cUHDRS) — 4-component composite now used in trials. "
            "Which 3 biomarkers should be the primary / key secondary endpoints for a "
            "laquinimod Phase 3 trial? "
            "What is the minimum trial duration to detect a meaningful NfL trajectory "
            "difference between laquinimod and placebo groups? "
            "Rate the biomarker readiness for a laquinimod trial: 0-100."
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Provide an integrated translational assessment and priority score for h113 "
            "(laquinimod) in the HD Research Hub pipeline. "
            "Score h113 on: "
            "(1) Human clinical evidence (LEGATO-HD Phase 2b MRI biomarker signal) (0-100), "
            "(2) Preclinical evidence quality (R6/2 Ellrichmann 2012) (0-100), "
            "(3) Mechanistic orthogonality to existing HD pipeline (novel NF-κB/BDNF axis "
            "vs all h001-h112) (0-100), "
            "(4) Clinical development feasibility (existing safety data from MS trials, "
            "oral dosing, known PK/PD, LEGATO-HD established HD trial infrastructure) (0-100), "
            "(5) Unmet need alignment (neuroprotection + BDNF elevation + anti-neuroinflammation "
            "simultaneously, addressing multiple HD pathways without HTT-lowering) (0-100). "
            "Compute a weighted composite score for h113. "
            "Compare laquinimod priority vs h110 (GLP-1R agonists), h111 (TREM2 agonists), "
            "h112 (MSH3 somatic expansion blockers). "
            "What is the single most tractable experiment the HD Research Hub can run with "
            "PubMed + LLM analysis on Jetson Orin to advance h113?"
        ),
    },
]


def run_experiment():
    results = []
    print(f"\n{'='*60}")
    print(f"Experiment #{EXPERIMENT_ID}: Laquinimod NF-κB/BDNF Axis in HD")
    print(f"Hypothesis: {HYPOTHESIS_ID} | Drug: {DRUG[:80]}...")
    print(f"{'='*60}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"\n--- {q['id']} ---")
        print(q["question"][:120] + "...")

        prompt = f"""Hypothesis h113: {DRUG}
Target: {TARGET}

Research Question {q['id']}:
{q['question']}

Provide a rigorous, evidence-based analysis. Cite specific studies where possible.
End with a numerical score (0-100) as requested and a one-sentence key takeaway."""

        response = call_llm(prompt, system=SYSTEM_PROMPT)
        results.append(
            {
                "question_id": q["id"],
                "question": q["question"],
                "response": response,
            }
        )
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
