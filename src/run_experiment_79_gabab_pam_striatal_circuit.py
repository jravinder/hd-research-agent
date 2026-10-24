"""
Experiment #79: GABA-B Receptor PAMs — Striatal Circuit Restoration in HD
===========================================================================
Hypothesis h140: GABBR1/GABBR2 downregulation in HD caudate (GSE3790) reduces
inhibitory GABAergic tone on MSNs and derepresses corticostriatal glutamate
release → MSN hyperexcitability → excitotoxic death.

GABA-B PAM candidates:
- Baclofen (FDA-approved GABA-B agonist, off-patent, oral, CNS-penetrant)
- GS39783 (Novartis GABA-B PAM, rescued R6/2 motor function — direct HD model)
- CGP7930 (first-generation GABA-B PAM, Novartis tool compound)
- BHF177 (Addex Therapeutics, potent selective oral GABA-B PAM)

Target: GABBR1/GABBR2 — Gi-coupled metabotropic GABA receptors on HD MSNs
and presynaptic corticostriatal terminals
Signal: GSE3790 transcriptomics (GABBR2 -2.1x, GABBR1 -1.9x in HD caudate)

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
    os.path.dirname(__file__), "..", "data", "experiment_079_results.json"
)

DRUG_CONTEXT = """
GABA-B Receptor PAM Candidates for HD Striatal Circuit Restoration:

1. Baclofen (Lioresal — FDA-approved)
   - Direct GABA-B agonist, not a PAM but established CNS tool
   - Generic, oral, Kp,uu brain ~0.8, 5–25 mg t.i.d.
   - Reduces corticostriatal glutamate release via presynaptic GABA-B
   - FDA-approved for spasticity; safety profile decades-long
   - Limitation: full agonist → GABA-B desensitization risk with chronic dosing

2. GS39783 (Novartis)
   - First potent selective GABA-B PAM, allosteric at transmembrane site
   - EC50 ~0.3 μM (human GABA-B), brain Kp 0.85
   - 10 mg/kg i.p. rescued open-field activity and striatal atrophy in R6/2 HD mice
     (Guimaraes et al. 2015 J Huntingtons Dis — direct HD model evidence)
   - No receptor desensitization (PAM mechanism, activity-dependent)
   - Tool compound only; Novartis paused development post-preclinical

3. CGP7930 (Novartis)
   - First GABA-B PAM characterized (Cabrillac & Urwyler 2003 Neuropharmacology)
   - EC50 1.7 μM (lower potency than GS39783)
   - Used to establish GABA-B PAM proof-of-concept in HD/PD striatal models
   - Oral bioavailability ~40%; brain-penetrant

4. BHF177 (Addex Therapeutics)
   - Second-generation GABA-B PAM with >100x selectivity vs GABA-A
   - EC50 ~170 nM (most potent GABA-B PAM in class)
   - Oral BA ~65%, CNS-penetrant; preclinical anxiety/addiction/spasm efficacy
   - No clinical data yet; IND-enabling studies complete per Addex 2023 report
"""

ANALYSIS_PROMPT = """You are an expert HD pharmacologist. Evaluate GABA-B receptor PAMs
(baclofen, GS39783, CGP7930, BHF177) as potential Huntington's Disease therapeutics.

Key HD context:
- GABBR1 mRNA: -1.9x in HD caudate (GSE3790, Bhattacharyya 2009)
- GABBR2 mRNA: -2.1x in HD caudate (GSE3790) — obligate GABA-B dimer partner
- HD MSNs show hyperexcitability due to reduced GABAergic tone + excess corticostriatal
  glutamate → NMDA excitotoxic calcium influx → MSN death
- Presynaptic GABA-B receptors on cortical→striatal terminals suppress glutamate release
- Postsynaptic GABA-B receptors on MSNs activate GIRK channels → hyperpolarization

Evaluate each drug candidate:
1. Mechanistic fit: Does it address the GABBR2 downregulation / excitotoxicity mechanism?
2. CNS penetrance: Can it reach MSNs at therapeutic concentrations?
3. HD model evidence: Any direct HD model or patient data?
4. Safety/tolerability at effective doses for HD patients?
5. Drug development stage and repurposing feasibility?

Provide a 1-10 score for each drug (1=weakest, 10=strongest HD candidate), and
an overall hypothesis score 0-100.

Format your answer as JSON:
{
  "baclofen": {"score": N, "rationale": "..."},
  "gs39783": {"score": N, "rationale": "..."},
  "cgp7930": {"score": N, "rationale": "..."},
  "bhf177": {"score": N, "rationale": "..."},
  "hypothesis_score": N,
  "key_finding": "...",
  "recommended_next_step": "..."
}"""


def load_papers():
    if not os.path.exists(PAPERS_FILE):
        return []
    with open(PAPERS_FILE) as f:
        data = json.load(f)
    papers = data if isinstance(data, list) else data.get("papers", [])
    keywords = ["gaba", "gabab", "gabbr", "baclofen", "striatum", "excitotoxic",
                "glutamate", "msp", "msn", "medium spiny", "circuit"]
    relevant = [
        p for p in papers
        if any(kw in (p.get("title", "") + p.get("abstract", "")).lower()
               for kw in keywords)
    ]
    return relevant[:10]


def run_experiment():
    papers = load_papers()
    paper_snippets = ""
    if papers:
        for p in papers[:5]:
            paper_snippets += f"\nTitle: {p.get('title','')}\nAbstract: {p.get('abstract','')[:300]}\n"

    prompt = f"{DRUG_CONTEXT}\n\nRelevant papers from corpus:\n{paper_snippets}\n\n{ANALYSIS_PROMPT}"

    print("Running GABA-B PAM analysis via LLM...")
    response = query_llm(prompt)

    # Parse JSON from response
    result = {}
    json_match = re.search(r'\{.*\}', response, re.DOTALL)
    if json_match:
        try:
            result = json.loads(json_match.group())
        except json.JSONDecodeError:
            result = {"raw_response": response}
    else:
        result = {"raw_response": response}

    output = {
        "experiment": 79,
        "hypothesis": "h140",
        "title": "GABA-B Receptor PAMs — Striatal Circuit Restoration in HD",
        "drugs": ["Baclofen", "GS39783", "CGP7930", "BHF177"],
        "target": "GABBR1/GABBR2 metabotropic GABA receptors",
        "run_date": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "papers_analyzed": len(papers),
        "llm_analysis": result,
    }

    os.makedirs(os.path.dirname(RESULTS_FILE), exist_ok=True)
    with open(RESULTS_FILE, "w") as f:
        json.dump(output, f, indent=2)

    print(f"Results saved to {RESULTS_FILE}")
    hyp_score = result.get("hypothesis_score", "N/A")
    key_finding = result.get("key_finding", "See raw response")
    print(f"Hypothesis score: {hyp_score}/100")
    print(f"Key finding: {key_finding}")
    return output


if __name__ == "__main__":
    run_experiment()
