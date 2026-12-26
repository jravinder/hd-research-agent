"""Experiment #7: Lipid-Proteostasis Cascade in HD

Motivated by Experiment #6 top findings:
- mHTT hijacks neuronal lipid rafts [95/100 hypothesis]
- UCHL3 (DUB) loss of proteostasis precedes neuronal decline [90/100]
- Lipid composition drives mHTT dimerization and membrane association

Research question: Is there a causal link between lipid raft disruption and
proteostasis failure? Does lipid dysregulation precede or follow DUB/UPS failure?

Approach: Mine PubMed for papers at the intersection of:
  - Lipid biology (rafts, cholesterol, sphingolipids) AND HD/mHTT
  - Proteostasis (UPS, DUBs, autophagy) AND HD/mHTT
  - iPSC-derived neurons and lipidomics
Then use LLM synthesis to map the cascade: what fails first?

Drug angles to evaluate:
  - anle138b (oligomer/membrane stabilizer)
  - Cholesterol modulators (cyclodextrin, statins)
  - UCHL3 inhibitors
  - mTOR/autophagy activators (Rapamycin, Metformin) as downstream rescue

Model: Gemma 4 (local Ollama)
"""

import json
import os
import re
import time
import tempfile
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

EXP_ID = "EXP-007-LIPID-PROTEOSTASIS"

SEARCH_QUERIES = [
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND (lipid[Title/Abstract] OR "lipid raft"[Title/Abstract] OR cholesterol[Title/Abstract] OR membrane[Title/Abstract])',
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND (proteostasis[Title/Abstract] OR ubiquitin[Title/Abstract] OR deubiquitinase[Title/Abstract] OR "UCHL3"[Title/Abstract] OR autophagy[Title/Abstract])',
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND ("iPSC"[Title/Abstract] OR "induced pluripotent"[Title/Abstract] OR lipidomics[Title/Abstract])',
    'anle138b AND (huntington[Title/Abstract] OR neurodegeneration[Title/Abstract])',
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


def search_pubmed(query, days=365, max_results=15):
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


def analyze_paper_lipid_proteostasis(title, text, abstract=""):
    prompt = f"""You are analyzing an HD research paper focused on the lipid-proteostasis cascade.

Key hypothesis to evaluate: "Lipid raft disruption by mHTT precedes and drives proteostasis failure
(UPS/DUB dysfunction, including UCHL3), creating a lipid→proteostasis failure cascade."

Title: {title}

TEXT:
{text[:40000]}

Return JSON:
{{
  "supports_lipid_first": true/false,
  "supports_proteostasis_first": true/false,
  "cascade_evidence": "What does this paper say about the order of failure?",
  "lipid_findings": ["specific lipid-related findings"],
  "proteostasis_findings": ["specific proteostasis/UPS/DUB findings"],
  "uchl3_mentioned": true/false,
  "anle138b_mentioned": true/false,
  "ipsc_data": true/false,
  "therapeutic_implications": ["what drugs or interventions does this suggest?"],
  "main_finding": "2-sentence summary",
  "relevance_score": 1-10,
  "confidence": "high|medium|low"
}}"""

    try:
        return ask_json(prompt,
            system="You are an HD researcher mapping the lipid-proteostasis cascade. Be precise about mechanistic order.")
    except Exception as e:
        return {"error": str(e), "main_finding": f"Failed: {e}"}


def synthesize_cascade(analyses, papers):
    summaries = []
    lipid_first = 0
    proteostasis_first = 0
    both = 0

    for a in analyses:
        an = a.get("analysis", {})
        if an.get("supports_lipid_first"):
            lipid_first += 1
        if an.get("supports_proteostasis_first"):
            proteostasis_first += 1
        if an.get("supports_lipid_first") and an.get("supports_proteostasis_first"):
            both += 1
        if an.get("main_finding") and "Failed" not in str(an.get("main_finding", "")):
            summaries.append(f"[{a['pmid']}] {a['title'][:60]}: {str(an.get('main_finding',''))[:120]}")

    prompt = f"""You have read {len(analyses)} HD papers specifically about lipid biology and proteostasis.

Evidence counts:
- Papers supporting "lipid disruption comes first": {lipid_first}
- Papers supporting "proteostasis failure comes first": {proteostasis_first}
- Papers supporting both simultaneously: {both}

Paper summaries:
{chr(10).join(summaries[:20])}

Previous experiment context:
- Exp 5 (Apr 2026): Copper homeostasis / cuproptosis → mitochondrial failure
- Exp 6 (Jun 2026): mHTT lipid raft hijacking [95/100], UCHL3 proteostasis failure [90/100]

Synthesize. Return JSON:
{{
  "cascade_verdict": "lipid_first|proteostasis_first|simultaneous|unclear",
  "cascade_confidence": 0-100,
  "cascade_model": "Describe the lipid→proteostasis failure model in 3-4 sentences",
  "intervention_window": "When in the cascade is the best therapeutic window?",
  "top_intervention_targets": [{{"target": "name", "cascade_stage": "early|mid|late", "rationale": "why here", "drugs": ["candidates"]}}],
  "anle138b_assessment": "Updated assessment of anle138b given cascade model",
  "uchl3_assessment": "Updated assessment of UCHL3 inhibition given cascade model",
  "novel_hypotheses": [{{"hypothesis": "description", "score": 0-100, "testable_by": "how to test"}}],
  "recommended_experiment_8": "What should Experiment #8 focus on?",
  "top_findings": ["3 most important findings"]
}}"""

    try:
        return ask_json(prompt,
            system="You are a senior HD researcher mapping disease cascade mechanisms. Be precise, cite evidence counts.")
    except Exception as e:
        return {"error": str(e)}


def generate_report(results):
    s = results.get("synthesis", {})
    now = datetime.now().strftime("%B %d, %Y")

    lines = [
        f"# Experiment #7: Lipid-Proteostasis Cascade in HD",
        f"",
        f"**Date:** {now}",
        f"**Model:** {MODEL}",
        f"**Papers analyzed:** {results['papers_analyzed']} ({results['full_text_count']} full text, {results['abstract_only_count']} abstract)",
        f"**Research question:** Does lipid raft disruption precede and drive proteostasis failure in HD?",
        f"",
        f"## Cascade Verdict",
        f"",
        f"**{s.get('cascade_verdict', 'unclear').replace('_', ' ').title()}** (confidence: {s.get('cascade_confidence', '?')}/100)",
        f"",
        f"{s.get('cascade_model', 'N/A')}",
        f"",
        f"**Intervention window:** {s.get('intervention_window', 'N/A')}",
        f"",
        f"## Top Findings",
        f"",
    ]
    for i, f_item in enumerate(s.get("top_findings", []), 1):
        lines.append(f"{i}. {f_item}")
    lines.append("")

    lines += ["## Top Intervention Targets", ""]
    lines.append("| Target | Stage | Rationale | Drug Candidates |")
    lines.append("|--------|-------|-----------|-----------------|")
    for t in s.get("top_intervention_targets", []):
        if isinstance(t, dict):
            drugs = ", ".join(t.get("drugs", []))
            lines.append(f"| {t.get('target','?')} | {t.get('cascade_stage','?')} | {str(t.get('rationale',''))[:60]} | {drugs} |")
    lines.append("")

    lines += [
        f"## anle138b Assessment",
        f"",
        f"{s.get('anle138b_assessment', 'N/A')}",
        f"",
        f"## UCHL3 Inhibition Assessment",
        f"",
        f"{s.get('uchl3_assessment', 'N/A')}",
        f"",
        "## Novel Hypotheses",
        "",
    ]
    for h in s.get("novel_hypotheses", []):
        if isinstance(h, dict):
            lines.append(f"- **[{h.get('score',0)}/100]** {h.get('hypothesis','')} *(Test: {h.get('testable_by','')})*")
    lines.append("")

    rec = s.get("recommended_experiment_8", "")
    if rec:
        lines += [f"## Recommended: Experiment #8", "", rec, ""]

    lines += [
        "---",
        "",
        "*Disclaimer: AI-generated educational content. Not clinical advice.*",
        "*Model: Gemma 4 local inference. Data: PubMed (last 12 months).*",
    ]

    return "\n".join(lines)


def run():
    print(f"\n{'='*60}")
    print(f"  {EXP_ID}")
    print(f"  Model: {MODEL}")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    # Search PubMed across all queries
    print("Phase 1: Searching PubMed for lipid + proteostasis HD papers...\n")
    all_pmids = set()
    for i, query in enumerate(SEARCH_QUERIES, 1):
        print(f"  Query {i}: {query[:60]}...")
        pmids = search_pubmed(query, days=365, max_results=15)
        print(f"  → {len(pmids)} results")
        all_pmids.update(pmids)
        time.sleep(1)

    all_pmids = list(all_pmids)
    print(f"\n  Total unique PMIDs: {len(all_pmids)}")

    # Fetch abstracts
    print("\nPhase 2: Fetching paper metadata...\n")
    papers = []
    for i in range(0, len(all_pmids), 20):
        batch = fetch_abstracts(all_pmids[i:i+20])
        papers.extend(batch)
        time.sleep(1)
    print(f"  Fetched {len(papers)} papers")

    # Get full text where available
    print("\nPhase 3: Checking PMC for full text...\n")
    pmc_map = get_pmc_ids([p["pmid"] for p in papers])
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

        sections = fetch_full_text(pmcid)
        if sections:
            text = "\n\n".join(f"## {s['section']}\n{s['text']}" for s in sections)
            total_chars = len(text)
            print(f"    Full text: {total_chars:,} chars")
            analysis = analyze_paper_lipid_proteostasis(title, text, paper.get("abstract", ""))
            text_type = "full_text"
        else:
            text = paper.get("abstract", "")
            total_chars = len(text)
            print(f"    Abstract only: {total_chars} chars")
            analysis = analyze_paper_lipid_proteostasis(title, text)
            text_type = "abstract"

        if "error" not in analysis:
            success += 1
            score = analysis.get("relevance_score", "?")
            finding = analysis.get("main_finding", "?")
            print(f"    Score: {score}/10 | {str(finding)[:70]}")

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
    for pmid in [p["pmid"] for p in papers if p["pmid"] not in pmc_map][:10]:
        paper = paper_lookup.get(pmid, {})
        abstract = paper.get("abstract", "")
        if not abstract:
            continue
        title = paper.get("title", "Unknown")[:80]
        print(f"  [{len(analyses)+1}] {title} (abstract)")
        analysis = analyze_paper_lipid_proteostasis(title, abstract)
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
    if success == 0:
        raise RuntimeError("EXP-007: no papers were analyzed successfully; preserving prior artifacts")

    # Synthesis
    print(f"\nPhase 5: Synthesizing cascade model...\n")
    synthesis = synthesize_cascade(analyses, papers)

    verdict = synthesis.get("cascade_verdict", "unclear")
    confidence = synthesis.get("cascade_confidence", 0)
    print(f"  Cascade verdict: {verdict} ({confidence}/100)")

    if "top_findings" in synthesis:
        for f_item in synthesis.get("top_findings", []):
            print(f"  - {str(f_item)[:100]}")

    # Save
    results = {
        "experiment_id": EXP_ID,
        "timestamp": datetime.now().isoformat(),
        "model": MODEL,
        "search_queries": SEARCH_QUERIES,
        "papers_analyzed": len(analyses),
        "full_text_count": sum(1 for a in analyses if a["type"] == "full_text"),
        "abstract_only_count": sum(1 for a in analyses if a["type"] == "abstract"),
        "total_characters_read": sum(a["total_chars"] for a in analyses),
        "analyses": analyses,
        "synthesis": synthesis,
    }

    report = generate_report(results)
    results_path = DATA_DIR / "experiment_007_lipid_proteostasis_results.json"
    report_path = DATA_DIR / "experiment_007_lipid_proteostasis_report.md"
    staged = []
    try:
        with tempfile.NamedTemporaryFile("w", dir=DATA_DIR, prefix=".exp007-",
                                         suffix=".json", delete=False) as f:
            staged.append(Path(f.name))
            json.dump(results, f, indent=2, default=str)
        with tempfile.NamedTemporaryFile("w", dir=DATA_DIR, prefix=".exp007-",
                                         suffix=".md", delete=False) as f:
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


if __name__ == "__main__":
    run()
