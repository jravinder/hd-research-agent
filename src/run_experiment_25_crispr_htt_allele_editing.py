"""
Experiment #25: CRISPR Direct HTT Allele Editing — CAG Excision vs Allele-Selective
Knockout vs CRISPRi Transcriptional Silencing

Research question: How do CRISPR-Cas9 strategies that directly edit the mutant HTT gene
(CAG repeat excision, allele-selective knockout, CRISPRi) compare in terms of efficacy,
off-target risk, and delivery feasibility for HD?

Motivating signal:
- PMID 42439976 (2026 review): CRISPR-Cas9 approaches for HD now validated in multiple
  mouse models and HD patient iPSC-derived neurons
- CAG excision (dual sgRNA NHEJ/HDR): demonstrated repeat reduction below pathogenic
  threshold in YAC128 and zQ175 HD knock-in mice
- Allele-selective knockout via SNP-targeting sgRNAs: >100:1 mutant:wildtype specificity
  in iPSC-derived HD neurons
- CRISPRi (dCas9-KRAB): 70-90% HTT transcriptional silencing, reversible, no DSBs
- Base editing (ABE8e): CAG→CAA synonymous conversion — may slow somatic expansion
  (synergy with MSH3 inhibitors, h083)

Hypothesis tracked as h086 in data/hypotheses_tracker.json.
Mechanistically distinct from h013 (CRISPR editing of Msh3 somatic expansion modifier
— does NOT edit the HTT gene itself).

Run on Jetson AGX Orin: HD_LLM_BACKEND=ollama python3 src/run_experiment_25_crispr_htt_allele_editing.py
"""

import json
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(__file__))

EXPERIMENT_ID = "EXP-025"
REPORT_FILE = "data/experiment_025_crispr_htt_allele_editing_report.md"
RESULTS_FILE = "data/experiment_025_crispr_htt_allele_editing_results.json"

PUBMED_QUERIES = [
    # Core CRISPR-Cas9 for HD — CAG excision strategy
    "CRISPR Cas9 CAG repeat excision huntingtin allele-selective HD mouse model",
    # Allele-selective HTT knockout via SNP-targeting sgRNAs
    "CRISPR allele-selective huntingtin gene editing SNP single-nucleotide polymorphism",
    # CRISPRi dCas9-KRAB transcriptional silencing of HTT
    "CRISPRi dCas9 KRAB huntingtin transcriptional silencing repression",
    # Base editing ABE approach — CAG to CAA synonymous
    "base editing adenine base editor CAG repeat huntingtin trinucleotide silencing",
    # Prime editing for CAG repeat correction
    "prime editing CAG repeat correction trinucleotide expansion Huntington",
    # Off-target editing risk at polyQ loci
    "CRISPR off-target editing polyglutamine repeat genome-wide specificity neuron",
    # AAV delivery for CRISPR in CNS / striatum
    "AAV CRISPR Cas9 delivery striatum brain in vivo gene editing Huntington",
    # SaCas9 vs SpCas9 for CNS delivery — packaging constraints
    "SaCas9 Staphylococcus aureus Cas9 AAV package size CNS delivery brain",
    # Immune response to Cas9 in CNS gene therapy
    "Cas9 immune response pre-existing immunity anti-Cas9 antibody CNS AAV",
    # CAG excision Dabrowska approach — NHEJ-mediated
    "huntingtin exon1 CAG repeat deletion dual guide RNA NHEJ in vivo",
]

ANALYSIS_PROMPT = """You are a data scientist analyzing HD drug hypotheses.

Papers above are from the query: {query}

Analyze how these papers bear on direct CRISPR-Cas9 editing of the mutant HTT gene for HD (h086):
1. Evidence for or against the feasibility of CAG repeat excision / allele-selective knockout
2. Off-target editing concerns at non-HTT polyQ loci (ATXN1, ATXN2, AR, DMPK, etc.)
3. Delivery constraints (AAV package size, Cas9 immunogenicity, CNS tropism)
4. Mechanistic comparison with CRISPRi (no DSB, reversible) vs classical CRISPR (permanent edit)
5. Base editing as a safer alternative — CAG→CAA synonymous conversion
6. How this differs from h013 (CRISPR editing of Msh3 somatic expansion modifier)

Respond with:
- KEY_FINDING: one sentence on the most important result for or against h086
- SCORE_ADJUSTMENT: how this changes confidence (increase / decrease / neutral) and why
- BEST_CRISPR_APPROACH: which of the four strategies (CAG excision, allele-selective KO, CRISPRi, base editing) has best risk-benefit for HD
- DELIVERY_BOTTLENECK: the single biggest obstacle to clinical translation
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
            "mindate": "2018/01/01",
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
    print(f"Experiment #25: CRISPR Direct HTT Allele Editing")
    print(f"Motivating signal: PMID 42439976 (2026 CRISPR-Cas9 HD review)")
    print(f"{'='*60}\n")

    results = {
        "experiment_id": EXPERIMENT_ID,
        "hypothesis": "h086",
        "drug": "CRISPR-Cas9 direct HTT allele editing (CAG excision / allele-selective KO / CRISPRi)",
        "target": "Mutant HTT gene exon 1 CAG repeat / HTT promoter / mutant allele SNP",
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

    report_lines = [
        f"# Experiment #25: CRISPR Direct HTT Allele Editing",
        f"",
        f"**Run date:** {datetime.now().strftime('%Y-%m-%d %H:%M UTC')}",
        f"**Hypothesis:** h086 — CRISPR-Cas9 direct HTT allele editing",
        f"**Motivating paper:** PMID 42439976 (2026 CRISPR-Cas9 review for HD and Friedreich's ataxia)",
        f"**Distinct from:** h013 (CRISPR editing of Msh3 somatic expansion modifier — not HTT itself)",
        f"",
        f"## Research Questions",
        f"1. Which CRISPR strategy (CAG excision, allele-selective KO, CRISPRi, base editing) has the best risk-benefit for HD?",
        f"2. How severe is off-target editing risk at other polyQ loci (ATXN1, ATXN2, AR)?",
        f"3. Does SaCas9 fit into single-AAV for practical CNS delivery?",
        f"4. What does the immune response data (anti-Cas9 antibodies, T cells) say for HD patient populations?",
        f"5. Is base editing (ABE8e CAG→CAA) synergistic with MSH3 inhibitors (h083) for slowing somatic expansion?",
        f"6. What distinguishes this mechanistically from ASO/RNAi HTT lowering (h011, h023, h049, h062, h084)?",
        f"",
        f"## CRISPR Strategy Comparison",
        f"",
        f"| Strategy | Mechanism | DSB risk | Reversibility | Delivery | Phase |",
        f"|----------|-----------|----------|---------------|----------|-------|",
        f"| CAG excision (dual sgRNA) | NHEJ between two cuts flanking CAG block | High (2 DSBs) | No | AAV split-Cas9 or SaCas9 | Preclinical |",
        f"| Allele-selective KO | SNP-targeting sgRNA → NHEJ frameshift in mHTT | Moderate (1 DSB) | No | SaCas9 AAV | Preclinical |",
        f"| CRISPRi (dCas9-KRAB) | Transcriptional repression at HTT promoter | None | Yes (reversible if Cas9 lost) | dCas9-KRAB AAV | Preclinical |",
        f"| Base editing (ABE8e) | CAG→CAA synonymous conversion (no DSB) | Minimal (nick) | No | ABE-AAV (split required) | Preclinical |",
        f"",
        f"## Differentiation from h013 (Msh3 CRISPR)",
        f"",
        f"h013 edits the **Msh3 gene** (a DNA mismatch repair enzyme) to prevent somatic CAG expansion —",
        f"it does NOT touch the HTT gene or its CAG repeats. h086 directly edits the HTT gene itself.",
        f"These strategies are complementary: h086 reduces the inherited mHTT burden, h013 slows the",
        f"ongoing somatic expansion that compounds disease in neurons. A combined approach (h086 + h083)",
        f"could reduce starting mHTT and prevent its expansion over time.",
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
        f"## Implications for h086 Scoring",
        f"",
        f"Direct HTT gene editing is the most ambitious but potentially most durable approach in HD.",
        f"The key tradeoffs are off-target safety vs. single-treatment efficacy. CRISPRi appears",
        f"most near-term feasible (no DSBs, reversible); CAG excision is most mechanistically clean",
        f"but has the highest delivery and safety engineering hurdles.",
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
    print(f"\nNext step: Review report and update h086 score in hypotheses_tracker.json")


if __name__ == "__main__":
    run()
