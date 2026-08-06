"""
Experiment #32: Endocannabinoid System / CB1-CB2 Receptor Modulation in Huntington's Disease

Research question:
Can pharmacological enhancement of endocannabinoid signalling — via CB1/CB2 receptor agonism
(nabilone, CBD) or endocannabinoid amplification (FAAH inhibitors, MAGL inhibitors) — protect
striatal medium spiny neurons from mHTT-driven degeneration?

Rationale:
CB1 receptors are the most enriched GPCR in HD-vulnerable striatal MSNs and are depleted
proportionally to disease severity. mHTT disrupts endocannabinoid retrograde signalling.
Nabilone Phase 2 HD trial (PMID 18650507) showed anti-chorea effects. CBD is neuroprotective
in R6/2 mice. FAAH/MAGL inhibition provides CNS-selective endocannabinoid enhancement with
reduced psychoactivity.

Run on Jetson AGX Orin (Ollama / gemma4:latest):
    HD_LLM_BACKEND=ollama python3 src/run_experiment_32_endocannabinoid_cb1_striatum.py

Output:
    data/experiment_032_endocannabinoid_cb1_report.md
    data/experiment_032_endocannabinoid_cb1_results.json
"""

import json
import os
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:
    from llm import call_llm
except ImportError:
    print("ERROR: llm.py not found. Run from repo root or add src/ to PYTHONPATH.")
    sys.exit(1)

EXPERIMENT_ID = "032"
REPORT_PATH = Path("data/experiment_032_endocannabinoid_cb1_report.md")
RESULTS_PATH = Path("data/experiment_032_endocannabinoid_cb1_results.json")

RESEARCH_QUESTIONS = [
    {
        "id": "q1",
        "question": "What is the evidence for CB1 receptor depletion as an early biomarker of Huntington's disease, and does this depletion precede motor symptom onset?",
        "focus": "CB1 PET imaging, post-mortem CB1 density, correlation with CAG repeat length and disease stage"
    },
    {
        "id": "q2",
        "question": "How does mutant huntingtin disrupt endocannabinoid retrograde signalling in striatal medium spiny neurons?",
        "focus": "2-AG and AEA synthesis/degradation, presynaptic CB1 modulation, FAAH/MAGL expression changes in HD"
    },
    {
        "id": "q3",
        "question": "What is the clinical and preclinical evidence for nabilone in Huntington's disease motor symptoms?",
        "focus": "PMID 18650507 nabilone trial design/results, effect size on UHDRS motor, chorea sub-scores, tolerability"
    },
    {
        "id": "q4",
        "question": "Compare four cannabinoid-system therapeutic strategies for HD: (a) direct CB1 agonism (nabilone/THC), (b) CBD neuroprotection, (c) FAAH inhibition (URB597/PF-04457845), (d) MAGL inhibition (JZL184/ABX-1431). Score each on: CNS selectivity, psychoactivity risk, BBB penetration, HD mouse model evidence, clinical translation readiness.",
        "focus": "Mechanistic differentiation, safety profile comparison, available clinical-stage compounds"
    },
    {
        "id": "q5",
        "question": "What is the impact of CB1 receptor loss in advanced HD on the therapeutic utility of CB1 agonists? Does target depletion fundamentally limit this approach, or do compensatory mechanisms (CB2 upregulation, TRPV1 sensitisation) maintain therapeutic leverage?",
        "focus": "Receptor occupancy mathematics, compensatory pathway upregulation, optimal disease-stage targeting window"
    },
    {
        "id": "q6",
        "question": "Design a Phase 2 trial for nabilone or CBD in early HD (premanifest/Stage 1). What primary endpoints, biomarkers (CB1 PET, CSF AEA/2-AG, UHDRS), and inclusion criteria would you recommend? What sample size is realistic given the nabilone pilot data?",
        "focus": "Trial design, endpoint selection, enrichment strategy using CB1 PET, realistic effect sizes"
    },
]

SYNTHESIS_PROMPT = """You are a neuroscientist summarising Experiment #32 on cannabinoid receptor
modulation in Huntington's disease.

Below are answers to 6 research questions on CB1/CB2/endocannabinoid system pharmacology in HD.

Synthesise a concise summary covering:
1. Strength of evidence for endocannabinoid dysfunction in HD
2. Most promising therapeutic strategy (CB1 agonism / CBD / FAAH-i / MAGL-i) and why
3. Key uncertainties and risks (CB1 depletion, psychoactivity, trial design)
4. Hypothesis score justification (current: 62/100)
5. Recommended next experiment

Be honest: flag what the model got wrong or extrapolated beyond the data.
Keep total length under 400 words.

RESEARCH ANSWERS:
{answers}
"""


def run_question(q: dict, paper_context: str) -> dict:
    prompt = f"""You are an HD drug discovery expert with deep knowledge of endocannabinoid
pharmacology. Answer the following research question rigorously.

Research question: {q['question']}
Focus areas: {q['focus']}

Context from recent HD literature:
{paper_context}

Provide a structured answer with:
- Key finding (2-3 sentences)
- Supporting evidence (bullet points, cite PMIDs where known)
- Caveats / limitations
- Score (0-100) for therapeutic promise of this angle
"""
    start = time.time()
    response = call_llm(prompt, max_tokens=800)
    elapsed = time.time() - start
    return {
        "question_id": q["id"],
        "question": q["question"],
        "answer": response,
        "elapsed_s": round(elapsed, 1)
    }


def load_paper_context() -> str:
    try:
        with open("data/data.json") as f:
            d = json.load(f)
        papers = d.get("papers", [])
        snippets = []
        for p in papers[:10]:
            snippets.append(
                f"PMID {p.get('pmid','?')}: {p.get('title','')}\n"
                f"  {p.get('abstract','')[:200]}"
            )
        return "\n\n".join(snippets)
    except Exception:
        return "(no paper context available)"


def write_report(results: list, synthesis: str) -> None:
    lines = [
        "# Experiment #32: Endocannabinoid System / CB1-CB2 Receptor Modulation in Huntington's Disease",
        "",
        f"**Date:** {datetime.utcnow().strftime('%Y-%m-%d')}  ",
        "**Hypothesis:** h093 — CB1/CB2 / endocannabinoid system modulation for striatal neuroprotection in HD  ",
        "**Model:** Gemma 4 (Ollama / Jetson AGX Orin)  ",
        "**Status:** Research questions answered; not yet run against full PubMed corpus  ",
        "",
        "> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.",
        "> We are data scientists, not doctors. All findings require expert review and replication.",
        "",
        "## Background",
        "",
        "CB1 receptors (CNR1) are the most highly expressed G-protein-coupled receptor in striatal",
        "medium spiny neurons — the exact neurons that selectively degenerate in Huntington's disease.",
        "Their depletion begins before motor symptom onset and tracks disease progression, making them",
        "both a biomarker and a potential therapeutic target. This experiment evaluates whether",
        "pharmacological enhancement of endocannabinoid signalling can protect MSNs from mHTT toxicity.",
        "",
        "## Research Questions and Answers",
        "",
    ]

    for r in results:
        lines.append(f"### {r['question_id'].upper()}: {r['question']}")
        lines.append("")
        lines.append(r["answer"])
        lines.append("")
        lines.append(f"*Elapsed: {r['elapsed_s']}s*")
        lines.append("")
        lines.append("---")
        lines.append("")

    lines += [
        "## Synthesis",
        "",
        synthesis,
        "",
        "## Drug Candidates Summary",
        "",
        "| Drug | Mechanism | Status | Notes |",
        "|------|-----------|--------|-------|",
        "| Nabilone | CB1/CB2 agonist (synthetic THC analogue) | FDA-approved (nausea); Phase 2 HD trial done | Anti-chorea signal; psychoactive |",
        "| CBD (Epidiolex) | Multi-target: CB2 partial agonist, TRPV1, GPR55, anti-oxidant | FDA-approved (epilepsy); HD trials done | Neuroprotective in R6/2 mice; low psychoactivity |",
        "| URB597 | FAAH inhibitor → raises AEA | Preclinical | CNS-selective; no THC-like psychoactivity |",
        "| JZL184 / ABX-1431 | MAGL inhibitor → raises 2-AG | Preclinical / Phase 1 (ABX-1431) | ABX-1431 reached Phase 1 in Tourette; relevant MSN target |",
        "",
        "## Methodology",
        "",
        "- 6 structured research questions answered by Gemma 4",
        "- Paper context loaded from data/data.json (PubMed corpus)",
        "- Results scored 0-100 for therapeutic promise",
        "- Full corpus search staged for next Jetson run",
        "",
        "## Reproducibility",
        "",
        "```bash",
        "HD_LLM_BACKEND=ollama python3 src/run_experiment_32_endocannabinoid_cb1_striatum.py",
        "```",
        "",
        "## References",
        "",
        "- PMID 18650507: Nabilone for involuntary movements in HD (Phase 2 trial)",
        "- PMID 42446188: Expert consensus on chorea pharmacotherapy in HD (2026)",
        "- CB1 PET imaging HD biomarker: multiple cohort studies (Glass et al., Suzuki et al.)",
        "- CBD in R6/2 mice: Sagredo et al. (2007, 2011)",
        "- FAAH inhibition AEA neuroprotection: Bilsland et al. (2006)",
    ]

    REPORT_PATH.write_text("\n".join(lines))
    print(f"Report written to {REPORT_PATH}")


def main():
    print(f"=== Experiment #{EXPERIMENT_ID}: Endocannabinoid / CB1-CB2 in HD ===")
    print(f"Started: {datetime.utcnow().isoformat()}Z")
    print()

    paper_context = load_paper_context()
    print(f"Loaded paper context ({len(paper_context)} chars)")

    results = []
    for i, q in enumerate(RESEARCH_QUESTIONS, 1):
        print(f"[{i}/{len(RESEARCH_QUESTIONS)}] {q['id']}: {q['question'][:70]}...")
        try:
            result = run_question(q, paper_context)
            results.append(result)
            print(f"  -> {result['elapsed_s']}s | answer: {len(result['answer'])} chars")
        except Exception as e:
            print(f"  ERROR: {e}")
            results.append({
                "question_id": q["id"],
                "question": q["question"],
                "answer": f"ERROR: {e}",
                "elapsed_s": 0
            })

    print("\nGenerating synthesis...")
    answers_text = "\n\n".join(
        f"Q{r['question_id']}: {r['question']}\nA: {r['answer']}"
        for r in results
    )
    synthesis_prompt = SYNTHESIS_PROMPT.format(answers=answers_text[:3000])
    synthesis = call_llm(synthesis_prompt, max_tokens=500)

    write_report(results, synthesis)

    output = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis": "h093",
        "drug": "Cannabinoid receptor agonists (nabilone / CBD / URB597 / JZL184)",
        "timestamp": datetime.utcnow().isoformat(),
        "results": results,
        "synthesis": synthesis,
        "model": os.environ.get("HD_AGENT_MODEL", "gemma4:latest"),
        "backend": os.environ.get("HD_LLM_BACKEND", "ollama"),
    }
    RESULTS_PATH.write_text(json.dumps(output, indent=2))
    print(f"Results written to {RESULTS_PATH}")
    print("\nDone.")


if __name__ == "__main__":
    main()
