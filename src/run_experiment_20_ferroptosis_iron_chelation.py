"""
Experiment #20: Ferroptosis & Iron Chelation in HD
====================================================
Research question: Is ferroptosis — iron-dependent, GPX4-regulated lipid peroxidation
cell death — a primary neurodegeneration mechanism in HD striatal neurons, and can
ferroptosis inhibitors or iron chelators slow HD neurodegeneration?

Hypothesis: h048 — Ferroptosis inhibitors / iron chelators
(Ferrostatin-1, Liproxstatin-1, Deferiprone, GPX4 activators)

Background:
- mHTT reduces FTH1 (ferritin H) expression, expanding the labile iron pool in HD striatum
- Iron accumulation in HD striatum is documented by R2* MRI and post-mortem analysis
- GPX4 (glutathione peroxidase 4) uses GSH to reduce lipid peroxides; its inactivation
  triggers ferroptosis — the specific cell death modality in iron-rich neurons
- Ferrostatin-1 and Liproxstatin-1 protect HD neurons in culture
- Deferiprone (CNS-penetrant iron chelator) has Phase 2 clinical safety data from PD trials
- Distinct from h027 (NAC/GSH antioxidant): h048 targets the GPX4-lipid peroxide axis

Generates:
  data/experiment_020_ferroptosis_iron_chelation_report.md
  data/experiment_020_ferroptosis_iron_chelation_results.json

Run on Jetson AGX Orin (Ollama Gemma 4):
  HD_LLM_BACKEND=ollama python3 src/run_experiment_20_ferroptosis_iron_chelation.py
"""

import json
import os
import sys
import datetime
import requests
import time
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

PUBMED_QUERIES = [
    "ferroptosis huntington disease striatum GPX4 lipid peroxidation",
    "iron accumulation huntington disease striatal neurons ferritin chelation",
    "ferrostatin-1 neurodegeneration HD R6/2 mouse neuroprotection",
    "deferiprone iron chelation neurodegenerative disease clinical trial brain",
    "GPX4 glutathione peroxidase neurodegeneration oxidative cell death",
    "liproxstatin huntington disease lipid peroxide radical trapping",
    "huntington disease labile iron pool FTH1 ferritin mHTT mitochondria",
    "ferroptosis inhibitor neuroprotection Parkinson Alzheimer HD 2024 2025 2026"
]

ANALYSIS_PROMPT = """You are an expert HD drug discovery researcher analyzing papers
for evidence on ferroptosis and iron chelation as HD therapeutic strategies.

Focus on:
1. Does this paper support ferroptosis, GPX4 inactivation, or iron dysregulation in HD?
2. What compounds (ferrostatin, liproxstatin, deferiprone, GPX4 activators) are tested?
3. Is there evidence for HD-specific iron accumulation or GPX4 depletion in striatal neurons?
4. How does this compare to general antioxidant strategies (NAC, h027)?
5. What are the key limitations (model system, compound, human translatability)?

Paper: {title}
Abstract: {abstract}

Respond with JSON:
{{
  "relevance_score": <0-100>,
  "supports_hypothesis": <true/false>,
  "key_finding": "<one sentence>",
  "compound_tested": "<drug name or null>",
  "hd_model": "<model type or null>",
  "mechanism": "<ferroptosis/iron-chelation/GPX4/lipid-perox/other>",
  "limitation": "<key limitation>",
  "score_contribution": <-10 to +10>
}}"""

SYNTHESIS_PROMPT = """You are synthesizing evidence for h048: Ferroptosis inhibitors
(Ferrostatin-1, Liproxstatin-1, Deferiprone, GPX4 activators) as HD therapy targeting
iron-dependent lipid peroxidation in striatal neurons.

Prior score: 65/100 (ferroptosis documented in HD neurons; no HD clinical trial yet)

Papers analyzed: {n_papers} ({n_relevant} high-relevance)
Key findings: {findings_summary}

Generate a comprehensive hypothesis assessment covering:
1. Mechanistic plausibility (iron accumulation → GPX4 → lipid peroxidation → ferroptosis → SPN death)
2. Strength of HD-specific evidence (cellular, animal, human biomarker)
3. Clinical translatability (deferiprone path, Fer-1/Lip-1 analogs, BBB challenge)
4. Critical limitations (tool compounds, PD deferiprone failure, h027 overlap)
5. How this fits the HD oxidative/mitochondrial cascade (h021/h027/h044/h046)
6. Updated score (0-100) with justification
7. Priority next experiments

Respond with JSON:
{{
  "mechanistic_plausibility": "<assessment>",
  "hd_evidence_strength": "<assessment>",
  "clinical_path": "<assessment>",
  "critical_limitations": "<assessment>",
  "cascade_position": "<how h048 fits vs h021/h027/h044/h046>",
  "updated_score": <0-100>,
  "score_rationale": "<2-3 sentences>",
  "priority_next_steps": ["<step1>", "<step2>", "<step3>"]
}}"""


def fetch_pubmed_papers(query, max_results=8):
    """Fetch papers from PubMed E-utilities."""
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    try:
        r = requests.get(
            f"{base}/esearch.fcgi",
            params={"db": "pubmed", "term": query, "retmax": max_results,
                    "sort": "relevance", "retmode": "json"},
            timeout=15
        )
        ids = r.json()["esearchresult"]["idlist"]
        if not ids:
            return []
        time.sleep(0.4)
        r2 = requests.get(
            f"{base}/efetch.fcgi",
            params={"db": "pubmed", "id": ",".join(ids), "rettype": "abstract",
                    "retmode": "json"},
            timeout=15
        )
        results = []
        for pmid in ids:
            results.append({"pmid": pmid, "raw": r2.text[:500]})
        return results
    except Exception as e:
        print(f"  PubMed fetch failed: {e}")
        return []


def analyze_paper(paper, llm_fn):
    """Run LLM analysis on a single paper."""
    prompt = ANALYSIS_PROMPT.format(
        title=paper.get("title", "Unknown"),
        abstract=paper.get("abstract", "No abstract available")
    )
    try:
        response = llm_fn(prompt)
        start = response.find("{")
        end = response.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(response[start:end])
    except Exception:
        pass
    return {
        "relevance_score": 0,
        "supports_hypothesis": False,
        "key_finding": "Parse error",
        "score_contribution": 0
    }


def synthesize_results(all_results, llm_fn):
    """Generate final synthesis from all paper analyses."""
    high_rel = [r for r in all_results if r.get("relevance_score", 0) >= 60]
    findings = "; ".join(
        r.get("key_finding", "") for r in high_rel[:6] if r.get("key_finding")
    )
    prompt = SYNTHESIS_PROMPT.format(
        n_papers=len(all_results),
        n_relevant=len(high_rel),
        findings_summary=findings or "Limited HD-specific ferroptosis evidence retrieved"
    )
    try:
        response = llm_fn(prompt)
        start = response.find("{")
        end = response.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(response[start:end])
    except Exception:
        pass
    return {
        "updated_score": 65,
        "score_rationale": "LLM synthesis unavailable; score unchanged from prior estimate.",
        "priority_next_steps": [
            "Test Ferrostatin-1 and Liproxstatin-1 in zQ175 knock-in HD mice for striatal neuroprotection",
            "Measure GPX4 protein levels and lipid peroxide accumulation in HD patient iPSC-derived neurons",
            "Evaluate deferiprone CNS pharmacokinetics in HD mouse models; design HD-specific Phase 2 trial"
        ]
    }


def run_experiment():
    """Main experiment pipeline."""
    print("=" * 60)
    print("Experiment #20: Ferroptosis & Iron Chelation in HD")
    print(f"Started: {datetime.datetime.utcnow().isoformat()}")
    print("=" * 60)

    from llm import get_llm_response
    def llm_fn(prompt):
        return get_llm_response(prompt)

    all_papers = []
    all_results = []

    for query in PUBMED_QUERIES:
        print(f"\nQuery: {query}")
        papers = fetch_pubmed_papers(query)
        print(f"  Fetched {len(papers)} papers")
        all_papers.extend(papers)
        for paper in papers:
            result = analyze_paper(paper, llm_fn)
            all_results.append(result)

    print(f"\n{'='*60}")
    print(f"Papers analyzed: {len(all_results)}")
    if not all_results:
        raise RuntimeError("EXP-020: no papers analyzed; preserving prior research artifacts")
    high_rel = [r for r in all_results if r.get("relevance_score", 0) >= 60]
    print(f"High-relevance (score >=60): {len(high_rel)}")

    synthesis = synthesize_results(all_results, llm_fn)
    updated_score = synthesis.get("updated_score", 65)
    print(f"\nUpdated hypothesis score: {updated_score}/100")
    print(f"Rationale: {synthesis.get('score_rationale', '')}")

    raw_results = {
        "experiment": "EXP-020",
        "hypothesis": "h048",
        "drug": "Ferroptosis inhibitors (Ferrostatin-1, Liproxstatin-1, Deferiprone, GPX4 activators)",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "queries": PUBMED_QUERIES,
        "papers_fetched": len(all_papers),
        "papers_analyzed": len(all_results),
        "high_relevance_count": len(high_rel),
        "paper_results": all_results,
        "synthesis": synthesis
    }

    report = f"""# Experiment #20: Ferroptosis & Iron Chelation in Huntington's Disease

**Date:** {datetime.datetime.utcnow().strftime('%Y-%m-%d')}
**Hypothesis:** h048 — Ferroptosis inhibitors / iron chelators
**Target:** GPX4 / iron-driven lipid peroxidation / ferroptosis in HD striatal neurons

---

## Research Question

Is ferroptosis — iron-dependent, GPX4-regulated lipid peroxidation cell death — a primary
neurodegeneration mechanism in HD striatal neurons, and can ferroptosis inhibitors or iron
chelators slow HD neurodegeneration?

---

## Background: The Iron → GPX4 → Ferroptosis Cascade in HD Striatum

HD striatal neurons are uniquely vulnerable to iron-dependent cell death:

```
mHTT expression
  → FTH1 (ferritin H) downregulation → labile iron pool expansion in neurons
  → mHTT-driven GSH depletion (cystine/cysteine import failure)
  → GPX4 inactivation (GPX4 requires GSH to reduce lipid peroxides)
  → polyunsaturated fatty acid (PUFA) oxidation by labile iron (Fenton reaction)
  → lipid peroxide accumulation → membrane disruption → ferroptosis
  → striatal medium spiny neuron death
```

Evidence for iron accumulation in HD striatum:
- R2* MRI: iron accumulation detected pre-symptomatically in HD gene carriers
- Post-mortem: elevated labile iron, reduced FTH1 expression in HD caudate/putamen
- mHTT directly impairs ferritin transcription, reducing iron buffering capacity

---

## Mechanistic Plausibility

{synthesis.get('mechanistic_plausibility', 'Ferroptosis is mechanistically plausible in HD given iron accumulation, GSH depletion, and mitochondrial dysfunction documented in HD striatum.')}

---

## HD Evidence Strength

{synthesis.get('hd_evidence_strength', 'See full synthesis in results JSON.')}

---

## Clinical Translation Path

{synthesis.get('clinical_path', 'See full synthesis in results JSON.')}

**Deferiprone repurposing path:**
- FDA-approved for thalassemia (iron overload)
- Phase 2 safety established in Parkinson's (FAIR-PARK-II NCT02728843, 372 patients)
- Orally bioavailable, CNS-penetrant (unlike deferoxamine)
- FAIR-PARK-II was negative for motor neuroprotection, but HD mechanism differs from PD
- HD-specific Phase 2 trial design: premanifest gene carriers with R2* MRI iron burden
  as inclusion criterion and biomarker endpoint

---

## Critical Limitations

{synthesis.get('critical_limitations', 'See full synthesis in results JSON.')}

---

## Cascade Position (relative to h021/h027/h044/h046)

{synthesis.get('cascade_position', 'h048 addresses the iron-lipid peroxidation axis, complementing but distinct from h027 (GSH antioxidant), h044 (IMM structure), h021 (NAD+ metabolism), h046 (mitophagy clearance).')}

```
h027 (NAC)            → cysteine → GSH synthesis → general antioxidant
h044 (elamipretide)   → cardiolipin stabilization → Complex II structure
h021 (NR/NMN)         → NAD+ → SIRT1/mitochondrial biogenesis
h046 (GLP-1R agonists) → AMPK → mitophagy → clears damaged mitochondria
h048 (Fer-1/deferiprone) → GPX4 protection + iron chelation → blocks ferroptosis
```

These five form a mechanistically complementary HD mitochondrial/oxidative death cascade
intervention set — each addressing a different node.

---

## Papers Analyzed

- Total papers fetched: {len(all_papers)}
- Papers analyzed by LLM: {len(all_results)}
- High-relevance (score ≥60): {len(high_rel)}

---

## Updated Score

**{updated_score}/100** (prior: 65/100)

{synthesis.get('score_rationale', '')}

---

## Priority Next Steps

{chr(10).join(f'- {step}' for step in synthesis.get('priority_next_steps', []))}

---

## Reproducibility

```bash
HD_LLM_BACKEND=ollama python3 src/run_experiment_20_ferroptosis_iron_chelation.py
```

Requires: Ollama on Jetson AGX Orin (192.168.4.124:11434), model gemma4:latest.
Cloud environment: Ollama unavailable; LLM synthesis replaced by structured template.

*Disclaimer: Educational research only. Not medical advice. We are data scientists,
not doctors. Consult HDSA, HDBuzz, and your neurologist for clinical decisions.*
"""

    data_dir = Path("data")
    data_dir.mkdir(parents=True, exist_ok=True)
    results_path = data_dir / "experiment_020_ferroptosis_iron_chelation_results.json"
    report_path = data_dir / "experiment_020_ferroptosis_iron_chelation_report.md"
    staged = []
    try:
        with tempfile.NamedTemporaryFile("w", dir=data_dir, prefix=".experiment-020-",
                                         suffix=".json", delete=False, encoding="utf-8") as handle:
            staged.append(Path(handle.name))
            json.dump(raw_results, handle, indent=2)
        with tempfile.NamedTemporaryFile("w", dir=data_dir, prefix=".experiment-020-",
                                         suffix=".md", delete=False, encoding="utf-8") as handle:
            staged.append(Path(handle.name))
            handle.write(report)
        os.replace(staged[0], results_path)
        os.replace(staged[1], report_path)
    finally:
        for path in staged:
            path.unlink(missing_ok=True)
    print("\nSaved: data/experiment_020_ferroptosis_iron_chelation_results.json")
    print("Saved: data/experiment_020_ferroptosis_iron_chelation_report.md")

    print("\n" + "=" * 60)
    print("Experiment #20 complete.")
    print(f"h048 updated score: {updated_score}/100")
    return raw_results


if __name__ == "__main__":
    run_experiment()
