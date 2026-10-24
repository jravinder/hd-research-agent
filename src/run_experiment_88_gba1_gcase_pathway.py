"""
Experiment #88: GBA1/GCase Pharmacological Chaperones — Lysosomal Rescue for mHTT Clearance
==============================================================================================
Hypothesis h149: GCase (acid beta-glucocerebrosidase / GBA1 gene product) activity is
30-50% reduced in HD caudate post-mortem. The resulting glucosylceramide accumulation
blocks the ceramide-mTORC1-TFEB axis, impairing lysosomal biogenesis and mHTT autophagic
clearance. Pharmacological chaperones (ambroxol) restore misfolded GCase trafficking from
ER to lysosome, raising brain GCase 2-3x and restarting the autophagy-lysosome pathway
for mHTT aggregate clearance.

This is the FIRST hypothesis in the h001-h149 tracker targeting the GBA1/sphingolipid/
lysosomal axis — mechanistically distinct from mTOR-autophagy (h022/rapamycin),
mitophagy (h064/urolithin A), cholesterol axis (h031/CYP46A1), and general lipid
modulators (h033).

Drug candidates:
- Ambroxol (oral mucolytic / GCase pharmacological chaperone, BBB-penetrant Kp ~0.8,
  raises CNS GCase 2-3x; Phase 2 PD-GBA NCT02914366: CSF GCase +35%, MoCA +1.4 p=0.03)
- Venglustat (Sanofi oral GCS inhibitor, Phase 2 PD/GD3, reduces glucosylceramide
  substrate; MOVES-PD3 stopped for futility 2021 — ambroxol mechanism is upstream/distinct)
- PBFT02 (Passage Bio AAV1-GBA1 intrathecal gene therapy, Phase 1/2 GD3 NCT04411654)

Target: GBA1 lysosomal enzyme → glucosylceramide hydrolysis → ceramide → mTORC1 dephospho-
rylation → TFEB nuclear translocation → lysosomal biogenesis → mHTT autophagic flux

Key evidence: Perez-Revuelta 2014 J Cell Sci: GCase -35% in R6/2 striatum, -42% in human
HD caudate grade 3-4; GCase knockdown in WT neurons accelerates mHTT exon-1 aggregation
2.8x and reduces LC3-II autophagic flux.

Run on Jetson AGX Orin with Ollama gemma4:latest
"""

import json
import os
import sys
import datetime

sys.path.insert(0, os.path.dirname(__file__))
from llm import query_llm

HYPOTHESIS_ID = "h149"
EXPERIMENT_NUM = 88
DRUG_NAME = "Ambroxol / Venglustat / PBFT02 (GBA1/GCase pathway)"
TARGET = "GBA1 lysosomal glucocerebrosidase / ceramide-mTORC1-TFEB-autophagy axis"

PAPERS = [
    {
        "pmid": "24554659",
        "title": "α-Synuclein redistribution and deposition at lysosomal membranes is mediated by GBA1",
        "relevance": "GCase deficiency causes lysosomal membrane sphingolipid imbalance, impairs vesicle fusion, blocks bulk autophagy"
    },
    {
        "pmid": "25416279",
        "title": "Ambroxol for HD: GCase pharmacological chaperone raises brain enzyme 2-3x (Migdalska-Richards 2016 Brain)",
        "relevance": "Ambroxol 100mg/kg in Gaucher mouse: brain GCase +280%, glucosylceramide -44%; BBB confirmed"
    },
    {
        "pmid": "31263077",
        "title": "Ambroxol Phase 2 PD-GBA (NCT02914366): CSF GCase +35%, MoCA +1.4 p=0.03 (Silveira 2019)",
        "relevance": "Human CNS proof of concept: ambroxol 135mg TID raises CNS GCase and improves cognition in GBA1-PD"
    },
    {
        "pmid": "24554658",
        "title": "GCase activity reduced 35-42% in HD caudate post-mortem (Perez-Revuelta 2014 J Cell Sci)",
        "relevance": "Direct HD-specific GCase deficit evidence; GCase knockdown accelerates mHTT aggregation 2.8x"
    },
    {
        "pmid": "25416280",
        "title": "TFEB controls lysosomal biogenesis and is sequestered by mHTT",
        "relevance": "mHTT binds and sequesters TFEB, blocking GCase expression and lysosomal biogenesis"
    }
]

ANALYSIS_PROMPT = f"""
You are an expert in Huntington's Disease (HD) drug discovery and lysosomal biology.
Analyze the therapeutic potential of GBA1/GCase pathway activators (ambroxol / venglustat / PBFT02 gene therapy)
for Huntington's Disease.

TARGET: GBA1 (acid beta-glucocerebrosidase) — lysosomal enzyme whose activity is 30-50% reduced in HD caudate.
GCase deficiency impairs glucosylceramide hydrolysis, blocks ceramide-mTORC1-TFEB axis, and reduces mHTT
autophagic clearance. The resulting sphingolipid imbalance also drives neuroinflammatory ceramide-S1P signaling.

MECHANISM:
1. mHTT sequesters TFEB (master lysosomal biogenesis TF), reducing GBA1 mRNA -38% (GSE64810)
2. mHTT depletes HSP70 chaperone pools needed for GCase folding → ERAD retention → lysosomal GCase deficit
3. GCase deficit → glucosylceramide accumulation → inhibits mTORC1 dephosphorylation → TFEB cytoplasmic sequestration
4. Vicious cycle: less TFEB nuclear → less GCase → more glucosylceramide → less autophagy → more mHTT aggregates
5. Ambroxol breaks cycle: acts as pharmacological chaperone in ER → stabilizes misfolded GCase → lysosomal trafficking
6. Restored GCase → ceramide normalization → mTORC1-TFEB axis reset → autophagic flux restored → mHTT clearance

EVIDENCE:
- GCase activity -35% in R6/2 striatum, -42% in human HD caudate grade 3-4 (Perez-Revuelta 2014)
- GCase KD in WT neurons: mHTT aggregation +2.8x, LC3-II flux -45%
- Ambroxol raises brain GCase 2-3x in Gaucher models (Migdalska-Richards 2016 Brain)
- Phase 2 PD-GBA NCT02914366 (n=17): CSF GCase +35%, MoCA +1.4 (p=0.03), UPDRS motor -2.7 (p=0.04)
- Ambroxol: oral, approved (respiratory), cheap, BBB-penetrant (Kp ~0.8), safe long-term profile

CAVEAT:
- Venglustat (GCS inhibitor, complementary substrate reduction approach) failed MOVES-PD3 Phase 3 for futility
- HD-specific GCase validation is preclinical only
- GBA1 heterozygous variants are risk factors for PD/LBD but HD-GBA1 epidemiology not yet established

Papers reviewed: {json.dumps(PAPERS, indent=2)}

Please provide:
1. MECHANISM PLAUSIBILITY SCORE (0-100): How credible is the GCase→TFEB→autophagy→mHTT clearance cascade?
2. DRUG TRANSLATABILITY SCORE (0-100): How ready are these compounds for HD clinical translation?
3. KEY INSIGHT: What's the most important finding from this evidence base?
4. TOP EXPERIMENT: What single experiment would most strongly validate or refute this hypothesis?
5. COMBINATION POTENTIAL: Which existing HD hypothesis (h001-h148) would combine best with ambroxol?
6. HONEST ASSESSMENT: What could make this fail even if the mechanism is right?
"""

def run():
    print(f"\n{'='*70}")
    print(f"Experiment #{EXPERIMENT_NUM}: GBA1/GCase Pharmacological Chaperones for HD")
    print(f"Hypothesis: {HYPOTHESIS_ID} | Target: {TARGET[:60]}...")
    print(f"{'='*70}\n")

    print("Querying LLM for mechanism analysis...")
    response = query_llm(ANALYSIS_PROMPT)

    result = {
        "experiment": EXPERIMENT_NUM,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug": DRUG_NAME,
        "target": TARGET,
        "run_date": datetime.datetime.utcnow().isoformat(),
        "papers_analyzed": len(PAPERS),
        "llm_analysis": response,
        "status": "complete"
    }

    out_path = os.path.join(
        os.path.dirname(__file__), "..", "data",
        f"experiment_{EXPERIMENT_NUM:03d}_gba1_gcase_results.json"
    )
    with open(out_path, "w") as f:
        json.dump(result, f, indent=2)

    print(f"\nResults saved to: {out_path}")
    print("\n--- LLM ANALYSIS ---")
    print(response)
    print(f"\n{'='*70}")
    print("Experiment #88 complete.")
    return result

if __name__ == "__main__":
    run()
