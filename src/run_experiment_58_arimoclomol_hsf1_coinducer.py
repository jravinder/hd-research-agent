"""
Experiment #58: Arimoclomol (BRX-345) — HSF1 Co-activator / Stress-Selective HSP70 Co-inducer
Hypothesis h119: Arimoclomol amplifies the endogenous heat shock response in HD MSNs by
stabilizing trimerized HSF1 at heat shock elements (HSEs), selectively increasing HSP70
(HSPA1A/HSPA1B), HSPA5/GRP78, DNAJB1 (HSP40), and CHIP/STUB1 expression only in cells
already experiencing proteotoxic stress — a stress-gated neuroprotective amplifier.

Mechanistic focus: HSF1 co-activation as distinct from constitutive HSP induction.
Arimoclomol's "stress-gated" mechanism means amplification occurs only in HD MSNs
under proteotoxic load, not in healthy cells — unlike vorinostat/HDAC inhibitors that
broadly deacetylate HSP90 (releasing HSF1 from HSP90 repression systemically).

Research questions:
1. Mechanism of action: how arimoclomol stabilizes the HSF1 trimer vs sumoylation
   (K298)/phospho-Ser307 inactivation; stress-gated selectivity vs constitutive inducers.
2. Preclinical HD evidence: van Eersel 2017 eLife in R6/2 and zQ175 HD mice.
3. Clinical evidence: Phase 3 NPC1 (ClostrAIM), Phase 2/3 ALS; FDA Orphan Drug for HD.
4. Orthogonality: HSF1 co-activation vs h097 (ISRIB/eIF2B PERK-ISR branch), h096 (NRF2),
   h064 (HDAC inhibitors — indirect HSF1 release), h118 (BRD4 — HSP70 via c-Myc derepression).
5. Key unknowns: failed NPC1 primary endpoint implications; dose-response for HD.
6. Priority score and recommended next Jetson Orin experiment.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_58_arimoclomol_hsf1_coinducer.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_058"
HYPOTHESIS_ID = "h119"
DRUG = (
    "Arimoclomol (BRX-345 / AvacTM, Orphazyme A/S / KemPharm) — "
    "hydroxylamine co-inducer of the heat shock response; "
    "BIIB-104 (Biogen license for ALS); "
    "related compounds: BGP-15 (N-Gene Research), "
    "carbenoxolone (HSF1 activator via alternate mechanism)"
)
TARGET = (
    "HSF1 (Heat Shock Factor 1) — master transcriptional activator of the heat shock "
    "response; arimoclomol stabilizes the phosphorylated, sumoylation-resistant, trimerized "
    "form of HSF1 at HSEs (Heat Shock Elements, nGAAn pentamer arrays) in the promoters of "
    "HSPA1A/HSPA1B (HSP70), DNAJB1 (HSP40/HSPB1), HSPA5/GRP78/BiP (ER chaperone), "
    "HSPC (HSP90) — the full chaperone network needed for mHTT disaggregation, refolding, "
    "and CHIP/STUB1-mediated ubiquitin-proteasome targeting"
)

SYSTEM_PROMPT = """You are an expert in HSF1 biology, heat shock response pharmacology,
and Huntington's Disease proteostasis. Analyze arimoclomol (BRX-345) for HD with rigorous
mechanistic depth. The key concept: arimoclomol is NOT a constitutive HSP inducer — it is
a STRESS-SELECTIVE CO-ACTIVATOR of HSF1. In normal cells, it has minimal effect. In cells
experiencing proteotoxic stress (like HD MSNs overloaded with mHTT aggregates), it amplifies
the already-triggered HSF1 response 3-10x by preventing the inactivation of nuclear HSF1
through sumoylation (SUMO-1 conjugation at K298 by PIAS1) and inhibitory phosphorylation
(Ser307-ERK, Ser303-MEK). This stress-gating is what makes arimoclomol mechanistically
unique and potentially safer than broad HSP inducers like celastrol or geldanamycin.
Rate hypotheses 0-100 based on evidence quality and translational feasibility. Be honest
about the failed NPC1 trial primary endpoint and what it implies for HD applications."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Analyze arimoclomol's mechanism of action as a stress-selective HSF1 co-activator. "
            "Key mechanistic details to cover: "
            "(1) HSF1 lifecycle: under basal conditions HSF1 is held as an inactive monomer in "
            "complex with HSP90 (and HSP70/HSPA1A). During proteotoxic stress (mHTT aggregation), "
            "released HSP90/70 are recruited to misfolded proteins, freeing HSF1 to trimerize, "
            "undergo activating phosphorylation (Ser326, Ser230 by CaMKII, Ser121 dephosphorylation), "
            "translocate to nucleus, and bind HSEs. "
            "(2) Arimoclomol's specific action: how does it stabilize the active HSF1 trimer? "
            "What evidence supports the sumoylation-prevention model (PIAS1-K298-SUMO1 axis)? "
            "(3) Stress-gating: in HD MSNs with mHTT aggregate burden, what is the evidence that "
            "HSF1 is sub-optimally activated despite proteotoxic stress? (HSF1 sequestration into "
            "mHTT aggregates; competition between mHTT and normal client proteins for chaperone "
            "network capacity.) "
            "(4) Compare to constitutive inducers: celastrol (NF-kB + HSF1, pro-inflammatory), "
            "geldanamycin (HSP90 inhibitor, hepatotoxic), HDAC inhibitors (broad deacetylation "
            "including HSP90-Lys27, indirect HSF1 release) — why is arimoclomol's stress-gated "
            "approach theoretically safer? "
            "Provide a detailed mechanistic assessment."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Evaluate the preclinical HD evidence for arimoclomol. "
            "Primary study to analyze: van Eersel et al. 2017 eLife "
            "(arimoclomol in R6/2 and zQ175 HD mouse models): "
            "(1) R6/2 HD mice results: rotarod performance improvement timeline (weeks 9-13), "
            "novel object recognition (NOR) cognitive measure, open-field locomotor activity, "
            "intranuclear inclusion count in striatum and cortex (IHC quantification), "
            "survival extension data if reported. "
            "(2) zQ175 HD knock-in mice results: does arimoclomol show benefit in the more "
            "genetically faithful slow-progression model? "
            "(3) Molecular readouts: HSP70 upregulation in HD striatum vs wild-type; "
            "CHIP/STUB1 expression; ubiquitin-proteasome flux markers. "
            "(4) Dose-response: what dose was used and what does this imply for human exposure? "
            "(5) Supporting studies: Hageman et al. 2010 (original arimoclomol in HD context, "
            "if any), Bose et al. 2018 (polyQ aggregation and chaperone capacity). "
            "Assess the strength and reproducibility of this preclinical dataset."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Assess the clinical evidence for arimoclomol and implications for HD: "
            "(1) NPC1 (Niemann-Pick C1) Phase 3 ClostrAIM trial (NCT02612129, Orphazyme/KemPharm): "
            "primary endpoint (NPC Clinical Severity Scale — NPCCSS), result (missed primary endpoint), "
            "secondary biomarker trends. What does failure in NPC1 mean for HD — different "
            "disease mechanism (NPC1 = lysosomal cholesterol trapping, HD = polyQ aggregation); "
            "was the NPC dose/exposure optimal for HD? "
            "(2) ALS Phase 2/3 ALSTDI trial: what were the results? Safety profile established? "
            "(3) FDA Orphan Drug Designation for HD: what was the basis (preclinical data)? "
            "(4) Dose and pharmacokinetics: arimoclomol is oral, well-tolerated in humans at "
            "doses used in NPC (100 mg TID) — is this dose sufficient to achieve CNS exposure "
            "needed for HD? "
            "(5) Competitive landscape: is there a credible sponsor for an HD-specific trial? "
            "Assess overall clinical translatability."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Evaluate the mechanistic orthogonality of h119 (arimoclomol/HSF1) vs existing "
            "HD Research Hub hypotheses that touch the same pathways: "
            "(1) vs h097 (ISRIB/eIF2B/ISR-PERK): ISRIB targets the PERK-eIF2α-eIF2B axis of "
            "the integrated stress response — phospho-eIF2α → general translation repression → "
            "ATF4 activation. Arimoclomol targets HSF1 (heat shock pathway), which is activated "
            "by the SAME proteotoxic stress signal but operates via a completely orthogonal "
            "transcriptional program (HSEs vs CARE/AARE ATF4-binding elements). "
            "(2) vs h096 (NRF2/KEAP1 activators): NRF2 drives ARE (antioxidant response elements) "
            "→ HO-1, NQO1, GCL — redox homeostasis. HSF1 drives HSEs → HSP70, HSP40, HSP90 — "
            "proteostasis. Different TF, different elements, non-overlapping gene targets. "
            "(3) vs h064 (HDAC inhibitors — vorinostat): HDAC inhibitors deacetylate HSP90-Lys27, "
            "releasing sequestered HSF1 from the HSP90 repression complex — a different 'unlock' "
            "mechanism than arimoclomol's 'stabilize active trimer' mechanism. "
            "(4) vs h118 (BRD4/BET — c-Myc → HSP70 derepression): BRD4 inhibition induces HSP70 "
            "via c-Myc suppression (transcriptional derepression), while arimoclomol drives HSP70 "
            "via HSF1 co-activation (transcriptional activation) — same target gene (HSPA1A/1B), "
            "different TF mechanism; potentially synergistic. "
            "Conclude: is h119 genuinely orthogonal to warrant inclusion?"
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Provide a final integrated assessment: "
            "(1) Priority score (0-100) for arimoclomol in HD drug repurposing, with reasoning: "
            "strength of preclinical HD evidence (weight 40%), clinical safety/translatability "
            "(weight 30%), mechanistic orthogonality (weight 15%), actionability (weight 15%). "
            "(2) Key unknowns and how to address: optimal CNS-penetrating dose for HD; "
            "whether arimoclomol's stress-gated selectivity holds in vivo in HD brains; "
            "combination partner (h097 ISRIB + h119 arimoclomol = full ISR+HSR rescue?). "
            "(3) Recommended next Jetson Orin experiment: given that the LLM can analyze "
            "the existing published data, what specific analysis would add most value — "
            "gene-set enrichment comparing arimoclomol-upregulated HSPs vs HD-downregulated "
            "chaperome, or modeling synergy with ISRIB combination? "
            "(4) One-sentence verdict: should h119 stay in 'exploring' status or be promoted "
            "to 'prioritized'? "
            "Be concise and honest about limitations."
        ),
    },
]

OUTPUT_DIR = Path(__file__).parent.parent / "data"
OUTPUT_FILE = OUTPUT_DIR / "experiment_058_arimoclomol_hsf1_report.md"
RESULTS_FILE = OUTPUT_DIR / "experiment_058_arimoclomol_hsf1_results.json"


def run_experiment():
    results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug": DRUG,
        "target": TARGET,
        "answers": [],
        "final_score": None,
    }

    report_lines = [
        f"# Experiment #58: Arimoclomol (BRX-345) — HSF1 Co-activator / Stress-Selective HSP70 Co-inducer",
        f"**Hypothesis:** h119  |  **Drug:** Arimoclomol / BRX-345  |  **Target:** HSF1 co-activation",
        f"",
        f"## Overview",
        f"Arimoclomol is a hydroxylamine derivative that selectively amplifies the heat shock",
        f"response (HSR) in cells already experiencing proteotoxic stress. In HD MSNs overwhelmed",
        f"by mHTT aggregates, the endogenous HSF1 response is triggered but insufficient.",
        f"Arimoclomol stabilizes trimerized, nuclear HSF1 by preventing inactivating sumoylation",
        f"(PIAS1-K298-SUMO1) and inhibitory phosphorylation, leading to sustained HSP70/HSP40/",
        f"GRP78 upregulation — stress-gated, not constitutive.",
        f"",
        f"**Orthogonality rationale:** HSF1 co-activation is distinct from h097 (ISRIB/eIF2B —",
        f"PERK-ISR branch), h096 (NRF2 antioxidant response), h064 (HDAC inhibitors — indirect",
        f"HSP90-deacetylation route to HSF1 release), and h118 (BRD4 — c-Myc derepression of",
        f"HSPA1A/1B). Same downstream output (HSP70 upregulation), different TF and mechanism.",
        f"",
    ]

    for q in RESEARCH_QUESTIONS:
        print(f"Running {q['id']}...")
        messages = [
            {"role": "user", "content": (
                f"Drug: {DRUG}\nTarget: {TARGET}\n\n{q['question']}"
            )}
        ]
        answer = call_llm(messages, system=SYSTEM_PROMPT)
        results["answers"].append({"id": q["id"], "question": q["question"], "answer": answer})
        report_lines += [
            f"## {q['id']}",
            answer,
            "",
        ]

    score_match = None
    for ans in results["answers"]:
        text = ans.get("answer", "")
        import re
        m = re.search(r"\b([0-9]{2})\s*/\s*100\b", text)
        if m:
            score_match = int(m.group(1))
    results["final_score"] = score_match

    OUTPUT_FILE.write_text("\n".join(report_lines))
    RESULTS_FILE.write_text(json.dumps(results, indent=2))
    print(f"Report written to {OUTPUT_FILE}")
    print(f"Results written to {RESULTS_FILE}")
    if score_match:
        print(f"Extracted score: {score_match}/100")


if __name__ == "__main__":
    run_experiment()
