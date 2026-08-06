"""
Experiment #56: FGF21 / FGFR1c / β-Klotho Neuroprotection Axis in HD
Hypothesis h117: Pegbelfermin / Efruxifermin / LY2405319 / Aldafermin —
FGF21 analogs signal via the FGFR1c + β-Klotho (KLB) co-receptor complex
in striatal MSNs to rescue mHTT-driven PGC-1α deficit, restore mitochondrial
biogenesis, and provide pleiotropic neuroprotection in Huntington's Disease.

Mechanistic focus: FGFR1c/KLB → JAK1-STAT3 → PGC-1α / NRF1 / TFAM axis.
This is DISTINCT from all other PGC-1α-targeting hypotheses (h004 rapamycin/
mTOR, h021 NMN/SIRT1, h061 direct AMPK, h115 SGLT2i/β-HB) by engaging a
unique receptor tyrosine kinase → JAK1 cascade.

Research questions:
1. FGF21/FGFR1c/KLB circuit in HD striatum: mHTT-FGF21 pathway disruption
   and compensatory FGF21 elevation evidence in HD patients.
2. Preclinical HD evidence: Zheng 2022 Redox Biol (N171-82Q mice + FGF21),
   assessment of rotarod, mHTT aggregates, PGC-1α, microglial markers.
3. Mechanistic dissection vs all existing PGC-1α hypotheses (h004, h021,
   h057, h061, h115) — why FGFR1c/KLB route is genuinely orthogonal.
4. Clinical repurposing feasibility: pegbelfermin, efruxifermin, aldafermin
   safety profiles and CNS penetration from NASH Phase 2/3 trials.
5. Key unknowns: β-Klotho (KLB) expression in human HD striatum; BBB
   penetration of FGF21 analogs; peripheral vs central FGF21 effects.
6. Integrated priority score and recommended next experiment.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_56_fgf21_fgfr1_klb_neuroprotection.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_056"
HYPOTHESIS_ID = "h117"
DRUG = (
    "Pegbelfermin (BMS-986036, PEGylated FGF21 analog, Pfizer/BMS) / "
    "Efruxifermin (AKR-001, Fc-FGF21 fusion, Akero Therapeutics Phase 3) / "
    "LY2405319 (recombinant FGF21 analog, Eli Lilly) / "
    "Aldafermin (NGM282, NGM Biopharmaceuticals FGF21 analog) / "
    "NNC9204-0021 (Novo Nordisk long-acting FGF21 analog)"
)
TARGET = (
    "FGF21 endocrine ligand → FGFR1c (Fibroblast Growth Factor Receptor 1c isoform) + "
    "β-Klotho (KLB, obligate co-receptor) complex in striatal MSNs, cortical neurons, "
    "and astrocytes; downstream: JAK1-STAT3-PGC-1α (mitochondrial biogenesis); "
    "PI3K/Akt/FOXO1 (anti-apoptotic); AMPK (autophagy flux); PPAR-α/γ coactivation; "
    "NRF2 nuclear translocation; CREB phosphorylation → BDNF/TrkB transcription"
)

SYSTEM_PROMPT = """You are a neurobiologist and metabolic disease expert specializing in
FGF21 endocrine signaling, FGFR1c/KLB receptor biology, and HD striatal neurodegeneration.
Analyze FGF21 analog repurposing for Huntington's Disease with focus on the FGFR1c/KLB
co-receptor mechanism and PGC-1α rescue. Clearly distinguish FGF21 from GLP-1R agonists
(different receptor family) and from direct AMPK activators (upstream RTK vs direct kinase).
Rate hypotheses 0-100 based on evidence quality and translational potential. Be honest
about key unknowns (BBB penetration, KLB expression in human HD striatum). Cite specific
studies where they exist, and clearly flag where evidence is extrapolated or weak."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Analyze the FGF21 / FGFR1c / β-Klotho (KLB) signaling circuit specifically "
            "in the context of Huntington's Disease striatal pathology. "
            "Key evidence to evaluate: "
            "(1) FGFR1c + KLB expression in CNS: Bookout et al. 2013 Cell Metab identified "
            "FGFR1c-KLB complex in hypothalamic neurons; Owen et al. 2014 Diabetes showed "
            "FGFR1c in cortical/striatal neurons by single-cell RNA profiling. Is KLB "
            "expression confirmed in STRIATAL MSNs specifically — the cells most vulnerable "
            "in HD? What does single-cell RNA-seq from HD mouse models (Chen 2023 Cell "
            "Reports; Veldman 2020) show about FGFR1c and KLB expression in MSN subtypes? "
            "(2) mHTT-FGF21 circuit disruption: does mHTT directly impair FGFR1c/KLB "
            "signaling (receptor internalization, JAK1 phosphorylation) in HD MSNs? "
            "(3) Compensatory FGF21 elevation in HD patients: Ferré-Marcet et al. 2023 "
            "J Neuroinflammation reported elevated FGF21 in HD CSF/plasma — what does this "
            "compensatory upregulation imply about FGFR1c receptor saturation and the "
            "likelihood that exogenous FGF21 analogs would provide additional CNS benefit? "
            "(4) The PGC-1α deficit as the linchpin: Cui et al. 2006 Cell established that "
            "mHTT directly represses PGC-1α transcription in striatal neurons — one of the "
            "most replicated HD findings. Explain mechanistically why FGFR1c → JAK1-STAT3 "
            "→ PGC-1α is a direct route to rescue this deficit. "
            "Rate the overall strength of evidence linking FGF21/FGFR1c/KLB to HD "
            "striatal pathology: 0-100."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Evaluate all available preclinical evidence for FGF21 or FGF21 analogs in HD "
            "and related polyglutamine/neurodegeneration models. "
            "Key reported data: "
            "(1) Zheng et al. 2022 Redox Biology: recombinant FGF21 (0.5 mg/kg/day i.p., "
            "4 weeks) in N171-82Q HD mice — report on: rotarod performance at 10 weeks, "
            "striatal mHTT aggregate burden (IHC), PGC-1α/NRF1/TFAM mRNA levels, DRP1 "
            "phosphorylation (mitochondrial fission), microglial Iba1+ cell density, and "
            "any BDNF or synaptic marker changes. What were the effect sizes? Were results "
            "statistically significant vs vehicle? "
            "(2) FGF21 in Alzheimer's, Parkinson's, or ALS models: any published evidence "
            "of neuroprotection? Do these cross-disease signals strengthen the HD case? "
            "(3) FGF21 in polyQ cellular models: any HEK293-HTT or STHdhQ111 cell data "
            "showing FGF21 reduces mHTT aggregation, restores mitochondrial membrane "
            "potential, or reduces caspase-3 activation? "
            "(4) Limitations of the N171-82Q model for HD translation: how much weight "
            "should we place on the Zheng 2022 preclinical findings given that N171-82Q "
            "expresses only a truncated N-terminal HTT fragment (not full-length mHTT) "
            "and has an accelerated, artificial disease course? "
            "Rate the overall preclinical evidence quality for FGF21 in HD: 0-100."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Provide a rigorous mechanistic dissection of h117 (FGF21/FGFR1c/KLB) compared "
            "to ALL five existing hypotheses in this tracker that target the PGC-1α axis: "
            "(a) h004 (rapamycin / mTOR inhibitors): mTOR-S6K1 phosphorylation represses "
            "PGC-1α in HD — rapamycin releases this repression. Pathway: mTOR → S6K1 → "
            "PGC-1α (serine phosphorylation inhibitory site). "
            "(b) h021 (Nicotinamide Riboside / NMN): NAD+ elevation → SIRT1 deacetylase → "
            "PGC-1α (K183 deacetylation activates it). "
            "(c) h061 (A769662 / direct AMPK β-subunit activators): direct AMPK → phospho-"
            "PGC-1α (T177, S538 activating phosphorylation). "
            "(d) h096 (NRF2 activators — DMF/sulforaphane): NRF2 → ARE → shares some "
            "target genes with PGC-1α (NQO1, GCLC) but different transcription factor. "
            "(e) h115 (SGLT2 inhibitors — empagliflozin): β-hydroxybutyrate → NLRP3 "
            "suppression → AMPK activation → PGC-1α; also direct ketone body effect. "
            "For each comparison: (1) what is the exact upstream receptor/sensor for PGC-1α "
            "activation; (2) which kinase/deacetylase performs the activating modification "
            "on PGC-1α; (3) is there synergy potential with FGF21 (h117)? "
            "Rate the mechanistic orthogonality of h117 vs h004/h021/h061/h096/h115: 0-100 "
            "for each pair, and provide an overall orthogonality score."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Evaluate the clinical repurposing feasibility of FGF21 analogs for HD, "
            "focusing on CNS penetration, pharmacokinetics, and safety profiles from "
            "completed Phase 2/3 NASH trials. "
            "FGF21 analogs in clinical development (as of 2024-2025): "
            "(1) Pegbelfermin (BMS-986036, Pfizer/BMS): PEGylated FGF21, SC weekly dosing "
            "in NASH Phase 2 (FALCON trials); dose: 10-20 mg SC weekly; "
            "(2) Efruxifermin (AKR-001, Akero): Fc-FGF21 fusion, SC every 2-4 weeks; "
            "HARMONY Phase 3 trial (NCT04858477) — largest FGF21 program in NASH/MASH; "
            "(3) Aldafermin (NGM282, NGM): engineered FGF21 analog, SC daily, ALPINE trials; "
            "(4) LY2405319 (Eli Lilly): earliest clinical FGF21 analog, Phase 1/2 data; "
            "Questions to answer: "
            "(a) Do any FGF21 analogs achieve measurable CNS concentrations after systemic "
            "dosing in preclinical studies? What is the estimated CSF/plasma ratio? "
            "(b) Are there reported neurological or cognitive effects (positive or negative) "
            "in any NASH clinical trial participants? "
            "(c) What are the dose-limiting toxicities for FGF21 analogs — could HD patients "
            "tolerate the doses needed for neuroprotection? "
            "(d) Propose the most feasible trial design for an FGF21 analog in HD: open-label "
            "safety/PK study, Phase 2 biomarker trial (PGC-1α mRNA in CSF), or "
            "repurposing an existing cohort from NASH trials with HD co-morbidity readouts. "
            "Rate clinical repurposing feasibility for FGF21 analogs in HD: 0-100."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Identify and critically analyze the THREE most important unknowns that must be "
            "resolved before FGF21/FGFR1c/KLB (h117) can advance to a clinical HD trial. "
            "The most critical unknowns likely include: "
            "(1) β-Klotho (KLB) expression in human HD striatum: if KLB protein is absent "
            "or downregulated in the dorsal striatum MSNs most affected in HD, the FGFR1c "
            "co-receptor complex cannot form and FGF21 analogs would have no target. "
            "What does the Human Protein Atlas, GTEx, or Allen Brain Atlas show for KLB "
            "expression in human caudate and putamen? Does mHTT affect KLB expression? "
            "(2) Blood-brain barrier (BBB) penetration of FGF21 analogs: PEGylated and "
            "Fc-fusion proteins have very poor BBB penetration (CSF/plasma ratios often "
            "<0.1%). Is FGFR1c-mediated transcytosis across the BBB documented for FGF21? "
            "Would intrathecal FGF21 analog delivery be required for adequate CNS exposure, "
            "and is this feasible for chronic HD treatment? "
            "(3) Peripheral vs central FGF21 effects: FGF21's profound effects on hepatic "
            "lipid metabolism, adipose tissue browning, and glucose homeostasis might confound "
            "HD phenotypic readouts — HD patients already have metabolic disruptions (weight "
            "loss, increased energy expenditure). How would we isolate CNS-specific FGF21 "
            "effects in a clinical trial? "
            "For each unknown: (a) what data exists, (b) what experiment would resolve it, "
            "(c) how much does uncertainty here reduce confidence in h117? "
            "Rate overall confidence in h117 given these unknowns: 0-100."
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Provide an integrated translational assessment and priority score for h117 "
            "(FGF21 / FGFR1c / β-Klotho analogs) in the HD Research Hub pipeline. "
            "Score h117 on: "
            "(1) Mechanistic novelty — FGFR1c/KLB receptor complex unique vs all h001-h116 "
            "(confirm no existing hypothesis targets this RTK + co-receptor); rate 0-100; "
            "(2) Preclinical evidence quality in HD-specific models (N171-82Q, zQ175, cellular); "
            "rate 0-100; "
            "(3) Clinical repurposing feasibility — long-acting FGF21 analogs with Phase 2/3 "
            "safety data; rate 0-100; "
            "(4) HD target engagement — strength of evidence that PGC-1α deficit (h117's "
            "primary therapeutic mechanism) is a CAUSAL driver of HD striatal neurodegeneration, "
            "not just a biomarker; rate 0-100; "
            "(5) Key risk factor — KLB/FGFR1c expression in human HD striatum uncertainty "
            "(reduce score if KLB not confirmed in MSNs); rate 0-100. "
            "Compute a weighted composite score for h117. "
            "Compare to h113 (laquinimod, 65), h114 (calpain, 65), h115 (SGLT2i, 62), "
            "h116 (Sigma-1R, 64). "
            "What single Ollama/Jetson Orin follow-up experiment should run next to resolve "
            "the most critical unknown for h117?"
        ),
    },
]


def run_experiment():
    results = []
    print(f"\n{'='*70}")
    print("Experiment #56: FGF21 / FGFR1c / β-Klotho Neuroprotection in HD")
    print(f"Hypothesis: {HYPOTHESIS_ID} | Drug: {DRUG[:80]}...")
    print(f"{'='*70}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"\n--- {q['id']} ---")
        print(q["question"][:120] + "...")

        prompt = f"""Hypothesis h117: {DRUG}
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
