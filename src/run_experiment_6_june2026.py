"""Experiment #6: June 2026 Fresh Papers Analysis

Analyzes the latest 20 papers fetched from PubMed (last 30 days, as of 2026-06-27).
Builds on Experiment #5 findings (copper homeostasis, RNA modalities, gut-brain axis,
two-track pathology model) to see what has advanced in the last month.

Focused questions:
  - Do June 2026 papers validate copper/mitochondria signals from Exp 5?
  - Any new clinical-stage compounds or trial readouts?
  - What's the latest on splicing modulators (SKY-0515, PTC518)?
  - New mechanistic insights into extracellular HTT (seen in fresh titles)?

Model: Gemma 4 (local Ollama) or fallback to AI Studio
"""

import json
import os
import re
import sys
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

PMC_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

EXP_ID = "EXP-006-JUNE2026"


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
        cleaned = [l for l in lines if not l.strip().startswith("```")]
        text = "\n".join(cleaned)
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        text = re.sub(r'(?<!\\)\\(?!["\\/bfnrtu])', r'\\\\', text)
        text = re.sub(r'[\x00-\x1f]', ' ', text)
        return json.loads(text)


def get_pmc_ids(pmids):
    pmc_map = {}
    for i in range(0, len(pmids), 50):
        batch = pmids[i:i+50]
        resp = requests.get(
            "https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/",
            params={"ids": ",".join(batch), "format": "json"},
            timeout=15
        )
        if resp.ok:
            for rec in resp.json().get("records", []):
                if rec.get("pmcid"):
                    pmc_map[rec.get("pmid", "")] = rec["pmcid"]
        time.sleep(1)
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
        paragraphs = []
        for p in sec.findall(".//p"):
            text = ET.tostring(p, encoding="unicode", method="text").strip()
            if text:
                paragraphs.append(text)
        if paragraphs:
            sections.append({"section": title, "text": "\n\n".join(paragraphs)})

    return sections


def analyze_paper(title, sections, abstract=""):
    full_text = ""
    for sec in sections:
        full_text += f"\n\n## {sec['section']}\n{sec['text']}"
    if len(full_text) > 50000:
        full_text = full_text[:50000] + "\n\n[... truncated at 50K chars ...]"

    prompt = f"""You are analyzing a June 2026 HD research paper. Focus on what's *new* compared to the following known state of the field from Experiment #5 (April 2026):
- Copper homeostasis / cuproptosis link to mitochondrial failure
- RNA splicing modulators SKY-0515 and PTC518 advancing
- Gut-brain axis / postbiotics signals
- NLRP3 inflammasome blockade as neuroinflammation target
- ApoE / lipid metabolism relevance
- Extracellular HTT / matrix biology emerging

Title: {title}

FULL PAPER TEXT:
{full_text}

Return JSON:
{{
  "category": "gene_therapy|small_molecule|biomarker|mechanism|clinical_trial|aso|review|neuroprotection|combination_therapy|other",
  "main_finding": "2-3 sentence summary of the primary contribution",
  "therapeutic_approach": "What therapeutic strategy does this paper explore?",
  "targets": ["molecular targets or genes studied"],
  "compounds": ["drugs, compounds, or therapeutic agents mentioned"],
  "novel_insights": ["2-3 things this paper reveals that weren't widely known"],
  "drug_repurposing_signals": ["any existing drugs that could be repurposed for HD"],
  "validates_exp5": ["which Exp 5 signals this paper confirms, if any"],
  "challenges_exp5": ["which Exp 5 findings this nuances or contradicts, if any"],
  "clinical_readiness": "concept|preclinical|clinical",
  "relevance_score": 1-10,
  "confidence": "high|medium|low"
}}"""

    try:
        return ask_json(prompt,
            system="You are a senior HD researcher. Be specific. Flag genuine novelty vs. incremental work.")
    except Exception as e:
        return {"error": str(e), "main_finding": f"Analysis failed: {e}"}


def analyze_abstract(title, abstract):
    prompt = f"""Analyze this June 2026 HD paper abstract.

Title: {title}
Abstract: {abstract}

Return JSON:
{{
  "category": "gene_therapy|small_molecule|biomarker|mechanism|clinical_trial|aso|review|neuroprotection|other",
  "main_finding": "1-2 sentence summary",
  "targets": ["molecular targets mentioned"],
  "compounds": ["drugs or compounds mentioned"],
  "therapeutic_approach": "What approach does this paper explore?",
  "drug_repurposing_signals": ["existing drugs mentioned that could apply to HD"],
  "relevance_score": 1-10,
  "confidence": "low"
}}"""

    try:
        return ask_json(prompt, system="You are an HD researcher screening papers. Be concise and specific.")
    except Exception as e:
        return {"error": str(e), "main_finding": f"Abstract analysis failed: {e}"}


def synthesize(analyses):
    summaries = []
    all_targets = []
    all_compounds = []
    all_repurposing = []

    for a in analyses:
        an = a.get("analysis", {})
        if an.get("main_finding") and "failed" not in str(an.get("main_finding", "")).lower():
            summaries.append(f"[{a['pmid']}] {a['title'][:60]}: {str(an['main_finding'])[:120]}")
        all_targets.extend(str(t) for t in an.get("targets", []) if t)
        all_compounds.extend(str(c) for c in an.get("compounds", []) if c)
        all_repurposing.extend(str(r) for r in an.get("drug_repurposing_signals", []) if r)

    prompt = f"""You have read {len(analyses)} HD research papers published in June 2026.

The field as of Experiment #5 (April 2026):
- Copper homeostasis / cuproptosis: strong signal for mitochondrial failure
- SKY-0515, PTC518: splicing modulators advancing toward clinic
- NLRP3 inflammasome: neuroinflammation target
- Gut-brain axis: postbiotics emerging
- Extracellular HTT / matrix biology: newly emerging

Paper summaries:
{chr(10).join(summaries[:25])}

All targets mentioned: {', '.join(set(t.lower() for t in all_targets if t))[:600]}
All compounds mentioned: {', '.join(set(c.lower() for c in all_compounds if c))[:600]}
Drug repurposing signals: {', '.join(set(r.lower() for r in all_repurposing if r))[:400]}

Synthesize the June 2026 state of HD research. Return JSON:
{{
  "top_findings": ["3 most important new findings from June 2026 papers"],
  "field_momentum": "One paragraph: where is HD research heading in mid-2026?",
  "validated_from_exp5": ["Exp 5 signals confirmed by June papers"],
  "new_signals": ["genuinely new themes not seen before Exp 6"],
  "updated_target_rankings": [{{"target": "name", "mentions": N, "trend": "up|down|stable", "why": "reason"}}],
  "top_drug_candidates": [{{"drug": "name", "target": "target", "stage": "concept|preclinical|clinical", "confidence": 0-100, "rationale": "why promising"}}],
  "repurposing_opportunities": [{{"drug": "name", "original_use": "disease", "hd_mechanism": "how it might help", "evidence": "basis"}}],
  "novel_hypotheses": [{{"hypothesis": "description", "score": 0-100, "basis": "evidence"}}],
  "research_gaps": ["what's missing"],
  "recommended_experiment_7": "What should Experiment #7 focus on given these findings?"
}}"""

    try:
        return ask_json(prompt,
            system="You are a senior HD researcher synthesizing the latest June 2026 evidence. Compare rigorously against prior experiments.")
    except Exception as e:
        return {"error": str(e)}


def generate_report(results):
    s = results.get("synthesis", {})
    now = datetime.now().strftime("%B %d, %Y")

    lines = [
        f"# Experiment #6: June 2026 Fresh Papers Analysis",
        f"",
        f"**Date:** {now}",
        f"**Model:** {MODEL} (local Ollama)",
        f"**Papers analyzed:** {results['papers_analyzed']} ({results['full_text_count']} full text, {results['abstract_only_count']} abstract)",
        f"**Total characters read:** {results['total_characters_read']:,}",
        f"",
        f"## Overview",
        f"",
        f"Analyzed {results['papers_analyzed']} HD papers published in the last 30 days (as of June 27, 2026), ",
        f"building on Experiment #5 findings (copper homeostasis, RNA splicing modulators, gut-brain axis, two-track pathology).",
        f"",
        f"## Field Momentum (Mid-2026)",
        f"",
        f"{s.get('field_momentum', 'N/A')}",
        f"",
        f"## Top Findings",
        f"",
    ]
    for i, f_item in enumerate(s.get("top_findings", []), 1):
        lines.append(f"{i}. {f_item}")
    lines.append("")

    lines += ["## Validated from Experiment #5", ""]
    for v in s.get("validated_from_exp5", []):
        lines.append(f"- ✓ {v}")
    lines.append("")

    lines += ["## New Signals (First Seen in Experiment #6)", ""]
    for ns in s.get("new_signals", []):
        lines.append(f"- {ns}")
    lines.append("")

    lines += ["## Updated Target Rankings", ""]
    lines.append("| Target | Mentions | Trend | Why |")
    lines.append("|--------|----------|-------|-----|")
    for t in s.get("updated_target_rankings", []):
        if isinstance(t, dict):
            lines.append(f"| {t.get('target','?')} | {t.get('mentions','?')} | {t.get('trend','?')} | {t.get('why','')[:60]} |")
    lines.append("")

    lines += ["## Top Drug Candidates", ""]
    lines.append("| Drug | Target | Stage | Confidence | Rationale |")
    lines.append("|------|--------|-------|------------|-----------|")
    for d in s.get("top_drug_candidates", []):
        if isinstance(d, dict):
            lines.append(f"| {d.get('drug','?')} | {d.get('target','?')} | {d.get('stage','?')} | {d.get('confidence','?')}/100 | {str(d.get('rationale',''))[:60]} |")
    lines.append("")

    lines += ["## Repurposing Opportunities", ""]
    for r in s.get("repurposing_opportunities", []):
        if isinstance(r, dict):
            lines.append(f"**{r.get('drug','?')}** ({r.get('original_use','?')}): {r.get('hd_mechanism','')} — *Evidence: {r.get('evidence','')}*")
            lines.append("")

    lines += ["## Novel Hypotheses", ""]
    for h in s.get("novel_hypotheses", []):
        if isinstance(h, dict):
            lines.append(f"- **[{h.get('score',0)}/100]** {h.get('hypothesis','')} *(Basis: {h.get('basis','')})*")
    lines.append("")

    lines += ["## Research Gaps", ""]
    for g in s.get("research_gaps", []):
        lines.append(f"- {g}")
    lines.append("")

    rec = s.get("recommended_experiment_7", "")
    if rec:
        lines += [f"## Recommended: Experiment #7", "", rec, ""]

    lines += [
        "---",
        "",
        "*Disclaimer: This analysis is generated by AI for educational purposes. Not clinical advice. All findings should be verified against primary literature.*",
        "",
        "*Data: PubMed (last 30 days), ClinicalTrials.gov, HDBuzz. Model: Gemma 4 (local inference).*",
    ]

    return "\n".join(lines)


def save_artifacts(results, report, results_path, report_path):
    """Stage both outputs before replacing published experiment artifacts."""
    temporary_paths = []
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=results_path.parent,
                                         prefix=".experiment-006-", suffix=".json",
                                         delete=False) as handle:
            temporary_paths.append(Path(handle.name))
            json.dump(results, handle, indent=2, default=str)
        with tempfile.NamedTemporaryFile(mode="w", dir=report_path.parent,
                                         prefix=".experiment-006-", suffix=".md",
                                         delete=False) as handle:
            temporary_paths.append(Path(handle.name))
            handle.write(report)
        os.replace(temporary_paths[0], results_path)
        os.replace(temporary_paths[1], report_path)
    finally:
        for path in temporary_paths:
            path.unlink(missing_ok=True)


def run():
    print(f"\n{'='*60}")
    print(f"  {EXP_ID}: June 2026 Fresh Papers Analysis")
    print(f"  Model: {MODEL}")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    # Load fresh data (just fetched today)
    with open(DATA_DIR / "data.json") as f:
        data = json.load(f)

    papers = data.get("papers", [])
    print(f"  Papers from fresh fetch: {len(papers)}")

    # Get PMC IDs
    pmids = [str(p.get("pmid", p.get("id", ""))) for p in papers if p.get("pmid") or p.get("id")]
    pmids = [p for p in pmids if p]
    print(f"  PMIDs to resolve: {len(pmids)}")

    print("\nPhase 1: Checking PMC for full text...\n")
    pmc_map = get_pmc_ids(pmids)
    print(f"  Full text available: {len(pmc_map)} papers")
    print(f"  Abstract only: {len(pmids) - len(pmc_map)} papers")

    # Build pmid -> paper lookup
    paper_lookup = {}
    for p in papers:
        pid = str(p.get("pmid", p.get("id", "")))
        if pid:
            paper_lookup[pid] = p

    # Analyze papers
    analyses = []
    success = 0

    print(f"\nPhase 2: Analyzing papers with {MODEL}...\n")

    for pmid, pmcid in list(pmc_map.items()):
        paper = paper_lookup.get(pmid, {})
        title = paper.get("title", "Unknown")[:80]
        print(f"  [{len(analyses)+1}/{len(papers)}] {title}")
        print(f"    PMCID: {pmcid} (full text)")

        sections = fetch_full_text(pmcid)
        if not sections:
            abstract = paper.get("abstract", "")
            if abstract:
                print("    No full text, using abstract")
                analysis = analyze_abstract(title, abstract)
                analyses.append({
                    "pmid": pmid, "title": paper.get("title", ""),
                    "journal": paper.get("journal", ""), "type": "abstract",
                    "sections_count": 0, "total_chars": len(abstract),
                    "analysis": analysis,
                })
                if "error" not in analysis:
                    success += 1
            continue

        total_chars = sum(len(s["text"]) for s in sections)
        print(f"    {len(sections)} sections, {total_chars:,} chars")

        analysis = analyze_paper(title, sections, paper.get("abstract", ""))
        finding = analysis.get("main_finding", "?")
        score = analysis.get("relevance_score", "?")
        print(f"    Finding: {str(finding)[:80]}")
        print(f"    Score: {score}/10")

        if "error" not in analysis:
            success += 1

        analyses.append({
            "pmid": pmid, "pmcid": pmcid,
            "title": paper.get("title", ""),
            "journal": paper.get("journal", ""),
            "type": "full_text",
            "sections_count": len(sections),
            "total_chars": total_chars,
            "analysis": analysis,
        })
        print()
        time.sleep(2)

    # Abstract-only papers
    abstract_pmids = [p for p in pmids if p not in pmc_map]
    for pmid in abstract_pmids:
        paper = paper_lookup.get(pmid, {})
        abstract = paper.get("abstract", "")
        if not abstract:
            continue

        title = paper.get("title", "Unknown")[:80]
        print(f"  [{len(analyses)+1}/{len(papers)}] {title}")
        print(f"    PMID: {pmid} (abstract only)")

        analysis = analyze_abstract(title, abstract)
        finding = analysis.get("main_finding", "?")
        print(f"    Finding: {str(finding)[:80]}")

        if "error" not in analysis:
            success += 1

        analyses.append({
            "pmid": pmid, "title": paper.get("title", ""),
            "journal": paper.get("journal", ""),
            "type": "abstract",
            "sections_count": 0, "total_chars": len(abstract),
            "analysis": analysis,
        })
        print()
        time.sleep(1)

    print(f"\n  Successfully analyzed: {success}/{len(analyses)} papers")

    # Synthesis
    print(f"\nPhase 3: Synthesizing across {len(analyses)} papers...\n")
    synthesis = synthesize(analyses)

    if "top_findings" in synthesis:
        print("Top findings:")
        for f_item in synthesis.get("top_findings", []):
            print(f"  - {str(f_item)[:100]}")

    if "top_drug_candidates" in synthesis:
        print("\nTop drug candidates:")
        for d in synthesis.get("top_drug_candidates", [])[:5]:
            if isinstance(d, dict):
                print(f"  {d.get('drug','?')} -> {d.get('target','?')} [{d.get('stage','?')}] ({d.get('confidence',0)}/100)")

    if "novel_hypotheses" in synthesis:
        print("\nNovel hypotheses:")
        for h in synthesis.get("novel_hypotheses", []):
            if isinstance(h, dict):
                print(f"  [{h.get('score',0)}/100] {str(h.get('hypothesis',''))[:100]}")

    # Save results
    results = {
        "experiment_id": EXP_ID,
        "timestamp": datetime.now().isoformat(),
        "model": MODEL,
        "type": "june_2026_fresh_papers",
        "papers_analyzed": len(analyses),
        "full_text_count": sum(1 for a in analyses if a.get("type") == "full_text"),
        "abstract_only_count": sum(1 for a in analyses if a.get("type") == "abstract"),
        "total_sections_read": sum(a.get("sections_count", 0) for a in analyses),
        "total_characters_read": sum(a.get("total_chars", 0) for a in analyses),
        "analyses": analyses,
        "synthesis": synthesis,
    }

    results_path = DATA_DIR / "experiment_006_june2026_results.json"
    report = generate_report(results)
    report_path = DATA_DIR / "experiment_006_june2026_report.md"
    save_artifacts(results, report, results_path, report_path)

    print(f"\n{'='*60}")
    print(f"  {EXP_ID} complete!")
    print(f"  Papers analyzed: {len(analyses)}")
    print(f"  Characters read: {results['total_characters_read']:,}")
    print(f"  Results: {results_path}")
    print(f"  Report: {report_path}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    run()
