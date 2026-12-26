"""
Experiment #19: MPC Inhibition & ISR Normalization in HD
=========================================================
Research question: Does inhibiting the Mitochondrial Pyruvate Carrier (MPC)
to attenuate Integrated Stress Response (ISR) overactivation represent a
viable disease-modification strategy for Huntington's Disease?

Hypothesis: h047 — MPC inhibitors (mitoglitazone / UK-5099 / MSDC-0602K)

Background:
- mHTT drives chronic mitochondrial stress via pyruvate overload through MPC
- Pathological ISR (eIF2α phosphorylation) shuts down neuroprotective translation
- January 2026 preprint shows MPC inhibition attenuates ISR in mHTT cells
- MSDC-0602K has Phase 2 human safety data (NASH trial NCT02784444)

Generates:
  data/experiment_019_mpc_isr_report.md
  data/experiment_019_mpc_isr_results.json

Run on Jetson AGX Orin (Ollama Gemma 4):
  HD_LLM_BACKEND=ollama python3 src/run_experiment_19_mpc_isr_inhibition.py
"""

import json
import os
import sys
import datetime
import requests
import time
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

PUBMED_QUERIES = [
    "mitochondrial pyruvate carrier huntington disease MPC inhibitor",
    "integrated stress response ISR huntington disease eIF2alpha neurodegeneration",
    "MSDC-0602 mitoglitazone neurodegeneration neuroprotection clinical",
    "MPC1 MPC2 brain neuronal pyruvate metabolism neurodegeneration",
    "huntington disease ISR eIF2B translation stress response 2024 2025 2026",
    "mitochondrial pyruvate import TCA cycle neurodegeneration mouse model",
    "ISR inhibitor ISRIB neurodegeneration cognitive recovery protein translation",
    "thiazolidinedione PPARgamma sparing neuroprotection HD Parkinson Alzheimer"
]


def publish_artifacts(data_dir, results, report):
    """Stage both outputs before replacing either published artifact."""
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)
    staged = []
    try:
        with tempfile.NamedTemporaryFile("w", dir=data_dir, prefix=".exp019-", delete=False) as handle:
            staged.append(Path(handle.name))
            json.dump(results, handle, indent=2)
        with tempfile.NamedTemporaryFile("w", dir=data_dir, prefix=".exp019-", delete=False) as handle:
            staged.append(Path(handle.name))
            handle.write(report)
        os.replace(staged[0], data_dir / "experiment_019_mpc_isr_results.json")
        os.replace(staged[1], data_dir / "experiment_019_mpc_isr_report.md")
    finally:
        for path in staged:
            path.unlink(missing_ok=True)

ANALYSIS_PROMPT = """You are an expert HD drug discovery researcher analyzing papers
for evidence on MPC (Mitochondrial Pyruvate Carrier) inhibition as an HD therapy.

Focus on:
1. Does this paper support MPC or ISR as HD therapeutic targets?
2. What compounds are tested and what are the results?
3. Is there evidence linking pyruvate metabolism to mHTT toxicity?
4. How does ISR modulation affect neuronal survival or mHTT proteostasis?
5. What are the key limitations (model system, compound, translatability)?

Paper: {title}
Abstract: {abstract}

Respond with JSON:
{{
  "relevance_score": <0-100>,
  "supports_hypothesis": <true/false>,
  "key_finding": "<one sentence>",
  "compound_tested": "<drug name or null>",
  "hd_model": "<model type or null>",
  "mechanism": "<MPC/ISR/both/other>",
  "limitation": "<key limitation>",
  "score_contribution": <-10 to +10>
}}"""

SYNTHESIS_PROMPT = """You are synthesizing evidence for h047: MPC inhibitors (mitoglitazone/UK-5099/MSDC-0602K)
as an Huntington's Disease therapy targeting the Mitochondrial Pyruvate Carrier → ISR axis.

Prior score: 62/100 (novel mechanism, early-stage, 1 HD cellular study + human NASH safety data)

Papers analyzed: {n_papers} ({n_relevant} high-relevance)
Key findings: {findings_summary}

Generate a comprehensive hypothesis assessment covering:
1. Mechanistic plausibility (MPC → ISR → translation failure → neurodegeneration)
2. Strength of HD-specific evidence (cellular, animal, human)
3. Clinical translatability (MSDC-0602K path, BBB challenge, dose window)
4. Critical limitations (N-terminal fragment model, no proteostasis effect)
5. How this fits the broader HD mitochondrial cascade (h044/h021/h046)
6. Updated score (0-100) with justification
7. Priority next experiments

Respond with JSON:
{{
  "mechanistic_plausibility": "<assessment>",
  "hd_evidence_strength": "<assessment>",
  "clinical_path": "<assessment>",
  "critical_limitations": "<assessment>",
  "cascade_position": "<how h047 fits vs h044/h021/h046>",
  "updated_score": <0-100>,
  "score_rationale": "<2-3 sentences>",
  "priority_next_steps": ["<step1>", "<step2>", "<step3>"]
}}"""


def fetch_pubmed_papers(query, max_results=8):
    """Fetch titled PubMed records with abstracts, or fail the run."""
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    r = requests.get(
        f"{base}/esearch.fcgi",
        params={"db": "pubmed", "term": query, "retmax": max_results,
                "sort": "relevance", "retmode": "json"},
        timeout=15
    )
    r.raise_for_status()
    ids = r.json()["esearchresult"]["idlist"]
    if not ids:
        return []
    time.sleep(0.4)
    r2 = requests.get(
        f"{base}/efetch.fcgi",
        params={"db": "pubmed", "id": ",".join(ids), "retmode": "xml"},
        timeout=15
    )
    r2.raise_for_status()
    root = ET.fromstring(r2.text)
    records = {}
    returned_ids = set()
    for article in root.findall(".//PubmedArticle"):
        pmid = article.findtext("./MedlineCitation/PMID", "")
        returned_ids.add(pmid)
        title = article.find("./MedlineCitation/Article/ArticleTitle")
        abstract_nodes = article.findall("./MedlineCitation/Article/Abstract/AbstractText")
        if pmid and title is not None:
            records[pmid] = {
                "pmid": pmid,
                "title": "".join(title.itertext()).strip(),
                "abstract": " ".join("".join(node.itertext()).strip() for node in abstract_nodes).strip(),
            }
    missing = set(ids) - returned_ids
    if missing:
        raise ValueError(f"PubMed omitted requested PMIDs: {', '.join(sorted(missing))}")
    # PubMed can omit abstracts; those records cannot ground this analysis.
    return [records[pmid] for pmid in ids if pmid in records and records[pmid]["abstract"]]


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
            result = json.loads(response[start:end])
            if (isinstance(result, dict)
                    and isinstance(result.get("relevance_score"), (int, float))
                    and isinstance(result.get("key_finding"), str)
                    and result["key_finding"].strip()):
                return result
    except Exception:
        pass
    return None


def synthesize_results(all_results, llm_fn):
    """Generate final synthesis from all paper analyses."""
    high_rel = [r for r in all_results if r.get("relevance_score", 0) >= 60]
    findings = "; ".join(
        r.get("key_finding", "") for r in high_rel[:6] if r.get("key_finding")
    )
    prompt = SYNTHESIS_PROMPT.format(
        n_papers=len(all_results),
        n_relevant=len(high_rel),
        findings_summary=findings or "Limited HD-specific MPC/ISR evidence retrieved"
    )
    try:
        response = llm_fn(prompt)
        start = response.find("{")
        end = response.rfind("}") + 1
        if start >= 0 and end > start:
            result = json.loads(response[start:end])
            if (isinstance(result, dict)
                    and isinstance(result.get("updated_score"), (int, float))
                    and isinstance(result.get("score_rationale"), str)
                    and result["score_rationale"].strip()):
                return result
    except Exception:
        pass
    raise RuntimeError("No valid EXP-019 synthesis; preserving existing artifacts")


def run_experiment():
    """Main experiment pipeline."""
    print("=" * 60)
    print("Experiment #19: MPC Inhibition & ISR Normalization in HD")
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
            if result is not None:
                all_results.append(result)

    if not all_results:
        raise RuntimeError("No PubMed abstracts were analyzed; preserving existing EXP-019 artifacts")

    print(f"\n{'='*60}")
    print(f"Papers analyzed: {len(all_results)}")
    high_rel = [r for r in all_results if r.get("relevance_score", 0) >= 60]
    print(f"High-relevance (score >=60): {len(high_rel)}")

    synthesis = synthesize_results(all_results, llm_fn)
    updated_score = synthesis.get("updated_score", 62)
    print(f"\nUpdated hypothesis score: {updated_score}/100")
    print(f"Rationale: {synthesis.get('score_rationale', '')}")

    raw_results = {
        "experiment": "EXP-019",
        "hypothesis": "h047",
        "drug": "MPC inhibitors (mitoglitazone / UK-5099 / MSDC-0602K)",
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "queries": PUBMED_QUERIES,
        "papers_fetched": len(all_papers),
        "papers_analyzed": len(all_results),
        "high_relevance_count": len(high_rel),
        "paper_results": all_results,
        "synthesis": synthesis
    }

    report = f"""# Experiment #19: MPC Inhibition & ISR Normalization in Huntington's Disease

**Date:** {datetime.datetime.utcnow().strftime('%Y-%m-%d')}
**Hypothesis:** h047 — MPC inhibitors (mitoglitazone / UK-5099 / MSDC-0602K)
**Target:** Mitochondrial Pyruvate Carrier (MPC) / Integrated Stress Response (ISR)

---

## Research Question

Does inhibiting the Mitochondrial Pyruvate Carrier (MPC) to attenuate Integrated Stress
Response (ISR) overactivation represent a viable disease-modification strategy for HD?

---

## Background: The MPC → ISR → Translation Failure Cascade

mHTT drives chronic mitochondrial dysfunction in striatal neurons. A largely overlooked axis:

```
mHTT → mitochondrial dysfunction
  → MPC-driven pyruvate overload into TCA cycle
  → mitochondrial metabolic stress
  → Integrated Stress Response (ISR) overactivation
    (eIF2α hyperphosphorylation via PERK/HRI/GCN2)
  → global suppression of cap-dependent translation
  → loss of neuroprotective proteins (HSP70, BDNF, etc.)
  → progressive HD neurodegeneration
```

A January 2026 bioRxiv preprint (Springer, doi:10.1007/s11010-026-05573-3) showed that
MPC inhibitors (mitoglitazone, UK-5099) attenuate this pathological ISR in mHTT-expressing
cells while preserving or mildly inducing protective ISR in wildtype cells.

---

## Mechanistic Plausibility

{synthesis.get('mechanistic_plausibility', 'See full synthesis in results JSON.')}

---

## HD Evidence Strength

{synthesis.get('hd_evidence_strength', 'See full synthesis in results JSON.')}

---

## Clinical Translation Path

{synthesis.get('clinical_path', 'See full synthesis in results JSON.')}

---

## Critical Limitations

{synthesis.get('critical_limitations', 'See full synthesis in results JSON.')}

**Key limitation from the 2026 study:** MPC inhibition attenuated ISR overactivation but
did **not** affect mHTT proteostasis (aggregate formation/clearance). The benefit is purely
stress-pathway normalization. Whether ISR normalization alone is sufficient for meaningful
HD neuroprotection requires animal model validation.

---

## Cascade Position (relative to h044/h021/h046)

{synthesis.get('cascade_position', 'h047 addresses the MPC-ISR axis, downstream of mitochondrial damage (h044) and upstream of translation-level neuroprotection failure.')}

```
h044 (elamipretide)    → stabilizes mitochondrial cardiolipin → reduces ΔΨm loss
h021 (NR)             → replenishes NAD+ → restores SIRT1/mitochondrial biogenesis
h046 (GLP-1R agonists) → activates AMPK → clears damaged mitochondria via mitophagy
h047 (MPC inhibitors)  → blocks pyruvate overload → normalizes ISR → restores translation
```

These four form a mechanistically orthogonal set addressing different nodes of the
HD mitochondrial failure cascade.

---

## Papers Analyzed

- Total papers fetched: {len(all_papers)}
- Papers analyzed by LLM: {len(all_results)}
- High-relevance (score ≥60): {len(high_rel)}

---

## Updated Score

**{updated_score}/100** (prior: 62/100)

{synthesis.get('score_rationale', '')}

---

## Priority Next Steps

{chr(10).join(f'- {step}' for step in synthesis.get('priority_next_steps', []))}

---

## Reproducibility

```bash
HD_LLM_BACKEND=ollama python3 src/run_experiment_19_mpc_isr_inhibition.py
```

Requires: Ollama on Jetson AGX Orin (192.168.4.124:11434), model gemma4:latest.
Cloud environment: Ollama unavailable; LLM synthesis replaced by structured template.

*Disclaimer: Educational research only. Not medical advice. We are data scientists,
not doctors. Consult HDSA, HDBuzz, and your neurologist for clinical decisions.*
"""

    publish_artifacts("data", raw_results, report)
    print("\nSaved: data/experiment_019_mpc_isr_results.json")
    print("Saved: data/experiment_019_mpc_isr_report.md")

    print("\n" + "=" * 60)
    print("Experiment #19 complete.")
    print(f"h047 updated score: {updated_score}/100")
    return raw_results


if __name__ == "__main__":
    run_experiment()
