"""Experiment #10: NAD+ Metabolism and Mitochondrial Dysfunction in HD

Motivated by two June 2026 signals + Phase 2 clinical trial:
1. PMID 42109206 — iPSC from HD transgenic minipig show early mitochondrial/metabolic
   changes before symptom onset.
2. PMID 41850723 — HTT interactome analysis shows HD neurons have impaired DSB repair;
   PARP1 hyperactivation is a known NAD+ depletor in neuronal stress.
3. NCT06853743 — Phase 2 RCT of Nicotinamide Riboside (NR) in HD (120 patients,
   Oslo University Hospital, recruiting 2025).

Research question: Is NAD+ depletion — driven by PARP1 hyperactivation from impaired
DNA repair in HD neurons — a pre-symptomatic metabolic bottleneck, and can NR
supplementation restore the SIRT1/mitochondrial axis before irreversible neuron loss?

Drug candidates to evaluate:
  - Nicotinamide Riboside (NR): direct NAD+ precursor, Phase 2 HD trial underway
  - Nicotinamide Mononucleotide (NMN): alternative NAD+ precursor, more lipophilic
  - PARP1 inhibitors (olaparib, niraparib): block NAD+ depletion upstream
  - SIRT1 activators (SRT1720, resveratrol): activate downstream effector without
    full NAD+ restoration
  - Mitochondria-targeted antioxidants (MitoQ): address downstream ROS from
    mitochondrial dysfunction

Approach: Mine PubMed for papers on:
  1. NAD+ / PARP1 / SIRT1 in Huntington's disease
  2. Mitochondrial dysfunction and bioenergetics in HD models
  3. NR / NMN / NAD+ precursors in neurodegeneration
  4. PARP inhibitors in neurodegenerative disease
  5. HTT interactome / DNA repair in HD neurons
  6. NAD+ and epigenetics (SIRT1-TET1 connection)

Model: Gemma 4 (local Ollama on Jetson AGX Orin)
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

if __package__:
    from . import knowledge_base
else:  # Support the documented `cd src && python3 run_experiment_10_nad_metabolic.py`.
    import knowledge_base

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"

OLLAMA_BASE = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.environ.get("HD_AGENT_MODEL", "gemma4:latest")
PUBMED_SEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
PMC_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

EXP_ID = "EXP-010-NAD-METABOLIC"


def save_artifacts(results, report):
    """Stage complete outputs before replacing either published artifact."""
    results_path = DATA_DIR / "experiment_010_results.json"
    report_path = DATA_DIR / "experiment_010_nad_metabolic_report.md"
    staged = []
    try:
        with tempfile.NamedTemporaryFile("w", dir=DATA_DIR, prefix=".experiment_010_",
                                         suffix=".json", delete=False) as handle:
            staged.append(Path(handle.name))
            json.dump(results, handle, indent=2)
        with tempfile.NamedTemporaryFile("w", dir=DATA_DIR, prefix=".experiment_010_",
                                         suffix=".md", delete=False) as handle:
            staged.append(Path(handle.name))
            handle.write(report)
        os.replace(staged[0], results_path)
        os.replace(staged[1], report_path)
    finally:
        for path in staged:
            path.unlink(missing_ok=True)

SEARCH_QUERIES = [
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND (NAD[Title/Abstract] OR "nicotinamide"[Title/Abstract] OR PARP[Title/Abstract] OR SIRT1[Title/Abstract] OR "mitochondrial dysfunction"[Title/Abstract])',
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND (mitochondri[Title/Abstract] OR "bioenergetics"[Title/Abstract] OR "metabolic"[Title/Abstract] OR "oxidative stress"[Title/Abstract])',
    '("nicotinamide riboside"[Title/Abstract] OR "nicotinamide mononucleotide"[Title/Abstract] OR NMN[Title/Abstract] OR NR[Title/Abstract]) AND (neurodegeneration[Title/Abstract] OR "Alzheimer"[Title/Abstract] OR "Parkinson"[Title/Abstract] OR neuron[Title/Abstract])',
    '(PARP[Title/Abstract] OR "PARP1"[Title/Abstract] OR "poly(ADP-ribose)"[Title/Abstract]) AND (neurodegeneration[Title/Abstract] OR "DNA repair"[Title/Abstract] OR neuron[Title/Abstract])',
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND ("DNA repair"[Title/Abstract] OR "double-strand break"[Title/Abstract] OR "DNA damage"[Title/Abstract] OR interactome[Title/Abstract])',
    '(SIRT1[Title/Abstract] OR sirtuin[Title/Abstract]) AND (TET[Title/Abstract] OR "DNA methylation"[Title/Abstract] OR epigenetic[Title/Abstract]) AND (neuron[Title/Abstract] OR brain[Title/Abstract])',
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND (iPSC[Title/Abstract] OR "induced pluripotent"[Title/Abstract] OR "stem cell"[Title/Abstract]) AND (metabol[Title/Abstract] OR mitochondri[Title/Abstract])',
]


def ask_llm(prompt, system="", temperature=0.2):
    messages = []
    if system:
        messages.append({"role": "user", "content": f"[SYSTEM]\n{system}\n[/SYSTEM]\n\n{prompt}"})
    else:
        messages.append({"role": "user", "content": prompt})

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "options": {"temperature": temperature, "num_predict": 2048},
    }
    try:
        resp = requests.post(f"{OLLAMA_BASE}/api/chat", json=payload, timeout=120)
        resp.raise_for_status()
        return resp.json()["message"]["content"]
    except Exception as e:
        print(f"    LLM error: {e}")
        return ""


def search_pubmed(query, max_results=20, days=730):
    """Return list of PMIDs for a PubMed search."""
    params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "retmode": "json",
        "sort": "relevance",
        "reldate": days,
        "datetype": "pdat",
    }
    try:
        r = requests.get(PUBMED_SEARCH, params=params, timeout=30)
        r.raise_for_status()
        return r.json().get("esearchresult", {}).get("idlist", [])
    except Exception as e:
        print(f"    PubMed search error: {e}")
        return []


def fetch_abstracts(pmids):
    """Fetch titles + abstracts for a list of PMIDs."""
    if not pmids:
        return []
    params = {
        "db": "pubmed",
        "id": ",".join(pmids),
        "rettype": "abstract",
        "retmode": "xml",
    }
    try:
        r = requests.get(PUBMED_FETCH, params=params, timeout=60)
        r.raise_for_status()
        root = ET.fromstring(r.text)
        papers = []
        for article in root.findall(".//PubmedArticle"):
            pmid_el = article.find(".//PMID")
            title_el = article.find(".//ArticleTitle")
            abstract_texts = article.findall(".//AbstractText")
            pmid = pmid_el.text if pmid_el is not None else ""
            title = title_el.text if title_el is not None else ""
            abstract = " ".join(
                (el.text or "") for el in abstract_texts if el.text
            )
            if pmid and (title or abstract):
                papers.append({"pmid": pmid, "title": title, "abstract": abstract[:3000]})
        return papers
    except Exception as e:
        print(f"    PubMed fetch error: {e}")
        return []


def fetch_full_text_pmc(pmcid):
    """Try to fetch full text from PMC for a converted PMCID."""
    params = {"db": "pmc", "id": pmcid, "rettype": "full", "retmode": "xml"}
    try:
        r = requests.get(PMC_FETCH, params=params, timeout=60)
        r.raise_for_status()
        root = ET.fromstring(r.text)
        texts = []
        for el in root.iter():
            if el.tag in {"p", "title", "sec"} and el.text:
                texts.append(el.text.strip())
        full_text = " ".join(texts)[:8000]
        return full_text if len(full_text) > 200 else ""
    except Exception:
        return ""


def analyze_paper(paper):
    """Ask Gemma 4 to analyze a single paper for NAD+/metabolic HD signals."""
    system = (
        "You are an expert neuroscientist studying Huntington's disease. "
        "Evaluate this paper for signals relevant to NAD+ metabolism, mitochondrial dysfunction, "
        "PARP1/SIRT1 axis, or metabolic therapies (NR, NMN, PARP inhibitors) in HD or related neurodegeneration. "
        "Be concise, precise, and critical. Never make clinical claims. "
        "Respond in JSON: {\"relevance\": 0-100, \"key_finding\": str, \"drug_signal\": str or null, \"confidence\": 0-100}"
    )
    prompt = f"Title: {paper['title']}\n\nAbstract: {paper['abstract']}"
    raw = ask_llm(prompt, system=system)
    try:
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if m:
            return json.loads(m.group())
    except Exception:
        pass
    return {"relevance": 0, "key_finding": raw[:200], "drug_signal": None, "confidence": 0}


def synthesize_hypotheses(analyzed_papers):
    """Ask Gemma 4 to synthesize top drug hypotheses from analyzed papers."""
    top = sorted(analyzed_papers, key=lambda x: x.get("relevance", 0), reverse=True)[:15]
    summaries = []
    for i, p in enumerate(top):
        summaries.append(
            f"{i+1}. [{p['pmid']}] {p['title']}\n"
            f"   Relevance: {p.get('relevance', 0)}/100 | "
            f"Finding: {p.get('key_finding', '')[:150]} | "
            f"Drug signal: {p.get('drug_signal', 'none')}"
        )
    corpus_text = "\n".join(summaries)

    system = (
        "You are a drug repurposing scientist focused on Huntington's disease. "
        "Given these paper summaries about NAD+ metabolism, PARP1, SIRT1, and mitochondrial dysfunction in HD, "
        "synthesize the top 3 drug hypotheses. "
        "For each, provide: drug name, target pathway, rationale, confidence score (0-100), "
        "and any caveats. Be honest about uncertainty. Never make clinical claims. "
        "Respond in JSON: {\"hypotheses\": [{\"drug\": str, \"target\": str, \"rationale\": str, \"score\": int, \"caveats\": str}]}"
    )
    prompt = f"Paper corpus ({len(top)} top papers):\n\n{corpus_text}"
    raw = ask_llm(prompt, system=system, temperature=0.3)
    try:
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if m:
            return json.loads(m.group())
    except Exception:
        pass
    return {"hypotheses": [], "raw_synthesis": raw}


def run_experiment():
    print(f"\n{'='*60}")
    print(f"Experiment #10: NAD+ Metabolism in HD")
    print(f"Started: {datetime.now().isoformat()}")
    print(f"{'='*60}\n")

    # Step 1: Collect PMIDs from all queries
    all_pmids = set()
    for i, query in enumerate(SEARCH_QUERIES):
        print(f"Query {i+1}/{len(SEARCH_QUERIES)}: {query[:80]}...")
        pmids = search_pubmed(query, max_results=15, days=730)
        print(f"  Found {len(pmids)} PMIDs")
        all_pmids.update(pmids)
        time.sleep(0.5)

    print(f"\nTotal unique PMIDs: {len(all_pmids)}")

    # Step 2: Fetch abstracts
    pmid_list = list(all_pmids)
    print(f"\nFetching abstracts for {len(pmid_list)} papers...")
    papers = fetch_abstracts(pmid_list)
    print(f"Fetched {len(papers)} papers with content")

    # Step 3: Try to get full text for top PMIDs
    key_pmids = ["42109206", "41850723", "42322611"]
    eligible_pmids = [pmid for pmid in key_pmids if any(p["pmid"] == pmid for p in papers)]
    pmc_ids = knowledge_base.get_pmc_ids(eligible_pmids) if eligible_pmids else {}
    for pmid in key_pmids:
        matching = [p for p in papers if p["pmid"] == pmid]
        pmcid = pmc_ids.get(pmid)
        if matching and pmcid:
            print(f"\nFetching full text for PMID {pmid} ({pmcid})...")
            full_text = fetch_full_text_pmc(pmcid)
            if full_text:
                matching[0]["abstract"] = (matching[0]["abstract"] + " FULL TEXT: " + full_text)[:6000]
                print(f"  Got {len(full_text)} chars of full text")

    # Step 4: Analyze each paper with LLM
    print(f"\nAnalyzing {len(papers)} papers with {MODEL}...")
    analyzed = []
    for i, paper in enumerate(papers):
        print(f"  [{i+1}/{len(papers)}] {paper['title'][:60]}...")
        result = {**paper, **analyze_paper(paper)}
        analyzed.append(result)
        if (i + 1) % 5 == 0:
            time.sleep(1)

    analyzed.sort(key=lambda x: x.get("relevance", 0), reverse=True)

    # Step 5: Synthesize top hypotheses
    print("\nSynthesizing hypotheses...")
    synthesis = synthesize_hypotheses(analyzed)

    # Step 6: Save results
    results = {
        "experiment_id": EXP_ID,
        "run_date": datetime.now().isoformat(),
        "model": MODEL,
        "total_papers": len(papers),
        "papers_analyzed": analyzed,
        "synthesis": synthesis,
    }

    # Step 7: Prepare report before replacing either published artifact
    top_papers = [p for p in analyzed if p.get("relevance", 0) >= 60]
    hypotheses = synthesis.get("hypotheses", [])
    report = _write_report(results, top_papers, hypotheses)
    save_artifacts(results, report)
    print(f"\nResults saved to {DATA_DIR / 'experiment_010_results.json'}")
    print(f"Report saved to {DATA_DIR / 'experiment_010_nad_metabolic_report.md'}")

    print(f"\nDone. {len(top_papers)} high-relevance papers, {len(hypotheses)} hypotheses.")
    return results


def _write_report(results, top_papers, hypotheses):
    now = datetime.now().strftime("%B %d, %Y")
    lines = [
        f"# Experiment #10: NAD+ Metabolism and Mitochondrial Dysfunction in HD",
        f"",
        f"**Date:** {now}  ",
        f"**Model:** {results['model']}  ",
        f"**Papers analyzed:** {results['total_papers']}  ",
        f"**Experiment ID:** {results['experiment_id']}",
        f"",
        f"## Research Question",
        f"",
        f"Is NAD+ depletion — driven by PARP1 hyperactivation from impaired DNA repair in HD neurons — "
        f"a pre-symptomatic metabolic bottleneck? Can NR/NMN supplementation restore the SIRT1/mitochondrial "
        f"axis before irreversible neuron loss?",
        f"",
        f"## Motivation",
        f"",
        f"- **PMID 42109206** (HD minipig iPSC): Early mitochondrial/metabolic changes before symptom onset",
        f"- **PMID 41850723** (HTT interactome): HD neurons have impaired DSB repair → PARP1 hyperactivation → NAD+ depletion",
        f"- **NCT06853743**: Phase 2 RCT of Nicotinamide Riboside (NR) in HD, 120 patients, Oslo (recruiting)",
        f"",
        f"## Top Drug Hypotheses",
        f"",
    ]
    for i, hyp in enumerate(hypotheses):
        lines += [
            f"### {i+1}. {hyp.get('drug', 'Unknown')} — Score: {hyp.get('score', '?')}/100",
            f"",
            f"**Target:** {hyp.get('target', '')}  ",
            f"**Rationale:** {hyp.get('rationale', '')}  ",
            f"**Caveats:** {hyp.get('caveats', '')}",
            f"",
        ]

    lines += [
        f"## High-Relevance Papers (relevance ≥ 60)",
        f"",
        f"| PMID | Title | Relevance | Drug Signal |",
        f"|------|-------|-----------|-------------|",
    ]
    for p in top_papers[:20]:
        title = p.get("title", "")[:60]
        lines.append(
            f"| [{p['pmid']}](https://pubmed.ncbi.nlm.nih.gov/{p['pmid']}/) "
            f"| {title} | {p.get('relevance', 0)}/100 | {p.get('drug_signal') or '—'} |"
        )

    lines += [
        f"",
        f"## Disclaimer",
        f"",
        f"This analysis was generated by an autonomous AI research agent (Gemma 4) and is intended "
        f"for educational and exploratory purposes only. We are data scientists, not doctors. "
        f"Nothing here constitutes medical advice. All findings should be validated by domain experts "
        f"before any clinical consideration.",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    run_experiment()
