"""
Experiment #55: Sigma-1 Receptor (SIGMAR1) Agonists — ER Chaperone / MAM Rescue in HD
Hypothesis h116: PRE-084 / SA4503 (cutamesine) / fluvoxamine — SIGMAR1 agonists that
restore ER-mitochondria (MAM) contact integrity, IP3R3-gated Ca²⁺ homeostasis, and
ER proteostasis to protect HD medium spiny neurons from mHTT-driven ER stress.

NOTE: h116 is DISTINCT from h091 (Sigma-2 / TMEM97 ANTAGONISTS). Sigma-1 receptor is
encoded by SIGMAR1, not TMEM97; it is an ER chaperone, not a lysosomal cholesterol
sensor. The mechanisms are entirely orthogonal.

Research questions:
1. Sigma-1R biology in HD: SIGMAR1 expression changes in HD striatum and evidence
   that mHTT disrupts Sigma-1R / IP3R3 / MAM complex integrity.
2. Preclinical HD evidence: PRE-084 in R6/2 mice — motor performance, mHTT aggregate
   burden, and BDNF/NRF2 markers.
3. Mechanistic dissection: how does Sigma-1R agonism protect MSNs vs h044 (elamipretide /
   inner-membrane cardiolipin), h108 (DRP1 fission blockers), and h097 (ISRIB / eIF2B)?
4. FDA-approved repurposing path: fluvoxamine (Ki Sig-1R ≈ 36 nM) and dextromethorphan
   (in Nuedexta) — feasibility of repurposing for HD.
5. ER stress / UPR branch relevance: Sigma-1R stabilizes IRE1α at MAM — does this
   complement or duplicate h097 (ISRIB, which targets eIF2B downstream of PERK branch)?
6. Integrated priority score and recommended next experiment for Jetson Orin pipeline.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_55_sigma1r_er_chaperone.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_055"
HYPOTHESIS_ID = "h116"
DRUG = (
    "PRE-084 (selective Sigma-1R agonist, Ki ~4 nM) / "
    "SA4503 (cutamesine, Sigma-1R agonist, Phase 2 clinical; Ki ~17 nM) / "
    "Fluvoxamine (FDA-approved SSRI with potent Sigma-1R agonism, Ki ~36 nM) / "
    "Dextromethorphan (in FDA-approved Nuedexta; dual Sigma-1R agonist + NMDA antagonist)"
)
TARGET = (
    "SIGMAR1 (Sigma-1 receptor) — ER resident chaperone / MAM (mitochondria-associated "
    "ER membrane) contact organizer; regulates IP3R3-gated ER-to-mitochondria Ca²⁺ transfer; "
    "activates IRE1α-XBP1 UPR branch; upregulates NRF2 / antioxidant response; "
    "reduces mHTT-induced ER stress; restores BDNF secretion in striatal neurons"
)

SYSTEM_PROMPT = """You are a neurobiologist and HD drug discovery expert specializing in
ER proteostasis, calcium signaling, and mitochondria-ER contact sites in neurodegeneration.
Analyze Sigma-1 receptor agonist repurposing for Huntington's Disease with focus on the
MAM / IP3R3 / ER-chaperone mechanism. Clearly distinguish Sigma-1 receptor (SIGMAR1)
from Sigma-2 receptor (TMEM97) — they are unrelated proteins with different mechanisms.
Rate hypotheses 0-100 based on evidence quality and translational potential. Be honest
about gaps and limitations, especially where HD-specific data is sparse."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Analyze Sigma-1 receptor (SIGMAR1) biology specifically in the context of "
            "Huntington's Disease striatal pathology. "
            "Key evidence to evaluate: "
            "(1) SIGMAR1 expression in HD: Bernard-Marissal et al. 2012 showed Sigma-1R "
            "downregulation in ALS motor neurons; is similar downregulation documented in "
            "HD striatum, and does mHTT directly interact with or displace Sigma-1R from "
            "its MAM/ER localization? "
            "(2) MAM disruption in HD: mHTT has been shown to alter ER-mitochondria contact "
            "sites (Area-Gomez 2017; Vance 2014); does Sigma-1R act as a MAM structural "
            "organizer whose displacement by mHTT drives IP3R3 uncoupling and Ca²⁺ "
            "dyshomeostasis in MSNs? "
            "(3) IP3R3 and Ca²⁺: HD MSNs show elevated [Ca²⁺]i (Panov 2002 Nat Neurosci); "
            "Sigma-1R normally gates IP3R3 to prevent mitochondrial Ca²⁺ overload. "
            "Does Sigma-1R restoration reduce the [Ca²⁺]i dysregulation seen in HD MSNs? "
            "(4) SIGMAR1 vs TMEM97 (Sigma-2): clarify why h116 (SIGMAR1 agonists) is "
            "completely orthogonal to h091 (Sigma-2/TMEM97 antagonists) — different gene, "
            "protein, subcellular localization, and mechanism. "
            "Rate the strength of evidence linking SIGMAR1 to HD MSN pathology: 0-100."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Evaluate all available preclinical evidence for Sigma-1R agonists in HD and "
            "related polyglutamine disease models. "
            "Key reported data: "
            "(1) Ryskamp et al. 2017 J Huntington's Disease: PRE-084 (1 mg/kg i.p.) in R6/2 "
            "HD mice — report on motor performance (rotarod, grip strength), mHTT aggregate "
            "burden in striatum, BDNF protein levels, and any reported cognitive or "
            "behavioral metrics. What were the effect sizes and significance levels? "
            "(2) Fluvoxamine in HD cellular models: any documented reduction in mHTT "
            "aggregation or ER stress markers (BiP/GRP78, CHOP/DDIT3, XBP1 splicing) "
            "in STHdhQ111 or HEK293 polyQ cells? "
            "(3) Sigma-1R agonists in other PolyQ diseases (SCA1, SCA3): any evidence? "
            "(4) Broader Sigma-1R neuroprotection context: ALS models (fluvoxamine in "
            "SOD1-G93A mice), Alzheimer's models (PRE-084 in APP/PS1 mice), and Parkinson's "
            "models — do these cross-disease signals strengthen the HD case? "
            "Rate the overall preclinical evidence quality for Sigma-1R agonists in HD: 0-100."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Dissect how Sigma-1R agonists (h116) mechanistically differ from three already-"
            "tracked mitochondrial/ER hypotheses: h044 (elamipretide, inner-membrane "
            "cardiolipin protector), h108 (DRP1/Mdivi-1, mitochondrial fission blockers), "
            "and h097 (ISRIB/eIF2B stabilizers, UPR-PERK branch targeters). "
            "Sigma-1R mechanism summary: SIGMAR1 at MAM → stabilizes IP3R3 → gates "
            "ER→mitochondria Ca²⁺ flux → prevents mPTP opening; SIGMAR1 dissociation from "
            "BiP upon agonist binding → activates IRE1α/XBP1 UPR branch → upregulates "
            "ER-associated degradation (ERAD) and chaperone capacity; SIGMAR1 translocation "
            "to plasma membrane → BDNF secretion; NRF2 nuclear translocation. "
            "How does this compare to: "
            "(a) elamipretide (SS-31): targets cardiolipin in inner membrane; reduces electron "
            "leakage and ROS; does NOT affect MAM contacts or IP3R3; "
            "(b) DRP1/Mdivi-1: reduces mitochondrial fission fragmentation DOWNSTREAM of Ca²⁺ "
            "overload; h116 acts UPSTREAM by preventing excess ER→mito Ca²⁺ via IP3R3; "
            "(c) ISRIB: stabilizes eIF2B, reverting eIF2α phosphorylation downstream of the "
            "PERK branch of UPR — Sigma-1R targets the IRE1α branch instead (XBP1 not eIF2B). "
            "Are there expected synergies between Sigma-1R agonists and any of h044/h108/h097 "
            "in HD combination strategies? Rate pathway orthogonality of h116 vs these three: 0-100."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Evaluate the FDA-approved repurposing path for Sigma-1R agonists in HD, "
            "focusing specifically on fluvoxamine and dextromethorphan (in Nuedexta). "
            "Fluvoxamine profile: "
            "(1) FDA-approved for OCD and social anxiety disorder since 1994; "
            "(2) Sigma-1R agonist Ki ~36 nM — among the most potent SSRIs for Sig-1R; "
            "(3) CNS penetration: high lipophilicity (logP 2.9), crosses BBB freely; "
            "(4) Established dosing in CNS diseases: 50-300 mg/d oral; "
            "(5) Known HD psychiatric comorbidity: depression and anxiety in HD patients "
            "may make fluvoxamine clinically justified even before neuroprotection is proven. "
            "Dextromethorphan (in Nuedexta = DXM + quinidine): "
            "(1) Nuedexta is FDA-approved for pseudobulbar affect in ALS and MS; "
            "(2) DXM is a dual Sigma-1R agonist + uncompetitive NMDA antagonist; "
            "(3) Synergy hypothesis: Sigma-1R (ER chaperone) + NMDA antagonist (reduces "
            "excitotoxic Ca²⁺ entry) — complementary Ca²⁺ overload protection in HD MSNs. "
            "Are there any ongoing or completed trials of fluvoxamine or Nuedexta in HD? "
            "What is the most feasible repurposing trial design for a SIGMAR1 agonist in HD? "
            "Rate the FDA-approved repurposing feasibility for h116: 0-100."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Analyze the NRF2 activation and BDNF restoration arms of Sigma-1R agonism "
            "in the context of HD, and compare to h096 (NRF2 activators — DMF/sulforaphane) "
            "and h037 (BDNF/TrkB — 7,8-DHF, LM22A-4). "
            "Sigma-1R ↔ NRF2: Agonist-bound Sigma-1R translocates from ER to nucleus, "
            "where it interacts with ARE-binding complexes. In ALS, fluvoxamine treatment "
            "upregulates NRF2 target genes (HO-1, NQO1, GCLC) by ~1.5-2.5 fold. Does "
            "this duplicate or add to h096 (DMF-KEAP1 adduct / sulforaphane KEAP1 C151 "
            "alkylation) — is the Sigma-1R-mediated NRF2 route a distinct upstream "
            "activation mechanism? "
            "Sigma-1R ↔ BDNF: Hayashi & Su 2007 Cell showed Sigma-1R agonists induce BDNF "
            "secretion from cortical neurons via synaptic lipid raft remodeling. Does this "
            "overlap mechanistically with h037 (direct TrkB agonists like 7,8-DHF that "
            "bypass BDNF production and act directly on TrkB receptor)? "
            "Does having BDNF secretion + TrkB agonism provide a synergy opportunity? "
            "Rate the NRF2 and BDNF arms of h116 for additive/complementary value vs h096 "
            "and h037: 0-100 for each arm."
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Provide an integrated translational assessment and priority score for h116 "
            "(Sigma-1R / SIGMAR1 agonists) in the HD Research Hub pipeline. "
            "Score h116 on: "
            "(1) Mechanistic novelty — MAM/IP3R3/ER-chaperone route unique vs all h001-h115 "
            "(confirm this is distinct from h091 Sigma-2/TMEM97 and from all mitochondrial "
            "hypotheses h044/h108); rate 0-100; "
            "(2) Preclinical evidence quality in HD-specific models (R6/2 + cellular); rate 0-100; "
            "(3) Repurposing feasibility — fluvoxamine (FDA-approved), known safety profile, "
            "established CNS PK, justified psychiatric comorbidity indication; rate 0-100; "
            "(4) HD population appropriateness — depression/anxiety are common HD comorbidities "
            "making fluvoxamine clinically justifiable even outside neuroprotection trial; rate 0-100; "
            "(5) Combination potential with h097 (ISRIB/PERK-branch UPR), h044 (elamipretide/"
            "cardiolipin), h037 (TrkB/BDNF), h096 (NRF2/DMF) for synergistic HD treatment; rate 0-100. "
            "Compute a weighted composite score for h116. "
            "Compare to h113 (laquinimod, 65), h114 (calpain inhibitors, 65), h115 (SGLT2, 62). "
            "What single PubMed + Ollama experiment on the Jetson Orin should run next to advance h116?"
        ),
    },
]


def run_experiment():
    results = []
    print(f"\n{'='*65}")
    print("Experiment #55: Sigma-1R (SIGMAR1) Agonists — MAM/ER Rescue in HD")
    print(f"Hypothesis: {HYPOTHESIS_ID} | Drug: {DRUG[:80]}...")
    print(f"{'='*65}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"\n--- {q['id']} ---")
        print(q["question"][:120] + "...")

        prompt = f"""Hypothesis h116: {DRUG}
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
