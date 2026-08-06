"""
Experiment #51: MSH3 / MutSβ Inhibition — Blocking Somatic CAG Repeat Expansion in HD
Hypothesis h112: MSH3 ASOs / small-molecule MutSβ inhibitors (Triplex Therapeutics)
targeting somatic CAG expansion in post-mitotic HD striatal neurons

Research questions:
1. Mechanism of MutSβ (MSH2-MSH3) in promoting somatic CAG expansion — how does inhibiting
   MSH3 block expansion without causing global MMR failure?
2. Human genetic evidence: GeM-HD GWAS MSH3 modifier variants — what is the magnitude
   and disease-stage specificity of the effect?
3. Preclinical proof-of-concept: MSH3 KO and partial reduction in R6/1, HdhQ111, zQ175 mice.
4. Therapeutic window: can partial MSH3 inhibition (not full KO) sufficiently reduce
   somatic expansion while preserving mismatch repair fidelity and cancer safety?
5. CNS delivery strategy: ASO vs small-molecule inhibitor vs AAV-shRNA for MSH3 knockdown.
6. Integrated translational assessment and priority vs existing HD pipeline.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_51_msh3_somatic_expansion.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_051"
HYPOTHESIS_ID = "h112"
DRUG = (
    "MSH3 ASO (Triplex Therapeutics / IONIS-type) / small-molecule MutSβ inhibitors "
    "(Bayer preclinical) / AAV9-shMSH3 — somatic CAG expansion blockers targeting MutSβ heterodimer"
)
TARGET = (
    "MSH3 (MutS Homolog 3) — obligate subunit of MutSβ (MSH2-MSH3) mismatch repair heterodimer; "
    "specifically recognizes and stabilizes CAG hairpin slippage intermediates in post-mitotic neurons; "
    "required for somatic CAG repeat expansion in HD striatum; strongest human genetic modifier of HD onset age"
)

SYSTEM_PROMPT = """You are a computational neuroscientist and HD drug discovery researcher
specializing in repeat expansion diseases and DNA repair. Analyze Huntington's Disease drug
candidates rigorously. Be honest about evidence strength, distinguish preclinical from clinical
data, and flag speculative claims. When you don't know, say so. Rate hypotheses 0-100 based
on evidence quality and translational potential."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Explain the mechanistic basis for MSH3 / MutSβ inhibition as a strategy to block "
            "somatic CAG repeat expansion in post-mitotic HD striatal neurons. "
            "MutSβ (MSH2-MSH3 heterodimer) normally functions in mismatch repair. In the context "
            "of expanded CAG repeats, MutSβ has been found to recognize and stabilize CAG hairpin "
            "slippage intermediates formed during transcription-coupled repair or base excision repair "
            "(BER) of oxidative damage, facilitating TNR expansion rather than contraction. "
            "How does this differ from the canonical role of MMR in correcting replication errors? "
            "Why are post-mitotic neurons the cells with the most somatic CAG expansion — what "
            "DNA repair processes in non-dividing neurons drive expansion? "
            "What happens to somatic expansion when MSH3 is genetically deleted or reduced — "
            "does MutSβ loss completely prevent expansion or only slow it? "
            "Rate the mechanistic plausibility of MSH3 inhibition for HD: 0-100."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Critically assess the human genetic evidence that MSH3 variants modify HD onset age. "
            "The Genetic Modifiers of Huntington's Disease (GeM-HD) Consortium (2019 Cell, PMID "
            "31704568) performed GWAS on 4,082 HD gene carriers and identified several independent "
            "loci modifying CAG-adjusted onset age. MSH3 intronic variant rs557874766 (tagging the "
            "nonsynonymous p.Ala919Val variant) showed the strongest effect at the MSH3 locus. "
            "What is the direction and magnitude of the effect — does the minor allele delay or "
            "accelerate HD onset, and by how many years per allele? "
            "How does the GeM-HD 2023 follow-up study expand on these findings — was the MSH3 "
            "signal replicated and fine-mapped? "
            "What do the FAN1 and MLH1 modifier signals in the same GWAS tell us about the broader "
            "DNA damage response / MMR pathway as a modifier of HD? "
            "Is the MSH3 modifier effect consistent with a somatic expansion mechanism or "
            "could it reflect an independent biological pathway? "
            "Rate the human genetic evidence strength for MSH3 as an HD modifier target: 0-100."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Evaluate the preclinical evidence from MSH3 genetic ablation in HD mouse models. "
            "Key studies include: Wheeler et al. 2003 Nat Genet (MSH3 KO in R6/1 mice completely "
            "prevents somatic CAG expansion in striatum and cerebellum); Pinto et al. 2013 "
            "(MSH3 KO in HdhQ111 knock-in mice abolishes somatic expansion in liver and kidney, "
            "suggesting consistent mechanism across tissues); Owen et al. 2021 PLoS Genet "
            "(MSH3 heterozygous reduction in zQ175 knock-in mice substantially reduces but does "
            "not eliminate somatic expansion — haploinsufficiency is partially therapeutic). "
            "Do MSH3 KO HD mice show improved behavioral phenotypes (rotarod, grip strength, "
            "survival) beyond just the expansion reduction? "
            "Does MSH3 ablation reduce neuropathology (striatal volume, DARPP-32 loss, mHTT "
            "aggregate burden) in the HD mouse brain? "
            "What does the heterozygous reduction data (Owen 2021) imply about the therapeutic "
            "target level of MSH3 inhibition needed for meaningful clinical benefit? "
            "Rate the preclinical evidence strength: 0-100."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Analyze the cancer safety and MMR fidelity risk of partial MSH3 inhibition in HD patients. "
            "MSH3-deficient tumors show elevated microsatellite instability (MSI), particularly at "
            "tetranucleotide (EMAST) repeat loci, and MSH3 loss-of-function variants are found in "
            "colorectal and ovarian cancers with MMR deficiency. "
            "However, the HD modifier variant p.Ala919Val is a partial loss-of-function allele that "
            "is polymorphic in the general population (~10% minor allele frequency in Europeans), "
            "and healthy human carriers of MSH3 hypomorphic variants have not shown dramatically "
            "increased cancer rates in population studies. "
            "What level of MSH3 inhibition is needed to block CAG somatic expansion without "
            "causing clinically significant MSI or cancer predisposition? "
            "How does the therapeutic index compare between neurological benefit (expansion "
            "reduction at partial inhibition) vs oncology risk (MSI at full inhibition)? "
            "Can a CNS-targeted ASO approach (intrathecal/ICV delivery) achieve brain-selective "
            "MSH3 knockdown that avoids systemic MMR effects on gut epithelium or bone marrow "
            "where cell turnover is high and MMR is critical? "
            "Rate the cancer safety risk at therapeutic MSH3 inhibition levels: 0-100 "
            "(100 = unacceptable risk, 0 = negligible risk)."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Evaluate the CNS delivery strategy options for MSH3 inhibitors in HD. "
            "Three leading approaches are: "
            "(1) Antisense oligonucleotides (ASOs) targeting MSH3 mRNA — delivered intrathecally "
            "(same route as tominersen HTT-lowering ASO). ASOs can achieve good CNS distribution "
            "with q12w dosing; Triplex Therapeutics has disclosed MSH3 ASO programs in 2024. "
            "(2) Small molecule MutSβ protein-protein interaction (PPI) disruptors — targeting the "
            "MSH2/MSH3 interface or ATPase domain; Bayer reported early MSH3 inhibitor hits in "
            "2023-2024 using a DNA hairpin competition assay. "
            "(3) AAV9-shRNA or AAV-PHP.eB-shMSH3 for durable CNS-selective knockdown — one-time "
            "dosing but irreversible and harder to titrate. "
            "Which approach is most clinically practical given HD patient tolerability and the "
            "existing intrathecal delivery infrastructure from tominersen/WVE-003 trials? "
            "What is the predicted timeline from current preclinical to IND filing for the most "
            "advanced MSH3 inhibitor program? "
            "How does MSH3 inhibition compare strategically to HTT-lowering ASOs (like tominersen) — "
            "complementary or competitive? "
            "Rate the CNS delivery feasibility: 0-100."
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Provide an integrated translational assessment of MSH3 inhibition / MutSβ blockade "
            "as a disease-modifying strategy for Huntington's Disease. "
            "Score h112 on: "
            "(1) Human genetic validation (GWAS modifier evidence) (0-100), "
            "(2) Preclinical proof-of-concept (MSH3 KO HD mice) (0-100), "
            "(3) Mechanistic specificity (somatic expansion vs. general MMR disruption) (0-100), "
            "(4) Safety profile and therapeutic window for partial inhibition (0-100), "
            "(5) Differentiation from existing HD pipeline (h084 WVE-003 ASO, h086 CRISPR, "
            "h087 PTC518 splice modifier — all target mHTT expression, not expansion) (0-100). "
            "Compute a weighted composite score. "
            "What is the single most important experiment the HD Research Hub can run to "
            "advance h112 — given that we use PubMed/ClinicalTrials.gov data and can run "
            "literature-based LLM analysis on the Jetson Orin? "
            "Should h112 be prioritized above h110 (GLP-1R) or h111 (TREM2) in the next "
            "Jetson overnight autoresearch run?"
        ),
    },
]


def run_experiment():
    results = []
    print(f"\n{'='*60}")
    print(f"Experiment #{EXPERIMENT_ID}: MSH3 Somatic CAG Expansion Blockade")
    print(f"Hypothesis: {HYPOTHESIS_ID} | Drug: {DRUG[:80]}...")
    print(f"{'='*60}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"\n--- {q['id']} ---")
        print(q["question"][:120] + "...")

        prompt = f"""Hypothesis h112: {DRUG}
Target: {TARGET}

Research Question {q['id']}:
{q['question']}

Provide a rigorous, evidence-based analysis. Cite specific studies where possible.
End with a numerical score (0-100) as requested and a one-sentence key takeaway."""

        response = call_llm(prompt, system=SYSTEM_PROMPT)
        results.append(
            {
                "question_id": q["id"],
                "question": q["question"],
                "response": response,
            }
        )
        print(f"\nResponse ({len(response)} chars):\n{response[:300]}...")

    output = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug": DRUG,
        "target": TARGET,
        "questions": results,
    }

    out_path = Path(__file__).parent.parent / "data" / f"{EXPERIMENT_ID}_results.json"
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n\nResults saved to {out_path}")
    return output


if __name__ == "__main__":
    run_experiment()
