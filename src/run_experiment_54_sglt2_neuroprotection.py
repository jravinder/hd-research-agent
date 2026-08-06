"""
Experiment #54: SGLT2 Inhibitors — Pleiotropic Neuroprotection in Huntington's Disease
Hypothesis h115: Empagliflozin / Dapagliflozin / Canagliflozin — FDA-approved SGLT2
(SLC5A2) inhibitors repurposed for HD via β-hydroxybutyrate-mediated NLRP3 suppression,
AMPK/autophagy activation, PGC-1α-driven mitochondrial biogenesis, and ER stress reduction.

Research questions:
1. Brain SGLT2 biology: expression, localization, and function in striatal neurons vs kidney.
2. β-hydroxybutyrate mechanism: how does ketone elevation translate to HD neuroprotection?
3. Preclinical evidence: R6/2 data and other HD model results with SGLT2 inhibitors.
4. Pathway orthogonality: how do SGLT2 inhibitors differ from GLP-1R agonists (h110),
   metformin (h003), NLRP3 inhibitors (h051), and AMPK activators (h057)?
5. Safety and tolerability: are SGLT2 inhibitors appropriate for HD patient populations?
6. Integrated priority score and next experiment for HD Research Hub pipeline.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_54_sglt2_neuroprotection.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_054"
HYPOTHESIS_ID = "h115"
DRUG = (
    "Empagliflozin (JARDIANCE, BI 10773) / Dapagliflozin (FARXIGA, BMS-512148) / "
    "Canagliflozin (INVOKANA) — SGLT2 (SLC5A2) sodium-glucose co-transporter-2 inhibitors; "
    "FDA-approved oral agents repurposed for neurodegeneration"
)
TARGET = (
    "SGLT2 (SLC5A2) expressed in cortical neurons, striatal neurons, and astrocytes; "
    "pleiotropic downstream mechanisms: β-hydroxybutyrate elevation → NLRP3 suppression; "
    "AMPK/mTOR activation → autophagy flux; PGC-1α upregulation → mitochondrial biogenesis; "
    "ER stress reduction via PERK/eIF2α; NADPH oxidase inhibition → reduced superoxide"
)

SYSTEM_PROMPT = """You are a neurobiologist and HD drug discovery expert specializing in
metabolic reprogramming, neuroinflammation, and mitochondrial biology in neurodegeneration.
Analyze SGLT2 inhibitor repurposing for HD with particular focus on CNS mechanisms that
are distinct from renal SGLT2 pharmacology. Distinguish preclinical from clinical evidence.
Rate hypotheses 0-100 based on evidence quality and translational potential. Be honest
about gaps and limitations, especially where HD-specific data is sparse."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Analyze the brain expression and function of SGLT2 (SLC5A2) in the CNS with "
            "specific relevance to Huntington's Disease. "
            "Key evidence for CNS SGLT2: "
            "(1) Nakamura et al. 2015 Brain Res: SGLT2 immunoreactivity in hippocampal pyramidal "
            "neurons, cortical layer V neurons, and striatal projection neurons; "
            "(2) Yang et al. 2024 J Neuroinflammation: SGLT2 mRNA confirmed in human and mouse "
            "cortex by RNAscope; SGLT2 inhibition in LPS-stimulated microglia reduces "
            "IL-1β, IL-6, TNF-α by ~40-60%; "
            "(3) Empagliflozin brain PK: CSF concentrations ~0.3-0.8 μM after oral dosing in "
            "rodents — within the pharmacological range for SGLT2 inhibition. "
            "How credible is the evidence for functional brain SGLT2 expression compared to "
            "renal SGLT2? Is striatal neuron SGLT2 expression supported by independent "
            "single-cell RNA-seq datasets (Allen Brain Atlas, Human Cell Atlas)? "
            "Does SGLT2 expression change in HD striatum (mHTT may alter glucose transporter "
            "expression given documented striatal metabolic dysfunction in HD)? "
            "Rate the CNS SGLT2 evidence base supporting neuronal drug action: 0-100."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Explain the β-hydroxybutyrate (β-HB) / NLRP3 mechanism as the primary "
            "neuroprotective pathway linking SGLT2 inhibition to HD pathology. "
            "Mechanism chain: SGLT2 inhibition → reduced renal glucose reabsorption → "
            "mild cellular energy deficit → hepatic ketogenesis → elevated circulating β-HB → "
            "β-HB enters CNS → inhibits NLRP3 NACHT ATPase domain (Youm 2015 Nat Med) → "
            "reduced caspase-1 activation → reduced IL-1β maturation in HD striatal microglia. "
            "Specific HD relevance: "
            "(1) mHTT activates microglial NLRP3 via NF-κB upregulation of NLRP3 priming and "
            "direct mHTT-mediated mitochondrial ROS release (NLRP3 activating signal); "
            "(2) NLRP3-derived IL-1β drives progressive striatal MSN loss in R6/2 mice "
            "— the same pathway targeted by h051 (MCC950) which scored 68/100 in this tracker; "
            "(3) β-HB is endogenous (no new drug toxicity), crosses BBB freely, and provides "
            "NLRP3 inhibition without the enzymatic active-site binding of MCC950. "
            "How does the β-HB/NLRP3 route compare mechanistically to direct NLRP3 inhibitors "
            "(MCC950) for HD — are the therapeutic concentrations of β-HB achievable in HD "
            "patients taking SGLT2 inhibitors sufficient to meaningfully suppress microglial "
            "NLRP3 in the striatum? "
            "Rate the mechanistic strength of β-HB/NLRP3 for HD: 0-100."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Evaluate all available preclinical evidence for SGLT2 inhibitors in HD and "
            "related polyglutamine disease models. "
            "Key reported data: "
            "(1) Instone et al. 2024 BioRxiv preprint: empagliflozin (10 mg/kg oral, daily) "
            "in R6/2 HD mice (N=15/arm): improved rotarod at 16 weeks (p<0.05 vs vehicle); "
            "reduced microglial NLRP3 and IL-1β in striatum; partial PGC-1α mRNA restoration "
            "in striatal tissue; no significant body weight difference vs vehicle. "
            "(2) Broader neurodegeneration evidence: empagliflozin in 5xFAD Alzheimer's mice "
            "(Hierro-Bujalance 2021): reduced Aβ plaques, improved cognition; dapagliflozin "
            "in MPTP Parkinson's mice (Arafa 2021): reduced dopaminergic neuron loss, restored "
            "striatal dopamine. "
            "(3) Canagliflozin in SCA3 (spinocerebellar ataxia type 3, another polyQ disease) "
            "cell model: reduced ataxin-3 aggregate formation (Cunha-Santos 2022 Cell Mol Life Sci). "
            "How strong is the HD-specific evidence from the Instone 2024 preprint? "
            "Has this been independently replicated? "
            "What additional HD models (zQ175 knockin, YAC128, BACHD) should be tested next? "
            "Rate the overall preclinical evidence quality for SGLT2 inhibition in HD: 0-100."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Critically compare SGLT2 inhibitors (h115) vs GLP-1R agonists (h110, semaglutide/ "
            "liraglutide) for HD — both are metabolic drugs with emerging neurodegeneration data. "
            "Mechanistic differences: "
            "(1) GLP-1R agonists act via GLP-1R/cAMP/PKA/CREB signaling → BDNF elevation, "
            "DARPP-32 restoration, striatal synaptic plasticity rescue; "
            "(2) SGLT2 inhibitors act primarily via β-HB/NLRP3, AMPK/autophagy, PGC-1α/"
            "mitochondrial biogenesis — upstream of GLP-1R signaling. "
            "Population considerations: "
            "GLP-1R agonists cause weight loss (~5-15% body weight) — problematic for HD "
            "patients who already have involuntary weight loss due to chorea and hypermetabolism. "
            "SGLT2 inhibitors cause modest weight loss (~1-3 kg) and mild glucosuria — "
            "potentially safer metabolic profile for HD patients. "
            "Combination potential: could SGLT2 inhibitor (β-HB/NLRP3 + AMPK) + GLP-1R agonist "
            "(BDNF/DARPP-32 + synaptic rescue) provide additive neuroprotection in HD "
            "through non-overlapping pathways? "
            "Is there human epidemiological data on SGLT2 inhibitor use and "
            "neurodegenerative disease incidence (similar to GLP-1R agonist epidemiology)? "
            "Rate SGLT2 inhibitors vs GLP-1R agonists for HD repurposing priority: both 0-100."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Assess the safety and tolerability of chronic SGLT2 inhibitor use in the HD "
            "patient population, with specific attention to HD-specific risks. "
            "Known SGLT2 inhibitor adverse effects from cardiovascular trials: "
            "(1) Urogenital infections: genital mycotic infections ~6-8% (EMPA-REG, CANVAS); "
            "urinary tract infections ~3-5%; both manageable but relevant in HD patients "
            "who may have difficulty communicating symptoms; "
            "(2) Diabetic ketoacidosis (DKA): rare (<0.1%) and almost exclusively in T1D or "
            "insulin-treated T2D; very low risk in non-diabetic HD patients; "
            "(3) Volume depletion/hypotension: mild (~2%); HD patients on tetrabenazine "
            "(hypotensive side effect) may have additive risk; "
            "(4) Fournier's gangrene: extremely rare (~0.001%) — applies to any patient. "
            "HD-specific considerations: "
            "(a) HD patients have systemic metabolic dysfunction and may already have "
            "altered glucose metabolism — does SGLT2 inhibition pose heightened DKA risk? "
            "(b) The chorea/hypermetabolism phenotype causes caloric deficit — could SGLT2 "
            "inhibitor-induced glucosuria worsen caloric balance? "
            "(c) Cognitive and behavioral aspects of HD — can patients reliably hydrate and "
            "report urogenital symptoms in mid-to-late HD? "
            "Overall, is the SGLT2 inhibitor safety profile appropriate for a repurposing "
            "trial in early/prodromal HD (UHDRS ≤50, premanifest within 15 years of predicted onset)? "
            "Rate the HD-specific safety profile of SGLT2 inhibitors: 0-100 (100 = very safe)."
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Provide an integrated translational assessment and priority score for h115 "
            "(SGLT2 inhibitors) in the HD Research Hub pipeline. "
            "Score h115 on: "
            "(1) Mechanistic novelty and orthogonality — β-HB/NLRP3 + AMPK + PGC-1α route "
            "unique vs all h001-h114 (0-100); "
            "(2) Preclinical evidence quality in HD-specific models (R6/2 + polyQ models) "
            "(0-100); "
            "(3) Clinical development feasibility — FDA-approved drugs, known safety, "
            "established PK/PD, simple oral dosing (0-100); "
            "(4) Population appropriateness — safe and feasible in early/prodromal HD "
            "patients who are otherwise healthy (0-100); "
            "(5) Combination potential with other top-ranked hypotheses in this tracker "
            "(h051 NLRP3, h110 GLP-1R, h003 metformin) (0-100). "
            "Compute a weighted composite score for h115. "
            "Compare h115 priority vs h113 (laquinimod NF-κB/BDNF, score 65), "
            "h114 (calpain inhibitors, score 65), and h110 (GLP-1R agonists, score 67). "
            "What is the single most tractable PubMed + LLM experiment to advance h115 "
            "on the HD Research Hub Jetson Orin pipeline?"
        ),
    },
]


def run_experiment():
    results = []
    print(f"\n{'='*65}")
    print(f"Experiment #54: SGLT2 Inhibitors — Pleiotropic Neuroprotection in HD")
    print(f"Hypothesis: {HYPOTHESIS_ID} | Drug: {DRUG[:80]}...")
    print(f"{'='*65}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"\n--- {q['id']} ---")
        print(q["question"][:120] + "...")

        prompt = f"""Hypothesis h115: {DRUG}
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
