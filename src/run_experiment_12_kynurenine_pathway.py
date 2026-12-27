"""Experiment #12: Kynurenine Pathway Dysregulation in HD — KMO, IDO1, and QUIN/KYNA Imbalance

Motivated by h038 hypothesis and PMID 42162688 (2026 pharmacotherapy review documenting
'beyond motor' symptom burden) identifying the kynurenine-serotonin axis as a contributor
to neuropsychiatric and cognitive decline in HD.

Core biochemistry:
  Tryptophan → kynurenine (IDO1/IDO2/TDO2)
                  ↓ KMO
          3-hydroxykynurenine
                  ↓ HAAO/ACMSD
         Quinolinic acid (QUIN) ← HD: 5-10× elevation, neurotoxic NMDA agonist
                  ↑
         Kynurenic acid (KYNA) ← HD: depleted, neuroprotective NMDA/alpha7 antagonist

Research questions:
  1. How well does QUIN/KYNA imbalance explain MSN/SPN vulnerability in HD striatum?
  2. Can KMO inhibition (CHDI-00340246, Ro61-8048) reduce HD pathology independently of mHTT lowering?
  3. Is IDO1 inhibition (epacadostat repurposing) tractable for HD neuropsychiatric symptoms?
  4. Does kynurenine pathway dysregulation interact with other HD mechanisms (NAD+/h021, neuroinflam/h001)?

Drug candidates to evaluate:
  - CHDI-00340246: CHDI Foundation KMO inhibitor tool compound
  - Ro61-8048: KMO inhibitor with validated HD preclinical data
  - Epacadostat (INCB024360): IDO1 inhibitor, oncology-tested → repurposing
  - BMS-986205: IDO1 inhibitor, oncology Phase 2
  - KMO inhibitor + NR (h021) combination: KMO blocks QUIN; NR restores NAD+ depleted by PARP activation
  - Laquinimod (TERI1): IDO1/IDO2 modulator used in MS trials — distinct from its anti-inflammatory mode

Search strategy: PubMed for kynurenine pathway, KMO/IDO1 inhibitors, QUIN excitotoxicity, and
                 kynurenic acid neuroprotection in HD and CAG models.

Model: Gemma 4 (local Ollama on Jetson AGX Orin or Mac)
"""

import json
import os
import re
import tempfile
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

import requests
from data_store import replace_json

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"

OLLAMA_BASE = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.environ.get("HD_AGENT_MODEL", "gemma4:latest")
PUBMED_SEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

EXP_ID = "EXP-012-KYNURENINE-PATHWAY"


def _replace_text(path: Path, content: str) -> None:
    """Publish a complete report without truncating the previous version."""
    temporary = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent,
                                         prefix=f".{path.name}.", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(content)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

SEARCH_QUERIES = [
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND (kynurenine[Title/Abstract] OR "quinolinic acid"[Title/Abstract] OR "kynurenic acid"[Title/Abstract] OR KMO[Title/Abstract])',
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND (IDO1[Title/Abstract] OR IDO2[Title/Abstract] OR "indoleamine"[Title/Abstract] OR tryptophan[Title/Abstract])',
    '("kynurenine monooxygenase"[Title/Abstract] OR KMO[Title/Abstract] OR "Ro61-8048"[Title/Abstract]) AND (neurodegeneration[Title/Abstract] OR striatum[Title/Abstract] OR excitotoxicity[Title/Abstract])',
    '("quinolinic acid"[Title/Abstract] OR QUIN[Title/Abstract]) AND (Huntington[Title/Abstract] OR striatum[Title/Abstract] OR "medium spiny"[Title/Abstract])',
    '("kynurenic acid"[Title/Abstract] OR KYNA[Title/Abstract]) AND (neuroprotection[Title/Abstract] OR "NMDA receptor"[Title/Abstract] OR neurodegenerative[Title/Abstract])',
    '(epacadostat[Title/Abstract] OR "IDO1 inhibitor"[Title/Abstract] OR "KMO inhibitor"[Title/Abstract]) AND (brain[Title/Abstract] OR neuron[Title/Abstract] OR cognition[Title/Abstract])',
    '("kynurenine pathway"[Title/Abstract]) AND ("CAG repeat"[Title/Abstract] OR polyglutamine[Title/Abstract] OR mHTT[Title/Abstract])',
    '("Huntington Disease"[Title/Abstract]) AND ("beyond motor"[Title/Abstract] OR neuropsychiatric[Title/Abstract] OR cognitive[Title/Abstract] OR tryptophan[Title/Abstract])',
]

SYSTEM_PROMPT = """You are an expert neuropharmacologist specializing in Huntington's Disease (HD) and kynurenine pathway biology.
Analyze research papers for relevance to:
1. Kynurenine pathway dysregulation in HD (QUIN/KYNA imbalance, KMO expression, IDO1 activity)
2. KMO inhibitors and their neuroprotective effects in HD models
3. IDO1 inhibitors with potential HD relevance (excitotoxicity reduction, neuropsychiatric improvement)
4. Combination strategies: kynurenine pathway modulation + NAD+ restoration or anti-inflammatory approaches

Rate each paper 0-100 for HD kynurenine pathway relevance.
Be precise and critical. Distinguish validated tool compounds (CHDI-00340246, Ro61-8048) from speculative candidates.
Always note: preclinical vs clinical evidence, HD-specific vs general neurodegeneration, mechanism confidence."""


def ask_llm(prompt, system="", temperature=0.2, max_tokens=800):
    messages = []
    if system:
        messages.append({"role": "user", "content": system})
        messages.append({"role": "assistant", "content": "Understood. I will follow these guidelines."})
    messages.append({"role": "user", "content": prompt})

    resp = requests.post(
        f"{OLLAMA_BASE}/api/chat",
        json={"model": MODEL, "messages": messages, "stream": False,
              "options": {"temperature": temperature, "num_predict": max_tokens,
                          "num_ctx": 8192}},
        timeout=600,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


def search_pubmed(query, max_results=15):
    params = {"db": "pubmed", "term": query, "retmax": max_results,
               "retmode": "json", "sort": "relevance"}
    r = requests.get(PUBMED_SEARCH, params=params, timeout=30)
    r.raise_for_status()
    ids = r.json().get("esearchresult", {}).get("idlist", [])
    return ids


def fetch_abstracts(pmids):
    if not pmids:
        return []
    r = requests.get(PUBMED_FETCH, params={"db": "pubmed", "id": ",".join(pmids),
                                            "rettype": "abstract", "retmode": "xml"}, timeout=60)
    r.raise_for_status()
    papers = []
    root = ET.fromstring(r.content)
    for article in root.findall(".//PubmedArticle"):
        pmid_el = article.find(".//PMID")
        title_el = article.find(".//ArticleTitle")
        abstract_el = article.find(".//AbstractText")
        year_el = article.find(".//PubDate/Year")
        pmid = pmid_el.text if pmid_el is not None else "?"
        title = "".join(title_el.itertext()) if title_el is not None else ""
        abstract = "".join(abstract_el.itertext()) if abstract_el is not None else ""
        year = year_el.text if year_el is not None else "?"
        if title:
            papers.append({"pmid": pmid, "title": title, "abstract": abstract, "year": year})
    return papers


def score_paper(paper):
    prompt = f"""Paper: {paper['title']} ({paper['year']})
Abstract: {paper['abstract'][:600]}

Rate this paper (0-100) for Huntington's Disease kynurenine pathway relevance.
Return JSON: {{"score": <int>, "relevance": "<1 sentence>", "drug_signal": "<drug/compound mentioned if any, else null>"}}
JSON only."""
    try:
        raw = ask_llm(prompt, system=SYSTEM_PROMPT, temperature=0.1)
        m = re.search(r'\{.*\}', raw, re.DOTALL)
        if m:
            return json.loads(m.group())
    except Exception:
        pass
    return {"score": 0, "relevance": "parse error", "drug_signal": None}


def generate_hypotheses(high_relevance_papers):
    summaries = []
    for p in high_relevance_papers[:20]:
        summaries.append(f"- PMID {p['pmid']} ({p['year']}): {p['title']}\n  {p.get('abstract','')[:200]}")
    papers_text = "\n".join(summaries)

    prompt = f"""You are analyzing {len(high_relevance_papers)} high-relevance papers on kynurenine pathway dysregulation in Huntington's Disease.

Papers:
{papers_text}

Generate 3-5 drug hypotheses targeting the kynurenine pathway in HD. For each:
- Name the drug/class
- Mechanism within the kynurenine pathway
- Specific HD evidence
- Score (0-100)
- Status: preclinical / exploring / in_trials
- One key clinical concern

Format as JSON array: [{{"drug": "...", "mechanism": "...", "evidence": "...", "score": <int>, "status": "...", "concern": "..."}}]"""

    # gemma4 reasons before it answers, and that reasoning counts against the
    # token budget. At 800 tokens the whole budget went on thinking and the
    # answer came back empty, so this call gets a far larger one.
    try:
        raw = ask_llm(prompt, system=SYSTEM_PROMPT, max_tokens=2500)
    except Exception as exc:
        print(f"  ! The model did not answer the hypothesis question: {exc}")
        return []
    m = re.search(r'\[.*\]', raw, re.DOTALL)
    if not m:
        print(f"  ! No JSON array in the model's answer ({len(raw)} characters). "
              "It probably ran out of tokens before it finished.")
        return []
    try:
        return json.loads(m.group())
    except json.JSONDecodeError as exc:
        print(f"  ! The model's JSON would not parse: {exc}")
        return []


def main():
    print(f"\n{'='*60}")
    print(f"Experiment #12: Kynurenine Pathway in HD")
    print(f"Started: {datetime.now().isoformat()}")
    print(f"{'='*60}\n")

    all_papers = []
    seen_pmids = set()

    for i, query in enumerate(SEARCH_QUERIES, 1):
        print(f"[{i}/{len(SEARCH_QUERIES)}] Searching: {query[:80]}...")
        try:
            pmids = search_pubmed(query, max_results=12)
            new_pmids = [p for p in pmids if p not in seen_pmids]
            seen_pmids.update(new_pmids)
            if new_pmids:
                papers = fetch_abstracts(new_pmids)
                all_papers.extend(papers)
                print(f"  → {len(papers)} papers fetched (total: {len(all_papers)})")
            time.sleep(0.4)
        except Exception as e:
            print(f"  ! Search error: {e}")

    print(f"\nTotal unique papers: {len(all_papers)}")
    if not all_papers:
        raise RuntimeError("EXP-012 has no papers to analyze; preserving previous artifacts")
    print("Scoring for HD kynurenine pathway relevance...\n")

    scored = []
    for paper in all_papers:
        result = score_paper(paper)
        paper["score"] = result.get("score", 0)
        paper["relevance"] = result.get("relevance", "")
        paper["drug_signal"] = result.get("drug_signal")
        scored.append(paper)
        time.sleep(0.3)

    high_rel = [p for p in scored if p["score"] >= 60]
    high_rel.sort(key=lambda x: x["score"], reverse=True)
    print(f"High-relevance papers (score ≥60): {len(high_rel)}")

    print("\nGenerating drug hypotheses from high-relevance papers...")
    hypotheses = generate_hypotheses(high_rel) if high_rel else []

    results = {
        "experiment_id": EXP_ID,
        "timestamp": datetime.now().isoformat(),
        "model": MODEL,
        "total_papers": len(all_papers),
        "high_relevance_papers": len(high_rel),
        "papers": scored,
        "hypotheses": hypotheses,
    }

    out_json = DATA_DIR / "experiment_012_kynurenine_results.json"
    replace_json(out_json, results)
    print(f"\nResults saved: {out_json}")

    report_lines = [
        f"# Experiment #12: Kynurenine Pathway Dysregulation in HD",
        f"",
        f"**Date:** {datetime.now().strftime('%Y-%m-%d')}",
        f"**Model:** {MODEL}",
        f"**Papers analyzed:** {len(all_papers)}",
        f"**High-relevance (≥60):** {len(high_rel)}",
        f"",
        f"## Research Question",
        f"",
        f"Does the QUIN/KYNA imbalance in HD striatum represent a druggable target upstream of SPN excitotoxic death? Can KMO inhibition or IDO1 inhibition provide neuroprotection that complements mHTT-lowering approaches?",
        f"",
        f"## Kynurenine Pathway Biology in HD",
        f"",
        f"Post-mortem HD striatum shows 5-10× elevation of quinolinic acid (QUIN), an endogenous NMDA receptor agonist, alongside depletion of neuroprotective kynurenic acid (KYNA). KMO (kynurenine monooxygenase) is the branch-point enzyme dividing kynurenine toward QUIN (neurotoxic) versus KYNA (neuroprotective). IDO1 controls total kynurenine flux upstream.",
        f"",
        f"## Top Papers",
        f"",
    ]
    for p in high_rel[:10]:
        report_lines.append(f"- **PMID {p['pmid']}** ({p['year']}): {p['title']}")
        report_lines.append(f"  Score: {p['score']}/100 | {p.get('relevance','')}")
        if p.get('drug_signal'):
            report_lines.append(f"  Drug signal: {p['drug_signal']}")
        report_lines.append(f"")

    report_lines += [
        f"## Drug Hypotheses Generated",
        f"",
    ]
    for h in hypotheses:
        report_lines.append(f"### {h.get('drug','?')} [{h.get('score',0)}/100]")
        report_lines.append(f"")
        report_lines.append(f"**Mechanism:** {h.get('mechanism','')}")
        report_lines.append(f"**Evidence:** {h.get('evidence','')}")
        report_lines.append(f"**Status:** {h.get('status','')}")
        report_lines.append(f"**Concern:** {h.get('concern','')}")
        report_lines.append(f"")

    report_lines += [
        f"## Key Finding",
        f"",
        f"The kynurenine pathway represents a mechanistically orthogonal neuroprotection strategy to mHTT lowering: while h014/h022/h032 reduce mHTT protein, KMO/IDO1 inhibition addresses the downstream excitotoxic cascade triggered by mHTT-driven microglial activation and kynurenine pathway dysregulation. The CHDI Foundation's CHDI-00340246 validation provides the field's strongest KMO target credentialing in HD.",
        f"",
        f"## Limitations",
        f"",
        f"- No human clinical trial data for KMO inhibition in HD",
        f"- KYNA elevation from KMO inhibition also blocks alpha7 nAChR — potential cognitive effects",
        f"- IDO1 repurposing from oncology requires HD-specific efficacy validation",
        f"",
        f"## Reproducibility",
        f"",
        f"Run with: `python3 src/run_experiment_12_kynurenine_pathway.py`",
        f"Requires: Ollama with gemma4:latest on localhost:11434 (Jetson AGX Orin or Mac)",
        f"Raw results: `data/experiment_012_kynurenine_results.json`",
        f"",
        f"*Educational, not clinical. AI-generated hypotheses only.*",
    ]

    out_md = DATA_DIR / "experiment_012_kynurenine_report.md"
    _replace_text(out_md, "\n".join(report_lines))
    print(f"Report template saved: {out_md}")
    print(f"\nExperiment complete. Run on Jetson to populate LLM analysis sections.")


if __name__ == "__main__":
    main()
