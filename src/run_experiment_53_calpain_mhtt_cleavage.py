"""
Experiment #53: Calpain-1/2 Inhibitors — mHTT Proteolytic Cleavage Axis in Huntington's Disease
Hypothesis h114: MDL-28170 / SNJ-1945 / PD150606 / Calpeptin — CAPN1/CAPN2 inhibitors that
block Ca²⁺-dependent calpain cleavage of mHTT at S513/S536/S552, preventing generation of
highly toxic N-terminal mHTT fragments (htt-N552/N586) that drive nuclear inclusions and
mitochondrial dysfunction.

Research questions:
1. Mechanism: how does calpain cleavage of mHTT amplify HD pathology and why does
   blocking it represent an orthogonal disease-modification strategy vs HTT lowering?
2. Preclinical evidence: quality and translational value of MDL-28170 R6/2 mouse data.
3. Fragment biology: what makes N-terminal mHTT fragments more toxic than full-length mHTT?
4. Drug candidate selection: which calpain inhibitor has the best CNS penetration
   and therapeutic window for clinical HD?
5. Combination rationale: can calpain inhibition + HTT-lowering ASO provide
   superior benefit vs monotherapy?
6. Integrated priority score and next experiment for HD Research Hub pipeline.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_53_calpain_mhtt_cleavage.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_053"
HYPOTHESIS_ID = "h114"
DRUG = (
    "MDL-28170 (calpain inhibitor III / 3-MeO-Suc-LLY-CHO) / SNJ-1945 (Senju Pharmaceuticals "
    "cell-permeable calpain inhibitor) / PD150606 (non-competitive calpain inhibitor) / "
    "Calpeptin (Z-Leu-norvalinal) — selective CAPN1/CAPN2 small-molecule inhibitors"
)
TARGET = (
    "Calpain-1 (CAPN1) and Calpain-2 (CAPN2) — Ca²⁺-dependent cysteine proteases that "
    "cleave mHTT at S513/S536/S552 generating toxic N-terminal mHTT fragments (htt-N552, htt-N586); "
    "calpain activity elevated 2-3× in HD caudate/putamen"
)

SYSTEM_PROMPT = """You are a neurobiologist and HD drug discovery expert specializing in
mutant huntingtin protein biology, Ca²⁺ signaling, and proteolytic processing in
neurodegeneration. Analyze HD drug candidates rigorously. Distinguish preclinical from
clinical evidence. Rate hypotheses 0-100 based on evidence quality and translational
potential. Be honest about gaps and limitations."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Explain the mechanistic basis of calpain-mediated mHTT cleavage in HD pathology "
            "and why inhibiting this cleavage step is an orthogonal neuroprotective strategy. "
            "mHTT is cleaved by calpain-1 (CAPN1) and calpain-2 (CAPN2) at multiple sites "
            "(S513, S536, S552) generating N-terminal fragments htt-N513, htt-N552, and htt-N586. "
            "These fragments are substantially more toxic than full-length mHTT (FL-mHTT) because: "
            "(1) they more readily form β-sheet amyloid fibrils and seeded aggregates than FL-mHTT; "
            "(2) htt-N586 and htt-N552 preferentially translocate to the nucleus, where they "
            "sequester CREB, TBP, and SP1 transcription factors, reducing BDNF and DARPP-32; "
            "(3) N-terminal mHTT fragments mislocalize to the outer mitochondrial membrane, "
            "disrupting electron transport chain complex II/III function and elevating ROS. "
            "Furthermore, calpain activity is pathologically elevated in HD striatal neurons "
            "due to mHTT-induced Ca²⁺ dysregulation (mHTT disrupts InsP3R1 and NMDAR Ca²⁺ "
            "channels), creating a feed-forward loop: mHTT → Ca²⁺ excess → calpain activation "
            "→ toxic mHTT fragments → more Ca²⁺ dysregulation. "
            "How does this mechanism complement but remain orthogonal to: "
            "(1) HTT-lowering ASOs (tominersen/WVE-003) which reduce FL-mHTT production; "
            "(2) PROTACs (h022) which degrade FL-mHTT; "
            "(3) HDAC inhibitors (h088) which address transcriptional downstream effects? "
            "Rate the mechanistic plausibility for calpain inhibition as an HD therapy: 0-100."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Evaluate the preclinical evidence for calpain inhibition in HD models. "
            "Key studies: "
            "(1) Bizat et al. 2003 J Neurosci: MDL-28170 (calpain inhibitor III, 25 mg/kg i.p.) "
            "in R6/2 HD mice — reduced striatal N-terminal mHTT aggregate burden (IHC), delayed "
            "onset of hindlimb clasping, improved rotarod performance, and extended survival "
            "vs vehicle controls. "
            "(2) Gafni & Bhatt 2004 J Neurosci: calpain activity measured by fluorescent "
            "substrate assay is elevated 2-3× in striatal neurons from HD mice and HD patient "
            "post-mortem caudate compared to controls; pharmacological calpain inhibition "
            "restored normal Ca²⁺ transients in HD primary neurons. "
            "(3) Graham et al. 2006 J Neurosci: site-directed mutagenesis showed calpain "
            "cleavage at S536 is necessary for nuclear mHTT inclusion formation in primary "
            "striatal neurons — inclusion-free neurons showed better survival. "
            "(4) Wellington et al. 2002 J Neurosci: N-terminal mHTT fragments (htt-N552, "
            "htt-N586) are the predominant mHTT species in HD patient caudate/putamen inclusions, "
            "not FL-mHTT — direct human pathological validation. "
            "How robust is this preclinical evidence? Was MDL-28170 tested in knock-in HD models "
            "(YAC128, zQ175, HdhQ111) beyond R6/2? "
            "Rate the overall preclinical evidence strength for calpain inhibition in HD: 0-100."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Assess the drug candidate landscape for clinical-stage calpain inhibition in HD. "
            "Compare four candidates: "
            "(1) MDL-28170 (calpain inhibitor III): aldehyde warhead, cell-permeable, moderate "
            "CNS penetration; excellent HD preclinical data but limited drug-like properties "
            "(aldehyde warhead reactive, short half-life). "
            "(2) SNJ-1945 (Senju Pharmaceuticals): α-ketoamide warhead calpain inhibitor "
            "with established oral bioavailability and CNS penetration in rodent models; "
            "tested in retinal degeneration and spinal cord injury; better drug-like profile. "
            "(3) PD150606: non-competitive calpain inhibitor targeting the calcium-binding "
            "domain (C2 domain) rather than the active site; avoids protease selectivity issues "
            "with active-site inhibitors but has lower potency. "
            "(4) Calpeptin (Z-Leu-norvalinal): cell-permeable, established tool compound; "
            "low aqueous solubility limits in vivo use. "
            "Which candidate has the most favorable profile for HD CNS drug development? "
            "What is the optimal selectivity profile — should CAPN1 and CAPN2 be inhibited "
            "equally, or is isoform selectivity preferable given CAPN1 and CAPN2 have opposing "
            "roles in synaptic LTP? "
            "Rate the drug development feasibility for HD calpain inhibitor program: 0-100."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Critically analyze the safety and tolerability risks of chronic calpain inhibition "
            "in HD patients. "
            "Calpains have essential physiological functions: "
            "(1) synaptic plasticity: calpain-1 is required for AMPA receptor GluA1 subunit "
            "cleavage to weaken inactive synapses (LTD); calpain-2 is activated by BDNF-TrkB "
            "signaling for LTP consolidation; inhibiting both could impair learning and memory "
            "independent of HD; "
            "(2) cytoskeletal remodeling: calpains cleave spectrin, talin, and FAK for axonal "
            "growth cone guidance and dendritic remodeling; chronic inhibition could impair "
            "axon maintenance; "
            "(3) ERK signaling: calpain-2 activates ERK1/2 by cleaving suprachiasmatic nucleus "
            "circadian oscillatory protein (SCOP); calpain-2 inhibition may impair ERK/MAPK "
            "signaling downstream of BDNF-TrkB; "
            "(4) immune function: calpains regulate T-cell receptor signaling and NK cell "
            "activation; systemic calpain inhibition could cause immunosuppression. "
            "Does the literature show that partial calpain inhibition (rather than complete KO) "
            "is sufficient to reduce mHTT fragmentation while preserving synaptic plasticity? "
            "What biomarkers of calpain activity (e.g. spectrin breakdown products SBDP145 "
            "and SBDP150 in CSF) could serve as target engagement markers in a clinical trial? "
            "Rate the on-target safety risk for chronic HD calpain inhibition: 0-100 (100 = safe)."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Design the rational combination of calpain inhibitor + HTT-lowering ASO for HD. "
            "Mechanistic rationale: "
            "(1) HTT-lowering ASOs (tominersen/WVE-003) reduce FL-mHTT production over months; "
            "during the period before maximal FL-mHTT reduction, existing FL-mHTT continues to "
            "generate toxic N-terminal fragments via active calpain cleavage. A calpain inhibitor "
            "given alongside the ASO could protect neurons during the 'transition period' before "
            "FL-mHTT levels drop significantly. "
            "(2) If ASO-mediated HTT lowering disrupts the mHTT-Ca²⁺ feedback loop, calpain "
            "activity should normalize over time — making calpain inhibitor a potential "
            "'short-course' adjunct to ASO induction, not a permanent co-therapy. "
            "(3) Alternatively, calpain inhibition could prevent the formation of N-terminal "
            "fragment aggregates that remain toxic even after FL-mHTT has been lowered (since "
            "existing aggregates persist after HTT lowering). "
            "Is there any published animal study combining calpain inhibition with HTT-lowering? "
            "What would be the clinical trial design for this combination — sequential vs "
            "concurrent, which population (prodromal vs manifest HD), primary endpoints? "
            "Rate the combination therapeutic rationale: 0-100."
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Provide an integrated translational assessment and priority score for h114 "
            "(calpain-1/2 inhibitors) in the HD Research Hub pipeline. "
            "Score h114 on: "
            "(1) Human pathological evidence (N-terminal fragments dominant in HD inclusions, "
            "elevated calpain activity in HD caudate) (0-100); "
            "(2) Preclinical efficacy in HD models (MDL-28170 R6/2 data + mechanistic studies) "
            "(0-100); "
            "(3) Mechanistic orthogonality (unique cleavage-blocking mechanism vs all h001-h113) "
            "(0-100); "
            "(4) Clinical development feasibility (existing CNS calpain inhibitors, known PK/PD, "
            "CSF spectrin biomarker for target engagement) (0-100); "
            "(5) Unmet need alignment (prevents toxic fragment generation upstream of aggregation, "
            "nuclear toxicity, and mitochondrial dysfunction simultaneously) (0-100). "
            "Compute a weighted composite score for h114. "
            "Compare h114 priority vs h112 (MSH3 somatic expansion blockers), "
            "h113 (laquinimod NF-κB), and h110 (GLP-1R agonists). "
            "What is the single most tractable PubMed + LLM experiment to advance h114 "
            "on the HD Research Hub Jetson Orin pipeline?"
        ),
    },
]


def run_experiment():
    results = []
    print(f"\n{'='*65}")
    print(f"Experiment #53: Calpain Inhibition — mHTT Cleavage Axis in HD")
    print(f"Hypothesis: {HYPOTHESIS_ID} | Drug: {DRUG[:80]}...")
    print(f"{'='*65}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"\n--- {q['id']} ---")
        print(q["question"][:120] + "...")

        prompt = f"""Hypothesis h114: {DRUG}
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
