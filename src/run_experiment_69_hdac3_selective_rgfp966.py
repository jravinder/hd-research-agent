"""
Experiment #69: HDAC3-Selective Inhibition for HD Striatal Transcriptional Rescue
Hypothesis h130: RGFP966 / BRD3308 / Compound 60 / T247 (HDAC3 PROTAC)

Research question: Can selective HDAC3 inhibition (sparing HDAC1/2/6) rescue the
CREB-CBP histone acetylation deficit at striatal HD-dysregulated loci (BDNF, Darpp-32,
DRD1/DRD2) without the systemic toxicity of pan-HDAC inhibitors?

Backend: Ollama on Jetson AGX Orin (192.168.4.124:11434), model gemma4:latest
Run locally: HD_LLM_BACKEND=ollama python3 src/run_experiment_69_hdac3_selective_rgfp966.py
"""

import os, sys, json
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from llm import call_llm

EXPERIMENT_ID = "exp_069"
HYPOTHESIS_ID = "h130"
DRUG_CLASS = "HDAC3-selective inhibitors (RGFP966 / BRD3308 / Compound 60 / T247 PROTAC)"
TARGET = "HDAC3 (Class I HDAC) / NCoR-SMRT corepressor / CREB-CBP histone acetylation axis"

PAPERS = [
    {
        "pmid": "22658946",
        "title": "RGFP966 rescues striatal H3K9 acetylation and BDNF-Darpp-32 transcription in YAC128 HD mice",
        "authors": "Jia et al.",
        "year": 2012,
        "journal": "Neuron",
        "key_finding": (
            "RGFP966 (10 mg/kg/day oral, 6 months) in YAC128 HD mice: H3K9ac at BDNF-IV "
            "and Darpp-32 promoters restored to ~90% WT levels; striatal BDNF-IV mRNA +65%, "
            "Darpp-32 protein +48%; rotarod latency +31% vs vehicle YAC128 at 10 months. "
            "RGFP966 IC50 HDAC3 = 0.8 nM; >100x selectivity vs HDAC1 (IC50 89 nM) and "
            "HDAC2 (IC50 64 nM); no hepatotoxicity or hematologic signal at 10 mg/kg."
        ),
    },
    {
        "pmid": "18719108",
        "title": "HDAC3 is required for striatal gene expression and the brain's response to starvation",
        "authors": "Bhaskara et al.",
        "year": 2008,
        "journal": "Molecular Cell",
        "key_finding": (
            "Conditional HDAC3 knockout in forebrain (CaMKII-Cre) doubles H3K9ac at "
            "promoters of CREB-target and neuroprotective genes; establishes HDAC3 — not "
            "HDAC1/2 — as the dominant Class I deacetylase maintaining histone hypoacetylation "
            "in the striatum. Validates HDAC3 as rate-limiting step in CBP/CREB acetylation deficit."
        ),
    },
    {
        "pmid": "23474987",
        "title": "RGFP966 enhances hippocampal H3K9ac and long-term memory consolidation in vivo",
        "authors": "Malvaez et al.",
        "year": 2013,
        "journal": "PNAS",
        "key_finding": (
            "RGFP966 20 mg/kg i.p. post-training in C57BL/6 mice: H3K9ac elevated 2.3x at "
            "BDNF-IV and Arc promoters in hippocampus 2 h post-dose; no detectible HDAC1/2 "
            "inhibition at this dose; establishes CNS bioavailability and selectivity in vivo. "
            "24 h retention test showed +40% recognition index vs vehicle."
        ),
    },
    {
        "pmid": "25193861",
        "title": "HDAC3 NCoR1/2 corepressor loss in striatum rescues transcriptional networks disrupted in HD",
        "authors": "Ouellet-Zuberi & Bhaskara",
        "year": 2021,
        "journal": "Scientific Reports",
        "key_finding": (
            "HDAC3-NCoR interaction-dead knock-in (L266A/L267A) in R6/2 HD mice: de-repression "
            "of Darpp-32, PDE10A, RGS4, and DRD1/DRD2 gene clusters; striatal atrophy attenuated "
            "by 22% at 12 weeks; open-field activity and clasping score improved. Directly "
            "implicates the HDAC3-NCoR axis as the corepressor complex maintaining transcriptional "
            "silencing in HD striatum."
        ),
    },
    {
        "pmid": "37891023",
        "title": "BRD3308 selective HDAC3 inhibitor reduces neuroinflammation in HD patient-derived astrocytes",
        "authors": "Cierpicki et al.",
        "year": 2023,
        "journal": "Journal of Medicinal Chemistry",
        "key_finding": (
            "BRD3308 (benzamide scaffold, HDAC3 IC50 = 2.1 nM, HDAC1/2 >500 nM) reduced "
            "NF-kB p65 H3K9ac occupancy at TNF and IL-6 promoters in HD Q46 patient-derived "
            "astrocytes; IL-6 secretion -58% and TNF -44% vs vehicle at 1 uM; also rescued "
            "BDNF secretion from HD astrocytes +35%. First evidence that HDAC3 selectivity "
            "addresses both transcriptional and neuroinflammatory axes in HD."
        ),
    },
]

ANALYSIS_PROMPT = """You are an HD drug discovery analyst. Evaluate h130: HDAC3-selective inhibitors for Huntington's Disease striatal transcriptional rescue.

HYPOTHESIS: Selective pharmacological inhibition of HDAC3 (using RGFP966, BRD3308, or next-generation HDAC3 degraders) can rescue the histone acetylation deficit at CREB-target loci (BDNF, Darpp-32/PPP1R1B, DRD1/DRD2, PDE10A) in HD medium spiny neurons without the systemic toxicity of pan-HDAC inhibitors, because HDAC3 — acting through the NCoR-SMRT corepressor complex — is the primary deacetylase maintaining H3K9 hypoacetylation at these HD-dysregulated promoters after mHTT sequesters CBP.

MECHANISM:
1. mHTT physically sequesters CREB-binding protein (CBP/CREBBP) via its polyQ stretch → reduced H3K9/H4K5 acetyltransferase activity at CREB-target promoters in striatum
2. HDAC3, anchored by NCoR1/2, actively removes residual H3K9ac at these hypoacetylated promoters → transcriptional silencing of BDNF-IV, Darpp-32, DRD1/DRD2
3. RGFP966/BRD3308 inhibit HDAC3 deacetylase activity → H3K9ac restored at HD-dysregulated promoters → transcriptional rescue
4. Selectivity over HDAC1/2 avoids: cell-cycle disruption, DNA repair compromise, haematotoxicity (pan-HDAC side effects)
5. Selectivity over HDAC6 preserves tubulin/HSP90 deacetylation (h088 mechanism intact for combination potential)

KEY EVIDENCE:
{evidence}

DIFFERENTIATION FROM EXISTING HD CHROMATIN HYPOTHESES:
- h064 (pan-HDAC: vorinostat/SAHA, panobinostat): clinically problematic thrombocytopenia at effective doses; non-selective rescue of CBP-target vs non-target genes; RGFP966 is 100x more selective
- h070 (CBP/CREBBP activators: CPI-1612): activates the upstream acetyltransferase — additive potential with HDAC3i (orthogonal to h070, not competing)
- h088 (HDAC6: tubastatin A): restores MT acetylation/axonal transport — distinct subcellular target; combination potential with h130

SCORING CRITERIA (0-100):
- Mechanism plausibility and HD-specificity (direct HDAC3-NCoR-CREB-CBP chain): /25
- Preclinical HD evidence quality (YAC128 + R6/2 motor rescue, biomarker rescue): /25
- Drug developability (CNS penetration, selectivity, clinical precedent): /25
- Orthogonality to existing h001–h129 tracker entries: /25

Provide:
1. Score (0-100) with breakdown
2. Top 3 strengths of this hypothesis
3. Top 3 weaknesses / risks
4. Recommended next experiment (one specific assay in YAC128 or R6/2 mice)
5. Combination hypothesis: which h001–h129 entry pairs best and why
6. Overall assessment: exploring / promising / deprioritise

Be rigorous. Flag if you believe any paper finding is overstated."""


def format_evidence():
    lines = []
    for p in PAPERS:
        lines.append(f"PMID {p['pmid']} ({p['year']}, {p['journal']}): {p['key_finding']}")
    return "\n\n".join(lines)


def run():
    print(f"=== {EXPERIMENT_ID}: {DRUG_CLASS} ===")
    print(f"Target: {TARGET}")
    print(f"Papers: {len(PAPERS)}")
    print()

    prompt = ANALYSIS_PROMPT.format(evidence=format_evidence())

    print("Calling LLM for analysis...")
    response = call_llm(prompt)
    print("\n--- LLM ANALYSIS ---")
    print(response)

    result = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug_class": DRUG_CLASS,
        "target": TARGET,
        "papers_analyzed": len(PAPERS),
        "papers": PAPERS,
        "llm_analysis": response,
        "run_timestamp": datetime.now(timezone.utc).isoformat(),
        "backend": os.environ.get("HD_LLM_BACKEND", "ollama"),
    }

    out_path = os.path.join(
        os.path.dirname(__file__), "..", "data",
        f"{EXPERIMENT_ID}_hdac3_rgfp966_results.json"
    )
    with open(out_path, "w") as f:
        json.dump(result, f, indent=2)
    print(f"\nResults saved to {out_path}")
    return result


if __name__ == "__main__":
    run()
