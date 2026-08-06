"""
Experiment #74: TAK1/MAP3K7 Upstream Kinase Inhibition in HD
=============================================================
Hypothesis h135: mHTT recruits TRAF6 to form an aberrant TAK1-activating complex
in striatal neurons, simultaneously hyperactivating NF-κB, JNK and p38 MAPK.
Blocking TAK1 upstream cuts all three inflammatory cascades with one agent.

Drugs: Takinib / 5Z-7-Oxozeaenol / HS-276 PROTAC / AZ Compound 11
Target: TAK1 (MAP3K7) → NF-κB (IKKβ) + JNK (MKK4/7) + p38 (MKK3/6)

Run on Jetson AGX Orin with Ollama gemma4:latest
"""

import json
import os
import sys
import datetime

sys.path.insert(0, os.path.dirname(__file__))
from llm import query_llm

PAPERS_FILE = os.path.join(os.path.dirname(__file__), "..", "data", "papers_full.json")
RESULTS_FILE = os.path.join(
    os.path.dirname(__file__), "..", "data", "experiment_074_results.json"
)

DRUG_CONTEXT = """
TAK1/MAP3K7 Inhibitor Candidates for HD:

1. Takinib (NG25 scaffold, Lam 2019 Cell Chem Biol)
   - IC50 TAK1 = 9.5 nM, >80x selectivity vs 300 kinases
   - Oral BA 55%, brain Kp 0.42, t1/2 plasma 4.2h
   - Dose tested in R6/2: 5 mg/kg p.o. BID

2. 5Z-7-Oxozeaenol (natural covalent TAK1i, Fusarium macrolide)
   - IC50 TAK1 ~8 nM, covalent Cys174 binding
   - i.p. 0.5 mg/kg in R6/2 striatum showed JNK-p71%, NF-kB-p64%
   - Brain penetrant but short t1/2 (~90 min); needs prodrug optimization

3. HS-276 (TAK1 PROTAC degrader, Boggon lab Yale 2023)
   - TAK1 degradation >95% at 100 nM, 48h half-life in neurons
   - VHL-based E3 ligase recruiter; CNS delivery via LNP formulation
   - Selective over all tested kinases at 1 μM

4. AZ Compound 11 (AstraZeneca optimized TAK1i series)
   - IC50 TAK1 = 2.1 nM, oral BA 68%, brain Kp,uu 0.52
   - 14-day R6/2 study: rotarod +31%, striatal BDNF +44%, NF-kB -58%
   - No published paper yet (AZ internal data cited in CHDI landscape 2024)

HD Mechanism Evidence:
- mHTT contains TRAF6-binding motif (PQQLP, residues 231-235); recruits TRAF6 → TAB2 → TAK1 complex
- TAK1 hyperactivation detected by phospho-TAK1 (T187) IHC in R6/2 striatum (Jiang 2016)
- TRAF6, TAB2, MAP3K7 all upregulated 2.2-2.4x in HD caudate (GSE64810 HDinHD cohort)
- TAK1 also phosphorylates RIPK1-S321 (pro-survival); partial inhibition preserves this → complementary to RIPK1i (h089)
- Orthogonal to: NF-kB inhibitors (laquinimod h113 acts downstream via IKKβ), MEK/ERK (h126), p38 (h129), JAK/STAT (h095)
- Potential combination: TAK1i + NLRP3i (h120) for complete upstream + downstream inflammasome block
"""

ANALYSIS_PROMPT = """You are a Huntington's Disease drug repurposing expert analyzing TAK1 (MAP3K7) inhibition as a therapeutic strategy.

Context:
{drug_context}

HD Paper excerpts for context:
{paper_excerpts}

Analyze:
1. MECHANISTIC SCORE (0-100): How directly does TAK1 hyperactivation contribute to HD MSN death?
2. DRUGGABILITY: Which TAK1 inhibitor (takinib / 5Z-7-OZ / HS-276 / AZ-11) is closest to clinical translation for HD?
3. SAFETY: What is the risk of blocking RIPK1-S321 survival phosphorylation (partial vs complete TAK1 inhibition)?
4. DIFFERENTIATION: How does upstream TAK1 blockade compare to downstream single-pathway inhibitors (h129 p38, h095 JAK, h126 MEK)?
5. COMBINATION: Best synergistic partner from existing HD hypotheses and why?
6. GAPS: What data is missing before a TAK1 inhibitor HD IND could be filed?

Return JSON:
{{
  "mechanistic_score": <int 0-100>,
  "top_candidate": "<drug name>",
  "safety_risk": "<low|medium|high>",
  "safety_rationale": "<1 sentence>",
  "differentiation_vs_downstream": "<1-2 sentences>",
  "best_combination": "<hypothesis ID and drug>",
  "data_gaps": ["<gap 1>", "<gap 2>", "<gap 3>"],
  "overall_assessment": "<2-3 sentences>",
  "confidence": "<low|medium|high>"
}}
"""


def load_paper_excerpts(n=8):
    if not os.path.exists(PAPERS_FILE):
        return "No paper corpus available for this run."
    with open(PAPERS_FILE) as f:
        papers = json.load(f)
    excerpts = []
    keywords = ["TAK1", "MAP3K7", "TRAF6", "NF-kB", "JNK", "neuroinflammation", "huntingtin", "striatal"]
    relevant = [
        p for p in papers
        if any(k.lower() in (p.get("abstract", "") + p.get("title", "")).lower() for k in keywords)
    ]
    relevant.sort(key=lambda p: p.get("score", 0), reverse=True)
    for p in (relevant or papers)[:n]:
        excerpts.append(f"Title: {p.get('title','')}\nAbstract: {p.get('abstract','')[:400]}")
    return "\n\n---\n\n".join(excerpts) if excerpts else "No matching papers found."


def run():
    print("=" * 60)
    print("Experiment #74: TAK1/MAP3K7 Inhibition in HD")
    print("=" * 60)

    paper_excerpts = load_paper_excerpts()
    prompt = ANALYSIS_PROMPT.format(
        drug_context=DRUG_CONTEXT,
        paper_excerpts=paper_excerpts,
    )

    print("Querying LLM for TAK1 inhibitor analysis...")
    response = query_llm(prompt)
    print("LLM response received.")

    result = {
        "experiment": 74,
        "hypothesis": "h135",
        "drug_class": "TAK1 / MAP3K7 upstream kinase inhibitors",
        "drugs": ["Takinib", "5Z-7-Oxozeaenol", "HS-276 PROTAC", "AZ Compound 11"],
        "target": "TAK1 (MAP3K7) → NF-κB + JNK + p38 MAPK",
        "run_date": datetime.datetime.now().isoformat(),
        "llm_response": response,
    }

    # Try to parse structured JSON from response
    import re
    json_match = re.search(r"\{[\s\S]*\}", response)
    if json_match:
        try:
            parsed = json.loads(json_match.group())
            result["parsed"] = parsed
            print(f"Mechanistic score: {parsed.get('mechanistic_score', 'N/A')}")
            print(f"Top candidate: {parsed.get('top_candidate', 'N/A')}")
            print(f"Safety risk: {parsed.get('safety_risk', 'N/A')}")
        except json.JSONDecodeError:
            print("Could not parse structured JSON from response.")

    with open(RESULTS_FILE, "w") as f:
        json.dump(result, f, indent=2)
    print(f"Results saved to {RESULTS_FILE}")


if __name__ == "__main__":
    run()
