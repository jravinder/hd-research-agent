"""Experiment #11: PROTACs and the 2026 HD Clinical Pipeline

Motivated by three June 2026 signals not previously tracked:
1. HDBuzz Jun 25 2026 — PROTACs (Proteolysis Targeting Chimeras) selectively degrade
   mHTT in cells and HD mice while sparing wild-type HTT. First credible post-translational
   mHTT removal approach.
2. SKY-0515 (Skyhawk Therapeutics) — Oral splicing modifier, Phase 2/3 (NCT06873334,
   NCT07378644); 12-month data encouraging per HDBuzz Jun 1 2026.
3. Votoplam (Novartis) — Phase 3 with 770 patients (NCT07326709, March 2026 start);
   the largest active HD drug trial. May 2026 data suggests disease progression slowing.

Research questions:
  Q1. What is the mechanistic basis for PROTAC selectivity between mHTT and wtHTT, and
      what are the key barriers to CNS delivery?
  Q2. How does SKY-0515 compare to intrathecal ASO approaches (tominersen, WVE-003)
      in terms of HTT lowering, tolerability, and clinical evidence?
  Q3. What does the broader 2026 HD pipeline tell us about the field's convergence on
      protein lowering vs. downstream neuroprotection?
  Q4. Is there a combination strategy pairing a protein-lowering agent (PROTAC/ASO/splicing)
      with a metabolic/epigenetic protector (NR + ascorbate from h017/h021)?

Drug candidates evaluated:
  Primary (new):
    - PROTACs for selective mHTT degradation (h022)
    - SKY-0515 oral splicing modifier (h023)
    - Votoplam / disease modification (h024)
  Cross-check against prior hypotheses:
    - NR + ascorbate combination (h021 + h017): NAD+ + TET1 epigenetic dual rescue
    - CYP46A1 activators (efavirenz) as lipid-raft co-intervention (h012)

Approach: Mine PubMed for:
  1. PROTAC / targeted protein degradation in neurodegeneration
  2. RNA splicing modifiers for HD (SKY-0515, PTC518)
  3. HTT-lowering clinical trial landscape 2024-2026
  4. Votoplam / PDE10A / neuroprotection mechanism
  5. Combination therapy rationale for HD (protein lowering + metabolic protection)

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

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"

OLLAMA_BASE = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.environ.get("HD_AGENT_MODEL", "gemma4:latest")
PUBMED_SEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
PUBMED_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
PMC_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

EXP_ID = "EXP-011-PROTAC-CLINICAL-PIPELINE"

SEARCH_QUERIES = [
    # PROTAC / targeted protein degradation in neurodegeneration / HD
    '(PROTAC[Title/Abstract] OR "targeted protein degradation"[Title/Abstract] OR "proteolysis targeting chimera"[Title/Abstract]) AND (neurodegeneration[Title/Abstract] OR neuron[Title/Abstract] OR "Huntington"[Title/Abstract] OR "Parkinson"[Title/Abstract] OR "Alzheimer"[Title/Abstract])',
    # mHTT-specific degradation approaches
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND ("protein degradation"[Title/Abstract] OR "ubiquitin"[Title/Abstract] OR proteasome[Title/Abstract] OR "protein clearance"[Title/Abstract] OR "selective degradation"[Title/Abstract])',
    # RNA splicing modifiers for HD
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND ("splicing"[Title/Abstract] OR "splice"[Title/Abstract] OR "exon skipping"[Title/Abstract] OR "small molecule"[Title/Abstract]) AND ("RNA"[Title/Abstract] OR "mRNA"[Title/Abstract] OR transcript[Title/Abstract])',
    # SKY-0515 / PTC518 / branaplam
    '(SKY-0515[Title/Abstract] OR PTC518[Title/Abstract] OR branaplam[Title/Abstract] OR "splice modulator"[Title/Abstract]) AND (huntingtin[Title/Abstract] OR "Huntington"[Title/Abstract] OR HTT[Title/Abstract])',
    # HTT-lowering clinical landscape
    '("Huntington Disease"[Title/Abstract]) AND ("clinical trial"[Title/Abstract] OR "phase 2"[Title/Abstract] OR "phase 3"[Title/Abstract]) AND ("huntingtin lowering"[Title/Abstract] OR "HTT lowering"[Title/Abstract] OR "ASO"[Title/Abstract] OR "antisense"[Title/Abstract] OR "siRNA"[Title/Abstract])',
    # Votoplam / PDE10A / striatal neuroprotection
    '(votoplam[Title/Abstract] OR "PDE10A"[Title/Abstract] OR "phosphodiesterase 10"[Title/Abstract]) AND ("Huntington"[Title/Abstract] OR striatum[Title/Abstract] OR neuroprotection[Title/Abstract])',
    # Combination therapy HD: protein lowering + metabolic/epigenetic
    '("Huntington Disease"[Title/Abstract] OR huntingtin[Title/Abstract]) AND ("combination therapy"[Title/Abstract] OR "combination treatment"[Title/Abstract] OR synerg[Title/Abstract]) AND (neuroprotection[Title/Abstract] OR mitochondria[Title/Abstract] OR epigenetic[Title/Abstract])',
    # PROTAC CNS delivery / blood-brain barrier
    '(PROTAC[Title/Abstract] OR "targeted degrader"[Title/Abstract]) AND ("blood-brain barrier"[Title/Abstract] OR "CNS"[Title/Abstract] OR "brain"[Title/Abstract] OR "central nervous system"[Title/Abstract])',
]

# Papers known to be highly relevant from prior runs (anchor the analysis)
ANCHOR_PMIDS = [
    "42362792",  # anle138b (oligomer modifier, Exp 6)
    "41578740",  # UCHL3 (proteostasis, Exp 6)
    "42322611",  # TET1 epigenetic (Exp 8)
    "42109206",  # minipig iPSC / metabolic (Exp 10)
    "41850723",  # HTT interactome / DSB repair (Exp 10)
    "42265016",  # HTT1a transcript targeting (Exp 6)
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
        "options": {"temperature": temperature, "num_predict": 3000},
    }
    try:
        resp = requests.post(f"{OLLAMA_BASE}/api/chat", json=payload, timeout=180)
        resp.raise_for_status()
        return resp.json()["message"]["content"]
    except Exception as e:
        print(f"    LLM error: {e}")
        return ""


def parse_json_response(raw):
    if not raw:
        return {}
    try:
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if m:
            return json.loads(m.group())
    except json.JSONDecodeError:
        pass
    return {"raw": raw[:500]}


def search_pubmed(query, max_results=20, days=730):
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
            journal_el = article.find(".//Journal/Title")
            pmid = pmid_el.text if pmid_el is not None else ""
            title = title_el.text if title_el is not None else ""
            abstract = " ".join((el.text or "") for el in abstract_texts if el.text)
            journal = journal_el.text if journal_el is not None else ""
            if pmid and (title or abstract):
                papers.append({
                    "pmid": pmid,
                    "title": title,
                    "abstract": abstract[:3000],
                    "journal": journal,
                })
        return papers
    except Exception as e:
        print(f"    PubMed fetch error: {e}")
        return []


def analyze_paper(paper):
    system = (
        "You are an expert HD neuroscientist evaluating papers for signals relevant to: "
        "(1) PROTAC/targeted protein degradation approaches for mHTT, "
        "(2) RNA splicing modifiers (SKY-0515, PTC518, branaplam), "
        "(3) HTT-lowering clinical data, "
        "(4) Votoplam/PDE10A neuroprotection, "
        "(5) combination therapy rationale for HD. "
        "Be concise and critical. Flag genuine novelty. "
        "Respond in JSON: {\"relevance\": 0-100, \"key_finding\": str, "
        "\"drug_signal\": str or null, \"mechanism_category\": str, \"confidence\": 0-100}"
    )
    prompt = f"Title: {paper['title']}\n\nAbstract: {paper['abstract']}"
    raw = ask_llm(prompt, system=system)
    result = parse_json_response(raw)
    if not result or "relevance" not in result:
        return {"relevance": 0, "key_finding": raw[:200] if raw else "parse error",
                "drug_signal": None, "mechanism_category": "unknown", "confidence": 0}
    return result


def synthesize_hypotheses(analyzed_papers, pipeline_context):
    top = sorted(analyzed_papers, key=lambda x: x.get("relevance", 0), reverse=True)[:18]
    summaries = []
    for i, p in enumerate(top):
        summaries.append(
            f"{i+1}. [{p['pmid']}] {p['title'][:70]}\n"
            f"   Relevance: {p.get('relevance', 0)}/100 | "
            f"Mechanism: {p.get('mechanism_category', '?')} | "
            f"Finding: {p.get('key_finding', '')[:140]} | "
            f"Drug signal: {p.get('drug_signal', 'none')}"
        )

    pipeline_summary = "\n".join([
        f"- {t['drug']}: {t['phase']} ({t['nct']}), {t['patients']} patients — {t['status']}"
        for t in pipeline_context
    ])

    system = (
        "You are a drug repurposing scientist focused on Huntington's disease. "
        "Given these papers and the 2026 clinical pipeline context, synthesize: "
        "1. Top PROTAC-based mHTT degradation hypothesis "
        "2. Assessment of SKY-0515 vs ASOs vs gene therapy — which is leading? "
        "3. Best combination strategy from existing tracked candidates "
        "4. One novel hypothesis not yet in the literature. "
        "Be honest about uncertainty. Never make clinical claims. "
        "Respond in JSON: {\"protac_assessment\": str, \"lowering_landscape\": str, "
        "\"best_combination\": {\"drugs\": [str], \"rationale\": str, \"score\": int}, "
        "\"novel_hypothesis\": {\"hypothesis\": str, \"score\": int, \"basis\": str}, "
        "\"top_candidates\": [{\"drug\": str, \"target\": str, \"rationale\": str, \"score\": int, \"stage\": str}], "
        "\"field_momentum_2026\": str}"
    )
    prompt = (
        f"Paper corpus ({len(top)} top papers by relevance):\n\n{chr(10).join(summaries)}\n\n"
        f"2026 Active HD Clinical Pipeline:\n{pipeline_summary}"
    )
    raw = ask_llm(prompt, system=system, temperature=0.3)
    result = parse_json_response(raw)
    if not result:
        return {"raw_synthesis": raw}
    return result


def _write_report(results, top_papers, synthesis):
    now = datetime.now().strftime("%B %d, %Y")
    lines = [
        f"# Experiment #11: PROTACs and the 2026 HD Clinical Pipeline",
        f"",
        f"**Date:** {now}  ",
        f"**Model:** {results['model']}  ",
        f"**Papers analyzed:** {results['total_papers']}  ",
        f"**Experiment ID:** {results['experiment_id']}",
        f"",
        f"## Research Questions",
        f"",
        f"1. What is the mechanistic basis for PROTAC selectivity between mHTT and wtHTT, and what are the key barriers to CNS delivery?",
        f"2. How does SKY-0515 compare to intrathecal ASO approaches in terms of HTT lowering, tolerability, and clinical evidence?",
        f"3. What does the broader 2026 HD pipeline tell us about convergence on protein lowering vs. downstream neuroprotection?",
        f"4. Is there a combination strategy pairing a protein-lowering agent (PROTAC/splicing modifier) with a metabolic/epigenetic protector (NR + ascorbate)?",
        f"",
        f"## Motivation",
        f"",
        f"Three new signals from June 2026 not previously tracked:",
        f"",
        f"- **HDBuzz Jun 25 2026 — PROTACs for mHTT:** Selective degradation of mutant huntingtin in cells and HD mice while sparing wild-type HTT. First post-translational mHTT removal approach. Unlike ASOs (target RNA) or anle138b (modify oligomers), PROTACs eliminate already-formed mHTT protein.",
        f"- **SKY-0515 (Skyhawk):** Oral splicing modifier, Phase 2/3. HDBuzz Jun 1 2026: encouraging 12-month results — sustained HTT lowering and positive symptom trends. Two active Phase 2/3 trials + extension (NCT06873334, NCT07378644, NCT07537075).",
        f"- **Votoplam (Novartis) Phase 3:** 770-patient Phase 3 trial (NCT07326709) started March 2026 — the largest active HD drug trial. May 2026 data suggests disease progression slowing over 2 years.",
        f"",
        f"## 2026 Active HD Clinical Pipeline Context",
        f"",
        f"| Drug | Phase | Trial | Patients | Status | Note |",
        f"|------|-------|-------|----------|--------|------|",
        f"| Votoplam (Novartis) | Phase 3 | NCT07326709 | 770 | RECRUITING | Largest active HD trial |",
        f"| SKY-0515 (Skyhawk) | Phase 2/3 | NCT07378644 | 400 | RECRUITING | Oral splicing modifier |",
        f"| SKY-0515 extension | Phase 2/3 | NCT07537075 | 500 | ENROLLING | Extension arm |",
        f"| SKY-0515 (Skyhawk) | Phase 2/3 | NCT06873334 | 120 | ACTIVE | 12-mo data encouraging |",
        f"| ALN-HTT02 (Alnylam) | Phase 1 | NCT06585449 | 66 | RECRUITING | RNAi, Oct 2024 |",
        f"| ER2001 (ExoRNA) | Phase 1/2 | NCT07339514 | 27 | ACTIVE | Exosome-based, early manifest |",
        f"| NR/NAD+ (Oslo) | Phase 2 | NCT06853743 | 120 | RECRUITING | h021 — metabolic rescue |",
        f"| VO659 (Vico) | Phase 1/2 | NCT05822908 | 68 | RECRUITING | SCA1/SCA3/HD |",
        f"| AMT-130 (uniQure) | FDA application | — | — | Filing planned | HTT-lowering gene therapy |",
        f"",
    ]

    if synthesis.get("protac_assessment"):
        lines += [
            f"## PROTAC Assessment",
            f"",
            f"{synthesis['protac_assessment']}",
            f"",
        ]

    if synthesis.get("lowering_landscape"):
        lines += [
            f"## HTT-Lowering Landscape 2026: Comparative Assessment",
            f"",
            f"{synthesis['lowering_landscape']}",
            f"",
        ]

    if synthesis.get("best_combination"):
        combo = synthesis["best_combination"]
        lines += [
            f"## Best Combination Strategy",
            f"",
            f"**Drugs:** {', '.join(combo.get('drugs', []))}  ",
            f"**Rationale:** {combo.get('rationale', '')}  ",
            f"**Confidence:** {combo.get('score', '?')}/100",
            f"",
        ]

    if synthesis.get("novel_hypothesis"):
        nh = synthesis["novel_hypothesis"]
        lines += [
            f"## Novel Hypothesis",
            f"",
            f"**[{nh.get('score', '?')}/100]** {nh.get('hypothesis', '')}",
            f"",
            f"*Basis: {nh.get('basis', '')}*",
            f"",
        ]

    if synthesis.get("top_candidates"):
        lines += [
            f"## Top Drug Candidates",
            f"",
            f"| Drug | Target | Stage | Score | Rationale |",
            f"|------|--------|-------|-------|-----------|",
        ]
        for c in synthesis["top_candidates"]:
            lines.append(
                f"| {c.get('drug', '?')} | {c.get('target', '?')} | "
                f"{c.get('stage', '?')} | {c.get('score', '?')}/100 | "
                f"{str(c.get('rationale', ''))[:80]} |"
            )
        lines.append("")

    if synthesis.get("field_momentum_2026"):
        lines += [
            f"## Field Momentum (Mid-2026)",
            f"",
            f"{synthesis['field_momentum_2026']}",
            f"",
        ]

    lines += [
        f"## High-Relevance Papers (relevance ≥ 60)",
        f"",
        f"| PMID | Title | Relevance | Drug Signal | Mechanism |",
        f"|------|-------|-----------|-------------|-----------|",
    ]
    for p in top_papers[:20]:
        title = p.get("title", "")[:55]
        lines.append(
            f"| [{p['pmid']}](https://pubmed.ncbi.nlm.nih.gov/{p['pmid']}/) "
            f"| {title} | {p.get('relevance', 0)}/100 "
            f"| {p.get('drug_signal') or '—'} "
            f"| {p.get('mechanism_category', '?')} |"
        )

    lines += [
        f"",
        f"## New Hypotheses Added",
        f"",
        f"- **h022**: PROTACs for selective mHTT degradation [score: 83, preclinical] — HDBuzz Jun 25 2026",
        f"- **h023**: SKY-0515 oral splicing modifier [score: 79, in_trials] — NCT06873334/NCT07378644",
        f"- **h024**: Votoplam (Novartis) [score: 76, in_trials] — NCT07326709 (770 patients, Phase 3)",
        f"",
        f"## Disclaimer",
        f"",
        f"This analysis was generated by an autonomous AI research agent (Gemma 4) for educational "
        f"and exploratory purposes only. We are data scientists, not doctors. Nothing here constitutes "
        f"medical advice. All findings should be validated by domain experts before any clinical consideration.",
        f"",
        f"*Data: PubMed (2024-2026), ClinicalTrials.gov, HDBuzz. Model: Gemma 4 local inference.*",
    ]
    return "\n".join(lines)


def run_experiment():
    print(f"\n{'='*60}")
    print(f"Experiment #11: PROTACs and the 2026 HD Clinical Pipeline")
    print(f"Started: {datetime.now().isoformat()}")
    print(f"Model: {MODEL}")
    print(f"{'='*60}\n")

    pipeline_context = [
        {"drug": "Votoplam (Novartis)", "phase": "Phase 3", "nct": "NCT07326709", "patients": 770, "status": "RECRUITING"},
        {"drug": "SKY-0515 (Skyhawk)", "phase": "Phase 2/3", "nct": "NCT07378644", "patients": 400, "status": "RECRUITING"},
        {"drug": "SKY-0515 extension (Skyhawk)", "phase": "Phase 2/3", "nct": "NCT07537075", "patients": 500, "status": "ENROLLING BY INVITATION"},
        {"drug": "SKY-0515 (Skyhawk)", "phase": "Phase 2/3", "nct": "NCT06873334", "patients": 120, "status": "ACTIVE_NOT_RECRUITING"},
        {"drug": "ALN-HTT02 (Alnylam)", "phase": "Phase 1", "nct": "NCT06585449", "patients": 66, "status": "RECRUITING"},
        {"drug": "ER2001 (ExoRNA)", "phase": "Phase 1/2", "nct": "NCT07339514", "patients": 27, "status": "ACTIVE_NOT_RECRUITING"},
        {"drug": "NR/NAD+ (Oslo University)", "phase": "Phase 2", "nct": "NCT06853743", "patients": 120, "status": "RECRUITING"},
        {"drug": "VO659 (Vico Therapeutics)", "phase": "Phase 1/2", "nct": "NCT05822908", "patients": 68, "status": "RECRUITING"},
        {"drug": "AMT-130 (uniQure)", "phase": "FDA application planned", "nct": "—", "patients": 0, "status": "Phase I/II data → filing"},
    ]

    # Step 1: Collect PMIDs from all queries
    all_pmids = set(ANCHOR_PMIDS)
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

    # Step 3: Analyze each paper
    print(f"\nAnalyzing {len(papers)} papers with {MODEL}...")
    analyzed = []
    for i, paper in enumerate(papers):
        print(f"  [{i+1}/{len(papers)}] {paper['title'][:65]}...")
        result = {**paper, **analyze_paper(paper)}
        analyzed.append(result)
        if (i + 1) % 5 == 0:
            time.sleep(1)

    analyzed.sort(key=lambda x: x.get("relevance", 0), reverse=True)

    # Step 4: Synthesize
    print("\nSynthesizing hypotheses and landscape assessment...")
    synthesis = synthesize_hypotheses(analyzed, pipeline_context)

    # Step 5: Build both artifacts before changing either published file.
    results = {
        "experiment_id": EXP_ID,
        "run_date": datetime.now().isoformat(),
        "model": MODEL,
        "total_papers": len(papers),
        "papers_analyzed": analyzed,
        "pipeline_context": pipeline_context,
        "synthesis": synthesis,
    }

    # Step 6: Publish complete results and report.
    top_papers = [p for p in analyzed if p.get("relevance", 0) >= 60]
    report = _write_report(results, top_papers, synthesis)
    results_path = DATA_DIR / "experiment_011_protac_pipeline_results.json"
    report_path = DATA_DIR / "experiment_011_protac_pipeline_report.md"
    staged = []
    try:
        for path, write in (
            (results_path, lambda handle: json.dump(results, handle, indent=2)),
            (report_path, lambda handle: handle.write(report)),
        ):
            with tempfile.NamedTemporaryFile("w", dir=path.parent,
                                             prefix=f".{path.name}.", delete=False) as handle:
                staged.append((Path(handle.name), path))
                write(handle)
        for temporary, path in staged:
            os.replace(temporary, path)
    finally:
        for temporary, _ in staged:
            temporary.unlink(missing_ok=True)
    print(f"\nResults saved to {results_path}")
    print(f"Report saved to {report_path}")

    print(f"\nDone. {len(top_papers)} high-relevance papers found.")
    print(f"Synthesis keys: {list(synthesis.keys())}")
    return results


if __name__ == "__main__":
    run_experiment()
