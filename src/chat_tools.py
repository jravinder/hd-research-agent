"""Tools available to the agentic Gemma 4 chatbot.

Each tool has:
  - A Python implementation that reads from the shipped data/*.json files.
  - A function declaration in the shared shape consumed by `llm.ask_with_tools`:
        {"name", "description", "parameters": {type: object, properties, required}}

The same module is importable from:
  - api/chat.py    (Vercel serverless chatbot)
  - notebooks/*    (the Kaggle notebook)
  - src/agents/*   (future: agents that need on-demand data lookups)

Keep this module pure-Python with zero external state — the only inputs are the
JSON files in data/. That's what makes it portable to Kaggle and serverless.
"""

from __future__ import annotations

import hashlib
import json
import calendar
import os
import re
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

try:
    from .hd_relevance import is_hd_paper
except ImportError:
    from hd_relevance import is_hd_paper


# Repo root is the parent of src/ — work whether imported from src/, api/, notebooks/.
REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"


# -------- Data loaders (cached on first read) ----------------------------- #

_CACHE: dict[str, Any] = {}


def _load(name: str) -> Any:
    if name not in _CACHE:
        path = DATA_DIR / name
        if path.exists():
            with open(path) as f:
                _CACHE[name] = json.load(f)
        else:
            _CACHE[name] = {}
    return _CACHE[name]


# -------- Tool: search_papers --------------------------------------------- #

UPSTASH_URL = os.environ.get("UPSTASH_VECTOR_URL", "")
UPSTASH_TOKEN = os.environ.get("UPSTASH_VECTOR_TOKEN", "")
# Calibrate against live queries; the hosted query embedding may differ.
VECTOR_MIN_SCORE = float(os.environ.get("HD_VECTOR_MIN_SCORE", "0.79"))

_STOP = {"the","a","an","is","are","was","were","in","on","at","to","for","of",
         "and","or","with","that","this","what","how","why","can","do","does"}


def _evidence_excerpt(text: str, terms: set[str], limit: int = 600) -> str:
    positions = [text.lower().find(t) for t in terms if t in text.lower()]
    first = min(positions, default=0)
    start = max(0, first - 100) if first >= limit else 0
    return ("..." if start else "") + text[start:start + limit - (3 if start else 0)]


def _normalized_pmid(value: Any) -> str:
    text = str(value or "").strip()
    return str(int(text)) if re.fullmatch(r"[0-9]+", text) else text


def _paper_provenance(chunk: dict, paper: dict, corpus_paper: dict) -> dict:
    pmid = _normalized_pmid(chunk.get("pmid"))
    section = (chunk.get("section") or "").strip()
    pmcid = str(chunk.get("pmcid") or paper.get("pmcid") or "").strip()
    kind = "abstract" if section.lower() == "abstract" else "full_text" if section else "unknown"
    # Where the text we quote actually came from. Some papers have a PMC id but
    # NCBI will not serve the body, and Europe PMC does: linking those to PMC
    # sends a reader to a page that does not hold the words we quoted.
    text_source = str(chunk.get("text_source") or paper.get("text_source") or "").strip()
    if kind == "full_text" and re.fullmatch(r"PMC[0-9]+", pmcid):
        url = (f"https://europepmc.org/article/PMC/{pmcid}"
               if text_source == "europepmc"
               else f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/")
    elif re.fullmatch(r"[0-9]+", pmid):
        url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
    else:
        url = ""
    return {"pmid": pmid,
            "title": (chunk.get("title") or paper.get("title") or corpus_paper.get("title") or "")[:160],
            "section": section, "pmcid": pmcid, "source_kind": kind, "source_url": url}


_KB_HASH_CACHE: tuple[str, int, int, str] | None = None


def _kb_build_id(kb_path: Path) -> str:
    """Cache the knowledge_base.json SHA-256 by (path, mtime_ns, size)."""
    global _KB_HASH_CACHE
    st = kb_path.stat()
    key = (str(kb_path), st.st_mtime_ns, st.st_size)
    if _KB_HASH_CACHE and _KB_HASH_CACHE[:3] == key:
        return _KB_HASH_CACHE[3]
    digest = hashlib.sha256(kb_path.read_bytes()).hexdigest()
    _KB_HASH_CACHE = (*key, digest)
    return digest


def _upstash_search(query: str, top_k: int = 8) -> list[dict]:
    if not (UPSTASH_URL and UPSTASH_TOKEN):
        return []
    try:
        kb_path = DATA_DIR / "knowledge_base.json"
        if not kb_path.exists():
            return []
        kb_build_id = _kb_build_id(kb_path)
        # Filter before Upstash applies topK. Otherwise old vectors from a
        # previous KB build can occupy every result slot and hide current work.
        payload = json.dumps({"data": query, "topK": top_k, "includeMetadata": True,
                              "filter": f"kb_build_id = '{kb_build_id}'"}).encode()
        req = urllib.request.Request(
            f"{UPSTASH_URL}/query-data", data=payload,
            headers={"Authorization": f"Bearer {UPSTASH_TOKEN}",
                     "Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            # Upstash scores run 0 to 1, so an unrelated text still scores about
            # 0.62-0.73 (measured with nomic-embed-text, 24 Nov 2026). Drop weak or
            # unscored hits so keyword search takes over (Codex r20 #3).
            data["result"] = [r for r in data.get("result", [])
                              if isinstance(r.get("score"), (int, float))
                              and r["score"] >= VECTOR_MIN_SCORE]
            corpus = {_normalized_pmid(k): v for k, v in (_load("corpus.json").get("papers") or {}).items()}
            return [{
                **_paper_provenance(r.get("metadata") or {}, {},
                    corpus.get(_normalized_pmid((r.get("metadata") or {}).get("pmid")), {})),
                "text": (r.get("metadata", {}).get("text", "") or "")[:600],
                "score": r.get("score"), "score_kind": "semantic_similarity",
            } for r in data.get("result", [])
               if (r.get("metadata") or {}).get("kb_build_id") == kb_build_id]
    except Exception:
        return []


def _keyword_search(query: str, top_k: int = 8) -> list[dict]:
    """Search saved passages plus corpus abstracts; scores count keyword overlap."""
    corpus = {_normalized_pmid(k): v for k, v in (_load("corpus.json").get("papers") or {}).items()
              if is_hd_paper(v.get("title"), v.get("abstract"))}
    kb = _load("knowledge_base.json")
    papers = {_normalized_pmid(k): v for k, v in (kb.get("papers") or {}).items()}
    terms = set(re.findall(r"\w+", query.lower())) - _STOP
    # A term must start a word: "HD" does not match "ADHD", but
    # "aggregate" still matches "aggregates".
    patterns = [re.compile(r"\b" + re.escape(t)) for t in terms]
    scored: list[tuple[int, dict]] = []
    seen = set()
    chunks = list(kb.get("chunks") or [])
    chunks.extend({"pmid": pmid, "title": p.get("title"), "section": "abstract",
                   "text": p.get("abstract"), "pmcid": p.get("pmcid")}
                  for pmid, p in corpus.items())
    for chunk in chunks:
        if not isinstance(chunk, dict):
            continue
        pmid = _normalized_pmid(chunk.get("pmid"))
        text = " ".join(unicodedata.normalize("NFKC", chunk.get("text") or "").split())
        if not text or (pmid, text) in seen:
            continue
        seen.add((pmid, text))
        provenance = _paper_provenance(chunk, papers.get(pmid) or {}, corpus.get(pmid) or {})
        blob = f"{provenance['title']} {provenance['section']} {text}".lower()
        score = sum(1 for pattern in patterns if pattern.search(blob))
        if score:
            scored.append((score, {
                **provenance,
                "text": _evidence_excerpt(text, terms), "score": score, "score_kind": "keyword_overlap",
            }))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [c for _, c in scored[:top_k]]


def search_papers(query: str, top_k: int = 8) -> dict:
    """Semantic-first, keyword-fallback search over the HD research corpus."""
    try:
        k = max(1, min(20, int(top_k)))
    except (TypeError, ValueError):
        k = 8
    results = _upstash_search(query, top_k=k) or _keyword_search(query, top_k=k)
    return {"query": query, "results": results, "count": len(results)}


# -------- Tool: get_clinical_trials --------------------------------------- #

def get_clinical_trials(status: str = "", limit: int = 8) -> dict:
    """Return HD trials from data/data.json. Filter by status if provided
    (one of: recruiting, active). Case-insensitive. Completed trials are not cached."""
    try:
        cap = max(1, min(50, int(limit)))
    except (TypeError, ValueError):
        cap = 8
    data = _load("data.json")
    trials = data.get("trials") or []
    s = (status or "").strip().lower()
    if s == "completed":
        return {"status_filter": status, "count": None, "trials": [],
                "unavailable": True,
                "reason": "Completed studies are not in the active-trial cache."}
    # Map fuzzy user inputs to ClinicalTrials.gov status tokens.
    STATUS_GROUPS = {
        "recruiting":  {"recruiting"},
        "active":      {"recruiting", "active_not_recruiting", "enrolling_by_invitation"},
        "completed":   {"completed"},
        "open":        {"recruiting", "enrolling_by_invitation"},
    }
    if s:
        targets = STATUS_GROUPS.get(s, {s})
        trials = [t for t in trials
                  if (t.get("status", "") or "").lower() in targets]
    out = [{
        "nct_id": t.get("nct_id", ""),
        "title": t.get("title", ""),
        "status": t.get("status", ""),
        "phase": t.get("phase", ""),
        "sponsor": t.get("sponsor", ""),
        "intervention": t.get("intervention", ""),
        "enrollment": t.get("enrollment", ""),
    } for t in trials[:cap]]
    stats = data.get("stats", {}) or {}
    return {"status_filter": status, "count": len(trials), "trials": out,
            "summary_stats": stats}


# -------- Tool: check_drug_trials ----------------------------------------- #

def check_drug_trials(drug: str) -> dict:
    """Is a specific drug actually being studied in Huntington's Disease?

    Reads data/clinical_validation.json — a cross-reference of the project's
    tracked drug hypotheses against ClinicalTrials.gov. Lets the chatbot answer
    'is metformin in an HD trial?' with a real verdict + NCT links instead of
    just pointing users at ClinicalTrials.gov.
    """
    q = " ".join((drug or "").split()).casefold()
    if not q:
        return {"error": "no drug provided"}
    validation = _load("clinical_validation.json") or {}
    results = (validation.get("results") or {}) if isinstance(validation, dict) else {}

    VERDICT_TEXT = {
        "in_hd_trials": "Yes — studied in one or more real Huntington's Disease trials.",
        "drug_in_other_trials": "Registered in trials for other conditions in our data. Results and safety are not established here.",
        "no_trials_found": "No clinical trials found for this drug in our cross-reference.",
        "not_verified": "No matching intervention has been verified in ClinicalTrials.gov for this hypothesis.",
    }

    matches = []
    for hid, r in results.items():
        label = " ".join((r.get("drug", "") or "").split()).casefold()
        terms = {" ".join(t.split()).casefold() for t in (r.get("search_terms") or [])}
        # "Nicotinamide Riboside (NR) / NMN" also names "nmn" and "nr". Each part
        # must match whole, so "metformin plus aspirin" does not match "metformin".
        parts = {" ".join(x.split()) for x in re.split(r"[/(),]", label)} - {""}
        if q == label or q in terms or q in parts:
            matches.append({
                "hypothesis_id": hid,
                "drug": r.get("drug", ""),
                "verdict": r.get("verdict", ""),
                "verdict_plain": VERDICT_TEXT.get(r.get("verdict", ""), ""),
                "hd_trial_count": r.get("hd_trial_count", 0),
                "hd_trials": r.get("trials", [])[:3],
            })

    return {
        "query": drug,
        "validated_at": validation.get("validated_at", ""),
        "source": validation.get("source", "ClinicalTrials.gov cross-reference"),
        "matches": matches,
        "note": ("Cross-reference covers the project's tracked drug hypotheses. "
                 "If a drug isn't listed, it isn't in our tracked set — "
                 "ClinicalTrials.gov is the authoritative source."),
    }


# -------- Tool: get_target_info ------------------------------------------- #

def get_target_info(gene: str) -> dict:
    """Look up an HD target (gene/protein symbol) in the ranked targets table."""
    rankings = _load("target_rankings.json")
    targets = rankings.get("targets") or []
    g = (gene or "").strip().casefold()
    # These older labels name the same curated target. Avoid partial matches:
    # a short query such as "H" is not evidence of a target match.
    aliases = {"htt": {"htt gene", "huntingtin protein (htt)", "huntington gene (htt)"}}
    names = {g} | aliases.get(g, set()) if g else set()
    hits = [t for t in targets if
            (t.get("symbol", "") or "").strip().casefold() in names or
            (t.get("full_name", "") or "").strip().casefold() in names]
    result = {"query": gene, "matches": hits[:5],
              "total_targets_ranked": len(targets)}
    if not hits:
        # The ranked table only covers genes named in the latest analysed
        # papers, so most real HD targets (MSH3, FAN1, PDE10A) are absent from
        # it while the hypothesis tracker holds sourced entries for them.
        # Returning those keeps a target question grounded instead of empty.
        tracked = _tracked_target_hypotheses(g)
        if tracked:
            result["matches_from_hypotheses"] = tracked
            result["note"] = ("Not in the ranked targets table, which covers only the "
                              "genes named in the most recently analysed papers. These are "
                              "the project's tracked, unvalidated hypotheses for this target.")
    return result


def _tracked_target_hypotheses(gene: str, limit: int = 5) -> list[dict]:
    """Sourced hypotheses whose target or drug names this gene, highest score first."""
    if not gene:
        return []
    pattern = re.compile(r"(?<![A-Za-z0-9])" + re.escape(gene) + r"(?![A-Za-z0-9])",
                         re.IGNORECASE)
    tracker = _load("hypotheses_tracker.json") or {}
    rows = []
    for h in (tracker.get("hypotheses") or []):
        if not isinstance(h, dict):
            continue
        haystack = " ".join(str(h.get(field) or "") for field in ("target", "drug"))
        if not pattern.search(haystack):
            continue
        scores = [s for s in (h.get("scores") or [])
                  if isinstance(s, (int, float)) and not isinstance(s, bool)]
        rows.append({
            "hypothesis_id": h.get("id", ""),
            "drug": str(h.get("drug") or "")[:160],
            "target": str(h.get("target") or "")[:200],
            "status": h.get("status", ""),
            "score": scores[-1] if scores else None,
            "rationale": str(h.get("rationale") or "")[:600],
            "evidence_for": [_evidence_line(e) for e in (h.get("evidence_for") or [])[:3]],
            "evidence_against": [_evidence_line(e) for e in (h.get("evidence_against") or [])[:3]],
            "source": str(h.get("source") or "")[:120],
        })
    rows.sort(key=lambda r: (r["score"] if isinstance(r["score"], (int, float)) else -1), reverse=True)
    return rows[:limit]


def _evidence_line(entry: Any) -> str:
    if isinstance(entry, dict):
        finding = str(entry.get("finding") or entry.get("text") or "")
        pmid = str(entry.get("pmid") or "")
        return f"{finding} [{pmid}]"[:400] if pmid else finding[:400]
    return str(entry or "")[:400]


# -------- Tool: get_experiment_findings ----------------------------------- #

def load_publications(root: Path) -> list[dict]:
    """Resolve the shared registry for both package and standalone imports."""
    try:
        from .publications import load_publications as loader
    except ImportError:
        from publications import load_publications as loader
    return loader(root=root)


def _publication_file(relative: str) -> Path:
    if _artifact_path(relative) is None:
        raise ValueError("Invalid publication artifact path")
    path = (REPO_ROOT / relative).resolve()
    if not path.is_relative_to(REPO_ROOT.resolve()):
        raise ValueError("Publication source must be inside the repository")
    return path


def _artifact_path(value: Any) -> str | None:
    if not isinstance(value, str) or len(value) > 200:
        return None
    return value if re.fullmatch(r"(?:data/[A-Za-z0-9_-]+\.(?:json|md)|experiment-[0-9]+\.html)", value) else None


def _saved_text(value: Any, budget: int) -> str:
    """Clip saved prose by its ASCII-escaped JSON size, including an ellipsis."""
    if not isinstance(value, str):
        return ""
    used = 0
    for index, char in enumerate(value):
        used += len(json.dumps(char)) - 2
        if used > budget - 3:
            return value[:index] + "..."
    return value


def _compact_publication(pub: dict) -> dict:
    compact = {key: pub.get(key) for key in
               ("id", "title", "run_state", "summary", "limitations", "report", "results", "page")}
    for key, limit in (("title", 160), ("summary", 400)):
        compact[key] = _saved_text(compact.get(key), limit)
    compact["id"] = _saved_text(compact.get("id"), 64)
    compact["run_state"] = _saved_text(compact.get("run_state"), 24)
    for key in ("report", "results", "page"):
        compact[key] = _artifact_path(compact.get(key))
    limits = pub.get("limitations") or []
    compact["limitations"] = [_saved_text(value, 240) for value in limits[:6]]
    if len(limits) > 6:
        compact["limitations"].append("Additional limitations in the report.")
    return compact


def _compact_saved_row(row: dict) -> dict:
    """Only expose citation fields and short, useful saved evidence, not arbitrary payloads."""
    budgets = {"experiment_id": 64, "id": 64, "pmid": 32, "source_kind": 40,
               "validation_status": 48, "field": 48, "drug": 120, "hd_target": 120,
               "target": 120, "rationale": 240, "caveats": 120, "summary": 280,
               "status": 48, "score_kind": 48}
    out = {key: _saved_text(row[key], budget) for key, budget in budgets.items() if key in row}
    if "source_path" in row:
        out["source_path"] = _artifact_path(row["source_path"])
    if "score" in row:
        score = row["score"]
        out["score"] = score if isinstance(score, (int, float)) and abs(score) < 1e9 else _saved_text(score, 32)
    for key in ("evidence_for", "evidence_against", "dates", "scores"):
        if isinstance(row.get(key), list):
            out[key] = [({"pmid": _saved_text(v.get("pmid"), 12),
                          "finding": _saved_text(v.get("finding"), 100)}
                         if isinstance(v, dict) else _saved_text(v, 100) if isinstance(v, str) else v)
                        for v in row[key][:2] if isinstance(v, (str, int, float, dict))]
    return out


# -------- Tool: get_drug_hypotheses --------------------------------------- #

# How a score is read on the drug ideas page, so the model can explain the
# scale rather than invent one. Scores come from the overnight scoring loop:
# a model scores each repurposing idea against the HD literature it retrieved,
# and the newest score in the list is the current one.
HYPOTHESIS_SCALE = {
    "scale": "0 to 100, scored by the research loop against retrieved HD literature",
    "bands": {"85 and above": "strongest mechanistic case in this set",
              "70 to 84": "plausible, needs more evidence",
              "below 70": "weak or speculative"},
    "caveat": ("Scores are AI-generated and unvalidated. A high score means the written "
               "rationale held up against the literature the loop retrieved, not that the "
               "drug works in Huntington's disease."),
}


def get_drug_hypotheses(query: str = "", n: int = 5, min_score: int = 0,
                        status: str = "") -> dict:
    """Return the project's scored drug repurposing ideas, highest score first.

    Reads data/hypotheses_tracker.json, which the repurposing scanner and the
    overnight loop write and hypotheses.html is built from.
    """
    n = max(1, min(20, int(n or 5)))
    try:
        min_score = max(0, min(100, int(min_score or 0)))
    except (TypeError, ValueError):
        min_score = 0
    data = _load("hypotheses_tracker.json") or {}
    rows = data.get("hypotheses") or []
    terms = set(re.findall(r"\w+", (query or "").lower())) - _STOP
    wanted_status = (status or "").strip().lower()

    out = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        scores = [s for s in (row.get("scores") or []) if isinstance(s, (int, float))]
        score = int(scores[-1]) if scores else 0
        if score < min_score:
            continue
        if wanted_status and str(row.get("status", "")).lower() != wanted_status:
            continue
        blob = " ".join(str(row.get(k) or "") for k in ("drug", "target", "rationale")).lower()
        if terms and not any(t in blob for t in terms):
            continue
        out.append({
            "id": str(row.get("id") or ""),
            "drug": str(row.get("drug") or "")[:120],
            "target": str(row.get("target") or "")[:160],
            "score": score,
            "status": str(row.get("status") or ""),
            "rationale": str(row.get("rationale") or "")[:400],
            "evidence_for": len(row.get("evidence_for") or []),
            "evidence_against": len(row.get("evidence_against") or []),
            "source_url": f"hypotheses.html#{row.get('id') or ''}",
        })

    out.sort(key=lambda r: r["score"], reverse=True)
    return {
        "count": len(out[:n]),
        "total_tracked": len([r for r in rows if isinstance(r, dict)]),
        "matched": len(out),
        "last_run": str(data.get("last_run") or ""),
        "scoring": HYPOTHESIS_SCALE,
        "hypotheses": out[:n],
        "note": ("AI-generated, unvalidated repurposing ideas from this project's own "
                 "research loop. Not medical advice."),
    }


def get_experiment_findings(n: int = 5, experiment: str | int = "", query: str = "") -> dict:
    """Retrieve saved, unvalidated experiment outputs, never inferred successes."""
    n = max(0, min(20, int(n)))
    terms = set(re.findall(r"\w+", (query or "").lower())) - _STOP

    def matches(value):
        blob = json.dumps(value, ensure_ascii=False).lower()
        if not terms:
            return True
        return all(t in blob for t in specific) if specific else any(t in blob for t in terms)

    def selected(pub):
        token = "" if experiment in ("", None) else str(experiment).strip().upper()
        # A superseded run is history: return it only when asked for by its exact id.
        if pub.get("superseded_by") and token != str(pub.get("id", "")).upper():
            return False
        return not token or token == str(pub.get("id", "")).upper() or token == str(pub.get("number"))

    publications = [p for p in load_publications(root=REPO_ROOT)
                    if p.get("status") == "published" and selected(p)]

    # Topic words: in at least one experiment but no more than half of them.
    # "huntington", "find" or "results" occur almost everywhere and say nothing
    # about the topic, so only the rarer words must all match (r18 #4).
    def document(pub):
        text = json.dumps(pub, ensure_ascii=False)
        try:
            text += _publication_file(pub["results"]).read_text() if pub.get("results") else ""
        except Exception:
            pass
        return text.lower()

    documents = [document(p) for p in load_publications(root=REPO_ROOT)
                 if p.get("status") == "published"] if terms else []
    filler = {"about", "did", "we", "our", "find", "found", "findings", "results", "show", "tell",
              "me", "any", "there", "experiment", "experiments", "study", "studies", "paper",
              "papers", "research", "data", "say", "said"}
    specific = {t for t in terms - filler if 0 < sum(t in d for d in documents) <= len(documents) // 2}
    hypotheses, findings, errors, experiments = [], [], [], []
    for pub in publications:
        source = pub.get("results")
        base = {"experiment_id": pub["id"], "source_path": _artifact_path(source),
                "source_kind": "experiment_result", "validation_status": "AI-generated, unvalidated"}
        pub_findings, pub_hypotheses, pub_errors = [], [], []

        def finding(summary, **extra):
            if isinstance(summary, str) and summary.strip():
                pub_findings.append({**base, "summary": summary, **extra})

        def error(message, artifact=False):
            # Saved provider errors can contain hosts, paths and credentials.
            safe = ("Source artifact missing or unreadable." if artifact else
                    "Saved analysis timed out." if re.search(r"timed?\s*out|timeout", str(message), re.I)
                    else "Saved analysis failed.")
            for row in pub_errors:
                if row["error"] == safe:
                    row["count"] += 1
                    return
            pub_errors.append({**base, "error": safe, "count": 1})

        result = {}
        if source:
            try:
                result = json.loads(_publication_file(source).read_text())
                if not isinstance(result, dict):
                    raise ValueError("Expected an object in saved results")
            except (OSError, ValueError) as exc:
                error(str(exc), artifact=True)
                result = {}
        if result.get("error"):
            error(result["error"])
        synthesis = result.get("synthesis") or {}
        if not isinstance(synthesis, dict):
            synthesis = {}
        if synthesis.get("error"):
            error(synthesis["error"])
        else:
            for key, value in synthesis.items():
                if key in ("top_findings", "key_findings", "findings", "new_hypotheses",
                           "novel_hypotheses", "combination_hypotheses") and isinstance(value, list):
                    for item in value:
                        if isinstance(item, dict):
                            finding(item.get("hypothesis") or item.get("finding") or item.get("summary"), field=key)
                        else:
                            finding(item, field=key)
                elif key.endswith("_verdict") or key in ("summary", "conclusion"):
                    finding(value, field=key)
        saved_hypotheses = result.get("hypotheses")
        saved_hypotheses = list(saved_hypotheses) if isinstance(saved_hypotheses, list) else []
        if not synthesis.get("error") and isinstance(synthesis.get("hypotheses"), list):
            saved_hypotheses.extend(synthesis["hypotheses"])
        for h in saved_hypotheses:
            if not isinstance(h, dict):
                continue
            pub_hypotheses.append({**base, "drug": h.get("drug", ""),
                "hd_target": h.get("hd_target") or h.get("target", ""),
                "score": h.get("score", ""), "score_kind": "saved_model_score_not_confidence",
                "rationale": h.get("rationale", ""), "caveats": h.get("caveats", "")})
        analyses = result.get("analyses")
        if not isinstance(analyses, list):
            analyses = result.get("papers_analyzed")
        for item in analyses if isinstance(analyses, list) else []:
            if not isinstance(item, dict):
                continue
            analysis = item.get("analysis", item)
            if not isinstance(analysis, dict):
                continue
            if analysis.get("error"):
                error(analysis["error"])
                continue
            paper = item.get("paper") or item
            finding(analysis.get("main_finding") or analysis.get("key_finding") or analysis.get("finding"),
                    pmid=_normalized_pmid(paper.get("pmid")))
        if not source and pub.get("report"):
            base.update(source_path=_artifact_path(pub["report"]), source_kind="experiment_report")
            try:
                report = _publication_file(pub["report"]).read_text()
                for paragraph in re.split(r"\n\s*\n", report):
                    if matches(paragraph):
                        finding(_evidence_excerpt(paragraph, terms, limit=1600))
            except (OSError, ValueError) as exc:
                error(str(exc), artifact=True)
        # Match before limiting, including publication metadata for topic queries.
        metadata_match = matches({k: pub.get(k) for k in ("title", "question", "summary", "method")})
        hits = [x for x in pub_findings if metadata_match or matches(x)]
        hyp_hits = [x for x in pub_hypotheses if metadata_match or matches(x)]
        if experiment not in ("", None) or metadata_match or hits or hyp_hits or any(matches(e) for e in pub_errors):
            experiments.append(pub)
            findings.extend(hits)
            hypotheses.extend(hyp_hits)
            errors.extend(pub_errors)
    # Reserve room for evidence as well as metadata inside the API's 6,000-character cap.
    matched = len(experiments)
    total_findings, total_hypotheses = len(findings), len(hypotheses)
    compact = []
    for pub in experiments:
        candidate = _compact_publication(pub)
        if len(compact) >= max(1 if experiment not in ("", None) else 0, n):
            break
        if len(json.dumps(compact + [candidate], separators=(",", ":"))) > 2600:
            break
        compact.append(candidate)
    included = {p["id"] for p in compact}
    findings = [f for f in findings if f["experiment_id"] in included]
    hypotheses = [h for h in hypotheses if h["experiment_id"] in included]
    error_count = sum(e["count"] for e in errors)
    errors = [e for e in errors if e["experiment_id"] in included]
    bounded_errors = []
    for row in errors:
        if len(json.dumps(bounded_errors + [row], separators=(",", ":"))) > 800:
            break
        bounded_errors.append(row)
    tracked = [h for h in (_load("hypotheses_tracker.json").get("hypotheses") or []) if matches(h)]
    if experiment not in ("", None):
        # Tracker rows without an explicit experiment association cannot be attributed.
        ids = {p["id"] for p in publications}
        tracked = [h for h in tracked if h.get("experiment_id") in ids]
    response = {"experiments": compact,
            "disclaimer": "AI-generated, unvalidated. Not medical advice.",
            "errors": bounded_errors, "error_count": error_count,
            "omitted_error_count": error_count - sum(e["count"] for e in bounded_errors),
            "matched_experiments": matched, "omitted_experiments": matched - len(compact),
            "omitted_findings": total_findings, "omitted_hypotheses": total_hypotheses,
            "omitted_tracked_hypotheses": len(tracked),
            "experiment_findings": [], "top_experiment_hypotheses": [], "tracked_hypotheses": []}
    if terms:
        hypotheses.sort(key=lambda h: not matches(h.get("drug", "")))
        tracked.sort(key=lambda h: not matches(h.get("drug", "")))
    # Round-robin avoids letting long paper excerpts crowd out all drug hypotheses.
    # Check the complete JSON after every append; counters already reserve their space.
    groups = [("top_experiment_hypotheses", "omitted_hypotheses", hypotheses),
              ("experiment_findings", "omitted_findings", findings),
              ("tracked_hypotheses", "omitted_tracked_hypotheses", tracked)]
    for index in range(n):
        for key, omitted, rows in groups:
            if index >= len(rows):
                continue
            response[key].append(_compact_saved_row(rows[index]))
            response[omitted] -= 1
            if len(json.dumps(response, separators=(",", ":"))) > 5800:
                response[key].pop()
                response[omitted] += 1
    return response


# -------- Tool: get_latest_papers ----------------------------------------- #

def get_latest_papers(days: int = 30, limit: int = 8) -> dict:
    """Return papers whose recorded publication date overlaps the lookback."""
    corpus = _load("corpus.json")
    papers = corpus.get("papers") or {}
    items = [(k, p) for k, p in papers.items() if is_hd_paper(p.get("title"), p.get("abstract"))]
    days = max(1, min(365, int(days)))
    limit = max(1, min(20, int(limit)))
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    dated = []
    for pmid, p in items:
        d = p.get("pub_date") or p.get("date") or ""
        ts = None
        if d:
            try:
                ts = datetime.fromisoformat(d.replace("Z", "+00:00"))
                if ts.tzinfo is None:
                    ts = ts.replace(tzinfo=timezone.utc)
            except ValueError:
                # PubMed often provides only a publication month, such as "2026 Oct".
                for fmt in ("%Y %b", "%Y %B"):
                    try:
                        month = datetime.strptime(d, fmt)
                        ts = month.replace(day=calendar.monthrange(month.year, month.month)[1],
                                           tzinfo=timezone.utc)
                        break
                    except ValueError:
                        continue
        if ts and ts >= cutoff:
            dated.append((ts, pmid, p))
    dated.sort(key=lambda x: x[0], reverse=True)
    selected = dated[:limit]
    out = [{
        "pmid": pmid,
        "title": p.get("title", "")[:200],
        "abstract_snippet": (p.get("abstract", "") or "")[:300],
        "publication_date": p.get("pub_date") or p.get("date") or "",
    } for _, pmid, p in selected]
    return {"days": days, "count": len(out), "papers": out}


# -------- Tool registry --------------------------------------------------- #

# JSON-schema-style declarations used by both Ollama and AI Studio.
TOOLS: list[dict] = [
    {
        "name": "search_papers",
        "description": (
            "Semantic search over the HD Research Hub's full-text knowledge base "
            "(PubMed papers, including figure-derived findings). Returns matching "
            "chunks with PMID, title, section, and a short text excerpt. Use this "
            "for any research-content question."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Free-text research query."},
                "top_k": {"type": "integer", "description": "Max results (default 8)."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_clinical_trials",
        "description": (
            "Return current Huntington's Disease clinical trials from "
            "ClinicalTrials.gov as cached on the site. Filter by status."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "status": {
                    "type": "string",
                    "description": ("Optional status filter: 'recruiting', "
                                    "'active'. Completed is unavailable from this cache. Empty = all."),
                },
                "limit": {"type": "integer",
                          "description": "Max trials to return (default 8)."},
            },
            "required": [],
        },
    },
    {
        "name": "check_drug_trials",
        "description": (
            "Check whether a SPECIFIC drug is actually being studied in "
            "Huntington's Disease clinical trials. Use this when the user asks "
            "if a named drug (e.g. metformin, lithium, nicotinamide riboside) "
            "is in an HD trial. Returns a real verdict and NCT trial links from "
            "a ClinicalTrials.gov cross-reference of the project's drug hypotheses."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "drug": {"type": "string",
                         "description": "The drug name to check (e.g. 'metformin')."},
            },
            "required": ["drug"],
        },
    },
    {
        "name": "get_target_info",
        "description": (
            "Look up an HD target (gene/protein symbol such as HTT, IL-6, mHTT) "
            "in the project's ranked-target table. Returns score, mentions, "
            "associated compounds. When the gene is not in that table, returns "
            "matches_from_hypotheses: the project's tracked, unvalidated drug "
            "hypotheses for that target, with their evidence for and against."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "gene": {"type": "string",
                         "description": "Gene/protein symbol or partial name."},
            },
            "required": ["gene"],
        },
    },
    {
        "name": "get_experiment_findings",
        "description": (
            "Retrieve saved findings and hypotheses across the site's published experiments. "
            "Filter by experiment ID or research query. Includes report-only studies and "
            "run errors. AI-generated, UNVALIDATED computational ideas, not medical advice."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "n": {"type": "integer", "description": "Number to return (default 5)."},
                "experiment": {"type": "string", "description": "Optional registry experiment ID (e.g. EXP-010) or number."},
                "query": {"type": "string", "description": "Optional research topic or compound to match before limiting results."},
            },
            "required": [],
        },
    },
    {
        "name": "get_drug_hypotheses",
        "description": (
            "Return this project's scored drug repurposing ideas, highest score first, "
            "with the scoring scale and how many pieces of evidence for and against each "
            "one has. Use for questions about which drugs or ideas scored highest, how the "
            "scoring works, or the hypothesis tracker. AI-generated and UNVALIDATED."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Optional drug, target or topic to match."},
                "n": {"type": "integer", "description": "Number to return (default 5, max 20)."},
                "min_score": {"type": "integer", "description": "Optional lowest score to include."},
                "status": {"type": "string", "description": "Optional tracker status, e.g. exploring."},
            },
            "required": [],
        },
    },
    {
        "name": "get_latest_papers",
        "description": (
            "Return the most recently ingested HD research papers from the "
            "corpus. Use for 'what's new' or recency-sensitive questions."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "days": {"type": "integer",
                         "description": "Look-back window in days (default 30)."},
                "limit": {"type": "integer",
                          "description": "Max papers (default 8)."},
            },
            "required": [],
        },
    },
]


_DISPATCH = {
    "search_papers": search_papers,
    "get_clinical_trials": get_clinical_trials,
    "check_drug_trials": check_drug_trials,
    "get_target_info": get_target_info,
    "get_experiment_findings": get_experiment_findings,
    "get_drug_hypotheses": get_drug_hypotheses,
    "get_latest_papers": get_latest_papers,
}


def dispatch(name: str, args: dict | None) -> dict:
    """Execute a tool call by name. Unknown tool → returns an error dict."""
    fn = _DISPATCH.get(name)
    if fn is None:
        return {"error": f"unknown tool: {name}"}
    try:
        return fn(**(args or {}))
    except TypeError:
        # Tolerate extra/wrong kwargs — the model sometimes invents them.
        try:
            params = fn.__code__.co_varnames[:fn.__code__.co_argcount]
            kwargs = {k: v for k, v in (args or {}).items()
                      if k in params}
            return fn(**kwargs)
        except Exception:
            return {"error": f"{name} failed"}
    except Exception:
        return {"error": f"{name} failed"}


# -------- Vision guardrail (used by api/chat.py for image uploads) -------- #

GUARDRAIL_PROMPT = (
    "You are a strict gatekeeper. Look at the image and classify it as exactly one of:\n"
    "  PERSONAL_MEDICAL — a personal medical image: MRI, CT, X-ray, ultrasound, "
    "EEG/EKG trace, genetic test report, dermatology photo, photograph of a person.\n"
    "  RESEARCH_FIGURE — a chart, plot, graph, table, schematic, molecular structure, "
    "western blot, micrograph, or other scientific figure from a paper.\n"
    "  OTHER — anything else.\n"
    "Reply with one token only: PERSONAL_MEDICAL, RESEARCH_FIGURE, or OTHER."
)


def classify_uploaded_image(image: Any) -> str:
    """Classify an image; propagate failed calls so the HTTP gate fails closed."""
    try:
        from src.llm import ask_vision  # local import to avoid cycles
    except ImportError:
        from llm import ask_vision  # type: ignore
    raw = ask_vision(GUARDRAIL_PROMPT, [image], temperature=0.0)
    raw = (raw or "").strip().upper()
    # Fail closed (agy r4 #2): any mention of PERSONAL_MEDICAL wins, and a
    # research figure needs a reply that is exactly that label, so "not a
    # RESEARCH_FIGURE, this is an MRI" cannot pass as a figure.
    if "PERSONAL_MEDICAL" in raw:
        return "PERSONAL_MEDICAL"
    if re.findall(r"[A-Z_]+", raw) in (["RESEARCH_FIGURE"], ["LABEL", "RESEARCH_FIGURE"]):
        return "RESEARCH_FIGURE"
    return "OTHER"
