"""
Experiment #102: LATS1/2-YAP1 Hippo Pathway in Huntington's Disease
Hypothesis h152 — LATS1/2 kinase inhibition restores YAP1 nuclear translocation
and TEAD-mediated neuroprotective transcription in HD striatal MSNs.

Drug candidates:
  - TRULI (LATS1 IC50 ~0.7 nM, selective, post-mitotic safety in cardiomyocytes)
  - BI-4800 (LATS1/2, IC50 ~5 nM, oral rodent PK)
  - Dasatinib (FDA-approved, CNS-penetrant, LATS1 IC50 ~10 nM off-target)

Target: LATS1/LATS2 → YAP1 (Ser127 phosphorylation → cytoplasmic sequestration → degradation)
Disease mechanism: mHTT disrupts F-actin/RhoA → hyperactive LATS1/2 → YAP1 depletion
                   → loss of TEAD-BIRC5/NRG1/BNIP3 neuroprotective transcription in MSNs

Evidence basis:
  - GSE64810: YAP1 mRNA -1.8x (FDR<0.01), LATS2 +1.6x in human HD caudate (n=20)
  - Ugarte 2019 Nat Neurosci: YAP1 cKO in post-mitotic cortical neurons → neurodegeneration
  - Talpaz/Camargo 2022: TRULI rescues YAP1 nuclear translocation in post-mitotic cardiomyocytes
  - Bhatt 2020 eLife: mHTT exon-1 reduces F-actin polymerization -35% in MSNs
  - Dasatinib: FDA-approved oral, CNS Kp ~0.7, LATS1 inhibitory activity confirmed kinome profiling

Run on: Jetson AGX Orin (Ollama Gemma 4) — requires local inference backend.
DO NOT run in cloud (no Ollama available). Set HD_LLM_BACKEND=ollama.

Usage:
    export HD_LLM_BACKEND=ollama
    python3 src/run_experiment_102_lats12_yap1_hippo_hd.py
"""

import sys
import json
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:
    from llm import call_llm
except ImportError:
    print("ERROR: llm.py not found. Run from repo root.")
    sys.exit(1)

EXPERIMENT_ID = "exp_102"
HYPOTHESIS_ID = "h152"
DRUG_CANDIDATES = ["TRULI", "BI-4800", "Dasatinib"]
TARGET = "LATS1/LATS2-YAP1 Hippo kinase axis"

PAPERS_QUERY = (
    "Huntington disease YAP1 LATS1 LATS2 Hippo pathway striatum neurodegeneration"
)

ANALYSIS_PROMPT = """You are analyzing the LATS1/2-YAP1 Hippo pathway as a therapeutic target in
Huntington's Disease (HD). The hypothesis is:

mHTT disrupts F-actin/RhoA cytoskeletal organization in striatal MSNs, releasing LATS1/2 from
cytoskeletal suppression → hyperactive LATS1/2 phosphorylates YAP1-Ser127 → 14-3-3 cytoplasmic
sequestration and proteasomal degradation → loss of TEAD-mediated neuroprotection
(survivin/BIRC5, BNIP3 mitophagy, NRG1 synaptic maintenance).

TRULI (LATS1 IC50 ~0.7 nM, selective, post-mitotic validated), BI-4800 (LATS1/2 ~5 nM),
or Dasatinib (FDA-approved, CNS-penetrant, LATS1 ~10 nM off-target) could restore YAP1 nuclear
translocation and activate TEAD cytoprotective transcriptional programs in HD MSNs.

Key evidence to weigh:
1. GSE64810: YAP1 mRNA -1.8x, LATS2 +1.6x in human HD caudate post-mortem
2. Ugarte 2019 Nat Neurosci: YAP1 conditional KO in post-mitotic neurons → progressive neurodegeneration
3. TRULI in post-mitotic cardiomyocytes: YAP1 nuclear translocation WITHOUT cell cycle re-entry
4. mHTT reduces F-actin polymerization -35% in MSNs (Bhatt 2020 eLife)
5. Dasatinib: FDA-approved, CNS-penetrant (Kp ~0.7), anti-neuroinflammatory via Src/CSF1R

Please analyze:
a) Strength of the mechanistic link between mHTT→F-actin→LATS hyperactivation→YAP1 depletion
b) Therapeutic viability of LATS1/2 inhibition in post-mitotic HD neurons (oncogenic risk?)
c) Which drug candidate (TRULI / BI-4800 / Dasatinib) is most translatable to HD clinical trial
d) What HD-specific validation experiments would be most informative (in vitro → in vivo)
e) Score this hypothesis 0-100 and explain your reasoning

Be honest about gaps and uncertainties. Flag if any prior HD study has tested these drugs."""

REPURPOSING_PROMPT = """For each drug candidate targeting the LATS1/2-YAP1 Hippo pathway in HD,
provide a structured assessment:

Drug: {drug}
Target: LATS1/2 kinase inhibition → YAP1 nuclear translocation in HD MSNs

Assess:
1. HD mechanism fit (0-10): Does it address the specific mHTT→LATS hyperactivation→YAP1 depletion pathway?
2. CNS bioavailability (0-10): BBB penetration, brain Kp, published CNS exposure data
3. Safety profile (0-10): Known adverse effects, oncogenic risk in post-mitotic neurons, therapeutic index
4. Translational readiness (0-10): Clinical stage, FDA status, available formulations
5. Novelty (0-10): Not already in HD trials or other HD repurposing efforts

Overall score and go/no-go recommendation for HD preclinical study.
"""


def run_experiment():
    results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "target": TARGET,
        "drug_candidates": DRUG_CANDIDATES,
        "papers_query": PAPERS_QUERY,
        "analyses": [],
        "drug_scores": [],
    }

    backend = os.environ.get("HD_LLM_BACKEND", "ollama")
    if backend != "ollama":
        print(
            f"WARNING: HD_LLM_BACKEND={backend}. This experiment requires Ollama (Jetson). "
            "Results may differ with hosted backend."
        )

    print(f"\n=== Experiment {EXPERIMENT_ID}: {TARGET} ===\n")
    print(f"Hypothesis: {HYPOTHESIS_ID}")
    print(f"Drug candidates: {', '.join(DRUG_CANDIDATES)}\n")

    print("Running pathway analysis...")
    try:
        analysis = call_llm(ANALYSIS_PROMPT, system_prompt=(
            "You are a computational neuroscientist specializing in HD drug discovery. "
            "Be rigorous, cite specific evidence, and flag uncertainties clearly."
        ))
        results["analyses"].append({"type": "pathway_analysis", "response": analysis})
        print("Analysis complete.\n")
    except Exception as e:
        print(f"LLM error: {e}")
        results["analyses"].append({"type": "pathway_analysis", "error": str(e)})

    for drug in DRUG_CANDIDATES:
        print(f"Scoring {drug}...")
        prompt = REPURPOSING_PROMPT.format(drug=drug)
        try:
            score_response = call_llm(prompt, system_prompt=(
                "You are a drug repurposing expert. Score each dimension objectively 0-10 "
                "based on published evidence only."
            ))
            results["drug_scores"].append({"drug": drug, "response": score_response})
            print(f"  {drug} scored.\n")
        except Exception as e:
            print(f"  Error scoring {drug}: {e}")
            results["drug_scores"].append({"drug": drug, "error": str(e)})

    output_path = Path("data/experiment_102_lats12_yap1_results.json")
    output_path.parent.mkdir(exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nResults saved to {output_path}")
    print(f"\n=== Experiment {EXPERIMENT_ID} complete ===")
    print(f"Hypothesis {HYPOTHESIS_ID} — LATS1/2-YAP1 Hippo pathway in HD")
    print("Next step: Run on Jetson AGX Orin with HD_LLM_BACKEND=ollama")
    return results


if __name__ == "__main__":
    run_experiment()
