"""
Experiment #50: TREM2 Microglial Agonist Antibodies for HD
Hypothesis h111: AL002c / 4D9 anti-TREM2 mAbs — TREM2 agonism to restore neuroprotective
microglial phagocytosis and clear mHTT aggregates in HD striatum

Research questions:
1. What is the TREM2/DAP12/SYK signaling mechanism and how does it apply to mHTT clearance?
2. What does the HD scRNAseq evidence (Bhambri 2023) reveal about TREM2 in HD microglia?
3. How does AL002c Phase 2 INVOKE-2 (Alzheimer) inform repurposing for HD?
4. Can TREM2 agonism safely restore microglial phagocytosis without excessive synaptic pruning?
5. What is the mAb CNS delivery challenge and how can it be addressed for HD?
6. Integrated translational probability and recommended next experiment for HD Research Hub.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_50_trem2_microglial_agonism.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_050"
HYPOTHESIS_ID = "h111"
DRUG = "AL002c (Alector/AbbVie) / 4D9 anti-TREM2 mAb (Chen 2023) — TREM2 microglial agonist antibodies"
TARGET = "TREM2 (Triggering Receptor Expressed on Myeloid cells 2) / DAP12 → SYK/BTK → PI3K/Akt → enhanced microglial phagocytosis of mHTT aggregates"

SYSTEM_PROMPT = """You are a computational neuroscientist and HD drug discovery researcher.
Analyze Huntington's Disease drug candidates rigorously. Be honest about evidence strength,
distinguish preclinical from clinical data, and flag speculative claims. When you don't know,
say so. Rate hypotheses 0-100 based on evidence quality and translational potential."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Explain the TREM2/DAP12 signaling pathway and its role in microglial phagocytosis of "
            "protein aggregates. TREM2 is a C-type lectin-like receptor that, upon ligand binding "
            "(phospholipids, apolipoprotein E, polyanions on damaged cells), recruits DAP12 "
            "(TYROBP) → SYK/ZAP70 → PI3K/Akt → mTOR → enhanced lysosomal biogenesis and "
            "phagocytic cup formation. How well does mHTT — specifically the polyQ-expanded "
            "N-terminal exon1 fragment that forms aggregates in HD striatum — serve as a TREM2 "
            "ligand? Does the phosphatidylserine exposure on HD dying neurons activate TREM2? "
            "How does TREM2 signaling switch microglia from homeostatic to disease-associated "
            "microglial (DAM) state, and is the DAM state neuroprotective or harmful in HD? "
            "Rate the mechanistic plausibility of TREM2 agonism for mHTT clearance: 0-100."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Critically evaluate the Bhambri et al. 2023 (PMID 36563437) single-cell transcriptomic "
            "evidence for TREM2 dysregulation in HD. The study profiled caudate nucleus from manifest "
            "HD patients vs controls. Key reported finding: TREM2+ homeostatic microglial cluster is "
            "selectively depleted in HD, while surviving microglia upregulate pro-inflammatory "
            "CXCL10/CCL4 and downregulate DAM-associated TREM2/APOE/CSF1R/TYROBP. "
            "How robust is this finding — sample size, HD stage, technical confounds? "
            "Does TREM2 reduction precede or follow neurodegeneration (cause vs. consequence)? "
            "What does the TYROBP (DAP12) co-downregulation imply about pathway integrity? "
            "Can pharmacological TREM2 agonism restore the depleted microglial state, "
            "or is depletion irreversible in late HD? Rate the scRNAseq evidence as "
            "motivation for TREM2 agonist therapy in HD: 0-100."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Assess the AL002c Phase 2 INVOKE-2 trial (NCT04592341, n=265 Alzheimer disease, 2024) "
            "as a proof-of-concept for TREM2 agonist mAb repurposing to HD. "
            "Key findings: (a) CSF sTREM2 elevated dose-dependently — confirming CNS TREM2 "
            "engagement; (b) CSF p217+tau reduced vs placebo (downstream biomarker effect); "
            "(c) CSF mAb detected at ~0.3% serum concentration; (d) primary cognitive endpoint "
            "(CDR-SB) not met. "
            "What does the biomarker success + clinical failure tell us about TREM2 biology? "
            "Is HD a better indication than AD for TREM2 agonism — given that HD has clearer "
            "aggregate burden (mHTT) vs diffuse AD amyloid, and HD patients are younger with "
            "less comorbidity? What human safety signals emerged from INVOKE-2 relevant to HD? "
            "Rate the AD-to-HD translational confidence: 0-100."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Analyze the risk that TREM2 agonism might cause excessive synaptic pruning in HD, "
            "where corticostriatal synaptic density is already reduced. TREM2 on microglia "
            "cooperates with C1q/C3 complement-tagged synapses to promote pruning via CR3 "
            "(CD11b/CD18). In HD, early corticostriatal synapse loss precedes MSN death by years. "
            "Could TREM2 agonism accelerate synapse elimination in the HD striatum? "
            "Does the 4D9 mAb preclinical data (Chen 2023, PMID 36973386) show any synapse "
            "loss signal in P301S or 5xFAD mouse models? "
            "What molecular strategy could selectively enhance TREM2-mediated phagocytosis of "
            "mHTT aggregates while avoiding complement-mediated synaptic pruning — e.g., "
            "combining TREM2 agonism with C1q blockade (h039) or timing treatment to "
            "disease stages where MSNs are intact? Rate the synapse-pruning safety risk: 0-100 "
            "(100 = catastrophic risk, 0 = no risk)."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Evaluate the blood-brain barrier delivery challenge for anti-TREM2 monoclonal antibodies "
            "in HD. CNS mAb penetration is typically 0.1-0.3% of serum levels. At standard IV doses "
            "used for neurological mAbs (10-60 mg/kg q2-4w), what CNS concentrations would be "
            "achievable, and is this sufficient for TREM2 receptor occupancy on striatal microglia? "
            "How does TREM2 receptor density on microglia (estimated copies/cell from mass spec) "
            "affect the required CNS drug concentration? "
            "Compare delivery options: IV mAb vs intrathecal administration vs bispecific antibody "
            "with transferrin receptor 1 (TfR1) brain shuttle (Roche/Genentech technology) for "
            "enhanced CNS penetration. Which approach is most practical for HD clinical development "
            "given that HD patients tolerate lumbar punctures routinely for tominersen trials? "
            "Rate the CNS delivery feasibility for TREM2 agonist mAbs in HD: 0-100."
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Provide an integrated translational assessment of TREM2 agonist antibodies "
            "(AL002c / 4D9 class) for Huntington's Disease drug development. "
            "Score hypothesis h111 on: "
            "(1) mechanistic rationale strength (0-100), "
            "(2) HD-specific scRNAseq/transcriptomic evidence (0-100), "
            "(3) translational precedent from AL002c Alzheimer Phase 2 (0-100), "
            "(4) safety and CNS delivery feasibility (0-100), "
            "(5) differentiation from existing HD neuroinflammation pipeline (h039/h043/h051/h107) (0-100). "
            "Compute a single weighted composite score. "
            "What is the ONE most critical in vitro or preclinical experiment needed to advance "
            "TREM2 agonism from hypothesis to IND-enabling study for HD? "
            "Should the HD Research Hub prioritize this over h110 (GLP-1R) or h106 (PARP inhibitors)?"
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

        prompt = f"""Hypothesis h111: {DRUG}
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
