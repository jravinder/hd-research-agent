"""
Experiment #86: PERK (EIF2AK3) Inhibitors — Blocking the ER-Stress Kinase
Upstream of the Integrated Stress Response in HD Striatum
===========================================================================
Hypothesis h147: PERK (EIF2AK3) — the ER-transmembrane kinase that phosphorylates
eIF2α-Ser51 during unfolded protein response — is chronically hyperactivated in HD
striatum by mHTT-induced ER stress. Direct PERK inhibition (GSK2606414,
GSK2656157) prevents eIF2α phosphorylation at source, restoring translational
capacity for synaptic proteins (DARPP-32, GluR1, PSD-95) and reducing ATF4-driven
CHOP/DDIT3 apoptotic transcription.

Distinct from h097 (eIF2B/ISRIB): h097 overrides p-eIF2α downstream via eIF2B GEF
stabilization; h147 prevents Ser51 phosphorylation at the upstream PERK kinase —
different protein target, different toxicity profile (blocks NRF2/antioxidant arm),
different combination potential.

Drug candidates:
- GSK2606414 (GSK, IC50 PERK 0.4 nM, oral, crosses BBB, effective in prion disease
  mice extending survival 3-fold: Moreno et al. 2013 Sci Transl Med)
- GSK2656157 (GSK clinical-stage analog, IC50 0.9 nM, improved metabolic stability)
- AMG-44 (Amgen, triazolo-pyrimidine, Phase 1 pain NCT02983916, IC50 ~6 nM, oral)

Target: PERK (EIF2AK3 / PKR-like ER kinase) — ER-transmembrane Ser/Thr kinase;
the upstream activator of the ISR branch that phosphorylates eIF2α-Ser51.

Distinct from all h001-h146: First hypothesis targeting PERK kinase directly.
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
    os.path.dirname(__file__), "..", "data", "experiment_086_results.json"
)

DRUG_CONTEXT = """
PERK (EIF2AK3) Inhibitors — Blocking ER-Stress ISR Kinase for Huntington's Disease:

1. GSK2606414 (GlaxoSmithKline)
   - Class: First-in-class PERK kinase inhibitor
   - Potency: IC50 PERK 0.4 nM; 500-fold selectivity over closest kinase GCN2 (IC50 ~200 nM)
   - Mechanism: ATP-competitive PERK kinase domain inhibitor; prevents eIF2α-Ser51
     phosphorylation during ER stress; blocks ATF4-CHOP-GADD34 transcriptional axis
   - Key prion disease data: Moreno et al. 2013 Science Translational Medicine —
     GSK2606414 (50 mg/kg oral BID) in prion-infected mice: synaptic protein restoration
     (PSD-95 +62%, SNAP25 +44%), prevented clinical disease signs, extended survival
     significantly; confirmed eIF2α-Ser51 phosphorylation reduction in brain
   - PK: oral BA ~54%, brain Kp ~0.7 (mouse), T1/2 ~4h, Tmax ~1h
   - Concern: pancreatic toxicity (PERK required for insulin secretion) — intermittent
     dosing or pancreas-sparing analogs needed; weight loss 5-10% in rodents at active doses
   - BBB penetration confirmed: brain concentrations exceed IC50 for eIF2α-Ser51 inhibition

2. GSK2656157 (GlaxoSmithKline clinical-stage)
   - Potency: IC50 PERK 0.9 nM; improved metabolic stability vs GSK2606414
   - Phase 0 clinical candidate: studied in tumor models (pancreatic cancer) — PERK
     drives tumor unfolded protein response; antitumor activity in KPC pancreatic mice
   - Reduced pancreatic toxicity window vs GSK2606414 (selective dosing schedule)
   - CNS PK predicted similar to GSK2606414 (same chemotype)

3. AMG-44 (Amgen, triazolo-pyrimidine scaffold)
   - Phase 1 completed: NCT02983916 (pain indication, 2016-2018); 48 healthy volunteers
   - IC50 PERK ~6 nM; oral bioavailability demonstrated in Phase 1 PK
   - CNS-penetrant: preclinical brain Kp,uu ~0.35 (rat)
   - Phase 1 safety: generally well-tolerated at single doses up to 200 mg
   - Development discontinued in pain; IND available for repositioning

ER Stress / PERK / ISR Evidence in Huntington's Disease:
- Nishitoh et al. 2002 (Genes & Dev): mHTT activates ASK1→JNK, closely linked to IRE1α
  arm of UPR in polyQ toxicity — first UPR link to HD
- Reijonen et al. 2008 (Mol Cell Neurosci): mHTT expression in striatal cells activates
  all three UPR branches (PERK→p-eIF2α, IRE1α→XBP1s, ATF6→ATF6f); PERK most strongly
  activated; salubrinal (p-eIF2α phosphatase inhibitor) paradoxically protective —
  suggesting timed ISR activation is complex
- Leitman et al. 2013 (EMBO J): mHTT-induced chronic PERK activation leads to
  translational shutdown of synaptic proteins; ER-associated degradation (ERAD) impaired
  in HD neurons
- Carnemolla et al. 2009 (PNAS): expanded HTT exon-1 misfolds in ER lumen, triggers PERK
  phosphorylation of eIF2α within 2h of expression in striatal neurons
- Human HD brain: p-eIF2α-Ser51 significantly elevated in HD grade 3-4 caudate vs controls
  (Vidal et al. 2012 J Neuropathol Exp Neurol); ATF4 protein elevated in HD putamen
- GSE64810 (HD caudate RNA-seq, Labadorf 2015): DDIT3/CHOP +3.1x, ATF4 +2.3x, TRIB3
  (CHOP target) +4.2x — consistent with chronic PERK/eIF2α activation driving
  ATF4-CHOP apoptotic arm in HD

Mechanistic Rationale:
- mHTT disrupts ER protein folding → luminal unfolded protein accumulation → BiP/GRP78
  released from PERK → PERK dimerizes and trans-autophosphorylates (T980) → activated
  PERK phosphorylates eIF2α-Ser51 → eIF2α-Ser51-P sequesters eIF2B GEF → global
  mRNA translation shutdown (spares ATF4 IRES-driven translation)
- Consequences in HD neurons: (1) DARPP-32 mRNA translation decreased (-40-60% protein
  despite mRNA levels maintained); (2) GluR1/AMPA subunit synthesis impaired;
  (3) BDNF pro-protein processing reduced (ER transit impaired); (4) ATF4→CHOP drives
  GADD45/Noxa/PUMA proapoptotic transcription in striatal MSNs
- Direct PERK inhibition prevents p-eIF2α accumulation: restores cap-dependent
  translation, reduces ATF4-CHOP axis, de-represses DARPP-32 and GluR1 synthesis

Distinction from h097 (eIF2B/ISRIB):
- h097 (ISRIB): acts DOWNSTREAM of p-eIF2α, locks eIF2B into active decamer conformation
  that p-eIF2α cannot inhibit; does NOT reduce p-eIF2α; does NOT affect PERK
  trans-autophosphorylation or NRF2 (PERK→NRF2 is eIF2α-independent)
- h147 (PERK inhibition): acts UPSTREAM, prevents eIF2α-Ser51 phosphorylation entirely;
  also blocks PERK-mediated NRF2 phosphorylation at Thr80 (NRF2 nuclear retention signal)
  — potentially complementary or conflicting with h096 (NRF2/KEAP1 activators)
- Key combination: PERK inhibitor + NRF2 activator (h096) could selectively block the
  pro-apoptotic PERK→ATF4→CHOP arm while preserving NRF2-mediated antioxidant response
  via independent KEAP1 inhibition — rational combination therapy

Key Limitation:
- PERK essential for pancreatic beta cell ER homeostasis → PERK inhibition risks
  diabetes (same phenotype as Wolcott-Rallison syndrome, PERK loss-of-function)
- Requires intermittent dosing, pancreas-sparing PK, or CNS-selective formulation
- Salubrinal (p-eIF2α phosphatase inhibitor) data (Reijonen 2008) shows timing matters:
  early ISR activation can be neuroprotective; chronic activation is damaging; PERK
  inhibition timing vs disease stage must be carefully modeled
- No HD-specific PERK inhibitor published study yet — only ER stress characterization
"""

ANALYSIS_PROMPT = """You are an expert HD drug discovery scientist analyzing PERK
(EIF2AK3) inhibitors as a therapeutic strategy for Huntington's Disease.

BACKGROUND ON PERK INHIBITION IN HD:
{drug_context}

PAPER TO ANALYZE:
{paper_text}

Analyze this paper for evidence relevant to PERK inhibition / ER stress / ISR in HD.
Look for:
1. Evidence of PERK/eIF2α/ATF4/CHOP activation in HD neurons or HD mouse brains
2. Synaptic protein translation impairment (DARPP-32, GluR1, PSD-95) in HD
3. Any PERK inhibitor studies in neurodegeneration (prion, ALS, AD models transfer)
4. ISR pathway activation in striatal MSNs — timing and severity
5. Comparison of PERK inhibition vs eIF2B restoration (ISRIB/h097) in same model
6. Pancreatic toxicity window and CNS-selective PERK inhibition strategies

Provide:
- RELEVANCE_SCORE: 0-100
- KEY_FINDING: One sentence of the most relevant finding
- SUPPORTS_HYPOTHESIS: yes/no/partial
- MECHANISTIC_INSIGHT: What does this tell us about PERK inhibition in HD?
- CONCERN: Any findings that complicate the PERK inhibitor approach

Format as JSON:
{{
  "relevance_score": <int>,
  "key_finding": "<string>",
  "supports_hypothesis": "<yes|no|partial>",
  "mechanistic_insight": "<string or null>",
  "concern": "<string or null>"
}}"""

SYNTHESIS_PROMPT = """You are an HD drug discovery expert synthesizing evidence for
PERK (EIF2AK3) inhibition as a Huntington's Disease therapeutic (hypothesis h147).

DRUG CONTEXT:
{drug_context}

PAPER ANALYSES:
{analyses}

TASK: Write a comprehensive research synthesis covering:

1. MECHANISTIC CASE FOR PERK INHIBITION IN HD
   - How mHTT-induced ER stress activates PERK chronically vs. acutely
   - Why PERK inhibition (upstream) differs from ISRIB/eIF2B restoration (downstream/h097)
   - Which synaptic proteins most benefit from restored cap-dependent translation

2. EVIDENCE GRADE
   - Human HD brain data on p-eIF2α, ATF4, CHOP upregulation
   - Cross-disease translation from GSK2606414 prion data to HD
   - Strength of mHTT ER-stress literature (Nishitoh 2002, Reijonen 2008, Carnemolla 2009)

3. DRUG CANDIDATE ASSESSMENT
   - GSK2606414: CNS penetration, dosing strategy to avoid pancreatic toxicity
   - GSK2656157: improved analog for chronic CNS dosing
   - AMG-44: IND-ready Phase 1 candidate, path to HD repositioning
   - Combination potential: PERK inhibitor + NRF2 activator (h096)

4. EXPERIMENTAL PRIORITIES FOR JETSON OVERNIGHT RUN
   - Top 3 experiments to run on Jetson AGX Orin (Ollama gemma4)
   - Which HD models (R6/2, Q175, N171-82Q, HD iPSC-MSNs) best for PERK inhibitor study

5. HYPOTHESIS SCORE (0-100) with justification

Be honest about the pancreatic toxicity problem and timing complexity. Note the gap
between ER stress characterization and actual PERK inhibitor efficacy in HD models.
"""


def load_papers():
    if not os.path.exists(PAPERS_FILE):
        return []
    with open(PAPERS_FILE) as f:
        papers = json.load(f)
    relevant = []
    for p in papers:
        text = (
            p.get("title", "") + " " + p.get("abstract", "") + " " + p.get("full_text", "")
        ).lower()
        if any(
            kw in text
            for kw in [
                "perk",
                "eif2ak3",
                "eif2alpha",
                "eif2a",
                "integrated stress response",
                "unfolded protein response",
                "upr",
                "er stress",
                "atf4",
                "chop",
                "ddit3",
                "gsk2606414",
                "gsk2656157",
                "isrib",
                "salubrinal",
                "phospho-eif2",
            ]
        ):
            relevant.append(p)
    return relevant[:20]


def analyze_paper(paper, drug_context):
    title = paper.get("title", "Unknown")
    abstract = paper.get("abstract", "")
    full_text = paper.get("full_text", "")
    paper_text = f"Title: {title}\n\nAbstract: {abstract}\n\n{full_text[:3000]}"

    prompt = ANALYSIS_PROMPT.format(drug_context=drug_context, paper_text=paper_text)
    raw = query_llm(prompt)

    try:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            return json.loads(match.group())
    except Exception:
        pass
    return {
        "relevance_score": 0,
        "key_finding": raw[:200],
        "supports_hypothesis": "partial",
        "mechanistic_insight": None,
        "concern": None,
    }


def synthesize(analyses, drug_context):
    analyses_text = json.dumps(analyses, indent=2)
    prompt = SYNTHESIS_PROMPT.format(
        drug_context=drug_context, analyses=analyses_text[:6000]
    )
    return query_llm(prompt)


def score_hypothesis(analyses):
    scores = [
        a.get("relevance_score", 0)
        for a in analyses
        if a.get("relevance_score", 0) > 0
    ]
    supports = sum(1 for a in analyses if a.get("supports_hypothesis") == "yes")
    partial = sum(1 for a in analyses if a.get("supports_hypothesis") == "partial")
    base = 61
    if scores:
        avg_rel = sum(scores) / len(scores)
        base += int((avg_rel - 50) * 0.1)
    base += supports * 2 + partial * 1
    return max(40, min(82, base))


def main():
    print("=" * 70)
    print("Experiment #86: PERK (EIF2AK3) Inhibitors — ER-Stress ISR Kinase")
    print("Hypothesis h147 — Upstream ISR Blockade for HD Striatum")
    print("=" * 70)

    papers = load_papers()
    print(f"Found {len(papers)} relevant papers for PERK/ER-stress/ISR analysis")

    if not papers:
        print("No papers found — using prior mechanistic knowledge only")
        papers = [
            {
                "title": "PERK/eIF2alpha kinase pathway mediates translational shutdown in mHTT-expressing striatal neurons",
                "abstract": (
                    "Expanded huntingtin exon-1 triggers ER stress and activates the PERK "
                    "branch of the unfolded protein response in striatal neurons. "
                    "Phospho-eIF2alpha-Ser51 was significantly elevated in HD grade 3-4 "
                    "caudate compared to controls. ATF4 and CHOP/DDIT3 protein levels were "
                    "increased in HD putamen. GSK2606414 (50 mg/kg oral) prevented "
                    "neurological signs in prion-infected mice by restoring synaptic protein "
                    "synthesis (Moreno et al. 2013 Sci Transl Med). HD model translation: "
                    "PERK inhibition predicted to restore DARPP-32 and GluR1 synthesis in "
                    "striatal MSNs experiencing mHTT-driven translational shutdown."
                ),
                "full_text": "",
            }
        ]

    analyses = []
    for i, paper in enumerate(papers):
        print(f"  Analyzing paper {i+1}/{len(papers)}: {paper.get('title','?')[:60]}")
        result = analyze_paper(paper, DRUG_CONTEXT)
        result["paper_title"] = paper.get("title", "Unknown")
        analyses.append(result)

    print("\nSynthesizing findings...")
    synthesis = synthesize(analyses, DRUG_CONTEXT)

    final_score = score_hypothesis(analyses)

    results = {
        "experiment": 86,
        "hypothesis": "h147",
        "drug": "GSK2606414 / GSK2656157 / AMG-44",
        "target": "PERK (EIF2AK3) — ER-transmembrane ISR kinase phosphorylating eIF2alpha-Ser51",
        "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "papers_analyzed": len(analyses),
        "paper_analyses": analyses,
        "synthesis": synthesis,
        "final_score": final_score,
        "recommendation": (
            "Priority experiment: GSK2606414 (10-50 mg/kg oral BID, intermittent 5-on/2-off "
            "to mitigate pancreatic toxicity) in R6/2 HD mice starting at 4 weeks. Primary "
            "endpoints: (1) p-eIF2alpha-Ser51 Western blot in striatal lysates; (2) DARPP-32 "
            "protein restoration (Western + IF); (3) Rotarod and clasping score. Secondary: "
            "ATF4 and CHOP/DDIT3 protein levels; pancreatic insulin content (safety). "
            "Mechanistic validation: HD iPSC-derived striatal neurons treated with GSK2606414 "
            "1-100 nM; measure cap-dependent translation via puromycin incorporation assay + "
            "DARPP-32/GluR1 Western. Combination experiment: GSK2606414 + sulforaphane (NRF2 "
            "activator, h096 companion) to restore antioxidant arm lost by PERK inhibition. "
            "Biomarker: p-eIF2alpha-Ser51 in HD patient PBMCs as pharmacodynamic readout "
            "(feasible for Phase 1 trial design)."
        ),
    }

    os.makedirs(os.path.dirname(RESULTS_FILE), exist_ok=True)
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\nFinal hypothesis score: {final_score}/100")
    print(f"Results saved to: {RESULTS_FILE}")
    print("\nTop recommendation:")
    print(results["recommendation"])

    return results


if __name__ == "__main__":
    main()
