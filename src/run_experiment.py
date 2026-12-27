"""Run Experiment #1: AI-Powered HD Literature Analysis + Hypothesis Generation

Reads papers_full.json, sends each to LLM for structured analysis,
generates drug repurposing hypotheses from findings, scores them,
and publishes results as a markdown report.

No medical expertise needed — this is a data science experiment.
We're asking: what patterns can an LLM find in HD research that
a human skimming abstracts might miss?
"""

import argparse
import json
import os
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

import requests

from data_store import replace_json

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
OLLAMA_BASE = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
MODEL = os.environ.get("HD_AGENT_MODEL", "llama3.1:8b")


def preflight():
    """Check server connectivity and model availability without inference."""
    response = requests.get(f"{OLLAMA_BASE}/api/tags", timeout=10)
    response.raise_for_status()
    models = response.json().get("models", [])
    names = {row.get("name") or row.get("model") for row in models if isinstance(row, dict)}
    expected = MODEL if ":" in MODEL.rsplit("/", 1)[-1] else MODEL + ":latest"
    if MODEL not in names and expected not in names:
        raise RuntimeError(f"Model {MODEL!r} is not installed on the configured Ollama server. "
                           "Install it there or set HD_AGENT_MODEL to an installed model.")


def ask_llm(prompt, system="", temperature=0.2):
    """Call the configured Ollama server."""
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    resp = requests.post(
        f"{OLLAMA_BASE}/api/chat",
        json={"model": MODEL, "messages": messages, "stream": False, "options": {"temperature": temperature}},
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()["message"]["content"].strip()


def ask_json(prompt, system=""):
    """Call LLM and parse JSON response."""
    full_system = system + "\nRespond with valid JSON only. No markdown fences, no explanation."
    text = ask_llm(prompt, system=full_system, temperature=0.1)
    if text.startswith("```"):
        text = text.split("\n", 1)[1] if "\n" in text else text[3:]
    if text.endswith("```"):
        text = text[:-3]
    return json.loads(text.strip())


def analyze_paper(paper):
    """Extract structured insights from a paper abstract."""
    if not paper["abstract"].strip():
        return {"error": "No abstract in saved paper", "finding": "Analysis not attempted"}
    prompt = f"""Analyze this Huntington's disease research paper:

Title: {paper['title']}
Abstract: {paper['abstract'][:800]}

Return JSON:
{{
  "category": "gene_therapy|small_molecule|biomarker|mechanism|ai_ml|clinical_trial|review|other",
  "targets": ["molecular targets or genes mentioned"],
  "compounds": ["drugs or compounds mentioned"],
  "finding": "one sentence — the key discovery or result",
  "relevance": "high|medium|low",
  "repurposing_signal": true/false,
  "novel_target": true/false
}}"""
    try:
        result = ask_json(prompt, system="You are a biomedical research analyst.")
        if not isinstance(result, dict) or not isinstance(result.get("finding"), str) or not result["finding"].strip():
            raise ValueError("Analysis must contain a finding string")
        for key in ("targets", "compounds"):
            if not isinstance(result.get(key, []), list) or not all(isinstance(x, str) for x in result.get(key, [])):
                raise ValueError(f"Analysis {key} must be a list of strings")
        return result
    except Exception as e:
        return {"error": str(e), "finding": "Analysis failed"}


def generate_hypotheses(findings_summary):
    """Generate drug repurposing hypotheses from paper findings."""
    prompt = f"""Based on these recent Huntington's disease research findings, generate 5 novel drug repurposing hypotheses.

Recent findings:
{findings_summary}

For each hypothesis, pick an FDA-approved drug and explain why it might work for HD.

Return JSON array:
[{{
  "drug": "name",
  "original_use": "what it's approved for",
  "hd_target": "which HD mechanism",
  "rationale": "2 sentences on why this could work",
  "confidence": "high|medium|low",
  "score": 0-100,
  "next_experiment": "what would you test first"
}}]"""
    try:
        result = ask_json(prompt, system="You are a computational pharmacology expert. Be scientifically rigorous but creative.")
        if not isinstance(result, list) or not all(isinstance(row, dict) for row in result):
            raise ValueError("Hypotheses must be a JSON list of objects")
        for row in result:
            for key in ("drug", "original_use", "hd_target", "rationale", "confidence", "next_experiment"):
                if not isinstance(row.get(key), str) or not row[key].strip():
                    raise ValueError(f"Hypothesis {key} must be a nonempty string")
            score = row.get("score")
            if isinstance(score, bool) or not isinstance(score, (int, float)) or not 0 <= score <= 100:
                raise ValueError("Hypothesis score must be a number between 0 and 100")
        return result
    except Exception as e:
        return [{"error": str(e)}]


def run(papers_file=None, output_dir=None, limit=None):
    papers_file = Path(papers_file) if papers_file else DATA_DIR / "papers_full.json"
    if not papers_file.exists():
        raise FileNotFoundError(f"Missing paper snapshot: {papers_file}")

    with open(papers_file) as f:
        papers = json.load(f)
    if not isinstance(papers, list) or not papers:
        raise ValueError("Paper snapshot must be a nonempty JSON list")
    if limit is not None:
        if limit < 1:
            raise ValueError("Paper limit must be positive")
        papers = papers[:limit]
    for i, paper in enumerate(papers, 1):
        if not isinstance(paper, dict) or any(
            not isinstance(paper.get(key), str) or not paper[key].strip()
            for key in ("title", "pmid", "journal", "date")
        ) or not isinstance(paper.get("abstract"), str):
            raise ValueError(f"Paper {i} must have title, pmid, journal and date strings plus an abstract string")
    output_dir = Path(output_dir) if output_dir else DATA_DIR / "runs" / datetime.now().strftime("experiment-001-%Y%m%d-%H%M%S-%f")
    # Never overwrite published artifacts or an earlier reproduction run.
    output_dir.mkdir(parents=True, exist_ok=False)

    print(f"\n{'='*60}")
    print(f"  HD Research Experiment #1")
    print(f"  {len(papers)} papers | Ollama model: {MODEL}")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    # Phase 1: Analyze each paper
    print("Phase 1: Analyzing papers with LLM...\n")
    analyses = []
    for i, paper in enumerate(papers):
        print(f"  [{i+1}/{len(papers)}] {paper['title'][:60]}...")
        analysis = analyze_paper(paper)
        analyses.append({"paper": paper, "analysis": analysis})

        finding = analysis.get("finding", "?")
        targets = analysis.get("targets", [])
        print(f"    -> {finding[:80]}")
        if targets:
            print(f"    -> Targets: {', '.join(targets[:4])}")
        print()
        time.sleep(1)

    # A failed run no longer overwrites published artifacts: every run writes to
    # its own new directory, so the failure is recorded rather than raised.
    # Phase 2: Summarize findings
    print("\nPhase 2: Synthesizing findings...\n")
    failures = sum("error" in a["analysis"] for a in analyses)
    findings = [a["analysis"].get("finding", "") for a in analyses
                if "error" not in a["analysis"] and a["analysis"].get("finding")]
    high_relevance = [a for a in analyses if a["analysis"].get("relevance") == "high"]
    repurposing = [a for a in analyses if a["analysis"].get("repurposing_signal")]
    novel = [a for a in analyses if a["analysis"].get("novel_target")]

    all_targets = []
    for a in analyses:
        all_targets.extend(a["analysis"].get("targets", []))
    target_counts = {}
    for t in all_targets:
        t_lower = t.lower().strip()
        if t_lower:
            target_counts[t_lower] = target_counts.get(t_lower, 0) + 1
    top_targets = sorted(target_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    all_compounds = []
    for a in analyses:
        all_compounds.extend(a["analysis"].get("compounds", []))
    compound_counts = {}
    for c in all_compounds:
        c_lower = c.lower().strip()
        if c_lower:
            compound_counts[c_lower] = compound_counts.get(c_lower, 0) + 1
    top_compounds = sorted(compound_counts.items(), key=lambda x: x[1], reverse=True)[:10]

    print(f"  Papers analyzed: {len(analyses)}")
    print(f"  High relevance: {len(high_relevance)}")
    print(f"  Repurposing signals: {len(repurposing)}")
    print(f"  Novel targets: {len(novel)}")
    print(f"  Top targets: {', '.join(t[0] for t in top_targets[:5])}")
    print(f"  Top compounds: {', '.join(c[0] for c in top_compounds[:5])}")

    # Phase 3: Generate hypotheses
    print("\nPhase 3: Generating drug repurposing hypotheses...\n")
    findings_text = "; ".join(findings[:15])
    hypotheses = generate_hypotheses(findings_text) if findings else [{"error": "No successful findings to synthesize"}]
    failed = bool(failures or any("error" in h for h in hypotheses))

    if isinstance(hypotheses, list):
        for h in hypotheses:
            if "error" not in h:
                print(f"  [{h.get('score',0)}/100] {h.get('drug','?')} -> {h.get('hd_target','?')}")
                print(f"    {h.get('rationale','')[:100]}")
                print()

    # Phase 4: Write report
    print("\nPhase 4: Writing report...\n")
    report_file = output_dir / "experiment_001_report.md"

    report = f"""# Experiment #1: AI-Powered HD Literature Analysis

**Date:** {datetime.now().strftime('%B %d, %Y')}
**Model:** {MODEL} via configured Ollama server
**Papers analyzed:** {len(analyses)}
**Analysis failures:** {failures}
**Run status:** {"failed or partial" if failed else "completed"}
**Method:** Autonomous LLM analysis of recent PubMed abstracts + hypothesis generation

## Summary

We fed {len(papers)} saved paper abstracts to {MODEL} via Ollama and asked it to extract structured insights: molecular targets, compounds, key findings, and drug repurposing signals. This is a new run, not a replacement for the archived experiment.

This is not a clinical study. It's a data science experiment asking: **what patterns can an LLM surface from HD research that might help prioritize investigation?**

## Key Numbers

| Metric | Count |
|--------|-------|
| Papers analyzed | {len(analyses)} |
| High relevance | {len(high_relevance)} |
| Repurposing signals found | {len(repurposing)} |
| Novel targets identified | {len(novel)} |

## Most Mentioned Targets

| Target | Mentions |
|--------|----------|
"""
    for target, count in top_targets:
        report += f"| {target} | {count} |\n"

    report += f"""
## Most Mentioned Compounds

| Compound | Mentions |
|----------|----------|
"""
    for compound, count in top_compounds:
        report += f"| {compound} | {count} |\n"

    report += """
## Paper-by-Paper Analysis

"""
    for a in analyses:
        p = a["paper"]
        an = a["analysis"]
        report += f"### [{p['pmid']}] {p['title']}\n"
        report += f"- **Journal:** {p['journal']} ({p['date']})\n"
        report += f"- **Category:** {an.get('category', '?')}\n"
        report += f"- **Finding:** {an.get('finding', '?')}\n"
        report += f"- **Targets:** {', '.join(an.get('targets', []))}\n"
        report += f"- **Compounds:** {', '.join(an.get('compounds', []))}\n"
        report += f"- **Relevance:** {an.get('relevance', '?')}\n"
        report += f"- **Repurposing signal:** {'Yes' if an.get('repurposing_signal') else 'No'}\n"
        report += f"- [PubMed Link](https://pubmed.ncbi.nlm.nih.gov/{p['pmid']}/)\n\n"

    report += "## AI-Generated Drug Repurposing Hypotheses\n\n"
    report += "*These are exploratory ideas generated by an AI model, not clinical recommendations.*\n\n"

    if isinstance(hypotheses, list):
        for h in hypotheses:
            if "error" not in h:
                report += f"### {h.get('drug', '?')} -> {h.get('hd_target', '?')}\n"
                report += f"- **Original use:** {h.get('original_use', '?')}\n"
                report += f"- **Rationale:** {h.get('rationale', '?')}\n"
                report += f"- **Confidence:** {h.get('confidence', '?')}\n"
                report += f"- **Score:** {h.get('score', 0)}/100\n"
                report += f"- **Suggested next experiment:** {h.get('next_experiment', '?')}\n\n"

    report += f"""---

## Methodology

1. **Input:** Saved snapshot `{papers_file.name}`; this command does not fetch new papers
2. **Analysis:** Each paper abstract sent to {MODEL} with structured extraction prompt
3. **Hypothesis generation:** Findings summarized and fed to LLM for drug repurposing ideation
4. **Infrastructure:** Configured Ollama server; hardware not inferred by this runner
5. **Code:** [github.com/jravinder/hd-research-agent](https://github.com/jravinder/hd-research-agent)

## Disclaimer

This is an open-source research experiment by a curious data scientist, not a medical study. AI-generated hypotheses have not been clinically validated. Always consult qualified healthcare professionals. Published to contribute ideas to the HD research community.

Model scores are uncalibrated prioritization suggestions, not probabilities of clinical benefit.
"""

    # Save raw results. replace_json writes atomically, so a failed write
    # leaves the previous published artifacts in place.
    results_file = output_dir / "experiment_001_results.json"
    replace_json(results_file, {
            "timestamp": datetime.now().isoformat(),
            "model": MODEL,
            "run_status": "failed_or_partial" if failed else "completed",
            "papers_count": len(papers),
            "analyses": analyses,
            "hypotheses": hypotheses,
            "top_targets": top_targets,
            "top_compounds": top_compounds,
            "stats": {
                "analysis_failures": failures,
                "high_relevance": len(high_relevance),
                "repurposing_signals": len(repurposing),
                "novel_targets": len(novel),
            },
    })
    print(f"Raw results saved to {results_file}")

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=report_file.parent,
                                         prefix=".experiment_001_report-", suffix=".md",
                                         delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(report)
        os.replace(temporary, report_file)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    print(f"Report saved to {report_file}")

    print(f"\n{'='*60}")
    print("  Experiment #1 finished with errors." if failed else "  Experiment #1 complete!")
    print(f"  Report: {report_file}")
    print(f"{'='*60}\n")
    return 1 if failed else 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Rerun the saved abstract-analysis experiment using a configured Ollama server.")
    parser.add_argument("--check", action="store_true", help="Check server/model availability without inference or output writes")
    parser.add_argument("--input", type=Path, default=DATA_DIR / "papers_full.json", help="Saved paper JSON snapshot")
    parser.add_argument("--limit", type=int, help="Analyze only the first N papers")
    parser.add_argument("--output-dir", type=Path, help="New directory for this run; must not already exist")
    args = parser.parse_args()
    try:
        preflight()
        if args.check:
            print(f"Ollama preflight passed for {MODEL}; inference was not tested.")
        else:
            sys.exit(run(papers_file=args.input, output_dir=args.output_dir, limit=args.limit))
    except (requests.RequestException, OSError, ValueError, RuntimeError) as exc:
        print(f"Experiment could not run: {exc}", file=sys.stderr)
        sys.exit(1)
