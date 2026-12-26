"""
Experiment #23: Thiamine + Biotin TCA Cycle Rescue in HD

Research question: Can high-dose thiamine and biotin restore TCA cycle enzyme
activity in HD striatum, and what is the mechanistic overlap with BTBGD?

Motivating signal:
- α-KGDH activity specifically reduced in HD post-mortem striatum
- BTBGD (SLC19A3): HD-like striatal neurodegeneration reversed by thiamine + biotin
- NCT04478734: active Phase 2 RCT in HD (24 patients, recruiting)

Run on Jetson AGX Orin: HD_LLM_BACKEND=ollama python3 src/run_experiment_23_thiamine_biotin_tca_rescue.py
"""

import json
import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path

sys.path.insert(0, os.path.dirname(__file__))

EXPERIMENT_ID = "EXP-023"
REPORT_FILE = "data/experiment_023_thiamine_biotin_tca_rescue_report.md"
RESULTS_FILE = "data/experiment_023_thiamine_biotin_tca_rescue_results.json"

PUBMED_QUERIES = [
    # Core TCA enzyme deficiency in HD
    "Huntington's disease alpha-ketoglutarate dehydrogenase TCA cycle mitochondria",
    "pyruvate dehydrogenase complex huntingtin striatum energy failure",
    # Thiamine in neurodegeneration
    "thiamine pyrophosphate TPP neurodegeneration striatum cofactor",
    "biotin-thiamine-responsive basal ganglia disease SLC19A3 huntington striatal",
    # Animal models
    "pyrithiamine thiamine deficiency striatal lesion excitotoxicity animal model",
    # Clinical trial and intervention
    "thiamine biotin supplementation Huntington disease clinical trial NCT04478734",
    # Anaplerosis and pyruvate carboxylase
    "pyruvate carboxylase biotin anaplerosis TCA huntington striatum rescue",
    # Combination with other metabolic approaches
    "NAD+ thiamine mitochondrial cofactor combination neuroprotection huntington",
]

ANALYSIS_PROMPT = """You are a data scientist analyzing HD drug hypotheses.

Papers above are from the query: {query}

Analyze how these papers bear on the thiamine + biotin TCA cycle rescue hypothesis for HD:
1. Evidence for or against α-KGDH / PDHc deficiency in HD
2. Evidence from BTBGD / SLC19A3 disease analogies
3. Evidence from thiamine-deficiency models (pyrithiamine)
4. Clinical signals from NCT04478734 or similar trials
5. Gaps and risks vs. existing HD mitochondrial hypotheses (NR/h021, elamipretide/h044, MPC/h047)

Respond with:
- KEY_FINDING: one sentence on the most important result for or against h054
- SCORE_ADJUSTMENT: how this changes confidence (increase / decrease / neutral) and why
- COMBINATION_POTENTIAL: which existing h0XX hypotheses this best combines with
"""


def fetch_pubmed_papers(query: str, max_results: int = 10) -> list:
    """Fetch PubMed papers using E-utilities API."""
    import requests
    import time

    base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    try:
        search_url = f"{base_url}/esearch.fcgi"
        params = {
            "db": "pubmed",
            "term": query,
            "retmax": max_results,
            "sort": "relevance",
            "retmode": "json",
            "datetype": "pdat",
            "mindate": "2020/01/01",
        }
        resp = requests.get(search_url, params=params, timeout=15)
        resp.raise_for_status()
        pmids = resp.json()["esearchresult"]["idlist"]

        if not pmids:
            return []

        time.sleep(0.5)

        fetch_url = f"{base_url}/efetch.fcgi"
        fetch_params = {
            "db": "pubmed",
            "id": ",".join(pmids),
            "retmode": "xml",
            "rettype": "abstract",
        }
        fetch_resp = requests.get(fetch_url, params=fetch_params, timeout=20)
        fetch_resp.raise_for_status()

        import xml.etree.ElementTree as ET
        root = ET.fromstring(fetch_resp.content)
        papers = []
        for article in root.findall(".//PubmedArticle"):
            pmid_el = article.find(".//PMID")
            title_el = article.find(".//ArticleTitle")
            abstract_el = article.find(".//AbstractText")
            year_el = article.find(".//PubDate/Year")
            pmid = pmid_el.text if pmid_el is not None else "?"
            title = title_el.text if title_el is not None else "No title"
            abstract = abstract_el.text if abstract_el is not None else ""
            year = year_el.text if year_el is not None else "?"
            papers.append({"pmid": pmid, "title": title, "abstract": abstract, "year": year})
        return papers

    except Exception as e:
        raise RuntimeError(f"PubMed fetch failed for {query}") from e


def analyze_papers(papers: list, query: str) -> dict:
    """Analyze papers with LLM."""
    from llm import ask

    corpus = "\n\n".join(
        f"PMID {p['pmid']} ({p['year']}): {p['title']}\n{p['abstract'][:400]}"
        for p in papers[:8]
    )
    prompt = ANALYSIS_PROMPT.format(query=query)
    full_prompt = f"Papers:\n{corpus}\n\n{prompt}"
    response = ask(full_prompt)
    if not response or not response.strip():
        raise RuntimeError(f"LLM returned an empty analysis for {query}")
    return {"query": query, "papers": len(papers), "analysis": response}


def run():
    print(f"\n{'='*60}")
    print(f"Experiment #23: Thiamine + Biotin TCA Cycle Rescue in HD")
    print(f"Motivating signal: NCT04478734 (Phase 2 RCT, 24 patients)")
    print(f"{'='*60}\n")

    results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis": "h054",
        "drug": "Thiamine + Biotin",
        "target": "PDHc / α-KGDH / TCA cycle cofactor rescue",
        "run_date": datetime.now().isoformat(),
        "queries": [],
    }

    all_papers = []
    for i, query in enumerate(PUBMED_QUERIES, 1):
        print(f"[{i}/{len(PUBMED_QUERIES)}] Query: {query[:70]}...")
        papers = fetch_pubmed_papers(query)
        print(f"  → {len(papers)} papers found")
        analysis = analyze_papers(papers, query)
        results["queries"].append(analysis)
        all_papers.extend(papers)
        import time
        time.sleep(1)

    # Generate report
    report_lines = [
        f"# Experiment #23: Thiamine + Biotin TCA Cycle Rescue in HD",
        f"",
        f"**Run date:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}",
        f"**Hypothesis:** h054 — Thiamine + Biotin (NCT04478734, Phase 2 RCT)",
        f"**Target:** PDHc / α-KGDH / TCA cycle cofactor rescue in HD striatum",
        f"",
        f"## Research Questions",
        f"1. What is the evidence for α-KGDH and PDHc deficiency in HD striatum?",
        f"2. How strong is the BTBGD (SLC19A3) disease analogy for HD?",
        f"3. What thiamine-deficiency animal model data exists for striatal protection?",
        f"4. What does NCT04478734 tell us about the clinical development pathway?",
        f"5. How does this combine with other mitochondrial hypotheses (h021, h044, h047, h053)?",
        f"",
        f"## Analyses ({len(PUBMED_QUERIES)} queries, {len(all_papers)} total papers)",
    ]

    for res in results["queries"]:
        report_lines += [
            f"",
            f"### Query: {res['query']}",
            f"*Papers found: {res['papers']}*",
            f"",
            f"{res['analysis']}",
        ]

    report_lines += [
        f"",
        f"---",
        f"*Disclaimer: AI-generated research hypothesis. Not medical advice. "
        f"Educational only. Consult a physician for medical decisions.*",
    ]

    report = "\n".join(report_lines)
    report_path = Path(REPORT_FILE)
    results_path = Path(RESULTS_FILE)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    results_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_report = temporary_results = None
    try:
        # Finish both writes before replacing either reviewed artifact.
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=report_path.parent,
                                         prefix=f".{report_path.name}.", delete=False) as f:
            temporary_report = Path(f.name)
            f.write(report)
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=results_path.parent,
                                         prefix=f".{results_path.name}.", delete=False) as f:
            temporary_results = Path(f.name)
            json.dump(results, f, indent=2)
        os.replace(temporary_results, results_path)
        os.replace(temporary_report, report_path)
    finally:
        for temporary in (temporary_report, temporary_results):
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    print(f"\n✓ Report written to {REPORT_FILE}")
    print(f"✓ Results written to {RESULTS_FILE}")
    print(f"\nNext step: Review report and update h054 score in hypotheses_tracker.json")


if __name__ == "__main__":
    run()
