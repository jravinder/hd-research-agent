"""Falsification scanner — actively hunt for evidence AGAINST each hypothesis.

The rest of the pipeline is built to confirm: it searches for support and finds
it. That's the core methodological weakness called out in
docs/METHODOLOGY_LIMITATIONS.md. This is the corrective — an adversarial pass
that, for each top drug hypothesis, searches PubMed *specifically* for
disconfirming evidence (failed trials, negative results, no-effect studies,
safety signals) and asks the model whether that evidence actually challenges the
hypothesis.

A hypothesis that survives a genuine attempt to break it is stronger than one
that was only ever asked to confirm itself.

Writes data/falsification_report.json + .md:
  per hypothesis -> {disconfirming_hits, verdict (challenged/weakened/survives/sample_limited),
                     summary, counter_pmids}

Uses Gemma via Ollama for the assessment; degrades to retrieval-only if the LLM
is unavailable. Run: python3 src/falsification_scanner.py
"""

import json
import os
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

from data_store import replace_json

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"
OUT_JSON = DATA / "falsification_report.json"
OUT_MD = DATA / "falsification_report.md"

OLLAMA = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
MODEL = os.environ.get("HD_AGENT_MODEL", "gemma4:latest")
ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
EFETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

TOP_N = 8
DISCONFIRM = "(negative OR failed OR ineffective OR \"no effect\" OR \"no benefit\" OR worsened OR adverse OR toxicity OR contradict)"


def _primary_term(label: str) -> str:
    """Best single search term for a messy hypothesis label."""
    m = re.findall(r"\(([^)]*)\)", label)
    if m:
        first = re.split(r"[,;]", m[0])[0].strip()
        if first and len(first.split()) <= 3:
            return first
    return re.split(r"[/(]", label)[0].strip()


CLASS_WORDS = re.compile(
    r"\b(?:activators?|inhibitors?|modulators?|agents?|therap(?:y|ies)|chimeras|antagonists?|"
    r"agonists?|enhancers?|blockers?|openers?|restorers?|stabili[sz]ers?|disruptors?|chelators?|"
    r"analogues?|pathway|axis|compounds?|series|candidate|mAbs?)\b", re.I)
SPONSORS = re.compile(
    r"\b(?:Therapeutics|Pharma\w*|Novartis|Roche|Hoffmann|Bayer|AskBio|Sarepta|Spark|Alnylam|"
    r"uniQure|Vico|Rgenta|NTRC)\b", re.I)


def _search_terms(label: str, limit: int = 5) -> list[str]:
    """Search each named agent separately: "GLP-1R agonists (semaglutide /
    liraglutide)" gives semaglutide and liraglutide, not the class name."""
    label = re.split(r"\s+[\u2014-]{1,2}\s+", label)[0]  # drop a trailing "— note"
    parts = re.split(r"\s*(?:/|\+|;|\(|\)|(?<!\d),|,(?!\d))\s*", label)
    terms = [p.strip(" .") for p in parts]
    terms = [t for t in terms if len(t) >= 3 and len(t.split()) <= 3 and re.search(r"[^\W\d_]", t)
             and not CLASS_WORDS.search(t) and not SPONSORS.search(t)]
    return list(dict.fromkeys(terms))[:limit] or [_primary_term(label)]


def esearch(term: str, max_results: int = 5) -> list[str]:
    q = f'{term} AND (huntington OR neurodegeneration) AND {DISCONFIRM}'
    url = f"{ESEARCH}?db=pubmed&term={urllib.parse.quote(q)}&retmax={max_results}&retmode=json&sort=relevance"
    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            d = json.loads(r.read())
        return d.get("esearchresult", {}).get("idlist", []), int(d.get("esearchresult", {}).get("count", 0))
    except Exception as exc:
        raise RuntimeError("PubMed counter-evidence search failed") from exc


def fetch_abstracts(pmids: list[str]) -> list[dict]:
    if not pmids:
        return []
    url = f"{EFETCH}?db=pubmed&id={','.join(pmids)}&retmode=xml&rettype=abstract"
    try:
        with urllib.request.urlopen(url, timeout=25) as r:
            root = ET.fromstring(r.read())
    except Exception as exc:
        raise RuntimeError("PubMed counter-evidence fetch failed") from exc
    out = []
    for art in root.findall(".//PubmedArticle"):
        pid = art.findtext(".//PMID") or ""
        title = "".join(art.find(".//ArticleTitle").itertext()) if art.find(".//ArticleTitle") is not None else ""
        abst = " ".join("".join(a.itertext()) for a in art.findall(".//AbstractText"))
        out.append({"pmid": pid, "title": title, "abstract": abst[:1200]})
    # A successful HTTP response is not proof that efetch returned every
    # selected paper. Missing counter-evidence must not clear a hypothesis.
    requested = {str(pmid) for pmid in pmids}
    returned = {paper["pmid"] for paper in out}
    if returned != requested or len(out) != len(requested):
        raise RuntimeError("PubMed counter-evidence fetch incomplete")
    return out


def _llm_available() -> bool:
    try:
        urllib.request.urlopen(f"{OLLAMA}/api/tags", timeout=5)
        return True
    except Exception:
        return False


def assess(drug: str, rationale: str, counter: list[dict]) -> dict:
    if not counter:
        return {"verdict": "no_counter_evidence_found",
                "summary": "No disconfirming papers retrieved for this candidate."}
    ev = "\n".join(f"- [{c['pmid']}] {c['title']}: {c['abstract'][:300]}" for c in counter)
    prompt = f"""You are a skeptical reviewer trying to FALSIFY a drug hypothesis for Huntington's Disease.

HYPOTHESIS: {drug}
RATIONALE (what we claim): {rationale[:500]}

RETRIEVED POTENTIALLY DISCONFIRMING EVIDENCE:
{ev}

Does this evidence genuinely challenge the hypothesis? Be honest and specific.
Return JSON only:
{{"verdict": "challenged|weakened|survives|not_relevant",
  "summary": "2 sentences: what the counter-evidence says and whether it undermines the claim",
  "counter_pmids": ["pmids that actually challenge it"]}}"""
    try:
        resp = urllib.request.urlopen(urllib.request.Request(
            f"{OLLAMA}/api/chat",
            data=json.dumps({"model": MODEL, "stream": False,
                             "messages": [{"role": "user", "content": prompt}],
                             "options": {"temperature": 0.1}}).encode(),
            headers={"Content-Type": "application/json"}, method="POST"), timeout=600)
        text = json.loads(resp.read())["message"]["content"].strip()
        text = re.sub(r"^```(json)?|```$", "", text, flags=re.MULTILINE).strip()
        return json.loads(text)
    except Exception as e:
        return {"verdict": "assessment_unavailable",
                "summary": f"Retrieved {len(counter)} potential counter-papers; LLM assessment failed ({e}).",
                "counter_pmids": [c["pmid"] for c in counter]}


def _safe_assessment(value: dict, counter: list[dict]) -> dict:
    """Keep model prose separate from measured identifiers and search counts."""
    if not isinstance(value, dict):
        value = {}
    verdict = value.get("verdict")
    allowed = {"challenged", "weakened", "survives", "not_relevant",
               "no_counter_evidence_found", "assessment_unavailable", "retrieval_only"}
    if verdict not in allowed:
        verdict = "assessment_unavailable"
    summary = value.get("summary")
    if not isinstance(summary, str):
        summary = "Model assessment was unavailable."
    available = {str(c.get("pmid")) for c in counter}
    pmids = value.get("counter_pmids")
    if not isinstance(pmids, list):
        pmids = []
    return {"verdict": verdict, "summary": summary[:1200],
            "counter_pmids": [str(p) for p in pmids if str(p) in available]}


def _coverage_verdict(verdict: str, total_hits: int, papers_examined: int) -> str:
    """A small relevance-ranked sample cannot clear every matching paper."""
    if total_hits > papers_examined and verdict in {
        "survives", "not_relevant", "no_counter_evidence_found"
    }:
        return "sample_limited"
    return verdict


def run():
    tracker = json.load(open(DATA / "hypotheses_tracker.json"))
    hyps = sorted(tracker.get("hypotheses", []),
                  key=lambda h: (h.get("scores") or [0])[-1], reverse=True)[:TOP_N]
    have_llm = _llm_available()
    print(f"Falsification pass over top {len(hyps)} hypotheses (LLM: {'yes' if have_llm else 'no'})\n")

    results = []
    for h in hyps:
        drug = h["drug"]
        terms = _search_terms(drug)
        pmids, total = [], 0
        for term in terms:
            found, count = esearch(term)
            pmids.extend(found)
            total += count
            time.sleep(0.34)
        counter = fetch_abstracts(list(dict.fromkeys(pmids)))
        time.sleep(0.34)
        assessment = assess(drug, h.get("rationale", ""), counter) if have_llm else {
            "verdict": "retrieval_only",
            "summary": f"{total} disconfirming-query hits; {len(counter)} fetched. Enable Ollama for assessment.",
            "counter_pmids": [c["pmid"] for c in counter]}
        assessment = _safe_assessment(assessment, counter)
        assessment["verdict"] = _coverage_verdict(assessment["verdict"], total, len(counter))
        print(f"  {drug[:44]:44s} hits={total:3d} -> {assessment['verdict']}")
        results.append({
            "id": h["id"], "drug": drug, "search_term": terms[0],
            "search_terms": terms,
            "disconfirming_hits": total, "counter_papers_examined": len(counter),
            "verdict": assessment["verdict"], "summary": assessment["summary"],
            "counter_pmids": assessment["counter_pmids"],
        })

    payload = {
        "generated_at": datetime.now().isoformat(),
        "model": MODEL if have_llm else None,
        "method": ("Adversarial: for each top hypothesis, search PubMed with "
                   "disconfirming terms, examine up to five relevance-ranked abstracts, "
                   "then ask a skeptical reviewer if the sampled evidence challenges "
                   "the claim. Unexamined hits cannot clear a hypothesis."),
        "results": results,
    }
    replace_json(OUT_JSON, payload)

    lines = ["# Falsification Report", "",
             f"_Generated {datetime.now().strftime('%Y-%m-%d')}. An adversarial pass that "
             "actively searched for evidence AGAINST each top hypothesis._", "",
             "| Drug | Disconfirming hits | Verdict | Summary |",
             "|------|--------------------|---------|---------|"]
    for r in results:
        lines.append(f"| {r['drug'][:38]} | {r['disconfirming_hits']} | "
                     f"{r.get('verdict','')} | {str(r.get('summary',''))[:90]} |")
    lines += ["", "*Verdict: challenged = strong counter-evidence; weakened = partial; "
              "survives = examined counter-evidence didn't undermine it; "
              "sample_limited = too many hits remained unexamined to clear the hypothesis.*",
              "*AI-assisted, educational. Not medical advice.*"]
    OUT_MD.write_text("\n".join(lines))

    print(f"\nWrote {OUT_JSON.name} + {OUT_MD.name}")


if __name__ == "__main__":
    run()
