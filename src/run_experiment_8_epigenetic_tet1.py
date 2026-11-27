"""Experiment #8: Epigenetic Dysregulation in HD — TET1, DNA Methylation, and PTM Targets

Motivated by two new June 2026 papers:
1. PMID 42322611 — mHTT disrupts TET1 transcription before symptom onset in a knock-in pig model,
   causing 5mC/5hmC imbalance (epigenetic silencing of neural genes).
2. PMID 42231151 — First phosphoproteomic analysis of HD patient-derived neurons reveals
   widespread PTM dysregulation including the novel node MXRA8.

Research question: Is epigenetic dysregulation (DNA methylation via TET1 suppression) a
pre-symptomatic driver of HD neurodegeneration, and can PTM-kinase targets complement
early epigenetic intervention?

Drug candidates to evaluate:
  - Ascorbate (vitamin C): TET1 cofactor, may restore 5mC→5hmC conversion
  - Decitabine / azacitidine: DNMT inhibitors, reverse aberrant hypermethylation
  - TET1-activating small molecules (emerging class)
  - Kinase inhibitors matching HD phosphoproteome signature
  - MXRA8 pathway modulators

Approach: Mine PubMed for papers on:
  1. TET1 / DNA methylation / 5hmC in neurodegeneration and HD
  2. Epigenetic therapies in neurodegenerative disease
  3. Phosphoproteomics / PTM in HD and related CAG disorders
  4. Ascorbate / decitabine CNS effects

Model: Gemma 4 (local Ollama)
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

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"

OLLAMA_BASE = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.environ.get("HD_AGENT_MODEL", "gemma4:latest")
PUBMED_SEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
PMC_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

EXP_ID = "EXP-008-EPIGENETIC-TET1"

SEARCH_QUERIES = [
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND (TET1[Title/Abstract] OR "DNA methylation"[Title/Abstract] OR "5-hydroxymethylcytosine"[Title/Abstract] OR epigenetic[Title/Abstract])',
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND (phosphoproteom[Title/Abstract] OR "post-translational"[Title/Abstract] OR phosphorylation[Title/Abstract] OR kinase[Title/Abstract])',
    '(TET1[Title/Abstract] OR "DNA methylation"[Title/Abstract]) AND (neurodegeneration[Title/Abstract] OR "Parkinson"[Title/Abstract] OR "Alzheimer"[Title/Abstract] OR neuron[Title/Abstract])',
    '(decitabine[Title/Abstract] OR azacitidine[Title/Abstract] OR ascorbate[Title/Abstract]) AND (neurodegeneration[Title/Abstract] OR epigenetic[Title/Abstract])',
    '("CAG repeat"[Title/Abstract] OR polyglutamine[Title/Abstract]) AND (epigenetic[Title/Abstract] OR methylation[Title/Abstract] OR chromatin[Title/Abstract])',
]


def ask_llm(prompt, system="", temperature=0.2):
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    resp = requests.post(
        f"{OLLAMA_BASE}/api/chat",
        json={"model": MODEL, "messages": messages, "stream": False,
              "options": {"temperature": temperature, "num_ctx": 65536}},
        timeout=1800,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


def ask_json(prompt, system=""):
    full_system = system + "\nRespond with valid JSON only. No markdown fences."
    text = ask_llm(prompt, system=full_system, temperature=0.1)
    if "```" in text:
        lines = text.split("\n")
        text = "\n".join(l for l in lines if not l.strip().startswith("```"))
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        text = re.sub(r'(?<!\\)\\(?!["\\/bfnrtu])', r'\\\\', text)
        text = re.sub(r'[\x00-\x1f]', ' ', text)
        return json.loads(text)


def search_pubmed(query, days=730, max_results=15):
    resp = requests.get(PUBMED_SEARCH, params={
        "db": "pubmed", "term": query,
        "retmax": max_results, "retmode": "json",
        "datetype": "pdat", "reldate": days,
        "sort": "relevance",
    }, timeout=15)
    resp.raise_for_status()
    return resp.json().get("esearchresult", {}).get("idlist", [])


def fetch_abstracts(pmids):
    if not pmids:
        return []
    resp = requests.get(PUBMED_FETCH, params={
        "db": "pubmed", "id": ",".join(pmids),
        "retmode": "xml", "rettype": "abstract",
    }, timeout=30)
    resp.raise_for_status()
    root = ET.fromstring(resp.text)
    papers = []
    for article in root.findall(".//PubmedArticle"):
        pmid_el = article.find(".//PMID")
        title_el = article.find(".//ArticleTitle")
        abstract_texts = article.findall(".//AbstractText")
        abstract = " ".join(
            ET.tostring(a, encoding="unicode", method="text").strip()
            for a in abstract_texts if a.text
        )
        if pmid_el is not None and title_el is not None:
            papers.append({
                "pmid": pmid_el.text,
                "title": ET.tostring(title_el, encoding="unicode", method="text").strip(),
                "abstract": abstract,
            })
    return papers


def get_pmc_ids(pmids):
    pmc_map = {}
    resp = requests.get(
        "https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/",
        params={"ids": ",".join(pmids), "format": "json"},
        timeout=15
    )
    if resp.ok:
        for rec in resp.json().get("records", []):
            if rec.get("pmcid"):
                pmc_map[rec.get("pmid", "")] = rec["pmcid"]
    return pmc_map


def fetch_full_text(pmcid):
    resp = requests.get(PMC_FETCH, params={
        "db": "pmc", "id": pmcid, "retmode": "xml"
    }, timeout=30)
    if not resp.ok:
        return None
    root = ET.fromstring(resp.text)
    body = root.find(".//body")
    if body is None:
        return None
    sections = []
    for sec in body.findall(".//sec"):
        title_el = sec.find("title")
        title = title_el.text if title_el is not None and title_el.text else "Untitled"
        paragraphs = [
            ET.tostring(p, encoding="unicode", method="text").strip()
            for p in sec.findall(".//p")
            if ET.tostring(p, encoding="unicode", method="text").strip()
        ]
        if paragraphs:
            sections.append({"section": title, "text": "\n\n".join(paragraphs)})
    return sections


def analyze_paper_epigenetic(title, text, abstract=""):
    prompt = f"""You are analyzing an HD/neurodegeneration research paper focused on epigenetic regulation and post-translational modifications.

Key hypotheses to evaluate:
1. "TET1 suppression by mHTT causes pre-symptomatic DNA hypermethylation and silencing of neuroprotective genes"
2. "Aberrant kinase-driven phosphorylation in HD neurons is a targetable early event upstream of aggregation"

Drug candidates: ascorbate (TET cofactor), decitabine (DNMT inhibitor), azacitidine, TET1 activators, kinase inhibitors

Title: {title}

TEXT:
{text[:40000]}

Return JSON:
{{
  "supports_tet1_hypothesis": true/false,
  "supports_ptm_hypothesis": true/false,
  "tet1_findings": ["specific TET1/5hmC/5mC findings"],
  "ptm_findings": ["specific phosphorylation/kinase findings"],
  "pre_symptomatic_evidence": true/false,
  "drug_candidates_mentioned": ["any drugs or interventions discussed"],
  "ascorbate_relevant": true/false,
  "decitabine_relevant": true/false,
  "model_system": "pig|mouse|human_ipsc|human_tissue|other",
  "therapeutic_implications": ["what interventions does this suggest?"],
  "main_finding": "2-sentence summary",
  "novelty_score": 1-10,
  "confidence": "high|medium|low"
}}"""

    try:
        return ask_json(prompt,
            system="You are an HD epigenetics researcher. Be precise about mechanistic order and pre-symptomatic vs symptomatic findings.")
    except Exception as e:
        return {"error": str(e), "main_finding": f"Failed: {e}"}


def synthesize_epigenetic(analyses, papers):
    summaries = []
    supports_tet1 = 0
    supports_ptm = 0
    pre_symptomatic = 0

    for a in analyses:
        an = a.get("analysis", {})
        if an.get("supports_tet1_hypothesis"):
            supports_tet1 += 1
        if an.get("supports_ptm_hypothesis"):
            supports_ptm += 1
        if an.get("pre_symptomatic_evidence"):
            pre_symptomatic += 1
        if an.get("main_finding") and "Failed" not in str(an.get("main_finding", "")):
            summaries.append(f"[{a['pmid']}] {a['title'][:60]}: {str(an.get('main_finding',''))[:120]}")

    prompt = f"""You have read {len(analyses)} HD/neurodegeneration papers on epigenetics and PTM regulation.

Evidence counts:
- Papers supporting TET1/DNA methylation hypothesis: {supports_tet1}
- Papers supporting PTM/kinase hypothesis: {supports_ptm}
- Papers with pre-symptomatic evidence: {pre_symptomatic}

Paper summaries:
{chr(10).join(summaries[:20])}

Previous experiment context:
- Exp 7 (Jun 2026): Lipid raft disruption → proteostasis cascade. CYP46A1 top target [88/100].
- Exp 6 (Jun 2026): anle138b [90/100], UCHL3 proteostasis failure.
- Seed paper (PMID 42322611): TET1 decreases before symptom onset in HD pig — epigenetic window pre-dates clinical signs.
- Seed paper (PMID 42231151): First HD phosphoproteomics in patient neurons — MXRA8 novel node.

Question: Is epigenetic restoration (TET1/ascorbate/decitabine) a viable pre-symptomatic intervention that complements the lipid-first cascade found in Exp 7?

Synthesize. Return JSON:
{{
  "epigenetic_verdict": "primary_driver|contributing_factor|downstream_effect|unclear",
  "epigenetic_confidence": 0-100,
  "cascade_integration": "How does TET1 suppression fit the Exp 7 lipid-first cascade? Does it precede, follow, or run in parallel?",
  "pre_symptomatic_window": "When is the TET1 intervention window relative to symptom onset?",
  "top_drug_candidates": [
    {{"drug": "name", "target": "molecular target", "rationale": "why this drug", "confidence": 0-100, "repurposing_path": "existing approval or trial"}}
  ],
  "ascorbate_assessment": "Updated assessment of ascorbate as TET1 cofactor in HD",
  "decitabine_assessment": "Assessment of decitabine for CNS use in HD",
  "ptm_integration": "How do phosphoproteomic findings (MXRA8) connect to epigenetic dysregulation?",
  "novel_hypotheses": [
    {{"hypothesis": "description", "score": 0-100, "testable_by": "how to test"}}
  ],
  "recommended_experiment_9": "What should Experiment #9 focus on?",
  "top_findings": ["3 most important findings from this experiment"]
}}"""

    try:
        return ask_json(prompt,
            system="You are a senior HD researcher integrating epigenetics with the lipid-proteostasis cascade. Be precise. Cite evidence counts.")
    except Exception as e:
        return {"error": str(e)}


def generate_report(results):
    s = results.get("synthesis", {})
    now = datetime.now().strftime("%B %d, %Y")

    lines = [
        "# Experiment #8: Epigenetic Dysregulation in HD — TET1, DNA Methylation, and PTM Targets",
        "",
        f"**Date:** {now}",
        f"**Model:** {MODEL}",
        f"**Papers analyzed:** {results['papers_analyzed']} ({results['full_text_count']} full text, {results['abstract_only_count']} abstract)",
        "**Research question:** Is TET1/DNA methylation dysregulation a pre-symptomatic HD driver, and can epigenetic and PTM-kinase interventions complement the lipid-first cascade?",
        "",
        "## Epigenetic Verdict",
        "",
        f"**{s.get('epigenetic_verdict', 'unclear').replace('_', ' ').title()}** (confidence: {s.get('epigenetic_confidence', '?')}/100)",
        "",
        f"{s.get('cascade_integration', 'N/A')}",
        "",
        f"**Pre-symptomatic window:** {s.get('pre_symptomatic_window', 'N/A')}",
        "",
        "## Top Findings",
        "",
    ]
    for i, f_item in enumerate(s.get("top_findings", []), 1):
        lines.append(f"{i}. {f_item}")
    lines.append("")

    lines += ["## Top Drug Candidates", ""]
    lines.append("| Drug | Target | Rationale | Confidence | Repurposing Path |")
    lines.append("|------|--------|-----------|------------|------------------|")
    for t in s.get("top_drug_candidates", []):
        if isinstance(t, dict):
            lines.append(f"| {t.get('drug','?')} | {t.get('target','?')} | {str(t.get('rationale',''))[:60]} | {t.get('confidence','?')}/100 | {t.get('repurposing_path','?')} |")
    lines.append("")

    lines += [
        "## Ascorbate Assessment",
        "",
        f"{s.get('ascorbate_assessment', 'N/A')}",
        "",
        "## Decitabine Assessment",
        "",
        f"{s.get('decitabine_assessment', 'N/A')}",
        "",
        "## PTM Integration",
        "",
        f"{s.get('ptm_integration', 'N/A')}",
        "",
        "## Novel Hypotheses",
        "",
    ]
    for h in s.get("novel_hypotheses", []):
        if isinstance(h, dict):
            lines.append(f"- **[{h.get('score',0)}/100]** {h.get('hypothesis','')} *(Test: {h.get('testable_by','')})*")
    lines.append("")

    rec = s.get("recommended_experiment_9", "")
    if rec:
        lines += ["## Recommended: Experiment #9", "", rec, ""]

    lines += [
        "---",
        "",
        "*Disclaimer: AI-generated educational content. Not clinical advice.*",
        "*Model: Gemma 4 local inference. Data: PubMed (last 24 months).*",
    ]

    return "\n".join(lines)


def run():
    print(f"\n{'='*60}")
    print(f"  {EXP_ID}")
    print(f"  Model: {MODEL}")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    # Search PubMed
    print("Phase 1: Searching PubMed for epigenetic + PTM HD papers...\n")
    all_pmids = set()
    # Always include seed papers from current data
    all_pmids.update(["42322611", "42231151"])
    for i, query in enumerate(SEARCH_QUERIES, 1):
        print(f"  Query {i}: {query[:60]}...")
        try:
            pmids = search_pubmed(query, days=730, max_results=15)
            print(f"  → {len(pmids)} results")
            all_pmids.update(pmids)
        except Exception as e:
            print(f"  → ERROR: {e}")
        time.sleep(1)

    all_pmids = list(all_pmids)
    print(f"\n  Total unique PMIDs: {len(all_pmids)}")

    # Fetch abstracts
    print("\nPhase 2: Fetching paper metadata...\n")
    papers = []
    for i in range(0, len(all_pmids), 20):
        try:
            batch = fetch_abstracts(all_pmids[i:i+20])
            papers.extend(batch)
        except Exception as e:
            print(f"  Batch error: {e}")
        time.sleep(1)
    print(f"  Fetched {len(papers)} papers")

    # Get full text
    print("\nPhase 3: Checking PMC for full text...\n")
    try:
        pmc_map = get_pmc_ids([p["pmid"] for p in papers])
    except Exception as e:
        print(f"  PMC ID lookup error: {e}")
        pmc_map = {}
    print(f"  Full text: {len(pmc_map)}, abstract only: {len(papers) - len(pmc_map)}")

    paper_lookup = {p["pmid"]: p for p in papers}

    # Analyze
    print(f"\nPhase 4: Analyzing with {MODEL}...\n")
    analyses = []
    success = 0

    for pmid, pmcid in list(pmc_map.items())[:20]:
        paper = paper_lookup.get(pmid, {})
        title = paper.get("title", "Unknown")[:80]
        print(f"  [{len(analyses)+1}] {title}")

        try:
            sections = fetch_full_text(pmcid)
        except Exception as e:
            sections = None
            print(f"    Full text fetch error: {e}")

        if sections:
            text = "\n\n".join(f"## {s['section']}\n{s['text']}" for s in sections)
            total_chars = len(text)
            print(f"    Full text: {total_chars:,} chars")
            analysis = analyze_paper_epigenetic(title, text, paper.get("abstract", ""))
            text_type = "full_text"
        else:
            text = paper.get("abstract", "")
            total_chars = len(text)
            print(f"    Abstract only: {total_chars} chars")
            analysis = analyze_paper_epigenetic(title, text)
            text_type = "abstract"

        if "error" not in analysis:
            success += 1
            score = analysis.get("novelty_score", "?")
            finding = analysis.get("main_finding", "?")
            print(f"    Novelty: {score}/10 | {str(finding)[:70]}")

        analyses.append({
            "pmid": pmid,
            "pmcid": pmcid if text_type == "full_text" else None,
            "title": paper.get("title", ""),
            "type": text_type,
            "total_chars": total_chars,
            "analysis": analysis,
        })
        print()
        time.sleep(2)

    # Abstract-only
    for pmid in [p["pmid"] for p in papers if p["pmid"] not in pmc_map][:15]:
        paper = paper_lookup.get(pmid, {})
        abstract = paper.get("abstract", "")
        if not abstract:
            continue
        title = paper.get("title", "Unknown")[:80]
        print(f"  [{len(analyses)+1}] {title} (abstract)")
        analysis = analyze_paper_epigenetic(title, abstract)
        if "error" not in analysis:
            success += 1
        analyses.append({
            "pmid": pmid, "pmcid": None,
            "title": paper.get("title", ""),
            "type": "abstract",
            "total_chars": len(abstract),
            "analysis": analysis,
        })
        print()
        time.sleep(1)

    print(f"\n  Analyzed: {success}/{len(analyses)} papers")

    # Synthesis
    print(f"\nPhase 5: Synthesizing epigenetic cascade model...\n")
    synthesis = synthesize_epigenetic(analyses, papers)

    verdict = synthesis.get("epigenetic_verdict", "unclear")
    confidence = synthesis.get("epigenetic_confidence", 0)
    print(f"  Epigenetic verdict: {verdict} ({confidence}/100)")

    if "top_findings" in synthesis:
        for f_item in synthesis.get("top_findings", []):
            print(f"  - {str(f_item)[:100]}")

    # Save
    results = {
        "experiment_id": EXP_ID,
        "timestamp": datetime.now().isoformat(),
        "model": MODEL,
        "search_queries": SEARCH_QUERIES,
        "seed_pmids": ["42322611", "42231151"],
        "papers_analyzed": len(analyses),
        "full_text_count": sum(1 for a in analyses if a["type"] == "full_text"),
        "abstract_only_count": sum(1 for a in analyses if a["type"] == "abstract"),
        "total_characters_read": sum(a["total_chars"] for a in analyses),
        "analyses": analyses,
        "synthesis": synthesis,
    }

    report = generate_report(results)
    results_path = DATA_DIR / "experiment_008_epigenetic_tet1_results.json"
    report_path = DATA_DIR / "experiment_008_epigenetic_tet1_report.md"

    # Finish both writes before replacing either published artifact. A failed
    # serialization or report build must leave the previous research record.
    staged = []
    try:
        with tempfile.NamedTemporaryFile("w", dir=DATA_DIR, prefix=".exp008-", suffix=".json", delete=False) as f:
            staged.append(Path(f.name))
            json.dump(results, f, indent=2, default=str)
            f.write("\n")
        with tempfile.NamedTemporaryFile("w", dir=DATA_DIR, prefix=".exp008-", suffix=".md", delete=False) as f:
            staged.append(Path(f.name))
            f.write(report)
        os.replace(staged[0], results_path)
        os.replace(staged[1], report_path)
    finally:
        for path in staged:
            path.unlink(missing_ok=True)

    print(f"\n{'='*60}")
    print(f"  {EXP_ID} complete!")
    print(f"  Papers: {len(analyses)} | Chars: {results['total_characters_read']:,}")
    print(f"  Results: {results_path}")
    print(f"  Report:  {report_path}")
    print(f"{'='*60}\n")

    return results


if __name__ == "__main__":
    run()
