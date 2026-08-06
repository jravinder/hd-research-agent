"""
Experiment #24: Allele-Selective mHTT Lowering — SNP-Targeting vs CAG-Repeat vs Isoform Strategies

Research question: How does allele-selective HTT lowering via SNP targeting (WVE-003)
compare to CAG-repeat ASOs (VO659), non-selective HTT ASOs (tominersen), and RNAi
approaches, and what does wildtype HTT preservation contribute to safety and efficacy?

Motivating signal:
- WVE-003 (Wave Life Sciences): stereopure ASO targeting intronic SNP rs362331
  — present on mHTT allele in >99% of European-ancestry HD patients
- FOCUS-HD Phase 1b/2a: dose-dependent CSF mHTT reduction with preserved wt-HTT
- GENERATION HD1 (tominersen) suspension: safety signal possibly related to wt-HTT depletion
- VO659 (Vico Therapeutics): CAG-repeat ASO — affects both alleles proportionally
- WVE-120101/102 discontinuation → stereopure redesign as WVE-003: key chemistry lesson

Hypothesis tracked as h084 in data/hypotheses_tracker.json.

Run on Jetson AGX Orin: HD_LLM_BACKEND=ollama python3 src/run_experiment_24_allele_selective_mhtt_lowering.py
"""

import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

EXPERIMENT_ID = "EXP-024"
REPORT_FILE = "data/experiment_024_allele_selective_mhtt_lowering_report.md"
RESULTS_FILE = "data/experiment_024_allele_selective_mhtt_lowering_results.json"

PUBMED_QUERIES = [
    # WVE-003 / stereopure ASO allele-selective
    "WVE-003 Wave Life Sciences stereopure allele-selective huntingtin ASO FOCUS-HD",
    # SNP-targeting strategy for allele-selective HTT lowering
    "SNP-targeted antisense oligonucleotide huntingtin allele-selective rs362331",
    # Comparison: tominersen non-selective HTT lowering
    "tominersen GENERATION-HD1 huntingtin lowering CSF safety dose suspension",
    # CAG-repeat targeting ASO
    "VO659 CAG-repeat antisense oligonucleotide huntingtin allele-selective Vico",
    # Wildtype HTT function — why preservation matters
    "wildtype huntingtin neuroprotection loss of function HTT haploinsufficiency",
    # HTT1a isoform-selective approach
    "HTT1a short isoform antisense oligonucleotide allele-selective huntingtin transcript",
    # RNAi allele-selective
    "siRNA allele-selective huntingtin RNAi ALN-HTT SNP heterozygous",
    # Stereopure chemistry advantages
    "stereopure phosphorothioate antisense oligonucleotide CNS brain penetration specificity",
    # Biomarker endpoints for allele-selective lowering
    "CSF mutant huntingtin biomarker mHTT lowering clinical trial endpoint",
    # Genetic coverage of SNP rs362331 across HD populations
    "SNP rs362331 huntingtin allele frequency European ancestry HD population genetics",
]

ANALYSIS_PROMPT = """You are a data scientist analyzing HD drug hypotheses.

Papers above are from the query: {query}

Analyze how these papers bear on the allele-selective mHTT lowering strategy for HD (h084: WVE-003):
1. Evidence for wildtype HTT preservation being critical for safety vs efficacy
2. Evidence comparing SNP-targeting, CAG-repeat ASOs, and non-selective HTT lowering
3. Chemistry lessons from stereopure vs racemic ASO backbone for CNS delivery
4. Clinical signals from FOCUS-HD, GENERATION HD1, or related trials
5. Population genetics coverage of SNP rs362331 across different ancestry groups
6. Gaps and risks vs. existing HTT-lowering hypotheses (h011 HTT1a, h023 ALN-HTT02, h049 VO659, h062 tominersen)

Respond with:
- KEY_FINDING: one sentence on the most important result for or against h084
- SCORE_ADJUSTMENT: how this changes confidence (increase / decrease / neutral) and why
- DIFFERENTIATION: what specifically makes WVE-003 mechanistically unique vs other ASOs
- POPULATION_COVERAGE: what percentage of HD patients would be eligible based on SNP allele frequency data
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
        print(f"  [PubMed fetch failed: {e}]")
        return []


def analyze_papers(papers: list, query: str) -> dict:
    """Analyze papers with LLM."""
    try:
        from llm import call_llm

        corpus = "\n\n".join(
            f"PMID {p['pmid']} ({p['year']}): {p['title']}\n{p['abstract'][:400]}"
            for p in papers[:8]
        )
        prompt = ANALYSIS_PROMPT.format(query=query)
        full_prompt = f"Papers:\n{corpus}\n\n{prompt}"
        response = call_llm(full_prompt)
        return {"query": query, "papers": len(papers), "analysis": response}
    except Exception as e:
        return {"query": query, "papers": len(papers), "analysis": f"[LLM unavailable: {e}]"}


def run():
    print(f"\n{'='*60}")
    print(f"Experiment #24: Allele-Selective mHTT Lowering")
    print(f"Motivating signal: WVE-003 FOCUS-HD Phase 1b/2a (SNP rs362331)")
    print(f"{'='*60}\n")

    results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis": "h084",
        "drug": "WVE-003 (allele-selective SNP-targeting ASO)",
        "target": "Mutant HTT allele / SNP rs362331 / mHTT mRNA lowering with wt-HTT preservation",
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
        f"# Experiment #24: Allele-Selective mHTT Lowering — SNP vs CAG vs Isoform Strategies",
        f"",
        f"**Run date:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}",
        f"**Hypothesis:** h084 — WVE-003 (Wave Life Sciences stereopure allele-selective ASO)",
        f"**Target:** Mutant HTT allele via SNP rs362331 — mHTT lowering with wildtype HTT preservation",
        f"",
        f"## Research Questions",
        f"1. How critical is wildtype HTT preservation for long-term safety in HTT lowering?",
        f"2. What do GENERATION HD1 (tominersen) lessons tell us about non-selective lowering risks?",
        f"3. What is the therapeutic advantage of stereopure vs racemic ASO chemistry for CNS delivery?",
        f"4. How does WVE-003 FOCUS-HD data compare to VO659, HTT1a ASO, and ALN-HTT02 profiles?",
        f"5. What fraction of the global HD population carries rs362331 on their mHTT allele?",
        f"6. How does this combine with somatic expansion stabilizers (h073 MLH3, h083 MSH3) or protein clearance (h019 PROTACs)?",
        f"",
        f"## Context: ASO Strategy Landscape",
        f"",
        f"| Strategy | Drug | Target | Allele Selectivity |",
        f"|----------|------|--------|-------------------|",
        f"| Non-selective HTT lowering | Tominersen (h062) | HTT exon 36-39 | None — lowers both alleles |",
        f"| CAG-repeat targeting | VO659 (h049) | Expanded CAG | Partial — proportional to repeat length |",
        f"| HTT1a isoform selective | HTT1a ASO (h011) | Exon 1a splice junction | Isoform-selective, not allele-selective |",
        f"| SNP allele-selective | WVE-003 (h084) | Intronic SNP rs362331 | Full allele selectivity — mHTT only |",
        f"| RNAi allele-selective | ALN-HTT02 (h023) | SNP-containing exon | Allele-selective via SNP siRNA guide |",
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
        f"## Implications for h084 Scoring",
        f"",
        f"WVE-003 is the most advanced allele-selective ASO program with stereopure chemistry.",
        f"The key question is whether the FOCUS-HD data supports sufficient mHTT reduction",
        f"to achieve clinical benefit, and whether SNP coverage limitations vs. other strategies",
        f"represent a meaningful constraint on patient selection.",
        f"",
        f"---",
        f"*Disclaimer: AI-generated research hypothesis. Not medical advice. "
        f"Educational only. Consult a physician for medical decisions.*",
    ]

    report = "\n".join(report_lines)
    os.makedirs("data", exist_ok=True)
    with open(REPORT_FILE, "w") as f:
        f.write(report)
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)

    print(f"\n✓ Report written to {REPORT_FILE}")
    print(f"✓ Results written to {RESULTS_FILE}")
    print(f"\nNext step: Review report and update h084 score in hypotheses_tracker.json")


if __name__ == "__main__":
    run()
