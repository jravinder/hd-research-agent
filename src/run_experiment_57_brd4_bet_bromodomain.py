"""
Experiment #57: BRD4 / BET Bromodomain Inhibitors in Huntington's Disease
Hypothesis h118: JQ1 / Molibresib / OTX015 / dBET6 PROTAC —
BET bromodomain inhibitors displace BRD4/BRD2/BRD3 from aberrantly occupied
neuroinflammatory super-enhancers in HD MSNs, restoring normal transcriptional
landscape, suppressing c-Myc-driven HSP70 repression, and reducing mHTT aggregate
burden. The missing READER BLOCKER arm of the HD epigenetic triangle.

Mechanistic focus: BRD4 as the acetylated-chromatin reader that redistributes
to pro-inflammatory super-enhancers in HD — complementary to h064 (HDAC ERASERS),
h070 (CBP WRITERS), h078 (LSD1 methyl-ERASER), h092 (EZH2 methyl-WRITER).

Research questions:
1. BRD4 redistribution in HD: ChIP-seq evidence for aberrant BRD4/H3K27ac at
   neuroinflammatory super-enhancers in R6/2 mice and HD human brain.
2. Preclinical HD evidence: Chen 2020 Nat Commun (JQ1 in R6/2 mice) — rotarod,
   mHTT aggregates, DARPP-32, HD transcriptome normalization.
3. Mechanistic orthogonality: BET READER BLOCKER vs h064/h070/h078/h092 (ERASERS/WRITERS).
4. Clinical repurposing: molibresib, OTX015, BMS-986158 CNS penetration + PROTAC
   degraders (dBET6, ARV-825) as dose-sparing chronic treatment strategy.
5. Key unknowns: BRD2 off-target neuroprotection concern; chronic toxicity vs
   short-term cancer dosing; BD1 vs BD2 selectivity for HD application.
6. Integrated priority score and recommended next Jetson Orin experiment.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_57_brd4_bet_bromodomain.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_057"
HYPOTHESIS_ID = "h118"
DRUG = (
    "JQ1 (prototype BET bromodomain inhibitor, Bradner/DFCI) / "
    "Molibresib (GSK525762, GlaxoSmithKline, Phase 2 NUT carcinoma/DLBCL) / "
    "OTX015 (Birabresib / MK-8628, Merck/Oncoethix, Phase 1/2 glioblastoma) / "
    "ZEN-3694 (Zenith Epigenetics, Phase 1/2) / "
    "dBET6 (BRD4 PROTAC degrader, Gray Lab Harvard) / "
    "ARV-825 (BRD4 PROTAC, Arvinas) / "
    "BMS-986158 (Bristol-Myers Squibb, Phase 2 solid tumors)"
)
TARGET = (
    "BRD4 (Bromodomain-containing protein 4) / BRD2 / BRD3 — BET (Bromodomain and "
    "Extra-Terminal domain) family bromodomain proteins that read H3K27ac / H4K5/8/12/16ac "
    "chromatin marks at enhancers and super-enhancers via tandem BD1/BD2 domains → "
    "recruit P-TEFb (CDK9-CycT1) → phospho-Ser2 RNA Pol II pause-release → transcriptional "
    "elongation; in HD, BRD4 redistributes to neuroinflammatory super-enhancers (NF-κB, "
    "IL-6, CXCL10, TNF-α) and abandons striatal-identity loci (BDNF, PGC-1α, DARPP-32); "
    "BET inhibition normalizes this landscape; c-Myc suppression → HSP70 derepression → "
    "mHTT chaperone disaggregation"
)

SYSTEM_PROMPT = """You are an expert in BET bromodomain biology, chromatin regulation in
neurodegeneration, and HD epigenetics. Analyze BRD4/BET inhibition for Huntington's Disease
with rigorous mechanistic depth. The key distinguishing concept: BET inhibitors are READER
BLOCKERS that prevent BRD4 from reading acetylated chromatin — completely distinct from
HDAC inhibitors (ERASERS of acetylation) and CBP/p300 activators (WRITERS of acetylation).
This reader-writer-eraser triangle is fundamental to understanding why h118 (BRD4 inhibition)
is mechanistically orthogonal to h064, h070, h078, h092 already in the HD Research Hub tracker.
Rate hypotheses 0-100 based on evidence quality and translational feasibility. Be honest about
limitations: dose-limiting toxicity of BET inhibitors, BRD2 off-target neuroprotection concern,
and the difference between short-term cancer dosing and chronic neurodegeneration treatment."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Analyze BRD4 redistribution as a mechanism of transcriptional dysregulation in HD. "
            "Key evidence to evaluate: "
            "(1) ChIP-seq of H3K27ac and BRD4 in R6/2 HD mice vs wild-type: what does the "
            "super-enhancer landscape look like? Which neuroinflammatory super-enhancers gain "
            "BRD4 occupancy in HD striatum? Which striatal-identity enhancers (BDNF, DARPP-32, "
            "PGC-1α promoters) lose BRD4/H3K27ac in HD? "
            "(2) The CBP/p300 sequestration connection: Steffan et al. 2001 Nature showed mHTT "
            "polyQ directly binds and sequesters CBP/p300 and PCAF/GCN5 HAT coactivators — "
            "this reduces H3/H4 acetylation globally at neuroprotective loci. How does this "
            "connect mechanistically to BRD4 redistribution? If there is less H3K27ac at "
            "neuroprotective loci (because CBP is sequestered by mHTT), would BRD4 naturally "
            "redistribute to remaining H3K27ac-marked enhancers (neuroinflammatory loci)? "
            "(3) The c-Myc / HSP70 connection: how does BRD4 control c-Myc transcription via "
            "the +400bp super-enhancer, and how does c-Myc suppress HSP70 (HSPA1A/HSPA1B) "
            "expression? What is the evidence that JQ1-mediated c-Myc suppression derepresses "
            "HSP70 and promotes mHTT disaggregation? "
            "(4) NF-κB super-enhancer activation in HD: is there direct ChIP-seq or ATAC-seq "
            "evidence that NF-κB target loci (IL-6, CXCL10, TNF-α) have gained H3K27ac and "
            "BRD4 occupancy in HD striatum, making them amenable to BET inhibition? "
            "Rate the overall mechanistic evidence for BRD4 redistribution as HD pathomechanism: "
            "0-100."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Critically evaluate the Chen et al. 2020 Nature Communications study — the primary "
            "preclinical HD evidence for BET inhibition. "
            "Report on: "
            "(1) Experimental design: what HD mouse model, what JQ1 dose and schedule, what "
            "treatment window (preventive vs therapeutic), what primary and secondary endpoints? "
            "(2) Rotarod performance: what were the effect sizes at 11 weeks? Was the result "
            "statistically significant (p-value, sample size)? How does this compare to other "
            "HD drug candidates in R6/2 mice (e.g., riluzole, cystamine, tofersen)? "
            "(3) mHTT aggregate reduction: 35% reduction in nuclear aggregates — how was this "
            "quantified (antibody, IHC vs ELISA)? What brain regions were examined? "
            "(4) Transcriptome normalization: how many dysregulated genes were corrected? "
            "Which pathways were most robustly normalized — neuroinflammation, synapse "
            "maintenance, metabolic, or transcriptional programs? "
            "(5) DARPP-32 preservation: was MSN density quantified, or only DARPP-32 "
            "immunofluorescence intensity? "
            "(6) Critical limitations: was there any weight loss (known JQ1 off-target effect "
            "from BRD4-dependent adipose thermogenesis pathway)? Were any toxic effects noted? "
            "Was the treatment started before symptom onset (prophylactic) or after? "
            "Have other groups independently replicated these findings in HD mouse models? "
            "Rate the Chen 2020 preclinical evidence quality for h118: 0-100."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Provide a rigorous mechanistic orthogonality analysis of h118 (BRD4/BET READER "
            "BLOCKER) vs the four existing HD epigenetic hypotheses in the tracker: "
            "(a) h064 (HDAC1/2/3 inhibitors — vorinostat/SAHA, panobinostat, entinostat): "
            "HDAC inhibitors ERASE histone deacetylation, increasing global H3/H4 acetylation. "
            "What is the combinatorial logic: if HDACs are blocked (more acetylation placed), "
            "and simultaneously BET inhibitors prevent BRD4 from reading that acetylation at "
            "neuroinflammatory super-enhancers, would there be additive or synergistic "
            "neuroprotection? Or would increased global acetylation give BRD4 more targets? "
            "(b) h070 (CREBBP/CBP activators — CPI-1612, NEO2734): CBP/p300 HAT WRITERS that "
            "place H3K27ac at neuroprotective loci. If CBP activity is restored at BDNF/DARPP-32 "
            "loci by h070, and BRD4 is simultaneously displaced from neuroinflammatory "
            "super-enhancers by h118, is there rational for combination therapy? "
            "(c) h078 (LSD1/KDM1A inhibitors — iadademstat, pulrodemstat): LSD1 ERASES H3K4me1 "
            "and H3K4me2 at active enhancers. LSD1 is part of the CoREST/RCOR1 complex that "
            "co-localizes with BRD4 at active enhancers. Is there mechanistic crosstalk between "
            "LSD1 inhibition and BET inhibition at the same enhancers? "
            "(d) h092 (EZH2/PRC2 inhibitors — tazemetostat): EZH2 WRITES H3K27me3 repressive "
            "marks. H3K27me3 and H3K27ac are mutually exclusive on the same histone tail — "
            "what is the mechanistic relationship between EZH2 inhibition (more H3K27ac) "
            "and BRD4 redistribution (reading H3K27ac)? "
            "For each pair: (1) exact chromatin modification being targeted, (2) READER/WRITER/"
            "ERASER classification, (3) is there mechanistic synergy, antagonism, or independence? "
            "Overall orthogonality of h118 vs h064/h070/h078/h092: rate each pair 0-100."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Evaluate clinical repurposing feasibility of BET inhibitors and PROTAC degraders "
            "for Huntington's Disease, focusing on CNS penetration, tolerability, and dosing. "
            "(1) CNS penetration of clinical BET inhibitors: "
            "- Molibresib (GSK525762, GlaxoSmithKline): Phase 2 NUT carcinoma and DLBCL; "
            "report any published CSF/plasma ratios or CNS tumor penetration data; "
            "- OTX015/Birabresib (MK-8628): Phase 1 glioblastoma arm (Wen 2021 or equivalent); "
            "what brain exposure was achieved? "
            "- JQ1 brain/plasma ratio in mice: ~0.8 (highly CNS penetrant); LogP=3.1; "
            "does this predict human CNS exposure? "
            "(2) PROTAC degraders as dose-sparing strategy for chronic neurological use: "
            "- dBET6 (Gray Lab, 2018 Science): degrades BRD4 at nM concentrations, 10-100x "
            "lower than JQ1 for equivalent effect; what is dBET6's CNS penetration in mice? "
            "- ARV-825 (Arvinas): clinical-stage PROTAC; any CNS tumor data? "
            "- Could PROTAC degraders achieve sustained BRD4 degradation in HD brain at doses "
            "that avoid hematopoietic toxicity (thrombocytopenia)? "
            "(3) Dose-limiting toxicity challenge: "
            "- BET inhibitors at therapeutic cancer doses cause thrombocytopenia (BRD4 in "
            "megakaryocyte THPO-THPOR pathway), GI toxicity, fatigue; "
            "- HD patients require years of chronic dosing — is the safety window sufficient? "
            "- BD2-selective inhibitors (ABBV-744, GSK046) avoid thrombocytopenia — are they "
            "viable for HD where BRD2 neuroprotection is a concern? "
            "(4) Propose an optimal clinical development path: Phase 0 PK/CNS penetration "
            "study, Phase 1 dose-finding in HD, or biomarker-driven Phase 2? "
            "Rate clinical repurposing feasibility for BET inhibitors/PROTACs in HD: 0-100."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Analyze the TWO most critical risks for h118 (BRD4/BET bromodomain inhibitors) "
            "that distinguish it from other epigenetic HD hypotheses. "
            "(1) BRD2 off-target neuroprotection concern: "
            "PMID 31697812 (or related paper) suggests BRD2 has neuroprotective functions in "
            "HD or related contexts. If pan-BET inhibitors (JQ1, molibresib) block BRD2 and "
            "BRD3 in addition to BRD4, could they paradoxically reduce neuroprotective BRD2 "
            "activity? Does BRD2 have distinct functions from BRD4 in striatal MSNs? "
            "What does BRD2 knockdown vs BRD4 knockdown in STHdhQ111 HD cells show? "
            "Should h118 focus exclusively on BRD4-selective inhibitors (BD1/BD2-selective) "
            "to avoid this concern? "
            "(2) Chronic vs acute dosing paradigm: "
            "All clinical BET inhibitor experience is from 1-6 month treatment courses in "
            "cancer patients. HD requires years of treatment. What is known about BET inhibitor "
            "tolerability in chronic rodent studies (>3 months)? Do animals develop compensatory "
            "upregulation of BRD4 (protein stabilization, transcriptional upregulation)? "
            "Is BRD4 degradation (PROTAC approach) more likely to maintain efficacy chronically "
            "than occupancy inhibition (develops tolerance)? "
            "For each risk: (a) severity (1-5), (b) probability (%), (c) mitigation strategy. "
            "How much do these risks reduce the h118 priority score from 67?"
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Provide an integrated translational assessment and priority score for h118 "
            "(BRD4/BET bromodomain inhibitors) in the HD Research Hub pipeline. "
            "Score h118 on: "
            "(1) Mechanistic novelty — BET READER BLOCKER not previously in tracker (h001-h117); "
            "confirm orthogonality vs h064/h070/h078/h092; rate 0-100; "
            "(2) Preclinical evidence quality in HD-specific models (R6/2 mice, Chen 2020); "
            "rate 0-100; "
            "(3) Clinical repurposing feasibility — multiple Phase 2 compounds, PROTAC "
            "degraders, CNS penetration documented; rate 0-100; "
            "(4) HD target engagement — strength of evidence that BRD4 redistribution to "
            "neuroinflammatory super-enhancers is a CAUSAL driver of HD transcriptional "
            "dysregulation, not just a correlate; rate 0-100; "
            "(5) Safety risk for chronic neurological use (inverse score — higher = safer); "
            "rate 0-100. "
            "Compute weighted composite score for h118. "
            "Compare to recent additions: h113 (laquinimod, 65), h115 (SGLT2i, 62), "
            "h116 (Sigma-1R, 64), h117 (FGF21, 66). "
            "What single Jetson Orin (Ollama/Gemma) experiment should run NEXT to best resolve "
            "the most critical unknown for h118 before committing to in vitro validation?"
        ),
    },
]


def run_experiment():
    results = []
    print(f"\n{'='*70}")
    print("Experiment #57: BRD4 / BET Bromodomain Inhibitors in HD")
    print(f"Hypothesis: {HYPOTHESIS_ID} | Drug: {DRUG[:80]}...")
    print(f"{'='*70}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"\n--- {q['id']} ---")
        print(q["question"][:120] + "...")

        prompt = f"""Hypothesis h118: {DRUG}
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
