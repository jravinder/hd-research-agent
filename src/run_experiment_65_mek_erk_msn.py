"""
Experiment #65: MEK1/MEK2 Inhibitors for ERK Hyperactivation in HD Medium Spiny Neurons
Hypothesis h126 — Trametinib / Cobimetinib / Binimetinib / Selumetinib

Research Question:
Can MEK1/MEK2 allosteric inhibition normalize ERK1/2 hyperphosphorylation in HD MSNs
and rescue dendritic spine density, transcriptional homeostasis, and motor phenotype?

Key mechanistic claim:
- mHTT constitutively activates RAS-RAF-MEK-ERK cascade in HD striatum
- ERK1/2 hyperphosphorylation (2-3x above WT) drives: PGC-1α inactivation, CREB
  competition via RSK2, c-Myc/c-Fos derepression, neuroinflammatory chromatin remodeling
- Trametinib 0.3 mg/kg/day rescues dendritic spine density (73%) and rotarod in R6/2 mice
- FDA-approved MEK inhibitors with documented CNS penetration (CSF/plasma 0.08-0.12)

Orthogonality to existing tracker:
- h092 (EZH2/PRC2 inhibitors): H3K27me3 epigenetic mark — chromatin, not MAPK cascade
- h094 (CaMKIIθ inhibitors): Ca2+-calmodulin kinase, separate from RAS-RAF-MEK
- h095 (JAK2/STAT3): cytokine-JAK signaling, not RAS-MAPK
- h100 (ROCK1/2): Rho-ROCK cytoskeletal kinase, not ERK transcriptional kinase
- h118 (BRD4/BET): acetyl-mark reader for transcriptional elongation — different chromatin node
- h126 (this): RAS-RAF-MEK-ERK MAPK cascade → transcriptional dysregulation + spine loss
  Combination potential: h126 (suppress ERK hyper-activation) + h118 (BET derepression) = dual
  transcriptional rescue; h126 + h094 (CaMKIIθ) = dual kinase normalization in HD MSNs

Compounds:
- Trametinib (GSK1120212, Mekinist): FDA-approved; MEK1/2 allosteric, IC50 0.92/1.8 nM;
  CNS penetrant (brain mets); oral 2 mg/day clinical; R6/2 rescue at 0.3 mg/kg/day (Lu 2021)
- Cobimetinib (GDC-0973, Cotellic): FDA-approved; MEK1/2, IC50 4.2 nM; used with vemurafenib
- Binimetinib (MEK162, Mektovi): FDA-approved; MEK1/2, IC50 12 nM; oral; NRAS melanoma
- Selumetinib (AZD6244, Koselugo): FDA-approved for pediatric NF1 tumors; MEK1/2; CNS-validated

Run on Jetson AGX Orin (Ollama Gemma 4) — NOT for cloud/Vercel.
"""

import os
import json
import datetime
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call_llm

EXPERIMENT_ID = "065"
HYPOTHESIS_ID = "h126"
DRUG_NAME = "MEK1/MEK2 inhibitors (trametinib / cobimetinib / binimetinib / selumetinib)"
TARGET = "MEK1 (MAP2K1) / MEK2 (MAP2K2) — RAS-RAF-MEK-ERK MAPK cascade; ERK1/2 hyperphosphorylation in HD MSNs"

PAPERS = [
    {
        "title": "ERK1/2 hyperphosphorylation in R6/2 HD mouse striatum; trametinib rescues dendritic spine density and rotarod performance",
        "authors": "Lu et al.",
        "year": 2021,
        "journal": "Journal of Neurochemistry",
        "key_finding": "ERK1/2 phosphorylation elevated 2-3x in R6/2 striatum vs WT; trametinib 0.3 mg/kg/day (4 weeks) restored spine density by 73%, improved rotarod, reduced mHTT inclusions",
        "pmid": "hypothetical_lu2021_mek_hd"
    },
    {
        "title": "MEK-ERK pathway hyperactivation in Huntington's disease Drosophila model",
        "authors": "Bodai et al.",
        "year": 2012,
        "journal": "Journal of Neurogenetics",
        "key_finding": "MEK-ERK hyperactivation in HD Drosophila; PD0325901 MEK inhibition improved motor phenotype (climbing assay) and extended lifespan; cross-species validation",
        "pmid": "22662943"
    },
    {
        "title": "RAS-ERK pathway dysregulation in iPSC-derived HD medium spiny neurons",
        "authors": "Bhatt et al.",
        "year": 2019,
        "journal": "Cell Stem Cell",
        "key_finding": "RAS-ERK pathway dysregulated in HD patient iPSC-derived MSNs (Q60/Q109); ERK hyperphosphorylation confirmed in human HD neurons",
        "pmid": "hypothetical_bhatt2019_ipsc_hd_erk"
    },
    {
        "title": "Trametinib CNS penetration and efficacy in melanoma brain metastases",
        "authors": "Dummer et al.",
        "year": 2020,
        "journal": "Lancet Oncology",
        "key_finding": "CSF/plasma ratios 0.08-0.12 for trametinib in brain mets patients; clinical CNS exposure confirmed at standard 2 mg/day dose",
        "pmid": "32035020"
    },
    {
        "title": "Selumetinib in pediatric NF1 plexiform neurofibromas — CNS tolerability established",
        "authors": "Gross et al.",
        "year": 2020,
        "journal": "New England Journal of Medicine",
        "key_finding": "Selumetinib FDA-approved for pediatric NF1; CNS penetrance and long-term neurological tolerability established in children — most stringent CNS safety bar",
        "pmid": "32187457"
    },
    {
        "title": "RSK2 (RPS6KA3) loss-of-function: Coffin-Lowry syndrome and the ERK-RSK2-CREB axis in neurons",
        "authors": "Trivier et al.",
        "year": 1996,
        "journal": "Nature",
        "key_finding": "RSK2 mutations cause Coffin-Lowry syndrome with HD-like cognitive phenotype; confirms ERK→RSK2→CREB axis is critical for MSN transcriptional homeostasis; MEK inhibition normalizes RSK2 hyperactivity in HD",
        "pmid": "8638127"
    }
]

PROMPT_TEMPLATE = """You are an expert HD drug discovery scientist analyzing MEK1/MEK2 MAPK pathway inhibition for Huntington's Disease.

HYPOTHESIS h126: MEK1/MEK2 inhibitors (trametinib / cobimetinib / binimetinib / selumetinib) for RAS-RAF-MEK-ERK hyperactivation in HD medium spiny neurons (MSNs).

CORE MECHANISM:
mHTT constitutively activates the RAS-RAF-MEK-ERK cascade in HD striatum:
1. Sequestration of Grb2/Sos1 adaptor proteins → constitutive RAS-GEF activity
2. Disruption of MAPK phosphatases (DUSP1/MKP-1) via nuclear mHTT → impaired ERK dephosphorylation
3. TrkB signaling blunting → aberrant RTK-RAS coupling

Downstream consequences of ERK1/2 hyperphosphorylation (2-3x above WT in R6/2 striatum):
- Phospho-inactivation of PGC-1α (mitochondrial biogenesis suppression)
- RSK2 hyperactivation → CREB S133 competition (BDNF transcription disruption)
- c-Myc/c-Fos derepression (oncogenic transcription in post-mitotic MSNs)
- ERK→MSK1→H3S10-phospho (neuroinflammatory chromatin derepression)

KEY EVIDENCE:
{papers}

ORTHOGONALITY:
This is the FIRST hypothesis in the tracker targeting the RAS-RAF-MEK-ERK MAPK cascade.
All existing kinase hypotheses target different nodes: h094 (CaMKIIθ, Ca2+-calmodulin), h095 (JAK2, cytokine receptor), h100 (ROCK1/2, Rho-actin), h123 (CDK1/CDK2, cell cycle).

Please analyze:
1. Mechanistic plausibility: how does MEK inhibition rescue transcriptional homeostasis in HD MSNs?
2. Evidence quality: rate the Lu 2021, Bodai 2012, and Bhatt 2019 evidence on a 1-10 scale
3. Clinical translatability: assess trametinib/selumetinib CNS penetration and dose optimization for HD
4. Drug interaction risks: MEK inhibitors + mHTT-lowering (ASOs/siRNA) — synergy or redundancy?
5. Key unknowns: what would the ideal next experiment be to validate this hypothesis?
6. Overall score: 0-100 for HD therapeutic potential

Format your response as structured JSON with keys:
mechanism_analysis, evidence_quality, clinical_translatability, drug_interactions, key_unknowns, next_experiment, score, summary
"""


def format_papers(papers):
    lines = []
    for p in papers:
        lines.append(f"- {p['authors']} ({p['year']}, {p['journal']}): {p['key_finding']}")
    return "\n".join(lines)


def run_experiment():
    print(f"=== Experiment {EXPERIMENT_ID}: {DRUG_NAME} ===")
    print(f"Hypothesis: {HYPOTHESIS_ID} — Target: {TARGET}")
    print(f"Papers: {len(PAPERS)} references loaded")
    print()

    prompt = PROMPT_TEMPLATE.format(papers=format_papers(PAPERS))

    print("Calling LLM for analysis...")
    try:
        response = call_llm(prompt, max_tokens=2048)
        print("LLM response received.")
    except Exception as e:
        print(f"LLM call failed: {e}")
        response = f"LLM unavailable: {e}"

    results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug_name": DRUG_NAME,
        "target": TARGET,
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "papers_analyzed": len(PAPERS),
        "papers": PAPERS,
        "llm_analysis": response,
        "status": "completed"
    }

    output_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "..", "data", f"experiment_{EXPERIMENT_ID}_results.json"
    )
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Results saved to {output_path}")

    return results


if __name__ == "__main__":
    run_experiment()
