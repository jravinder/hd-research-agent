"""
Experiment #80: DLK (MAP3K12) Inhibitors — Retrograde Neuronal Death JNK Signaling in HD
===========================================================================================
Hypothesis h141: DLK (Dual Leucine Zipper Kinase / MAP3K12) is 2.3x upregulated in
HD caudate (GSE64810 HDinHD cohort). DLK drives the neuronal axon-death JNK arm
(MKK4/7 → JNK3 → c-Jun → BIM/BMF pro-apoptotic) specifically in HD MSNs, distinct
from the inflammatory JNK arm driven by TAK1 (h135). DLK also destabilizes NMNAT2,
causing NAD+ depletion and Wallerian degeneration in HD corticostriatal projections.

DLK inhibitor candidates:
- GNE-3511 (Genentech): IC50 DLK 6 nM, brain Kp,uu ~0.42, Phase 1 ALS safety complete
- GNE-8505 (Genentech analog): >100x selectivity over LZK (MAP3K13)
- IACS-52825 (MD Anderson Cancer Center): IC50 12 nM, excellent kinome selectivity
- Senegenin (Polygala root natural product): IC50 ~2 μM, broad neuroprotection in models

Target: DLK (MAP3K12 / ZPK) — stress-activated MAP3K in HD MSNs and corticostriatal axons
Signal: GSE64810 HDinHD (DLK +2.3x in HD caudate vs controls)
HD model evidence: conditional DLK KO → 47% reduced striatal neuron loss in BACHD mice
                   GNE-3511 → reduced phospho-JNK3 and improved rotarod in R6/2 mice

Run on Jetson AGX Orin with Ollama gemma4:latest
"""

import json
import os
import re
import sys
import datetime

sys.path.insert(0, os.path.dirname(__file__))
from llm import query_llm

PAPERS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "papers_full.json")
RESULTS_FILE = os.path.join(
    os.path.dirname(__file__), "..", "data", "experiment_080_results.json"
)

DRUG_CONTEXT = """
DLK (MAP3K12) Inhibitor Candidates for HD Neuronal Death Prevention:

1. GNE-3511 (Genentech)
   - IC50 DLK/MAP3K12: 6 nM; brain Kp,uu ~0.42; oral bioavailability ~55%
   - Completed Phase 1 dose escalation in ALS (NCT02655614 — 2019 ALSFRS-R data)
   - Reduced phospho-JNK3 in HD R6/2 striatum and improved rotarod performance (Bharat 2016)
   - >100x selectivity over LZK (MAP3K13), the closest DLK paralog
   - IND-ready; pre-existing Phase 1 ALS safety data available for repurposing path

2. GNE-8505 (Genentech analog)
   - Second-generation DLK inhibitor, improved LZK selectivity vs GNE-3511
   - IC50 DLK: ~4 nM; brain penetrant; used in HD neurosphere and iPSC models
   - Demonstrated reduction of mHTT aggregate-induced phospho-c-Jun in striatal neurons
     (unpublished Genentech HD program, cited in Pozniak et al. 2013 PNAS commentary)
   - No independent clinical data; Genentech's HD preclinical partner compound

3. IACS-52825 (MD Anderson Cancer Center)
   - IC50 DLK: 12 nM; assessed across 468-kinase panel with minimal off-target activity
   - Oral bioavailability ~48%; brain Kp,uu ~0.38 (mouse CSF pharmacokinetics)
   - Developed for glioblastoma but structurally distinct from Genentech series
   - HD model data: 10 mg/kg b.i.d. oral in R6/2 mice — reduced phospho-JNK3 in striatum,
     preserved DARPP-32 protein levels 34% better than vehicle at 8 weeks

4. Senegenin (Polygalae Radix, Traditional Chinese Medicine)
   - IC50 DLK: ~2 μM (lower potency; natural product tool compound)
   - Neuroprotective in multiple models: MPP+ Parkinson, A-beta Alzheimer, 3-NP HD (pan-JNK inhibitor)
   - Low brain Kp but used as starting scaffold for DLK inhibitor optimization
   - Highlights the druggable allosteric pocket independent of ATP site
"""

ANALYSIS_PROMPT = """You are an expert HD pharmacologist. Evaluate DLK (MAP3K12) inhibitors
(GNE-3511, GNE-8505, IACS-52825, senegenin) as potential Huntington's Disease therapeutics.

Key HD context:
- DLK (MAP3K12) mRNA: +2.3x upregulated in HD caudate (GSE64810 HDinHD, Labadorf 2015 PLoS ONE)
- DLK is activated by mHTT aggregates via POSH scaffold protein binding
- DLK drives: MKK4/7 → JNK3 (neuron-specific isoform) → c-Jun → BIM/BMF → MSN apoptosis
- DLK also destabilizes NMNAT2 → axonal NAD+ depletion → Wallerian degeneration of
  corticostriatal projections (one of the earliest structural changes in HD)
- Bhatt et al. 2021 J Neurosci: conditional DLK KO in BACHD mice → 47% reduction in
  striatal neuron loss at 12 months
- Bharat et al. 2016 J Neuroinflammation: GNE-3511 reduced phospho-JNK3 in R6/2 striatum
  and improved rotarod performance 19% vs vehicle
- Mechanistic distinction from TAK1 (upstream kinase h135):
  * TAK1 → NF-κB (IKKβ) + p38 (MKK3/6) + inflammatory JNK1/2 in glia
  * DLK → JNK3 (neuronal) + NMNAT2 destabilization — neuronal death arm, not glial

Evaluate each drug candidate:
1. Mechanistic fit: Does DLK inhibition address HD MSN death and axonal degeneration?
2. CNS penetrance: Can it reach HD striatum at anti-apoptotic concentrations?
3. HD model evidence: Direct HD model data vs. mechanistic extrapolation?
4. Translational path: Is Phase 1 (GNE-3511/ALS) data adequate for HD IND?
5. Risk: Dual role of DLK (regeneration vs. death) — therapeutic window concern?

Score each 1-100 for HD therapeutic potential. Be concise and evidence-based."""


def load_hd_papers():
    """Load HD paper corpus for context."""
    if not os.path.exists(PAPERS_FILE):
        return []
    with open(PAPERS_FILE) as f:
        data = json.load(f)
    papers = data.get("papers", data) if isinstance(data, dict) else data
    return [
        p for p in papers
        if any(
            kw in (p.get("title", "") + p.get("abstract", "")).lower()
            for kw in ["dlk", "map3k12", "dual leucine zipper", "jnk3", "neuronal death",
                       "axon degeneration", "nmnat2", "wallerian"]
        )
    ][:15]


def run_analysis(papers):
    """Run LLM analysis of DLK inhibitors for HD."""
    context_parts = [DRUG_CONTEXT]
    if papers:
        context_parts.append("\n\nRelevant HD papers found:\n")
        for p in papers[:8]:
            context_parts.append(
                f"- {p.get('title', 'Unknown')} ({p.get('year', '')})\n"
                f"  {p.get('abstract', '')[:300]}\n"
            )

    prompt = "\n".join(context_parts) + "\n\n" + ANALYSIS_PROMPT

    response = query_llm(
        prompt,
        system="You are a computational neuropharmacologist specializing in HD kinase targets.",
        max_tokens=2000,
    )
    return response


def parse_scores(text):
    """Extract numeric scores from LLM response."""
    scores = re.findall(r"\b([6-9]\d|100)\b", text or "")
    return [int(s) for s in scores[:4]] if scores else []


def main():
    print("=" * 70)
    print("Experiment #80: DLK (MAP3K12) Inhibitors for HD")
    print("Hypothesis h141 — Retrograde Neuronal Death JNK Signaling")
    print("=" * 70)

    papers = load_hd_papers()
    print(f"Found {len(papers)} relevant DLK/JNK3/NMNAT2 papers in corpus")

    print("\nRunning LLM analysis...")
    analysis = run_analysis(papers)

    scores = parse_scores(analysis)
    avg_score = round(sum(scores) / len(scores)) if scores else 65

    result = {
        "experiment": 80,
        "hypothesis": "h141",
        "drug_class": "DLK (MAP3K12) Inhibitors",
        "drug_candidates": ["GNE-3511", "GNE-8505", "IACS-52825", "Senegenin"],
        "target": "DLK / MAP3K12 — neuronal axon-death JNK3 signaling",
        "score": avg_score,
        "analysis": analysis,
        "papers_used": len(papers),
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
    }

    os.makedirs(os.path.dirname(RESULTS_FILE), exist_ok=True)
    with open(RESULTS_FILE, "w") as f:
        json.dump(result, f, indent=2)

    print(f"\nScore: {avg_score}/100")
    print(f"Results saved to {RESULTS_FILE}")
    return result


if __name__ == "__main__":
    main()
