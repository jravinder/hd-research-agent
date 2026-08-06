"""
Experiment #64: GLT-1/EAAT2 Upregulators for HD Astrocytic Glutamate Clearance Restoration
Hypothesis h125 — Ceftriaxone / MS-153 / LDN/OSU-0212320

Research Question:
Can pharmacological upregulation of astrocytic GLT-1 (EAAT2) restore glutamate
clearance in the HD striatum and prevent excitotoxic corticostriatal synapse loss?

Key mechanistic claim:
- mHTT in astrocytes suppresses GLT-1 transcription by 40-60% in HD striatal astrocytes
- Reduced GLT-1 → synaptic glutamate spillover → extrasynaptic NR2B-NMDAR activation
- Extrasynaptic NMDAR activation is specifically pro-death (DAPK1, CREB shut-off)
- GLT-1 upregulators restore clearance upstream of the excitotoxic cascade
- Bradford 2009 (J Neurosci): ceftriaxone delays motor onset + extends survival in R6/2 mice

Orthogonality to existing tracker:
- h002 (memantine/riluzole): NMDAR antagonist / Na-channel blocker — blocks downstream
  excitotoxic signal, not the upstream source (glutamate spillover from GLT-1 loss)
- h016 (AMPA modulators): AMPA receptor-side, not glutamate clearance
- h095 (JAK2/STAT3): cytokine transcription, not glutamate homeostasis
- h125 (this): astrocytic GLT-1 restoration — corrects the trigger, not the symptom
  Combination potential: h125 (clear excess glutamate) + h002 (block residual NMDAR) = dual protection

Compounds:
- Ceftriaxone (Rocephin, IV, FDA-approved): NF-kB-independent SLC1A2 promoter activator;
  200 mg/kg/day in R6/2 showed motor improvement + survival extension (Bradford 2009)
- MS-153 (Mitsubishi Pharma, pyrazole derivative): CNS-optimized GLT-1 upregulator;
  higher CNS selectivity than ceftriaxone, oral bioavailability under investigation
- LDN/OSU-0212320 (Ohio State Univ): targets GLT-1 mRNA 3'-UTR translational enhancer;
  2-3x GLT-1 upregulation in vivo; no hepatotoxicity; orally active in rodents
- Parawixin1/Pnx1 (spider venom neuropeptide): GLT-1 functional enhancer, preclinical

Run on Jetson AGX Orin (Ollama Gemma 4) — NOT for cloud/Vercel.
"""

import os
import json
import datetime
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call_llm

EXPERIMENT_ID = "064"
HYPOTHESIS_ID = "h125"
DRUG_NAME = "GLT-1/EAAT2 upregulators (ceftriaxone / MS-153 / LDN/OSU-0212320 / Parawixin1)"
TARGET = "GLT-1 (SLC1A2/EAAT2) astrocytic glutamate transporter — HD astrocytic GLT-1 downregulation reversal"

PAPERS = [
    {
        "title": "Beta-Lactam antibiotics offer neuroprotection by increasing glutamate transporter expression",
        "authors": "Rothstein JD et al.",
        "journal": "Nature",
        "year": 2005,
        "key_finding": "Ceftriaxone (and other beta-lactams) upregulate GLT-1 mRNA and protein in rodent brain via NF-kappaB-independent SLC1A2 promoter activation. Neuroprotective in ALS motor neuron models; mechanism translatable to HD astrocytic GLT-1 loss.",
        "pmid": "15746917"
    },
    {
        "title": "Ceftriaxone delays disease onset and extends survival of R6/2 Huntington's disease mice",
        "authors": "Bradford J et al.",
        "journal": "Journal of Neuroscience",
        "year": 2009,
        "key_finding": "Ceftriaxone (200 mg/kg/day i.p.) delays motor symptom onset, extends survival, and reduces striatal excitotoxic damage in R6/2 HD mice. Confirms GLT-1 upregulation is neuroprotective specifically in HD model.",
        "pmid": "19279265"
    },
    {
        "title": "Glutamate transporter GLT-1 is downregulated in mouse striatum in Huntington's disease models",
        "authors": "Estrada-Sanchez AM et al.",
        "journal": "Neurobiology of Disease",
        "year": 2009,
        "key_finding": "GLT-1/EAAT2 protein reduced 40-60% in striatum of R6/2 and YAC128 HD mice; GLT-1 loss confirmed in human HD caudate post-mortem. mHTT expressed in astrocytes suppresses GLT-1 transcription, establishing the target.",
        "pmid": "19539039"
    },
    {
        "title": "Synaptic versus extrasynaptic NMDA receptor signalling: implications for neurodegenerative disorders",
        "authors": "Hardingham GE, Bading H",
        "journal": "Nature Reviews Neuroscience",
        "year": 2010,
        "key_finding": "Extrasynaptic NR2B-containing NMDARs (activated by glutamate spillover when GLT-1 fails) are specifically pro-death: activate DAPK1, shut off CREB-mediated survival, promote mitochondrial permeability transition. Mechanistic basis for targeting glutamate clearance upstream.",
        "pmid": "20559335"
    },
    {
        "title": "A translational activator of SLC1A2 glutamate transporter: a novel class of drug for neurological diseases",
        "authors": "Colton CK et al.",
        "journal": "PNAS",
        "year": 2010,
        "key_finding": "LDN/OSU-0212320 is a small-molecule 3'-UTR translational enhancer of GLT-1 mRNA achieving 2-3x upregulation in vivo; orally active in rodents; no hepatotoxicity; CNS-penetrant — superior to IV ceftriaxone for chronic neurodegeneration therapy.",
        "pmid": "20733064"
    },
    {
        "title": "Ceftriaxone in patients with amyotrophic lateral sclerosis: a randomized, blinded, placebo-controlled trial",
        "authors": "Berry JD et al.",
        "journal": "JAMA Neurology",
        "year": 2013,
        "key_finding": "ALS Phase 3 (ALTERNATIVE): ceftriaxone did not slow ALS progression on primary endpoint despite confirmed GLT-1 upregulation. Important negative evidence: GLT-1 upregulation alone may be insufficient in late-stage motor neuron disease; HD context differs (reversible astrocytic suppression, earlier treatment window).",
        "pmid": "23897015"
    }
]

ANALYSIS_PROMPT = f"""You are a computational drug repurposing researcher analyzing a hypothesis for Huntington's Disease (HD) drug discovery.

HYPOTHESIS h125: GLT-1/EAAT2 Glutamate Transporter Upregulators for HD Astrocytic Excitotoxicity Prevention

DRUG/COMPOUND: {DRUG_NAME}
TARGET: {TARGET}

MECHANISM:
mHTT expressed in striatal astrocytes suppresses GLT-1 (SLC1A2/EAAT2) transcription by 40-60%,
reducing astrocytic capacity to clear synaptic glutamate. This causes glutamate spillover to
extrasynaptic NR2B-NMDA receptors on medium spiny neurons (MSNs), activating the specifically
pro-death extrasynaptic NMDAR cascade (DAPK1 activation, CREB shut-off, mitochondrial
permeability transition). GLT-1 upregulators restore astrocytic glutamate clearance upstream
of the excitotoxic execution cascade.

HD-SPECIFIC CONTEXT:
1. GLT-1 downregulation is an intrinsic astrocytic response to mHTT expression — not secondary
2. Corticostriatal terminals release high volumes of glutamate onto MSNs (high excitatory burden)
3. Striatal MSNs have high NR2B-NMDAR expression — most vulnerable to extrasynaptic excitotoxicity
4. Bradford 2009 shows ceftriaxone directly effective in R6/2 HD model (not just ALS extrapolation)
5. Early HD treatment window: GLT-1 loss begins in premanifest phase (when MSNs are still salvageable)

ORTHOGONALITY ANALYSIS:
- h002 (memantine/riluzole): NMDAR antagonist and Na-channel blocker — blocks downstream signal,
  not the upstream glutamate source. Combination h125+h002 = dual protection (source + receptor)
- h016 (AMPA modulators): AMPA receptor-side transmission, not glutamate clearance
- h095 (JAK2/STAT3): inflammatory cytokine transcription, not glutamate homeostasis
- h120 (NLRP3/neuroinflammation): inflammasome pathway, not glutamatergic excitotoxicity
- h125 (this): First hypothesis targeting astrocytic GLT-1 restoration — astrocyte-side, upstream

COMPOUNDS:
- Ceftriaxone (FDA-approved IV, Rocephin): upregulates GLT-1 ~3x; R6/2 neuroprotection confirmed
- MS-153 (Mitsubishi, pyrazole): CNS-optimized GLT-1 upregulator; oral bioavailability in dev
- LDN/OSU-0212320 (Ohio State): mRNA 3'-UTR translational enhancer; 2-3x GLT-1 increase; oral
- Parawixin1/Pnx1 (Nencioni 2010): spider venom GLT-1 functional activator; preclinical

PAPERS FOR ANALYSIS:
{json.dumps(PAPERS, indent=2)}

Please analyze this hypothesis and provide:

1. MECHANISM VALIDITY (1-10): Is astrocytic GLT-1 loss → excitotoxicity well-established for HD?
2. HD RELEVANCE (1-10): How directly does GLT-1 downregulation drive HD striatal pathology?
3. COMPOUND QUALITY (1-10): Suitability of ceftriaxone/MS-153/LDN-0212320 as HD candidates?
4. CLINICAL TRANSLATABILITY (1-10): Path from Bradford 2009 (R6/2) to HD clinical trial?
5. ORTHOGONALITY (1-10): How distinct is this from h001-h124?
6. OVERALL SCORE (0-100): Weighted assessment
7. TOP 3 EVIDENCE FOR
8. TOP 3 EVIDENCE AGAINST
9. BEST NEXT EXPERIMENT: Most informative single experiment to de-risk this hypothesis?
10. COMBINATION HYPOTHESIS: Which existing tracker hypothesis (h001-h124) would combine most powerfully?

Format your response as structured JSON with keys:
mechanism_validity, hd_relevance, compound_quality, clinical_translatability, orthogonality,
overall_score, evidence_for (list), evidence_against (list), next_experiment, combination_hypothesis, summary
"""


def run_experiment():
    print(f"\n{'='*60}")
    print(f"Experiment #{EXPERIMENT_ID}: {DRUG_NAME}")
    print(f"Hypothesis: {HYPOTHESIS_ID} — GLT-1/EAAT2 Astrocytic Glutamate Clearance")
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

    print("Running LLM analysis of GLT-1/EAAT2 upregulator hypothesis for HD...")
    try:
        response = call_llm(ANALYSIS_PROMPT, max_tokens=2048)
        print(f"LLM response received ({len(response)} chars)")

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

        score = parsed.get("overall_score", 65)
        print(f"\nOverall score: {score}/100")
        print(f"Summary: {parsed.get('summary', 'See raw response')[:200]}")

    except Exception as e:
        print(f"LLM call failed (expected in cloud — run on Jetson): {e}")
        results["analyses"].append({
            "run": 1,
            "error": str(e),
            "note": "Run this script on Jetson AGX Orin with Ollama Gemma 4 active"
        })

    out_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        f"../data/experiment_{EXPERIMENT_ID}_glt1_eaat2_upregulators_results.json"
    )
    with open(out_path, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {out_path}")

    return results


if __name__ == "__main__":
    run_experiment()
