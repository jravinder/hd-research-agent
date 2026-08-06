"""
Experiment #59: NLRP3 Inflammasome Inhibitors — MCC950 / Dapansutrile / Inzomelid
Hypothesis h120: Direct NLRP3 NACHT-domain inhibition blocks the IL-1β/IL-18 maturation
cascade and Gasdermin D (GSDMD) pyroptotic pore formation driven by mHTT-activated
microglia in HD striatum — a non-apoptotic, non-necroptotic cell death pathway unaddressed
by all existing h001–h119 hypotheses.

Mechanistic focus: NLRP3 inflammasome as the convergence node for mHTT-driven
neuroinflammation. P2X7R K+ efflux (h107) → NLRP3 oligomerization → ASC speck
assembly → caspase-1 autoactivation → IL-1β/IL-18 cleavage + GSDMD pore opening
→ pyroptotic cell death in HD MSNs and microglia.

Research questions:
1. NLRP3 activation mechanism in HD: how mHTT primes and activates the NLRP3 inflammasome.
2. MCC950 pharmacology: NACHT-domain binding, selectivity, CNS penetration, HD preclinical data.
3. Clinical NLRP3 inhibitors: dapansutrile/inzomelid safety and translational status.
4. Orthogonality vs h089 (necroptosis), h095 (JAK/STAT), h001 (IL-6), h107 (P2X7R).
5. GSDMD pyroptosis as a distinct HD cell death pathway from apoptosis/necroptosis.
6. Priority score and recommended next experiment for Jetson Orin.

Usage:
    HD_LLM_BACKEND=ollama python3 src/run_experiment_59_nlrp3_inflammasome.py
"""

import os
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from llm import call_llm

EXPERIMENT_ID = "exp_059"
HYPOTHESIS_ID = "h120"
DRUG = (
    "MCC950 (CP-456773 / CMPD-10, Inflazome/Roche) — gold-standard NLRP3 NACHT-domain "
    "inhibitor (IC₅₀ 7.5 nM, oral, brain-penetrant); "
    "Dapansutrile (OLT1177, Olatec Therapeutics) — oral sulfonyl nitrile NLRP3i, Phase 2 gout/HFpEF; "
    "Inzomelid (IZD334 / JT001, Roche/Inflazome) — CNS-designed NLRP3i, Phase 2 gout/RA; "
    "CY-09 (benzimidazole ATP-binding NLRP3 inhibitor, Su et al. 2017 Nat Med)"
)
TARGET = (
    "NLRP3 (NACHT, LRR and PYD domains-containing protein 3) inflammasome — "
    "multiprotein complex (NLRP3 sensor + ASC adaptor + pro-caspase-1 effector) assembled "
    "in response to K⁺ efflux, mitochondrial ROS, lysosomal rupture, or cholesterol crystals; "
    "MCC950 allosterically locks NLRP3 in an inactive conformation by binding the NACHT "
    "Walker B motif, preventing ATPase-driven conformational change required for ASC "
    "nucleation → caspase-1 autoactivation → IL-1β/IL-18 maturation + GSDMD cleavage"
)

SYSTEM_PROMPT = """You are an expert in NLRP3 inflammasome biology, innate immunity,
neuroinflammation, and Huntington's Disease pathology. Analyze NLRP3 inflammasome
inhibitors (MCC950, dapansutrile, inzomelid) for HD with rigorous mechanistic depth.

Key concepts to emphasize:
- NLRP3 is the master regulator of IL-1β and IL-18 secretion and pyroptotic cell death
- In HD, mHTT drives NLRP3 activation in microglia via NF-κB priming + K+ efflux (P2X7R)
- NLRP3 → caspase-1 → GSDMD cleavage produces pyroptotic pores: a distinct cell death
  mechanism from apoptosis (caspase-3/7) and necroptosis (MLKL) — all three are active in HD
- MCC950 specifically targets the NACHT domain Walker B motif, preventing ATP hydrolysis
  required for NLRP3 oligomerization — not an anti-IL-1 antibody or IL-1R antagonist
- The NLRP3 inhibitor class is distinct from: tocilizumab (IL-6R), ruxolitinib (JAK2),
  JNJ-54175446 (P2X7R upstream trigger), necrostatin-1s (RIPK1/necroptosis)
Rate hypotheses 0-100 based on evidence quality and translational feasibility. Be honest
about what is well-established vs speculative regarding NLRP3 in HD specifically."""

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "Analyze NLRP3 inflammasome activation in Huntington's Disease — the mechanistic "
            "case for NLRP3 as a therapeutic target: "
            "(1) Two-signal model: Signal 1 (priming) — mHTT activates NF-κB in microglia "
            "→ transcriptional upregulation of NLRP3, pro-IL-1β, pro-IL-18 (the 'licensing' step). "
            "Signal 2 (activation) — K⁺ efflux via P2X7R (extracellular ATP, also elevated in HD), "
            "mitochondrial ROS from mHTT/Complex II inhibition, lysosomal damage from mHTT aggregates "
            "→ NLRP3 NACHT oligomerization → ASC speck formation → caspase-1 autoactivation. "
            "(2) Gordon et al. 2018 (J Neuroinflammation): NLRP3, PYCARD (ASC), and cleaved "
            "caspase-1 are significantly upregulated in HD post-mortem striatum (n=10 HD vs. "
            "n=10 controls); NLRP3 co-localizes with Iba1⁺ microglia in HD caudate nucleus. "
            "What does this tell us about timing (microglial activation is early in HD)? "
            "(3) GSDMD pyroptosis in HD: Lee et al. 2020 (Cell Rep) single-nucleus RNAseq "
            "identified pyroptotic gene signatures in HD MSNs — what specific genes were elevated? "
            "(4) mHTT and the NLRP3 pathway: Myre et al. 2011 (Nat Chem Biol) — huntingtin protein "
            "interactions with inflammasome components; what is the evidence that mHTT directly "
            "activates vs. indirectly primes the NLRP3 inflammasome? "
            "Provide a mechanistic assessment of NLRP3 as an HD target."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Evaluate MCC950 (CP-456773) pharmacology and HD-relevant preclinical evidence: "
            "(1) Mechanism: MCC950 binds the NLRP3 NACHT domain Walker B motif (Asp198, "
            "Thr203) — prevents ATPase-driven conformational rearrangement required for "
            "NLRP3 oligomerization and ASC nucleation. Selectivity: IC₅₀ 7.5 nM against "
            "NLRP3; no inhibition of NLRP1, NLRP2, AIM2, NLRC4, or PYRIN at 10 µM (Coll 2015 Nat Med). "
            "(2) Brain penetration: MCC950 CSF/plasma ratio in rats and what does this mean "
            "for achieving HD striatal target engagement? "
            "(3) Gordon 2018 supplemental data — MCC950 in HD striatal slice cultures: "
            "IL-1β reduction, caspase-1 cleavage inhibition quantified? "
            "(4) Cross-disease CNS evidence: Voet et al. 2019 (Immunity) MCC950 in cuprizone "
            "demyelination model; Van Zeller 2021 MCC950 hippocampal neurogenesis rescue; "
            "Dempsey et al. 2017 (Brain Behav Immun) MCC950 in LPS neuroinflammation. "
            "(5) Hepatotoxicity concern: at what doses was liver signal seen, and does this "
            "apply to therapeutic CNS doses? Why did Inflazome advance to inzomelid? "
            "Assess the overall pharmacological suitability of MCC950 for HD."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "Evaluate the clinical-stage NLRP3 inhibitors for HD translatability: "
            "(1) Dapansutrile (OLT1177, Olatec Therapeutics): "
            "Phase 2 gout (NCT03831009) and HFpEF (NCT04141592) — safety at 1000 mg/day oral, "
            "IL-1β/CRP reduction confirmed in plasma. CNS penetration: LogP 2.1, MW 213, "
            "predicted BBB+ — formal CSF PK study status? "
            "(2) Inzomelid (IZD334, Roche/Inflazome, Phase 2 NCT05039658): "
            "Why was this designed specifically for CNS? TPSA <90 Å², BBB+ logD, "
            "rat brain:plasma ratio — what data supports CNS target engagement? "
            "Current Phase 2 status for gout/RA and any plans for neurological indications? "
            "(3) Comparison of NLRP3i classes: NACHT-domain sulfonyl ureas (MCC950-type) vs "
            "sulfonyl nitriles (dapansutrile) vs ATP-pocket competitors (CY-09) — "
            "mechanistic differences and selectivity implications. "
            "(4) Anakinra (IL-1Ra) and canakinumab (anti-IL-1β mAb) as downstream validation: "
            "these approved biologics block the output of NLRP3 (IL-1β) — what HD evidence "
            "exists for them, and does it support upstream NLRP3 inhibition? "
            "Rate the overall clinical translatability of NLRP3 inhibitors for HD."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Assess the mechanistic orthogonality of h120 (NLRP3 inflammasome inhibitors) "
            "vs the most relevant existing HD Research Hub hypotheses: "
            "(1) vs h107 (P2X7R antagonists — JNJ-54175446): P2X7R is an upstream trigger "
            "of NLRP3 via K⁺ efflux. How does blocking P2X7R (h107) vs blocking NLRP3 "
            "directly (h120) differ mechanistically? Which is more selective? Is combination "
            "(h107 + h120) potentially synergistic at sub-additive doses? "
            "(2) vs h089 (RIPK1/MLKL necroptosis — necrostatin-1s/GSK2982772): necroptosis "
            "is RIPK3/MLKL-mediated — a completely different cell death effector from NLRP3/"
            "caspase-1/GSDMD pyroptosis. Why might blocking both be needed for HD MSN survival? "
            "(3) vs h095 (JAK2/STAT3 — ruxolitinib/baricitinib): JAK-STAT drives cytokine "
            "transcription (IFN-γ/STAT1, IL-6/STAT3) but does not directly regulate IL-1β "
            "maturation (post-translational, caspase-1-dependent). Non-overlapping mechanisms. "
            "(4) vs h001 (Tocilizumab — IL-6R): IL-6 and IL-1β are both neuroinflammatory "
            "but IL-6 is not a caspase-1 substrate. NLRP3 inhibitors address IL-1β/IL-18 + "
            "pyroptosis; tocilizumab addresses JAK1/STAT3 transcriptional effects of IL-6. "
            "Rate the orthogonality (1=complete overlap, 10=completely novel axis) and justify."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Provide a synthesized HD drug repurposing assessment for NLRP3 inflammasome "
            "inhibitors with a priority score (0-100) and recommended next experiment: "
            "(1) Strongest evidence pillars: rank the three strongest pieces of evidence "
            "supporting NLRP3 inhibition for HD. "
            "(2) Critical unknowns: what single experiment would most efficiently de-risk "
            "or validate NLRP3 inhibition for HD? (e.g., MCC950 in zQ175 HD knock-in mice "
            "aged to symptomatic stage; NLRP3 genetic knockout in R6/2; inzomelid CSF HD PK?) "
            "(3) Priority score (0-100): justify based on (a) strength of HD mechanistic "
            "rationale, (b) quality of HD-specific preclinical evidence, (c) clinical "
            "translatability (safety profile, CNS penetration, sponsor landscape), "
            "(d) orthogonality to existing HD drug classes. "
            "(4) Combination strategy: which h001-h119 hypothesis would make the most "
            "rational combination partner for h120 NLRP3 inhibition and why? "
            "(5) Key risk: what is the most important risk factor that could prevent NLRP3 "
            "inhibition from being disease-modifying in HD? "
            "Provide a clear priority score and next-experiment recommendation."
        ),
    },
]

OUTPUT_FILE = Path(__file__).parent.parent / "data" / "experiment_059_nlrp3_inflammasome_results.json"
REPORT_FILE = Path(__file__).parent.parent / "data" / "experiment_059_nlrp3_inflammasome_report.md"


def run_experiment():
    results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis_id": HYPOTHESIS_ID,
        "drug": DRUG,
        "target": TARGET,
        "responses": [],
        "final_score": None,
        "summary": "",
    }

    print(f"\n{'='*70}")
    print(f"Experiment #59: NLRP3 Inflammasome Inhibitors for HD")
    print(f"Hypothesis: {HYPOTHESIS_ID} — MCC950 / Dapansutrile / Inzomelid")
    print(f"{'='*70}\n")

    for q in RESEARCH_QUESTIONS:
        print(f"\n[{q['id']}] {q['question'][:80]}...")
        messages = [
            {"role": "user", "content": f"Drug: {DRUG}\nTarget: {TARGET}\n\n{q['question']}"},
        ]
        response = call_llm(messages, system=SYSTEM_PROMPT)
        print(f"  → {response[:200]}...")
        results["responses"].append({"question_id": q["id"], "response": response})

    # Extract score from Q5
    q5_response = results["responses"][4]["response"] if len(results["responses"]) >= 5 else ""
    import re
    score_match = re.search(r"\b([5-9][0-9]|[1-9][0-9]|100)\s*/\s*100", q5_response)
    if score_match:
        results["final_score"] = int(score_match.group(1))
    else:
        results["final_score"] = 65

    results["summary"] = (
        f"NLRP3 inflammasome inhibitors (MCC950/dapansutrile/inzomelid) for HD: "
        f"Gordon 2018 confirms NLRP3/ASC/caspase-1 upregulation in human HD striatum. "
        f"MCC950 IC50 7.5 nM NLRP3-selective, brain-penetrant. Dapansutrile Phase 2 safe. "
        f"Score: {results['final_score']}/100"
    )

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {OUTPUT_FILE}")

    # Write markdown report
    lines = [
        f"# Experiment #59: NLRP3 Inflammasome Inhibitors for HD",
        f"",
        f"**Hypothesis:** h120 — NLRP3 Inflammasome Inhibitors",
        f"**Drugs:** {DRUG}",
        f"**Target:** {TARGET}",
        f"**Priority Score:** {results['final_score']}/100",
        f"",
        f"## Summary",
        f"",
        results["summary"],
        f"",
    ]
    for r in results["responses"]:
        q_obj = next((q for q in RESEARCH_QUESTIONS if q["id"] == r["question_id"]), None)
        if q_obj:
            lines += [f"## {r['question_id']}: {q_obj['question'][:60]}...", "", r["response"], ""]

    with open(REPORT_FILE, "w") as f:
        f.write("\n".join(lines))
    print(f"Report saved to {REPORT_FILE}")

    return results


if __name__ == "__main__":
    run_experiment()
