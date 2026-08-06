"""
Experiment #60: Clemastine / M1 Muscarinic Receptor Antagonism — OPC Differentiation
and Remyelination for Huntington's Disease White Matter Repair
Hypothesis h121: CHRM1 (M1 muscarinic receptor) antagonism with clemastine fumarate or
benztropine relieves the inhibitory brake on oligodendrocyte precursor cell (OPC)
differentiation → restored myelination of HD white matter tracts + reduced oligodendrocyte-
driven neuroinflammation.

Mechanistic focus: HD white matter pathology as a direct, causally confirmed disease
mechanism (PMID 41495356: oligodendroglial mHTT alone is sufficient to drive striatal
neuroinflammation in PLP-150Q mice). Clemastine's REBUILD Trial (Green 2017 Lancet)
provides the only human proof-of-concept that a small molecule can drive CNS remyelination.

Research questions:
1. Oligodendrocyte pathology in HD: evidence from PLP-150Q model and DTI white matter studies.
2. CHRM1 / M1 muscarinic mechanism of OPC differentiation inhibition and clemastine pharmacology.
3. Clemastine preclinical remyelination evidence (Mei 2014 Science) and REBUILD Trial results.
4. HD-specific OPC biology: is the OPC differentiation block present in R6/2, zQ175, HD iPSC?
5. Orthogonality vs h098 (siponimod S1P), h042 (cholinergic cognitive agents), h039 (complement).
6. Priority score and recommended next experiment on Jetson Orin.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_60_clemastine_opc_remyelination.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_060"
HYPOTHESIS_ID = "h121"
DRUG = (
    "Clemastine fumarate (Tavist / Antihist-1, FDA-approved H1 antihistamine + CHRM1 antagonist, "
    "oral 1.34–2.68 mg BID); "
    "Benztropine mesylate (Cogentin, FDA-approved anticholinergic, oral / IM); "
    "IPH-098 (investigational selective CHRM1 antagonist, preclinical); "
    "GSK-239512 (selective M1 muscarinic antagonist, AstraZeneca/GSK, CNS Phase 1)"
)
TARGET = (
    "CHRM1 (M1 muscarinic acetylcholine receptor, Gi-coupled GPCR) — constitutively expressed "
    "on oligodendrocyte precursor cells (OPCs); CHRM1 activation maintains OPCs in an "
    "undifferentiated, proliferating state by activating MEK/ERK and suppressing OLIG2/NKX2.2 "
    "transcription factors required for myelin basic protein (MBP) and proteolipid protein (PLP) "
    "expression; CHRM1 pharmacological blockade de-represses the OPC-to-oligodendrocyte "
    "differentiation program → myelination of denuded HD white matter axons"
)

SYSTEM_PROMPT = """You are an expert in oligodendrocyte biology, remyelination pharmacology,
white matter neuroscience, and Huntington's Disease pathology. Analyze oligodendrocyte-targeted
therapies — specifically clemastine and M1 muscarinic receptor antagonism — for HD with
rigorous mechanistic depth.

Key concepts to emphasize:
- HD is not only a striatal MSN disease: white matter degeneration begins presymptomatically
  and oligodendrocyte dysfunction is a direct disease driver, not just secondary damage
- CHRM1 (M1 muscarinic receptor) on OPCs acts as an inhibitory brake on differentiation:
  acetylcholine from axons signals OPCs to stay undifferentiated; blocking this brake with
  clemastine releases the OPC differentiation program
- Clemastine is an FDA-approved antihistamine with a well-established human safety profile;
  its OPC differentiation effect was discovered by high-content drug screening (Mei 2014 Science)
- The REBUILD Trial (Green 2017 Lancet) established human proof-of-concept: oral clemastine
  improved VEP latency in relapsing MS — the only small molecule with published human remyelination
  biomarker evidence
- Distinguish from h098 (siponimod/S1P modulators): siponimod targets S1P5 on OPCs for
  survival/migration (different receptor, different mechanism from CHRM1 differentiation block)
- Distinguish from h042 (donepezil/cholinesterase inhibitors for cognitive decline):
  those increase acetylcholine (ACh) — the OPPOSITE of CHRM1 blockade; different application
Rate hypotheses 0-100. Be honest about what is well-established vs speculative for HD specifically."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Analyze oligodendrocyte and white matter pathology in Huntington's Disease as a "
            "causal, primary disease mechanism — not just secondary neuronal damage: "
            "(1) PMID 41495356 (2025 J Neuroinflammation, PLP-150Q mouse): this model expresses "
            "mHTT selectively in oligodendrocytes via PLP promoter. What specific neuroinflammatory "
            "phenotypes did mHTT-expressing oligodendrocytes cause? What does this tell us about "
            "oligodendrocyte-to-microglia crosstalk in HD — does oligodendroglial mHTT alone "
            "drive TNF-α/IL-6 elevation and microglial morphology changes? "
            "(2) Rosas et al. 2006 Ann Neurol (PMID 16871582): DTI fractional anisotropy in "
            "premanifest HD gene carriers — which white matter tracts show early degeneration, "
            "and what is the temporal relationship to striatal atrophy? Do white matter changes "
            "precede or follow gray matter atrophy? "
            "(3) Post-mortem HD brain white matter: what does myelin staining (Luxol Fast Blue, "
            "MBP immunohistochemistry) show in HD caudate/putamen projection fibers and corpus "
            "callosum compared to controls? "
            "(4) OPC pool in HD: are OPCs present but arrested, or are they depleted? What does "
            "single-nucleus RNAseq data (Bhambri 2023, Lee 2020) show about oligodendrocyte "
            "lineage cells in HD striatum — transcriptional state, differentiation markers? "
            "Synthesize the case for oligodendrocyte remyelination as an HD therapeutic strategy."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Explain the CHRM1 (M1 muscarinic receptor) mechanism of OPC differentiation "
            "inhibition and clemastine's pharmacology: "
            "(1) Physiological mechanism: how do axonal acetylcholine signals inhibit OPC "
            "differentiation via CHRM1 → Gq/11 → IP3/DAG → MEK/ERK cascade? What happens "
            "to OLIG2, NKX2.2, and SOX10 transcription factor activity downstream of CHRM1 "
            "activation vs. blockade? What MBP/PLP expression changes follow CHRM1 blockade? "
            "(2) Clemastine pharmacology: H1 antagonist (primary approved indication) vs "
            "CHRM1 antagonist (OPC differentiation mechanism). Ki values for H1 (subnanomolar) "
            "vs CHRM1 (micromolar range) — does H1 antagonism contribute to OPC effects? "
            "CNS penetration: brain:plasma ratio, T½ ~21h, sedation liability confirms CNS exposure. "
            "(3) Mei et al. 2014 Science (PMID 24993978): what screening assay was used to identify "
            "clemastine as an OPC differentiation promoter? What EC₅₀ was measured for MBP+ OPC "
            "maturation? What was the lysolecithin and cuprizone model efficacy data — doses, "
            "endpoints, magnitude of remyelination improvement? "
            "(4) Deshmukh et al. 2013 Nat Neurosci (PMID 23770565): benztropine as OPC "
            "differentiation promoter — what M1-KO experiment established M1 muscarinic receptor "
            "as the mechanistic target? Was the OPC effect abolished in M1-KO mice? "
            "Provide a mechanistic and pharmacological assessment of the CHRM1/clemastine axis."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Evaluate the clinical evidence for clemastine-driven CNS remyelination and its "
            "translational relevance for HD: "
            "(1) REBUILD Trial (Green et al. 2017 Lancet, NCT02040298, n=50 relapsing MS): "
            "Clemastine 5.36 mg BID × 3 months (crossover design): "
            "Primary endpoint — P100 visual evoked potential (VEP) latency (demyelination "
            "biomarker) — what was the magnitude of improvement (ms latency reduction)? "
            "Was the effect statistically significant (p-value)? Did latency improvement "
            "persist after drug washout — and what does persistence imply about remyelination "
            "vs. acute neurophysiological effects? "
            "Secondary endpoints: FSS fatigue scale (clemastine reduced fatigue), EDSS — any "
            "trend? What were the main AEs (sedation, anticholinergic effects)? "
            "(2) Post-REBUILD MS trials: has any subsequent Phase 2/3 trial confirmed "
            "clemastine remyelination in MS? Current status of the ReCOVer trial? "
            "(3) HD-specific PK considerations: the REBUILD dose was 5.36 mg BID (high dose, "
            "above antihistamine labeling of 1.34 mg). What CNS exposure does this achieve, "
            "and is this compatible with HD patient tolerability given existing motor symptoms? "
            "(4) Regulatory path: clemastine is off-patent; is there an orphan drug / HD-specific "
            "clinical development strategy, or would this be investigator-initiated? "
            "Rate the clinical translatability of clemastine for HD (0-100)."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Assess whether a CHRM1 block / OPC differentiation strategy is genuinely orthogonal "
            "to all existing HD Research Hub hypotheses (h001–h120): "
            "(1) vs h098 (siponimod/fingolimod — S1P receptor modulators, h098): siponimod has "
            "documented OPC-protective effects via S1P5 (EDG-5) and S1P1 — but the mechanism "
            "is receptor-mediated OPC survival/migration (Kappos 2010 NEJM, neuroprotection in "
            "SPMS), NOT CHRM1-mediated differentiation block removal. Are these two mechanisms "
            "additive or redundant? Specific mechanistic distinction required. "
            "(2) vs h042 (Donepezil/Galantamine — AChE inhibitors for HD cognitive decline): "
            "AChE inhibitors INCREASE synaptic acetylcholine → would ACTIVATE CHRM1 on OPCs, "
            "the opposite of clemastine. Is there a drug-drug interaction concern if used "
            "together? This is mechanistically important — h042 could antagonize h121. "
            "(3) vs h039 (complement inhibitors — anti-C1q, C3 inhibitors): complement "
            "activation contributes to oligodendrocyte injury (synaptic and myelin pruning). "
            "Combining complement inhibition (prevent OPC/myelin injury) + clemastine "
            "(promote remyelination) — would these be mechanistically synergistic? "
            "(4) vs h092 (EZH2/PRC2 inhibitors, tazemetostat): EZH2 regulates OPC "
            "differentiation epigenetically (H3K27me3 on OLIG2 targets). PMID 42463580 "
            "identifies EZH2 disruption in HD NSCs. Is h092 upstream of h121 in the same "
            "OPC differentiation pathway? How do they compare mechanistically? "
            "Rate orthogonality (1-10) and justify for each comparison."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Provide a synthesized HD drug repurposing assessment for clemastine / M1 muscarinic "
            "receptor antagonism (h121) with priority score and recommended next experiment: "
            "(1) Strongest evidence pillars: rank the top three most compelling pieces of "
            "evidence supporting this hypothesis for HD. "
            "(2) Critical unknowns: what is the single most important experiment to validate "
            "or invalidate h121? Options: (a) MBP immunostaining in R6/2 or zQ175 HD mice "
            "striatal white matter tracts (is there measurable demyelination?); (b) OPC "
            "differentiation assay on HD patient iPSC-derived OPCs with clemastine treatment; "
            "(c) clemastine oral treatment in PLP-150Q mice (PMID 41495356 model) — does "
            "it reduce striatal neuroinflammation markers? "
            "(3) Priority score (0-100): assess based on (a) HD mechanistic rationale strength, "
            "(b) quality of HD-specific evidence (OPC biology in HD models), (c) clinical "
            "translatability (clemastine safety, REBUILD remyelination proof-of-concept), "
            "(d) orthogonality — is the oligodendrocyte/white matter compartment truly "
            "neglected by existing HD therapies? "
            "(4) Key risk: what is the most important risk that could prevent this from "
            "working in HD? (OPC depletion vs. arrest; cognitive M1 blockade risk; "
            "CHRM1 expression in HD OPCs not confirmed) "
            "(5) Recommended combination partner from h001–h120 and mechanistic rationale."
        ),
    },
]


def run_experiment():
    results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug": DRUG,
        "target": TARGET,
        "questions": [],
    }

    print(f"\n{'='*60}")
    print(f"Experiment #60: Clemastine / CHRM1 / OPC Remyelination (h121)")
    print(f"{'='*60}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"Running {q['id']}: {q['question'][:80]}...")
        messages = [
            {"role": "user", "content": f"{q['question']}\n\nDrug: {DRUG}\nTarget: {TARGET}"}
        ]
        response = call_llm(messages, system=SYSTEM_PROMPT, temperature=0.3)
        result = {
            "question_id": q["id"],
            "question": q["question"],
            "response": response,
        }
        results["questions"].append(result)
        print(f"  Response length: {len(response)} chars\n")

    output_path = Path(__file__).parent.parent / "data" / "experiment_060_clemastine_opc_results.json"
    with open(output_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {output_path}")
    return results


if __name__ == "__main__":
    run_experiment()
