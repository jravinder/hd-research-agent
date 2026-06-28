"""Experiment #7: Lipid-Proteostasis Failure Cascade in HD

Builds on Experiment #6 (June 2026) findings:
  - Membrane lipid composition (POPC/POPE) directly controls mHTT binding at neuronal membranes
  - UCHL3 (deubiquitinase) identified as novel negative regulator of neuronal health
  - anle138b shows broad preclinical efficacy against aggregated species

This experiment targets the proposed cascade:
  mHTT membrane binding (lipid-dependent)
    -> oligomerization at membrane
      -> DUB failure (UCHL3 depletion)
        -> proteostasis collapse
          -> neuronal death

Focused PubMed queries:
  - UCHL3 huntingtin / UCHL3 neurodegeneration
  - anle138b huntington / anle138b neurodegeneration
  - Membrane lipid phospholipid huntingtin POPC POPE
  - BAF complex chromatin HTT TET1 epigenetic
  - Msh3 mismatch repair huntington somatic CAG

Model: Gemma 4 via Ollama (local Jetson) or AI Studio fallback
"""

import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

import requests

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"

OLLAMA_BASE = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.environ.get("HD_AGENT_MODEL", "gemma4:latest")

PUBMED_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
PMC_FETCH = f"{PUBMED_BASE}/efetch.fcgi"

EXP_ID = "EXP-007-LIPID-DUB"

# Targeted search queries derived from Experiment #6 signals
SEARCH_QUERIES = [
    {
        "label": "anle138b_hd",
        "query": 'anle138b AND ("Huntington" OR "neurodegeneration" OR "alpha-synuclein")',
        "max_results": 15,
        "why": "anle138b top candidate from Exp 6 (90/100); confirm preclinical evidence and mechanism"
    },
    {
        "label": "uchl3_neurodegeneration",
        "query": 'UCHL3 AND ("neurodegeneration" OR "huntingtin" OR "proteostasis" OR "deubiquitinase")',
        "max_results": 15,
        "why": "UCHL3 identified as novel negative regulator in Exp 6; map its role in HD pathology"
    },
    {
        "label": "membrane_lipid_huntingtin",
        "query": '("huntingtin" OR "huntington disease") AND ("phospholipid" OR "POPC" OR "POPE" OR "lipid raft" OR "membrane binding")',
        "max_results": 15,
        "why": "Quantitative biophysics from Exp 6 shows lipid composition gates mHTT membrane binding"
    },
    {
        "label": "baf_chromatin_htt",
        "query": '("huntingtin" OR "huntington disease") AND ("BAF complex" OR "chromatin remodeling" OR "TET1" OR "epigenetic" OR "mismatch repair")',
        "max_results": 15,
        "why": "Chromatin remodeling + Msh3 signals from Exp 6; map TET1/BAF disruption mechanism"
    },
    {
        "label": "lipid_dub_cascade",
        "query": '("deubiquitinase" OR "DUB" OR "ubiquitin proteasome") AND ("neurodegeneration" OR "huntington" OR "protein aggregation") AND ("lipid" OR "membrane")',
        "max_results": 10,
        "why": "Test the proposed cascade: lipid disruption -> DUB failure -> proteostasis collapse"
    },
]

# Exp 6 state to compare against
EXP6_SIGNALS = """
Experiment #6 (June 2026) established:
- Membrane lipid composition (POPC/POPE) directly gates mHTT binding — quantitative biophysics
- UCHL3 (DUB) is a novel negative regulator of neuronal health in HD
- anle138b shows broad preclinical efficacy in mouse + C. elegans HD models
- BAF complex / TET1 epigenetic disruption by mHTT
- Msh3 mismatch repair pathway: somatic CRISPR rescue in mouse
- Gut-brain axis: mHTT propagates via gut AAV, systemic inflammation role
- anle138b top candidate (90/100); Lipid modulators (72/100); Msh3 modulators (68/100)
"""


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


def pubmed_search(query, max_results=20, days=90):
    """Search PubMed for recent papers on a specific query."""
    from datetime import timedelta
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    params = {
        "db": "pubmed",
        "term": query,
        "retmax": max_results,
        "sort": "relevance",
        "datetype": "pdat",
        "mindate": start_date.strftime("%Y/%m/%d"),
        "maxdate": end_date.strftime("%Y/%m/%d"),
        "retmode": "json",
    }
    resp = requests.get(f"{PUBMED_BASE}/esearch.fcgi", params=params, timeout=30)
    resp.raise_for_status()
    ids = resp.json().get("esearchresult", {}).get("idlist", [])
    if not ids:
        return []

    # Fetch abstracts
    fetch_resp = requests.get(
        f"{PUBMED_BASE}/efetch.fcgi",
        params={"db": "pubmed", "id": ",".join(ids), "retmode": "xml"},
        timeout=60,
    )
    fetch_resp.raise_for_status()

    papers = []
    root = ET.fromstring(fetch_resp.text)
    for article in root.findall(".//PubmedArticle"):
        pmid_el = article.find(".//PMID")
        title_el = article.find(".//ArticleTitle")
        abstract_els = article.findall(".//AbstractText")

        pmid = pmid_el.text if pmid_el is not None else ""
        title = title_el.text if title_el is not None else ""
        abstract = " ".join(
            ET.tostring(a, encoding="unicode", method="text").strip()
            for a in abstract_els
        )
        papers.append({"pmid": pmid, "title": title, "abstract": abstract})

    return papers


def get_pmc_ids(pmids):
    pmc_map = {}
    for i in range(0, len(pmids), 50):
        batch = pmids[i:i+50]
        resp = requests.get(
            "https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/",
            params={"ids": ",".join(batch), "format": "json"},
            timeout=15,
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


def analyze_paper(title, sections_or_abstract, query_label, is_full_text=False):
    if is_full_text:
        full_text = ""
        for sec in sections_or_abstract:
            full_text += f"\n\n## {sec['section']}\n{sec['text']}"
        if len(full_text) > 50000:
            full_text = full_text[:50000] + "\n\n[... truncated at 50K chars ...]"
        content_label = "FULL PAPER TEXT"
        content = full_text
    else:
        content_label = "ABSTRACT"
        content = sections_or_abstract

    prompt = f"""You are analyzing an HD research paper, focusing on the lipid-proteostasis failure cascade.

Known field state from Experiment #6 (June 2026):
{EXP6_SIGNALS}

Search context: This paper was found via query \"{query_label}\" — focus on what it reveals about this angle.

Title: {title}

{content_label}:
{content}

Return JSON:
{{
  "category": "gene_therapy|small_molecule|biomarker|mechanism|clinical_trial|aso|review|neuroprotection|other",
  "main_finding": "2-3 sentence summary of the primary contribution",
  "therapeutic_approach": "What therapeutic strategy does this paper explore?",
  "targets": ["molecular targets or genes studied"],
  "compounds": ["drugs, compounds, or therapeutic agents mentioned"],
  "cascade_position": "Where does this fit in the lipid->DUB->proteostasis->death cascade? Or 'unrelated'",
  "validates_exp6": ["which Exp 6 signals this confirms"],
  "challenges_exp6": ["which Exp 6 findings this nuances or contradicts"],
  "drug_repurposing_signals": ["existing drugs that could be repurposed based on this paper"],
  "anle138b_relevance": "How does this paper relate to anle138b mechanism or efficacy? Or 'not mentioned'",
  "clinical_readiness": "concept|preclinical|clinical",
  "relevance_score": 1-10,
  "key_quote": "The most important sentence from this paper for HD drug discovery"
}}"""

    try:
        return ask_json(
            prompt,
            system="You are a senior HD researcher mapping the lipid-DUB-proteostasis cascade. Be mechanistically specific."
        )
    except Exception as e:
        return {"error": str(e), "main_finding": f"Analysis failed: {e}"}


def synthesize_cascade(all_analyses, query_results):
    summaries = []
    all_targets = []
    all_compounds = []
    validates = []
    challenges = []

    for a in all_analyses:
        an = a.get("analysis", {})
        if an.get("main_finding") and "failed" not in str(an.get("main_finding", "")).lower():
            summaries.append(
                f"[{a['pmid']}|{a.get('query_label','')}] {a['title'][:60]}: "
                f"{str(an['main_finding'])[:120]}"
            )
        all_targets.extend(str(t) for t in an.get("targets", []) if t)
        all_compounds.extend(str(c) for c in an.get("compounds", []) if c)
        validates.extend(str(v) for v in an.get("validates_exp6", []) if v)
        challenges.extend(str(c) for c in an.get("challenges_exp6", []) if c)

    query_summary = "\n".join(
        f"  - {q['label']}: {q['papers_found']} papers (focus: {q['why']})"
        for q in query_results
    )

    prompt = f"""You have read {len(all_analyses)} HD papers specifically focused on the lipid-DUB-proteostasis cascade proposed by Experiment #6.

Experiment #6 proposed cascade:
  mHTT membrane binding (lipid-gated) -> oligomerization -> UCHL3/DUB failure -> proteostasis collapse -> neuronal death

Search queries used:
{query_summary}

Paper summaries:
{chr(10).join(summaries[:30])}

Targets mentioned: {', '.join(set(t.lower() for t in all_targets if t))[:600]}
Compounds mentioned: {', '.join(set(c.lower() for c in all_compounds if c))[:600]}
Exp 6 signals validated: {'; '.join(set(v[:80] for v in validates if v))[:400]}
Exp 6 signals challenged: {'; '.join(set(c[:80] for c in challenges if c))[:300]}

Synthesize findings. Return JSON:
{{
  "cascade_validated": true|false,
  "cascade_assessment": "How strongly does the evidence support the lipid->DUB->proteostasis cascade?",
  "lipid_arm_evidence": "Evidence for the lipid composition -> mHTT membrane binding arm",
  "dub_arm_evidence": "Evidence for the UCHL3/DUB failure arm",
  "anle138b_update": "What did we learn about anle138b this run?",
  "top_findings": ["3 most important findings from this targeted search"],
  "updated_candidates": [
    {{
      "drug": "name",
      "target": "target",
      "stage": "concept|preclinical|clinical",
      "new_confidence": 0-100,
      "delta_from_exp6": "+5|-10|same",
      "rationale": "why score changed or stayed"
    }}
  ],
  "new_repurposing_opportunities": [
    {{
      "drug": "name",
      "original_use": "disease/use",
      "hd_mechanism": "how it might help in the cascade",
      "evidence": "what paper/finding supports this"
    }}
  ],
  "novel_hypotheses": [
    {{
      "hypothesis": "description",
      "score": 0-100,
      "cascade_position": "where in lipid->DUB->death cascade this applies",
      "basis": "evidence from these papers"
    }}
  ],
  "research_gaps": ["what's still missing to complete the cascade picture"],
  "recommended_experiment_8": "What should Experiment #8 focus on?"
}}"""

    try:
        return ask_json(
            prompt,
            system="You are a senior HD researcher. Rigorously assess the lipid-DUB cascade hypothesis. Be honest about what the evidence does and doesn't support."
        )
    except Exception as e:
        return {"error": str(e)}


def generate_report(results):
    s = results.get("synthesis", {})
    now = datetime.now().strftime("%B %d, %Y")

    lines = [
        f"# Experiment #7: Lipid-Proteostasis Cascade in HD",
        f"",
        f"**Date:** {now}",
        f"**Model:** {MODEL} (local Ollama)",
        f"**Papers analyzed:** {results['papers_analyzed']} ({results['full_text_count']} full text, {results['abstract_only_count']} abstract)",
        f"**Queries run:** {results['queries_run']}",
        f"**Total characters read:** {results['total_characters_read']:,}",
        f"",
        f"## Hypothesis Under Test",
        f"",
        f"Experiment #6 proposed a failure cascade:",
        f"> mHTT membrane binding (lipid-gated, POPC/POPE) -> oligomerization -> UCHL3/DUB failure -> proteostasis collapse -> neuronal death",
        f"",
        f"This experiment tests whether the literature supports each arm of this cascade.",
        f"",
        f"## Cascade Validation",
        f"",
        f"**Validated:** {'YES' if s.get('cascade_validated') else 'PARTIAL/NO'}",
        f"",
        f"**Overall assessment:** {s.get('cascade_assessment', 'N/A')}",
        f"",
        f"### Lipid Arm",
        f"{s.get('lipid_arm_evidence', 'N/A')}",
        f"",
        f"### DUB/UCHL3 Arm",
        f"{s.get('dub_arm_evidence', 'N/A')}",
        f"",
        f"### anle138b Update",
        f"{s.get('anle138b_update', 'N/A')}",
        f"",
        f"## Top Findings",
        f"",
    ]
    for i, f_item in enumerate(s.get("top_findings", []), 1):
        lines.append(f"{i}. {f_item}")
    lines.append("")

    lines += ["## Updated Drug Candidates", ""]
    lines.append("| Drug | Target | Stage | Confidence | Delta | Rationale |")
    lines.append("|------|--------|-------|------------|-------|-----------|")
    for d in s.get("updated_candidates", []):
        if isinstance(d, dict):
            lines.append(
                f"| {d.get('drug','?')} | {d.get('target','?')} | "
                f"{d.get('stage','?')} | {d.get('new_confidence','?')}/100 | "
                f"{d.get('delta_from_exp6','?')} | {str(d.get('rationale',''))[:60]} |"
            )
    lines.append("")

    lines += ["## New Repurposing Opportunities", ""]
    for r in s.get("new_repurposing_opportunities", []):
        if isinstance(r, dict):
            lines.append(
                f"**{r.get('drug','?')}** ({r.get('original_use','?')}): "
                f"{r.get('hd_mechanism','')} — *Evidence: {r.get('evidence','')}*"
            )
            lines.append("")

    lines += ["## Novel Hypotheses", ""]
    for h in s.get("novel_hypotheses", []):
        if isinstance(h, dict):
            lines.append(
                f"- **[{h.get('score',0)}/100]** {h.get('hypothesis','')} "
                f"*(Position: {h.get('cascade_position','?')} | Basis: {h.get('basis','')[:100]})*"
            )
    lines.append("")

    lines += ["## Research Gaps", ""]
    for g in s.get("research_gaps", []):
        lines.append(f"- {g}")
    lines.append("")

    rec = s.get("recommended_experiment_8", "")
    if rec:
        lines += [f"## Recommended: Experiment #8", "", rec, ""]

    lines += [
        "---",
        "",
        "*Disclaimer: This analysis is generated by AI for educational purposes. Not clinical advice. All findings should be verified against primary literature.*",
        "",
        "*Data: PubMed (targeted queries). Model: Gemma 4 (local inference). Builds on Experiment #6 (June 2026).*",
    ]

    return "\n".join(lines)


def run():
    print(f"\n{'='*60}")
    print(f"  {EXP_ID}: Lipid-Proteostasis Cascade Analysis")
    print(f"  Model: {MODEL}")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    all_analyses = []
    query_results = []
    seen_pmids = set()

    # Phase 1: Targeted PubMed searches
    print("Phase 1: Targeted PubMed searches\n")
    all_papers = []
    for q in SEARCH_QUERIES:
        print(f"  Query: {q['label']}")
        print(f"  Why: {q['why']}")
        try:
            papers = pubmed_search(q["query"], max_results=q["max_results"], days=180)
            new_papers = [p for p in papers if p["pmid"] not in seen_pmids]
            for p in new_papers:
                p["query_label"] = q["label"]
                seen_pmids.add(p["pmid"])
            print(f"  Found: {len(papers)} papers, {len(new_papers)} new")
            query_results.append({
                "label": q["label"],
                "query": q["query"],
                "papers_found": len(new_papers),
                "why": q["why"],
            })
            all_papers.extend(new_papers)
        except Exception as e:
            print(f"  ERROR: {e}")
            query_results.append({"label": q["label"], "papers_found": 0, "why": q["why"], "error": str(e)})
        time.sleep(2)

    print(f"\n  Total unique papers: {len(all_papers)}\n")

    # Phase 2: Full text retrieval
    print("Phase 2: PMC full text check\n")
    pmids = [p["pmid"] for p in all_papers if p.get("pmid")]
    pmc_map = get_pmc_ids(pmids) if pmids else {}
    print(f"  Full text available: {len(pmc_map)}")
    print(f"  Abstract only: {len(pmids) - len(pmc_map)}\n")

    paper_lookup = {p["pmid"]: p for p in all_papers if p.get("pmid")}

    # Phase 3: Analysis
    print(f"Phase 3: Analyzing {len(all_papers)} papers with {MODEL}\n")
    success = 0

    for pmid, pmcid in list(pmc_map.items()):
        paper = paper_lookup.get(pmid, {})
        title = paper.get("title", "Unknown")[:80]
        query_label = paper.get("query_label", "?")
        print(f"  [{len(all_analyses)+1}/{len(all_papers)}] [{query_label}] {title}")
        print(f"    PMCID: {pmcid} (full text)")

        sections = fetch_full_text(pmcid)
        if sections:
            total_chars = sum(len(s["text"]) for s in sections)
            print(f"    {len(sections)} sections, {total_chars:,} chars")
            analysis = analyze_paper(title, sections, query_label, is_full_text=True)
        else:
            abstract = paper.get("abstract", "")
            print("    No full text, using abstract")
            analysis = analyze_paper(title, abstract, query_label, is_full_text=False)
            total_chars = len(abstract)

        finding = analysis.get("main_finding", "?")
        score = analysis.get("relevance_score", "?")
        cascade = analysis.get("cascade_position", "?")
        print(f"    Finding: {str(finding)[:80]}")
        print(f"    Score: {score}/10 | Cascade: {cascade}")

        if "error" not in analysis:
            success += 1

        all_analyses.append({
            "pmid": pmid,
            "pmcid": pmcid,
            "title": paper.get("title", ""),
            "query_label": query_label,
            "type": "full_text" if sections else "abstract",
            "sections_count": len(sections) if sections else 0,
            "total_chars": total_chars,
            "analysis": analysis,
        })
        print()
        time.sleep(2)

    abstract_pmids = [p for p in pmids if p not in pmc_map]
    for pmid in abstract_pmids:
        paper = paper_lookup.get(pmid, {})
        abstract = paper.get("abstract", "")
        if not abstract:
            continue

        title = paper.get("title", "Unknown")[:80]
        query_label = paper.get("query_label", "?")
        print(f"  [{len(all_analyses)+1}/{len(all_papers)}] [{query_label}] {title}")
        print(f"    PMID: {pmid} (abstract only)")

        analysis = analyze_paper(title, abstract, query_label, is_full_text=False)
        finding = analysis.get("main_finding", "?")
        print(f"    Finding: {str(finding)[:80]}")

        if "error" not in analysis:
            success += 1

        all_analyses.append({
            "pmid": pmid,
            "title": paper.get("title", ""),
            "query_label": query_label,
            "type": "abstract",
            "sections_count": 0,
            "total_chars": len(abstract),
            "analysis": analysis,
        })
        print()
        time.sleep(1)

    print(f"\n  Successfully analyzed: {success}/{len(all_analyses)} papers")

    # Phase 4: Synthesis
    print(f"\nPhase 4: Synthesizing cascade evidence...\n")
    synthesis = synthesize_cascade(all_analyses, query_results)

    if "cascade_validated" in synthesis:
        print(f"  Cascade validated: {synthesis['cascade_validated']}")
    if "top_findings" in synthesis:
        print("  Top findings:")
        for f_item in synthesis.get("top_findings", []):
            print(f"    - {str(f_item)[:100]}")
    if "updated_candidates" in synthesis:
        print("\n  Updated drug candidates:")
        for d in synthesis.get("updated_candidates", []):
            if isinstance(d, dict):
                delta = d.get("delta_from_exp6", "same")
                print(f"    {d.get('drug','?')}: {d.get('new_confidence',0)}/100 ({delta})")

    # Save results
    results = {
        "experiment_id": EXP_ID,
        "timestamp": datetime.now().isoformat(),
        "model": MODEL,
        "type": "lipid_dub_cascade_analysis",
        "queries_run": len(SEARCH_QUERIES),
        "query_results": query_results,
        "papers_analyzed": len(all_analyses),
        "full_text_count": sum(1 for a in all_analyses if a.get("type") == "full_text"),
        "abstract_only_count": sum(1 for a in all_analyses if a.get("type") == "abstract"),
        "total_sections_read": sum(a.get("sections_count", 0) for a in all_analyses),
        "total_characters_read": sum(a.get("total_chars", 0) for a in all_analyses),
        "analyses": all_analyses,
        "synthesis": synthesis,
    }

    results_path = DATA_DIR / "experiment_007_lipid_dub_results.json"
    with open(results_path, "w") as f:
        json.dump(results, f, indent=2, default=str)

    report = generate_report(results)
    report_path = DATA_DIR / "experiment_007_lipid_dub_report.md"
    with open(report_path, "w") as f:
        f.write(report)

    print(f"\n{'='*60}")
    print(f"  {EXP_ID} complete!")
    print(f"  Papers analyzed: {len(all_analyses)}")
    print(f"  Characters read: {results['total_characters_read']:,}")
    print(f"  Results: {results_path}")
    print(f"  Report: {report_path}")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    run()
