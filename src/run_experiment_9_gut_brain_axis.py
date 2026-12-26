"""Experiment #9: Gut-Brain Axis in HD — Peripheral mHTT Propagation and Enteric Interventions

Motivated by two new June 2026 papers:
1. PMID 42031349 — First direct evidence that gut-injected mHTT propagates to the brain,
   inducing HD-like pathology in mice (vagal/enteric route confirmed).
2. PMID 42209021 — HTT loss-of-function (haploinsufficiency) reduces striatal projection neuron
   (SPN) excitability in the adult brain — a druggable early vulnerability.

Research question: Is the gut-brain axis a viable peripheral intervention point for HD, and
can SPN excitability restoration compensate for HTT haploinsufficiency?

Drug candidates to evaluate:
  - Rifaximin: gut-specific antibiotic (FDA-approved for hepatic encephalopathy gut-brain axis)
  - Sodium butyrate: gut microbiome HDAC inhibitor, crosses BBB, HD mouse model data exists
  - Probiotics (Lactobacillus, Bifidobacterium): restore dysbiotic gut microbiome
  - AMPA PAMs (ampakines, CX516, CX717): restore SPN excitability via AMPA receptor potentiation
  - KATP channel openers (diazoxide, levcromakalim): modulate SPN hyperpolarization threshold
  - Levetiracetam (anti-epileptic): known effects on striatal excitability, CNS-penetrant

Approach: Mine PubMed for papers on:
  1. Gut-brain axis in neurodegeneration (especially PD as analogous model)
  2. mHTT gut/enteric nervous system findings
  3. Rifaximin / butyrate / probiotic in neurodegeneration
  4. SPN excitability, HTT LOF, potassium/AMPA channels in HD
  5. Gut microbiome dysbiosis in HD patients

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

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"

OLLAMA_BASE = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.environ.get("HD_AGENT_MODEL", "gemma4:latest")
PUBMED_SEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
PMC_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

EXP_ID = "EXP-009-GUT-BRAIN-AXIS"

SEARCH_QUERIES = [
    # Core: gut-brain axis in HD
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND ("gut-brain"[Title/Abstract] OR "gut brain"[Title/Abstract] OR "enteric"[Title/Abstract] OR "intestinal"[Title/Abstract] OR "microbiome"[Title/Abstract])',
    # PD gut-brain axis as analogous model
    '("Parkinson"[Title/Abstract]) AND ("gut-brain"[Title/Abstract] OR "alpha-synuclein"[Title/Abstract] AND "gut"[Title/Abstract]) AND (propagation[Title/Abstract] OR "vagal"[Title/Abstract] OR "enteric nervous"[Title/Abstract])',
    # Rifaximin / butyrate in neurodegeneration
    '(rifaximin[Title/Abstract] OR butyrate[Title/Abstract] OR "sodium butyrate"[Title/Abstract]) AND (neurodegeneration[Title/Abstract] OR neuron[Title/Abstract] OR "Huntington"[Title/Abstract])',
    # SPN excitability and HTT
    '("striatal"[Title/Abstract] OR "striatum"[Title/Abstract] OR "spiny projection neuron"[Title/Abstract]) AND (excitability[Title/Abstract] OR "potassium channel"[Title/Abstract] OR "AMPA"[Title/Abstract]) AND (huntingtin[Title/Abstract] OR "Huntington"[Title/Abstract])',
    # HD gut microbiome
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND (microbiome[Title/Abstract] OR microbiota[Title/Abstract] OR dysbiosis[Title/Abstract] OR probiotic[Title/Abstract])',
    # mHTT propagation / prion-like spread
    '(huntingtin[Title/Abstract] OR "mutant huntingtin"[Title/Abstract]) AND (propagation[Title/Abstract] OR "prion-like"[Title/Abstract] OR "cell-to-cell"[Title/Abstract] OR "spreading"[Title/Abstract])',
    # AMPA PAMs in neurodegeneration
    '("AMPA receptor"[Title/Abstract] OR ampakine[Title/Abstract] OR "AMPA potentiator"[Title/Abstract]) AND (neuroprotect[Title/Abstract] OR neurodegeneration[Title/Abstract] OR striatum[Title/Abstract])',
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


def analyze_paper_gut_brain(title, text, abstract=""):
    prompt = f"""You are analyzing an HD or neurodegeneration research paper on the gut-brain axis and striatal neuron excitability.

Key hypotheses to evaluate:
1. "mHTT can propagate from the gut/enteric nervous system to the brain via the vagal route"
2. "HTT loss-of-function (haploinsufficiency) impairs striatal projection neuron (SPN) excitability before degeneration"

Drug candidates: rifaximin, sodium butyrate, probiotics, AMPA PAMs (ampakines), KATP channel openers (diazoxide), levetiracetam

Title: {title}

TEXT:
{text[:40000]}

Return JSON:
{{
  "supports_gut_brain_hypothesis": true/false,
  "supports_spn_excitability_hypothesis": true/false,
  "gut_findings": ["specific gut-brain / enteric / microbiome findings"],
  "spn_findings": ["specific SPN excitability / ion channel / HTT LOF findings"],
  "propagation_mechanism": "vagal|enteric|bloodstream|unknown|not_applicable",
  "drug_candidates_mentioned": ["any drugs or interventions discussed"],
  "rifaximin_relevant": true/false,
  "butyrate_relevant": true/false,
  "ampa_relevant": true/false,
  "model_system": "mouse|rat|pig|human_ipsc|human_tissue|human_patient|other",
  "therapeutic_implications": ["what interventions does this suggest?"],
  "main_finding": "2-sentence summary",
  "novelty_score": 1-10,
  "confidence": "high|medium|low"
}}"""

    try:
        return ask_json(prompt,
            system="You are an HD researcher specializing in gut-brain axis mechanisms and striatal physiology. Be precise.")
    except Exception as e:
        return {"error": str(e), "main_finding": f"Failed: {e}"}


def synthesize_gut_brain(analyses, papers):
    summaries = []
    supports_gut = 0
    supports_spn = 0
    vagal_route = 0

    for a in analyses:
        an = a.get("analysis", {})
        if an.get("supports_gut_brain_hypothesis"):
            supports_gut += 1
        if an.get("supports_spn_excitability_hypothesis"):
            supports_spn += 1
        if an.get("propagation_mechanism") == "vagal":
            vagal_route += 1
        if an.get("main_finding") and "Failed" not in str(an.get("main_finding", "")):
            summaries.append(f"[{a['pmid']}] {a['title'][:60]}: {str(an.get('main_finding',''))[:120]}")

    prompt = f"""You have read {len(analyses)} HD/neurodegeneration papers on the gut-brain axis and SPN excitability.

Evidence counts:
- Papers supporting gut-brain mHTT propagation: {supports_gut}
- Papers supporting SPN excitability hypothesis: {supports_spn}
- Papers identifying vagal route: {vagal_route}

Paper summaries:
{chr(10).join(summaries[:20])}

Previous experiment context:
- Exp 8 (Jun 2026): TET1 epigenetic dysregulation pre-symptomatic. Ascorbate, decitabine candidates.
- Exp 7 (Jun 2026): Lipid raft disruption → proteostasis cascade. CYP46A1 top target [88/100].
- Exp 6 (Jun 2026): anle138b [90/100], UCHL3 proteostasis failure.
- Seed paper (PMID 42031349): First direct gut-to-brain mHTT propagation in mice.
- Seed paper (PMID 42209021): HTT haploinsufficiency reduces SPN excitability in adult brain.

Questions:
1. How strong is the case for gut-targeted HD intervention vs. purely CNS-focused approaches?
2. Is SPN excitability restoration (AMPA PAMs, KATP modulators) a viable complement to upstream interventions?
3. How does the gut-brain axis fit with the PD alpha-synuclein propagation model?

Synthesize. Return JSON:
{{
  "gut_brain_verdict": "strong_evidence|moderate_evidence|weak_evidence|insufficient_data",
  "gut_brain_confidence": 0-100,
  "spn_excitability_verdict": "strong_evidence|moderate_evidence|weak_evidence|insufficient_data",
  "spn_excitability_confidence": 0-100,
  "propagation_route": "What is the most supported route of gut-to-brain mHTT propagation?",
  "pd_analogy_strength": "How strongly does the PD gut-brain axis model translate to HD?",
  "top_drug_candidates": [
    {{"drug": "name", "target": "molecular target", "rationale": "why this drug", "confidence": 0-100, "repurposing_path": "existing approval or trial"}}
  ],
  "rifaximin_assessment": "Assessment of rifaximin for HD gut-brain intervention",
  "butyrate_assessment": "Assessment of sodium butyrate for HD",
  "ampa_pam_assessment": "Assessment of AMPA PAMs for SPN excitability restoration",
  "cascade_integration": "How does gut-brain axis fit with lipid raft → proteostasis cascade from Exp 7?",
  "novel_hypotheses": [
    {{"hypothesis": "description", "score": 0-100, "testable_by": "how to test"}}
  ],
  "recommended_experiment_10": "What should Experiment #10 focus on?",
  "top_findings": ["3 most important findings from this experiment"]
}}"""

    try:
        return ask_json(prompt,
            system="You are a senior HD researcher integrating gut-brain axis biology with established HD pathology cascades. Be precise. Cite evidence counts.")
    except Exception as e:
        return {"error": str(e)}


def generate_report(results):
    s = results.get("synthesis", {})
    now = datetime.now().strftime("%B %d, %Y")

    lines = [
        "# Experiment #9: Gut-Brain Axis in HD — Peripheral mHTT Propagation and SPN Excitability",
        "",
        f"**Date:** {now}",
        f"**Model:** {MODEL}",
        f"**Papers analyzed:** {results['papers_analyzed']} ({results['full_text_count']} full text, {results['abstract_only_count']} abstract)",
        "**Research questions:** (1) Can gut-targeted interventions intercept mHTT before it reaches the brain? (2) Can SPN excitability restoration compensate for HTT haploinsufficiency?",
        "",
        "## Gut-Brain Axis Verdict",
        "",
        f"**{s.get('gut_brain_verdict', 'insufficient_data').replace('_', ' ').title()}** (confidence: {s.get('gut_brain_confidence', '?')}/100)",
        "",
        f"**Propagation route:** {s.get('propagation_route', 'N/A')}",
        "",
        f"**PD analogy strength:** {s.get('pd_analogy_strength', 'N/A')}",
        "",
        "## SPN Excitability Verdict",
        "",
        f"**{s.get('spn_excitability_verdict', 'insufficient_data').replace('_', ' ').title()}** (confidence: {s.get('spn_excitability_confidence', '?')}/100)",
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
        "## Rifaximin Assessment",
        "",
        f"{s.get('rifaximin_assessment', 'N/A')}",
        "",
        "## Sodium Butyrate Assessment",
        "",
        f"{s.get('butyrate_assessment', 'N/A')}",
        "",
        "## AMPA PAM Assessment",
        "",
        f"{s.get('ampa_pam_assessment', 'N/A')}",
        "",
        "## Cascade Integration",
        "",
        f"{s.get('cascade_integration', 'N/A')}",
        "",
        "## Novel Hypotheses",
        "",
    ]
    for h in s.get("novel_hypotheses", []):
        if isinstance(h, dict):
            lines.append(f"- **[{h.get('score',0)}/100]** {h.get('hypothesis','')} *(Test: {h.get('testable_by','')})*")
    lines.append("")

    rec = s.get("recommended_experiment_10", "")
    if rec:
        lines += ["## Recommended: Experiment #10", "", rec, ""]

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
    print("Phase 1: Searching PubMed for gut-brain axis + SPN excitability HD papers...\n")
    all_pmids = set()
    # Always include seed papers
    all_pmids.update(["42031349", "42209021"])
    for i, query in enumerate(SEARCH_QUERIES, 1):
        print(f"  Query {i}: {query[:70]}...")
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
            analysis = analyze_paper_gut_brain(title, text, paper.get("abstract", ""))
            text_type = "full_text"
        else:
            text = paper.get("abstract", "")
            total_chars = len(text)
            print(f"    Abstract only: {total_chars} chars")
            analysis = analyze_paper_gut_brain(title, text)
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
        analysis = analyze_paper_gut_brain(title, abstract)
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
        raise RuntimeError("EXP-009 has no successful paper analyses; preserving published artifacts")

    # Synthesis
    print(f"\nPhase 5: Synthesizing gut-brain cascade model...\n")
    synthesis = synthesize_gut_brain(analyses, papers)
    if not isinstance(synthesis, dict) or synthesis.get("error"):
        raise RuntimeError("EXP-009 synthesis failed; preserving published artifacts")

    gut_verdict = synthesis.get("gut_brain_verdict", "insufficient_data")
    gut_conf = synthesis.get("gut_brain_confidence", 0)
    spn_verdict = synthesis.get("spn_excitability_verdict", "insufficient_data")
    spn_conf = synthesis.get("spn_excitability_confidence", 0)
    print(f"  Gut-brain verdict: {gut_verdict} ({gut_conf}/100)")
    print(f"  SPN excitability verdict: {spn_verdict} ({spn_conf}/100)")

    if "top_findings" in synthesis:
        for f_item in synthesis.get("top_findings", []):
            print(f"  - {str(f_item)[:100]}")

    # Save
    results = {
        "experiment_id": EXP_ID,
        "timestamp": datetime.now().isoformat(),
        "model": MODEL,
        "search_queries": SEARCH_QUERIES,
        "seed_pmids": ["42031349", "42209021"],
        "papers_analyzed": len(analyses),
        "full_text_count": sum(1 for a in analyses if a["type"] == "full_text"),
        "abstract_only_count": sum(1 for a in analyses if a["type"] == "abstract"),
        "total_characters_read": sum(a["total_chars"] for a in analyses),
        "analyses": analyses,
        "synthesis": synthesis,
    }

    report = generate_report(results)
    results_path = DATA_DIR / "experiment_009_gut_brain_axis_results.json"
    report_path = DATA_DIR / "experiment_009_gut_brain_axis_report.md"
    staged = []
    try:
        # Complete both outputs before replacing either published artifact.
        for destination, writer in (
            (results_path, lambda handle: json.dump(results, handle, indent=2, default=str)),
            (report_path, lambda handle: handle.write(report)),
        ):
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=destination.parent,
                prefix=f".{destination.name}.", delete=False,
            ) as handle:
                staged.append(Path(handle.name))
                writer(handle)
        for temporary, destination in zip(staged, (results_path, report_path)):
            os.replace(temporary, destination)
    finally:
        for temporary in staged:
            temporary.unlink(missing_ok=True)

    print(f"\n{'='*60}")
    print(f"  {EXP_ID} complete!")
    print(f"  Papers: {len(analyses)} | Chars: {results['total_characters_read']:,}")
    print(f"  Results: {results_path}")
    print(f"  Report:  {report_path}")
    print(f"{'='*60}\n")

    return results


if __name__ == "__main__":
    run()
