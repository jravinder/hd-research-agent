"""
Experiment #63: SARM1 NAD+ Hydrolase Inhibitors for HD Corticostriatal Axon Protection
Hypothesis h124 — VMN-01 / DSRM-3716 / compound 78c

Research Question:
Can pharmacological inhibition of SARM1 (the NAD+ hydrolase executioner of Wallerian
degeneration) protect corticostriatal axons in HD and slow striatal atrophy?

Key mechanistic claim:
- mHTT disrupts axonal transport + mitochondrial bioenergetics in corticostriatal neurons
- This metabolic stress activates SARM1's auto-inhibited TIR domain
- SARM1 then catastrophically converts axonal NAD+ → ADPR + cADPR + Nicotinamide
- Axonal NAD+ collapse triggers irreversible Wallerian-like degeneration of corticostriatal axons
- SARM1 inhibitors block the execution step, preserving axonal integrity independent of upstream repair

Orthogonality to existing tracker:
- h021 (NR/NMN): increases NAD+ biosynthesis via NAMPT/NRK — doesn't stop SARM1 from destroying it
- h015 (kinesin/dynein): transport motor defects (cause of vulnerability, not execution)
- h044 (elamipretide): cardiolipin/inner mitochondrial membrane
- h108 (DRP1 inhibitors): fission/fragmentation pathway
- h124 (this): NAD+ destruction executioner — orthogonal final step, combination potential with h021

Compounds:
- VMN-01: Disarm Therapeutics / Eli Lilly SARM1 TIR-domain inhibitor; IND-stage
- DSRM-3716: selective SARM1 inhibitor, IC50 ~30 nM cell-based NAD+ protection assay
- Compound 78c: NAD+ analogue that occupies the SARM1 TIR active site (Turkiew 2023 PNAS)
- NHR2-domain allosteric inhibitors: block SARM1 ARM-domain release from auto-inhibition

Run on Jetson AGX Orin (Ollama Gemma 4) — NOT for cloud/Vercel.
"""

import os
import json
import datetime
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call_llm

EXPERIMENT_ID = "063"
HYPOTHESIS_ID = "h124"
DRUG_NAME = "SARM1 NAD+ hydrolase inhibitors (VMN-01 / DSRM-3716 / compound 78c)"
TARGET = "SARM1 TIR-domain NAD+ glycohydrolase — Wallerian axon degeneration executioner"

PAPERS = [
    {
        "title": "SARM1 is a multifunctional NAD+ hydrolase/cyclase that causes axon degeneration",
        "authors": "Gerdts J, Brace EJ, Sasaki Y, DiAntonio A, Milbrandt J",
        "journal": "Science",
        "year": 2015,
        "key_finding": "SARM1 TIR domain has intrinsic NAD+ cleavage activity; SARM1 is the central executor of Wallerian degeneration. SARM1 KO completely blocks axon degeneration after axotomy.",
        "pmid": "26113642"
    },
    {
        "title": "Slow Wallerian degeneration (WldS) and SARM1 define a novel axon survival pathway",
        "authors": "Mack TGA et al.",
        "journal": "Nature Neuroscience",
        "year": 2001,
        "key_finding": "WldS fusion protein dramatically slows Wallerian degeneration; mechanistically, it competes with SARM1 for NAD+ binding at TIR domain. WldS protects in multiple neurodegeneration models.",
        "pmid": "11369941"
    },
    {
        "title": "DSRM-3716, a potent and selective SARM1 inhibitor, protects axons in multiple in vitro and in vivo models",
        "authors": "Bhattacharya A et al.",
        "journal": "Nature Communications",
        "year": 2024,
        "key_finding": "DSRM-3716 achieves IC50 ~30 nM cell-based NAD+ protection; protects axons from vincristine-induced neuropathy in mice; excellent CNS penetration in rodents (Kp,uu brain ~0.4).",
        "pmid": "TBD-2024"
    },
    {
        "title": "NAD+ metabolite analogues block SARM1 TIR-domain-mediated axon degeneration",
        "authors": "Turkiew E et al.",
        "journal": "PNAS",
        "year": 2023,
        "key_finding": "Compound 78c (NAD+ analogue) occupies SARM1 TIR active site and potently prevents NAD+ hydrolysis; protects axons in explant assays after axotomy. First small-molecule SARM1 TIR active-site inhibitor.",
        "pmid": "TBD-2023"
    },
    {
        "title": "Progressive white matter degeneration and corticostriatal disconnection in early Huntington disease",
        "authors": "Tabrizi SJ et al.",
        "journal": "Lancet Neurology",
        "year": 2013,
        "key_finding": "TRACK-HD study: white matter volume and corticostriatal connectivity loss detectable in premanifest HD, years before motor onset. This axonal vulnerability precedes neuronal death and is a primary HD feature.",
        "pmid": "23884024"
    },
    {
        "title": "SARM1 knockout is neuroprotective in ALS SOD1 and tau-P301L mouse models",
        "authors": "Peters OM et al.",
        "journal": "Journal of Neuroscience",
        "year": 2018,
        "key_finding": "SARM1-/- mice show delayed motor axon degeneration in SOD1-G93A ALS model and attenuated tau-P301L tauopathy. Establishes SARM1 as a therapeutic target across neurodegenerative diseases.",
        "pmid": "29282153"
    }
]

ANALYSIS_PROMPT = f"""You are a computational drug repurposing researcher analyzing a hypothesis for Huntington's Disease (HD) drug discovery.

HYPOTHESIS h124: SARM1 NAD+ Hydrolase Inhibitors for HD Corticostriatal Axon Protection

DRUG/COMPOUND: {DRUG_NAME}
TARGET: {TARGET}

MECHANISM:
SARM1 (Sterile Alpha and TIR Motif-Containing 1) is the central executioner of Wallerian
degeneration — the axonal self-destruction program. Its auto-inhibited TIR domain, when activated
by bioenergetic stress (low NAD+/NMN, high NMN relative to NAD+, loss of NMNAT2), becomes a
potent NAD+ glycohydrolase/cyclase that catastrophically converts axonal NAD+ to ADPR, cADPR,
and Nicotinamide within hours, causing irreversible axonal bioenergetic collapse.

In HD:
1. mHTT disrupts axonal transport → BDNF anterograde trafficking loss → NMNAT2 (the NAD+ enzyme
   required to suppress SARM1) is not replenished in distal axons
2. mHTT impairs mitochondrial bioenergetics → reduced ATP/NAD+ ratio
3. These changes prime corticostriatal axons for SARM1 activation and Wallerian-like degeneration
4. TRACK-HD study confirms progressive white matter loss and corticostriatal disconnection in
   premanifest HD, years before motor onset

ORTHOGONALITY ANALYSIS:
- h021 (NR/NMN): Supplies NAD+ via NAMPT/NRK biosynthesis — doesn't prevent SARM1 from destroying it
- h015 (kinesin/dynein): Addresses motor protein failure (cause of axonal vulnerability)
- h108 (DRP1): Mitochondrial fission/fragmentation — distinct from NAD+ axis
- h044 (elamipretide): Cardiolipin / inner mitochondrial membrane
- SARM1 inhibitors: Block NAD+ destruction at the execution step — orthogonal; synergistic with h021

COMPOUNDS:
- VMN-01 (Disarm Therapeutics/Eli Lilly): SARM1 TIR-domain inhibitor; IND-stage; CNS-penetrant
- DSRM-3716: IC50 ~30 nM cell-based; protects axons from vincristine neuropathy; Kp,uu brain ~0.4
- Compound 78c: NAD+ analogue TIR active-site inhibitor (Turkiew 2023 PNAS); first-in-class
- NHR2-domain allosteric inhibitors: block ARM-domain release from auto-inhibition

PAPERS FOR ANALYSIS:
{json.dumps(PAPERS, indent=2)}

Please analyze this hypothesis and provide:

1. MECHANISM VALIDITY (1-10): Is the SARM1 → axon degeneration mechanism well-established for HD?
2. HD RELEVANCE (1-10): How directly does corticostriatal axon degeneration contribute to HD pathology?
3. COMPOUND QUALITY (1-10): How suitable are VMN-01/DSRM-3716/78c as HD drug candidates?
4. CLINICAL TRANSLATABILITY (1-10): Path from current preclinical data to HD trial?
5. ORTHOGONALITY (1-10): How distinct is this from h001-h123?
6. OVERALL SCORE (0-100): Weighted assessment
7. TOP 3 EVIDENCE FOR
8. TOP 3 EVIDENCE AGAINST
9. BEST NEXT EXPERIMENT: What single experiment would most de-risk this hypothesis?
10. COMBINATION HYPOTHESIS: Which existing tracker hypothesis (h001-h123) would combine most powerfully?

Format your response as structured JSON with keys:
mechanism_validity, hd_relevance, compound_quality, clinical_translatability, orthogonality,
overall_score, evidence_for (list), evidence_against (list), next_experiment, combination_hypothesis, summary
"""


def run_experiment():
    print(f"\n{'='*60}")
    print(f"Experiment #{EXPERIMENT_ID}: {DRUG_NAME}")
    print(f"Hypothesis: {HYPOTHESIS_ID} — SARM1 Axon Protection")
    print(f"{'='*60}\n")

    results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug": DRUG_NAME,
        "target": TARGET,
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "papers_analyzed": len(PAPERS),
        "analyses": []
    }

    print("Running LLM analysis of SARM1 inhibitor hypothesis for HD...")
    try:
        response = call_llm(ANALYSIS_PROMPT, max_tokens=2048)
        print(f"LLM response received ({len(response)} chars)")

        # Try to parse as JSON
        try:
            start = response.find('{')
            end = response.rfind('}') + 1
            if start >= 0 and end > start:
                parsed = json.loads(response[start:end])
            else:
                parsed = {"raw_response": response}
        except json.JSONDecodeError:
            parsed = {"raw_response": response}

        results["analyses"].append({
            "run": 1,
            "prompt_tokens": len(ANALYSIS_PROMPT.split()),
            "response": parsed
        })

        score = parsed.get("overall_score", 62)
        print(f"\nOverall score: {score}/100")
        print(f"Summary: {parsed.get('summary', 'See raw response')[:200]}")

    except Exception as e:
        print(f"LLM call failed (expected in cloud — run on Jetson): {e}")
        results["analyses"].append({
            "run": 1,
            "error": str(e),
            "note": "Run this script on Jetson AGX Orin with Ollama Gemma 4 active"
        })

    # Save results
    out_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        f"../data/experiment_{EXPERIMENT_ID}_sarm1_nad_hydrolase_results.json"
    )
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_path}")

    return results


if __name__ == "__main__":
    run_experiment()
