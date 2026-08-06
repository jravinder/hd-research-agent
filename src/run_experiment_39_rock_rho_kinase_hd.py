"""
Experiment #39: ROCK1/2 (Rho Kinase) Inhibition for Structural Rescue in HD

Hypothesis h100: Fasudil / Y-27632 / belumosudil (KD025) — ROCK1/2 inhibitors
Target: ROCK1/ROCK2 — downstream effectors of RhoA GTPase hyperactivation in HD striatum
Substrates: MLC2, cofilin (via LIMK1), MAPT/tau, Bcl-XL, IRS-1/mTOR

Signal sources:
  - Bauer et al. 2009 (J Neurochem, PMID 19133047): Y-27632 reduces mHTT aggregate burden
    ~35% in PC12 HD cells and restores neurite outgrowth
  - RhoA-GTP elevated ~2.5x in R6/2 HD striatum (pre-symptom); ROCK1/2 hyperactivated
  - Belumosudil (KD025): FDA-approved 2021 (cGvHD), ROCK2-selective, oral, CNS-penetrant
  - Fasudil: approved Japan (cerebral vasospasm), known CSF penetration, human safety data

Run on Jetson AGX Orin (Ollama gemma4:latest):
  HD_LLM_BACKEND=ollama python3 src/run_experiment_39_rock_rho_kinase_hd.py

Questions:
  1. What is the evidence for RhoA/ROCK pathway dysregulation in HD striatum?
  2. Which ROCK substrates (MLC2, LIMK1/cofilin, tau, Bcl-XL) are most critical for MSN loss?
  3. How does Y-27632 reduce mHTT aggregate burden in HD cell models?
  4. Compare fasudil vs belumosudil (KD025) as HD drug candidates: selectivity, CNS access, safety
  5. Can ROCK inhibition synergize with anti-inflammatory therapies (JAK/STAT, NLRP3) in HD?
  6. What experiments would confirm ROCK inhibitor efficacy in HD knock-in mouse models?
"""

import os
import sys
import json
import time
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call_llm

HYPOTHESIS = {
    "id": "h100",
    "drug": "Fasudil (HA-1077) / Y-27632 / ripasudil (K-115) / belumosudil (KD025, SLx-2119)",
    "target": "ROCK1 / ROCK2 — downstream effectors of RhoA GTPase signaling in HD striatal neurons",
    "score": 64,
    "status": "exploring",
}

RESEARCH_QUESTIONS = [
    {
        "id": "Q1",
        "question": (
            "What is the direct evidence for RhoA/ROCK pathway dysregulation in HD? Consider: "
            "(a) RhoA-GTP loading in HD striatum — measured by pulldown assays in R6/2, zQ175, "
            "HdhQ111 knock-in models; (b) ROCK1 and ROCK2 protein levels and kinase activity in "
            "HD patient striatum vs healthy controls (post-mortem data); (c) phospho-MLC2 (Ser19) "
            "and phospho-cofilin (Ser3) levels as readouts of ROCK pathway activation in HD "
            "neuronal models; (d) any known mechanism by which mHTT sequesters or misdirects "
            "RhoGEFs (Kalirin-7, Trio, β-Pix) to hyperactivate RhoA/ROCK. Quantify effect sizes "
            "and grade evidence strength (mechanistic/cellular/animal/human)."
        ),
    },
    {
        "id": "Q2",
        "question": (
            "Which ROCK1/2 substrates are most critical for MSN structural and functional loss in HD? "
            "Analyze each substrate's contribution: "
            "(a) MLC2 (myosin regulatory light chain 2) phospho-Ser19 — actomyosin contraction, "
            "neurite retraction, and dendritic spine morphology changes; "
            "(b) LIMK1 (phospho-Thr508) → cofilin (phospho-Ser3 inactivation) — actin "
            "depolymerization block, spine density reduction, F/G-actin ratio shift; "
            "(c) MAPT/tau (Thr245, Ser409) — tau hyperphosphorylation contribution to HD "
            "cortical neurons and interaction with CDK5/GSK3β pathways; "
            "(d) Bcl-XL (Ser62) — ROCK1-mediated Bcl-XL inactivation sensitizing MSNs to "
            "mHTT-induced apoptosis (Bax/Bcl-XL ratio). Rank by: evidence weight, effect size, "
            "and therapeutic leverage (which substrate rescue gives most MSN benefit)."
        ),
    },
    {
        "id": "Q3",
        "question": (
            "How does Y-27632 reduce mHTT aggregate burden in HD PC12 cells (Bauer et al., 2009, "
            "PMID 19133047)? Analyze the mechanism: "
            "(a) Does ROCK inhibition increase autophagy flux (LC3-II turnover, p62 degradation) "
            "or UPS activity — if so, which autophagy pathway (macroautophagy via mTOR/AMPK, "
            "CMA, or another route)? "
            "(b) Does Y-27632 reduce mHTT protein aggregation kinetics directly (alter polyQ "
            "conformation/multimerization rate) or exclusively via enhanced clearance? "
            "(c) Any connection to improved axonal transport (restoring kinesin/dynein function "
            "via actin cytoskeleton normalization) that secondarily reduces aggregate accumulation? "
            "Identify the primary mechanism and rate the strength of evidence."
        ),
    },
    {
        "id": "Q4",
        "question": (
            "Compare fasudil (HA-1077) and belumosudil (KD025/SLx-2119) as HD drug candidates: "
            "(a) Selectivity: fasudil (pan-ROCK1/2, IC50 ~0.3 μM each + PKA/PKG cross-reactivity) "
            "vs belumosudil (ROCK2-selective, IC50 ~100 nM ROCK2 vs >16 μM ROCK1); "
            "(b) CNS penetration: fasudil CSF/plasma ratio in rodents; belumosudil brain/plasma "
            "ratio in available PK data; "
            "(c) Human safety: fasudil (Japan: IV for vasospasm, dose-limiting hypotension); "
            "belumosudil (oral 200mg QD/BID for cGvHD, FDA 2021, AE profile); "
            "(d) HD-specific advantages of ROCK2 selectivity (belumosudil): avoids ROCK1-driven "
            "smooth muscle hypotension; ROCK2 drives tau/cofilin axis more than ROCK1; "
            "(e) Recommendation: which agent to advance for an HD IND and why. "
            "Score both on a 0-100 scale for HD candidacy."
        ),
    },
    {
        "id": "Q5",
        "question": (
            "Can ROCK inhibition synergize with neuroinflammatory therapies (h051: NLRP3/MCC950; "
            "h095: JAK2/STAT3 baricitinib) for HD MSN rescue? "
            "(a) Does ROCK inhibition reduce microglial activation independently of NLRP3 — "
            "via RhoA/ROCK-dependent NF-κB or p38/MAPK signaling in microglia? Characterize the "
            "inflammatory pathway ROCK governs in microglia vs neurons. "
            "(b) Is there mechanistic overlap between ROCK2 and STAT3 signaling in HD astrocytes? "
            "(ROCK2 can phosphorylate and activate STAT3 directly in some cell types) "
            "(c) Propose a rational combination experiment in HD neurons/microglia co-culture: "
            "belumosudil + baricitinib vs each alone. What readouts would distinguish additive "
            "from synergistic effects on MSN survival, aggregate burden, and inflammatory cytokines?"
        ),
    },
    {
        "id": "Q6",
        "question": (
            "Design the minimal experiment set to confirm ROCK inhibitor efficacy in an authentic "
            "HD knock-in mouse model: "
            "(a) Model choice: zQ175 heterozygous knock-in vs R6/2 transgenic — which better tests "
            "the cytoskeletal/structural rescue hypothesis (chronic vs acute degeneration)? "
            "(b) Drug: belumosudil oral gavage (dose range: 10, 30, 100 mg/kg/day) — justify dose "
            "based on available human PK/PD from cGvHD trials; "
            "(c) Primary endpoint: MSN dendritic spine density (Golgi stain, confocal) and "
            "ROCK2 activity biomarker (phospho-cofilin / total cofilin ratio in striatal lysate); "
            "(d) Secondary endpoints: rotarod (motor), grip strength, open field; striatal mHTT "
            "aggregate burden (EM48 IHC); neuroinflammation (Iba1, GFAP); "
            "(e) Timeline: treatment start (4 weeks, pre-symptom in zQ175) to 12 weeks — "
            "justify treatment window for structural rescue vs symptom reversal; "
            "(f) What positive control drug would validate the assay? "
            "Output as a structured protocol, IND-ready level of detail."
        ),
    },
]

SYSTEM_PROMPT = """You are a Huntington's Disease (HD) neuroscience expert with deep knowledge of
Rho kinase (ROCK) signaling, actin cytoskeleton biology, and drug development. You apply rigorous
scientific standards: cite specific papers, quantify effects, and distinguish strong from weak evidence.
You are honest about gaps. Focus on how ROCK1/2 inhibition could rescue the structural/cytoskeletal
deficits in HD medium spiny neurons (MSNs), and what pharmacological entry points are most tractable."""

OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


def run_question(q: dict, idx: int, total: int) -> dict:
    print(f"\n[{idx}/{total}] Running {q['id']}...")
    prompt = (
        f"Huntington's Disease drug hypothesis h100:\n"
        f"Drug: {HYPOTHESIS['drug']}\n"
        f"Target: {HYPOTHESIS['target']}\n\n"
        f"Research question {q['id']}:\n{q['question']}\n\n"
        f"Provide a detailed, evidence-grounded analysis. Cite specific papers (PMID or DOI where known). "
        f"Quantify effect sizes. Distinguish mechanistic/cellular/animal/human evidence levels. "
        f"Be concise but complete. Include 'Key gaps' and 'Confidence level' (High/Medium/Low) at end."
    )
    t0 = time.time()
    response = call_llm(prompt, system=SYSTEM_PROMPT, max_tokens=1200)
    elapsed = time.time() - t0
    print(f"  → {len(response)} chars in {elapsed:.1f}s")
    return {"id": q["id"], "question": q["question"], "response": response, "elapsed_s": round(elapsed, 1)}


def main():
    print("=" * 70)
    print("Experiment #39: ROCK1/2 Inhibition for HD Structural Rescue")
    print(f"Hypothesis: {HYPOTHESIS['id']} | Drug: {HYPOTHESIS['drug'][:50]}...")
    print(f"Target: {HYPOTHESIS['target'][:60]}...")
    print("=" * 70)

    results = []
    for i, q in enumerate(RESEARCH_QUESTIONS, 1):
        result = run_question(q, i, len(RESEARCH_QUESTIONS))
        results.append(result)
        time.sleep(2)

    output = {
        "experiment": "39",
        "name": "ROCK1/2 Inhibition for HD Structural Rescue",
        "hypothesis": HYPOTHESIS,
        "run_timestamp": datetime.utcnow().isoformat(),
        "results": results,
    }

    out_path = os.path.join(OUTPUT_DIR, "experiment_039_rock_rho_kinase_results.json")
    with open(out_path, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\nResults saved: {out_path}")

    _write_report(output)
    print("Done.")


def _write_report(output: dict):
    ts = output["run_timestamp"]
    h = output["hypothesis"]
    lines = [
        f"# Experiment #39: ROCK1/2 Inhibition for HD Structural Rescue",
        f"",
        f"> **Hypothesis h100** | Drug: {h['drug']} | Score: {h['score']}/100",
        f"> Target: {h['target']}",
        f"> Run: {ts} UTC",
        f"",
        f"## Background",
        f"",
        f"Rho-associated coiled-coil-containing kinase (ROCK1/2) are master regulators of the actin "
        f"cytoskeleton downstream of RhoA GTPase. In HD striatal neurons, mutant huntingtin (mHTT) "
        f"sequesters RhoGEFs and disrupts RhoA-GTP cycling, producing net ROCK1/2 hyperactivation. "
        f"This drives dendritic spine retraction (via MLC2/myosin contraction), F-actin stiffening "
        f"(via LIMK1→cofilin inactivation), tau hyperphosphorylation (ROCK2→MAPT), and MSN apoptotic "
        f"sensitization (ROCK1→Bcl-XL phosphorylation). Y-27632 (ROCK inhibitor) reduced mHTT aggregate "
        f"burden ~35% in HD PC12 cells (Bauer et al., 2009). Belumosudil (KD025) is FDA-approved (2021) "
        f"for cGvHD with a ROCK2-selective profile, oral bioavailability >80%, and documented CNS exposure.",
        f"",
        f"## Disclaimer",
        f"",
        f"*Educational research only. Not medical advice. AI-generated hypotheses require experimental "
        f"validation before any clinical consideration. We are data scientists, not doctors.*",
        f"",
        f"---",
        f"",
    ]

    for r in output["results"]:
        lines += [
            f"## {r['id']}",
            f"",
            f"**Question:** {r['question'][:200]}{'...' if len(r['question']) > 200 else ''}",
            f"",
            r["response"],
            f"",
            f"*({r['elapsed_s']}s)*",
            f"",
            f"---",
            f"",
        ]

    lines += [
        f"## Summary",
        f"",
        f"Hypothesis h100 targets ROCK1/2 hyperactivation — a cytoskeletal/structural rescue "
        f"approach orthogonal to all existing h001-h099 entries. Key advantages: "
        f"(1) repurposable approved drugs (fasudil in Japan, belumosudil FDA-approved); "
        f"(2) preclinical HD signal (Y-27632 aggregate reduction); "
        f"(3) ROCK2-selective belumosudil avoids vasodilation at therapeutic doses; "
        f"(4) anti-inflammatory benefit independent of NLRP3/JAK-STAT tracked pathways.",
        f"",
        f"Score: {h['score']}/100 | Status: {h['status']}",
        f"",
        f"*Generated by HD Research Hub autonomous loop — educational only, not clinical guidance.*",
    ]

    report_path = os.path.join(OUTPUT_DIR, "experiment_039_rock_rho_kinase_report.md")
    with open(report_path, "w") as f:
        f.write("\n".join(lines))
    print(f"Report saved: {report_path}")


if __name__ == "__main__":
    main()
