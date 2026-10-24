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

import json
import hashlib
import os
import re
import unicodedata
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any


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


def _exact_pmid_query(query: str) -> str | None:
    match = re.fullmatch(r"(?:PMID(?:\s*:\s*|\s+))?([0-9]{1,9})", query.strip(), re.IGNORECASE)
    if not match or int(match[1]) == 0:
        return None
    return _normalized_pmid(match[1])


def _passage_hash(text: str) -> str:
    normalized = " ".join(unicodedata.normalize("NFKC", text).split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def _publication_metadata(paper: dict) -> dict:
    raw = paper.get("pub_date") or paper.get("date") or ""
    interval = _publication_interval(raw)
    return {"publication_date": raw, "date_precision": interval[2] if interval else "unknown"}


def _paper_provenance(chunk: dict, paper: dict, corpus_paper: dict) -> dict:
    pmid = _normalized_pmid(chunk.get("pmid"))
    section = (chunk.get("section") or "").strip()
    pmcid = str(chunk.get("pmcid") or paper.get("pmcid") or "").strip()
    kind = "abstract" if section.lower() == "abstract" else "full_text" if section else "unknown"
    url = (f"https://pmc.ncbi.nlm.nih.gov/articles/{pmcid}/"
           if kind == "full_text" and re.fullmatch(r"PMC[0-9]+", pmcid)
           else f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if re.fullmatch(r"[0-9]+", pmid) else "")
    return {"pmid": pmid,
            "title": (chunk.get("title") or paper.get("title") or corpus_paper.get("title") or "")[:160],
            "section": section, "pmcid": pmcid, "source_kind": kind, "source_url": url,
            **_publication_metadata(next((p for p in (corpus_paper, paper, chunk)
                                          if p.get("pub_date") or p.get("date")), {}))}


def _upstash_search(query: str, top_k: int = 8) -> list[dict]:
    if not (UPSTASH_URL and UPSTASH_TOKEN):
        return []
    try:
        payload = json.dumps({"data": query, "topK": top_k, "includeMetadata": True}).encode()
        req = urllib.request.Request(
            f"{UPSTASH_URL}/query-data", data=payload,
            headers={"Authorization": f"Bearer {UPSTASH_TOKEN}",
                     "Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            corpus = {_normalized_pmid(k): v for k, v in (_load("corpus.json").get("papers") or {}).items()}
            return [{
                **_paper_provenance(r.get("metadata") or {}, {},
                    corpus.get(_normalized_pmid((r.get("metadata") or {}).get("pmid")), {})),
                "text": (r.get("metadata", {}).get("text", "") or "")[:600],
                "_passage_hash": _passage_hash((r.get("metadata") or {}).get("text") or ""),
                "score": r.get("score"), "score_kind": "semantic_similarity",
                "retrieval_source": "semantic_index", "index_updated_at": "unknown",
            } for r in data.get("result", [])]
    except Exception:
        return []


def _keyword_search(query: str, top_k: int = 8, corpus_only: bool = False) -> list[dict]:
    """Search saved passages plus corpus abstracts; scores count keyword overlap."""
    exact_pmid = _exact_pmid_query(query)
    corpus = {_normalized_pmid(k): v for k, v in (_load("corpus.json").get("papers") or {}).items()}
    kb = {} if corpus_only else _load("knowledge_base.json")
    papers = {_normalized_pmid(k): v for k, v in (kb.get("papers") or {}).items()}
    terms = set(re.findall(r"\w+", query.lower())) - _STOP
    scored: list[tuple[int, dict]] = []
    seen = set()
    chunks = [dict(c, retrieval_source="knowledge_base.json")
              for c in (kb.get("chunks") or []) if isinstance(c, dict)]
    chunks.extend({"pmid": pmid, "title": p.get("title"), "section": "abstract",
                   "text": p.get("abstract"), "pmcid": p.get("pmcid"), "retrieval_source": "corpus.json"}
                  for pmid, p in corpus.items())
    for chunk in chunks:
        if not isinstance(chunk, dict):
            continue
        pmid = _normalized_pmid(chunk.get("pmid"))
        if exact_pmid and pmid != exact_pmid:
            continue
        text = " ".join(unicodedata.normalize("NFKC", chunk.get("text") or "").split())
        if not text or (pmid, text) in seen:
            continue
        seen.add((pmid, text))
        provenance = _paper_provenance(chunk, papers.get(pmid) or {}, corpus.get(pmid) or {})
        blob = f"{provenance['title']} {provenance['section']} {text}".lower()
        score = 1 if exact_pmid else sum(1 for t in terms if t in blob)
        if score:
            scored.append((score, {
                **provenance,
                "text": _evidence_excerpt(text, set() if exact_pmid else terms), "score": score,
                "score_kind": "exact_pmid" if exact_pmid else "keyword_overlap",
                "_passage_hash": _passage_hash(text),
                "retrieval_source": chunk["retrieval_source"],
            }))
    def rank(item):
        interval = _publication_interval(item[1].get("publication_date")) if corpus_only else None
        return item[0], interval[0] if interval else datetime.min.replace(tzinfo=timezone.utc)
    scored.sort(key=rank, reverse=True)
    return [c for _, c in scored[:top_k]]


def _retrieval_key(row):
    if not isinstance(row, dict) or not isinstance(row.get("text"), str):
        return None
    pmid = _normalized_pmid(row.get("pmid"))
    if not row["text"].strip() or not re.fullmatch(r"[1-9][0-9]*", pmid):
        return None
    return pmid, row.get("_passage_hash") or _passage_hash(row["text"])


def search_papers(query: str, top_k: int = 8) -> dict:
    """Fuse ranked local and semantic passages without comparing unlike scores."""
    query = query.strip()
    top_k = max(1, min(20, int(top_k)))
    if not query:
        return {"query": query, "results": [], "count": 0}
    candidates = top_k * 2
    exact_pmid = _exact_pmid_query(query)
    ranked = {}
    unavailable = []
    corpus_rows = []
    corpus_last_run = ""
    try:
        corpus_last_run = _load("corpus.json").get("last_run", "")
        corpus_rows = _keyword_search(query, top_k=candidates, corpus_only=True)
    except (OSError, ValueError, TypeError, AttributeError):
        unavailable.append("corpus")
    corpus_key = next((key for row in corpus_rows if (key := _retrieval_key(row))), None)
    # Local-first insertion resolves equal fused ranks deterministically. Local
    # metadata wins on duplicate passages; remote scores never imply confidence.
    for method, retrieve in (
        ("keyword", _keyword_search),
        ("semantic", _upstash_search),
    ):
        # An identifier-only request is a local lookup, not a similarity query.
        if exact_pmid and method == "semantic":
            continue
        try:
            rows = retrieve(query, top_k=candidates)
        except (OSError, ValueError, TypeError, AttributeError):
            unavailable.append(method)
            rows = []
        if method == "keyword":
            # Admit corpus candidates missed by the mixed list's cap. They share
            # the keyword vote; reservation is a selection policy, not a third retriever.
            rows = rows + corpus_rows
        seen = set()
        for row in rows:
            key = _retrieval_key(row)
            if key is None:
                continue
            pmid = key[0]
            text = " ".join(unicodedata.normalize("NFKC", row["text"]).split())
            if key in seen:
                continue
            seen.add(key)
            if key not in ranked:
                ranked[key] = {**{k: v for k, v in row.items() if k != "_passage_hash"},
                               "pmid": pmid, "text": text,
                               "rank_score": 0.0, "rank_method": "reciprocal_rank_fusion",
                               "retrieval_methods": []}
            ranked[key]["rank_score"] += 1.0 / (60 + len(seen))
            ranked[key]["retrieval_methods"].append(method)
    selected = sorted(ranked, key=lambda key: ranked[key]["rank_score"], reverse=True)[:top_k]
    if top_k >= 2 and corpus_key in ranked and corpus_key not in selected:
        selected = selected[:top_k - 1] + [corpus_key]
    results = [ranked[key] for key in selected]
    return {"query": query, "corpus_last_run": corpus_last_run,
            "unavailable_retrievers": unavailable,
            "selection_policy": "rrf_with_corpus_reservation",
            "ranking_note": "Combined local keyword and semantic ranks. Ranking scores are "
                            "retrieval heuristics, not scientific confidence or evidence validation. "
                            "Raw semantic and keyword scores are not comparable. For limits of two or more, "
                            "one slot is reserved for the best corpus match (publication date breaks relevance ties), "
                            "without an extra ranking vote. Corpus refresh time is not publication time; "
                            "semantic index freshness is unknown.",
            "results": results, "count": len(results)}


# -------- Tool: get_clinical_trials --------------------------------------- #

def get_clinical_trials(status: str = "", limit: int = 8) -> dict:
    """Return HD trials from data/data.json. Filter by status if provided
    (one of: recruiting, active, completed). Case-insensitive."""
    data = _load("data.json")
    trials = data.get("trials") or []
    s = (status or "").strip().lower()
    # Map fuzzy user inputs to ClinicalTrials.gov status tokens.
    STATUS_GROUPS = {
        "recruiting":  {"recruiting"},
        "active":      {"active_not_recruiting", "enrolling_by_invitation"},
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
    } for t in trials[:limit]]
    stats = data.get("stats", {}) or {}
    return {"status_filter": status, "count": len(out), "trials": out,
            "summary_stats": stats}


# -------- Tool: check_drug_trials ----------------------------------------- #

def check_drug_trials(drug: str) -> dict:
    """Is a specific drug actually being studied in Huntington's Disease?

    Reads current saved trials and data/clinical_validation.json, a historical cross-reference of the project's
    tracked drug hypotheses against ClinicalTrials.gov. Lets the chatbot answer
    'is metformin in an HD trial?' with a real verdict + NCT links instead of
    just pointing users at ClinicalTrials.gov.
    """
    q = (drug or "").strip().lower()
    if not q:
        return {"error": "no drug provided"}
    validation = _load("clinical_validation.json") or {}
    results = (validation.get("results") or {}) if isinstance(validation, dict) else {}

    VERDICT_TEXT = {
        "in_hd_trials": "Historical cross-reference recorded one or more HD trials; see its evidence date.",
        "drug_in_other_trials": "Historical cross-reference found other-condition trials, but no HD trial in its searched set. This does not establish safety.",
        "no_trials_found": "No trials were found in the historical searched set at its evidence date; current absence is not established.",
    }

    matches = []
    for hid, r in results.items():
        label = (r.get("drug", "") or "").lower()
        terms = [t.lower() for t in (r.get("search_terms") or [])]
        if q in terms or (not terms and q == label):
            matches.append({
                "hypothesis_id": hid,
                "evidence_source": "clinical_validation.json",
                "evidence_as_of": validation.get("validated_at", ""),
                "drug": r.get("drug", ""),
                "verdict": r.get("verdict", ""),
                "verdict_plain": VERDICT_TEXT.get(r.get("verdict", ""), ""),
                "hd_trial_count": r.get("hd_trial_count", 0),
                "hd_trials": r.get("trials", [])[:3],
            })

    data = _load("data.json") or {}
    source_status = (data.get("source_status") or {}).get("trials") or {}
    # Never relabel retained trial rows with another source's newer global refresh.
    as_of = source_status.get("last_updated", "")
    pattern = re.compile(r"(?<!\w)" + re.escape(q) + r"(?!\w)", re.IGNORECASE)
    current, seen = [], set()
    for trial in data.get("trials") or []:
        nct = trial.get("nct_id", "")
        if not re.fullmatch(r"NCT[0-9]{8}", nct) or nct in seen:
            continue
        if not any(pattern.search(str(trial.get(field) or "")) for field in ("intervention", "title")):
            continue
        seen.add(nct)
        current.append({**{key: trial.get(key, "") for key in
                          ("nct_id", "title", "intervention", "status", "phase", "sponsor")},
                        "url": "https://clinicaltrials.gov/study/" + nct})
    current_matches = [{"drug": drug, "verdict": "in_hd_trials",
                        "verdict_plain": "Matching HD trial records occur in the saved daily trial subset; see their status and evidence date.",
                        "hd_trial_count": len(current), "hd_trials": current[:3],
                        "evidence_source": "data.json trials", "evidence_as_of": as_of}] if current else []
    return {
        "query": drug,
        "validated_at": validation.get("validated_at", ""),
        "source": "Saved ClinicalTrials.gov daily subset and historical hypothesis cross-reference",
        "trial_source_status": source_status.get("status", "unknown"),
        "trial_snapshot_as_of": as_of,
        "note": ("Daily results are a capped active-trial subset, not a comprehensive search. "
                 "Historical matches retain their original evidence date and may differ. Daily subset precedence does not mean its snapshot is newer. "
                 "No match does not establish that no trial exists. Trial presence is not approval, efficacy, or safety evidence. "
                 "Drug names are matched directly; unverified synonyms are not inferred. ClinicalTrials.gov is the authoritative source."),
        "matches": current_matches or matches,
        "historical_matches": matches if current else [],
    }


# -------- Tool: get_target_info ------------------------------------------- #

def get_target_info(gene: str) -> dict:
    """Look up an HD target (gene/protein symbol) in the ranked targets table."""
    rankings = _load("target_rankings.json")
    targets = rankings.get("targets") or []
    g = (gene or "").strip().lower()
    hits = [t for t in targets if g and g in (t.get("symbol", "") or "").lower()]
    if not hits:
        # Broader match against full_name and role
        hits = [t for t in targets
                if g and (g in (t.get("full_name", "") or "").lower()
                          or g in (t.get("role", "") or "").lower())]
    return {"query": gene, "matches": hits[:5],
            "total_targets_ranked": len(targets)}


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
    if pub.get("category") in ("analysis", "concept", "project_note"):
        compact["category"] = pub["category"]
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
            out[key] = [_saved_text(v, 100) if isinstance(v, str) else v
                        for v in row[key][:2] if isinstance(v, (str, int, float))]
    return out


def get_experiment_findings(n: int = 5, experiment: str | int = "", query: str = "") -> dict:
    """Retrieve saved, unvalidated experiment outputs, never inferred successes."""
    n = max(0, min(20, int(n)))
    terms = set(re.findall(r"\w+", (query or "").lower())) - _STOP

    def matches(value):
        blob = json.dumps(value, ensure_ascii=False).lower()
        return not terms or any(t in blob for t in terms)

    def selected(pub):
        if experiment in ("", None):
            return True
        token = str(experiment).strip().upper()
        return token == str(pub.get("id", "")).upper() or token == str(pub.get("number"))

    publications = [p for p in load_publications(root=REPO_ROOT)
                    if p.get("status") == "published" and selected(p)]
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

def _publication_interval(value: Any):
    """Return UTC bounds and precision, without treating a month as an exact day."""
    if not isinstance(value, str) or not value.strip():
        return None
    value = " ".join(value.split())
    try:
        precision = None
        if re.fullmatch(r"\d{4}", value):
            start = datetime(int(value), 1, 1, tzinfo=timezone.utc)
            end = start.replace(year=start.year + 1)
            precision = "year"
        elif re.fullmatch(r"\d{4}-\d{2}|\d{4} \d{1,2}", value):
            start = datetime.strptime(value.replace(" ", "-"), "%Y-%m").replace(tzinfo=timezone.utc)
            precision = "month"
        elif re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
            start = datetime.strptime(value, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            precision = "day"
        elif re.fullmatch(r"\d{4} [A-Za-z]+(?: \d{1,2})?", value):
            parts = value.split()
            months = ("january", "february", "march", "april", "may", "june",
                      "july", "august", "september", "october", "november", "december")
            month = next((i for i, name in enumerate(months, 1)
                          if parts[1].lower() in (name, name[:3])), None)
            if month is None:
                return None
            start = datetime(int(parts[0]), month, int(parts[2]) if len(parts) == 3 else 1,
                             tzinfo=timezone.utc)
            precision = "day" if len(parts) == 3 else "month"
        else:
            # Only accept explicit ISO timestamps here, not compact dates that
            # fromisoformat would silently give day-level precision.
            if not re.match(r"^\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}", value):
                return None
            start = datetime.fromisoformat(value.replace("Z", "+00:00"))
            start = start.replace(tzinfo=timezone.utc) if start.tzinfo is None else start.astimezone(timezone.utc)
            return start, start, "timestamp"
        if precision == "month":
            end = start.replace(year=start.year + 1, month=1) if start.month == 12 else start.replace(month=start.month + 1)
        elif precision == "day":
            end = start + timedelta(days=1)
        return start, end - timedelta(microseconds=1), precision
    except (ValueError, OverflowError):
        return None


def get_latest_papers(days: int = 30, limit: int = 8) -> dict:
    """Find publication-date intervals overlapping a UTC look-back window."""
    days = max(1, min(36500, int(days)))
    limit = max(1, min(20, int(limit)))
    corpus = _load("corpus.json")
    papers = corpus.get("papers") or {}
    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=days)
    dated = []
    unknown = future = 0
    for pmid, p in papers.items():
        d = p.get("pub_date") or p.get("date") or ""
        interval = _publication_interval(d)
        if interval is None:
            unknown += 1
            continue
        start, end, precision = interval
        if start > now:
            future += 1
            continue
        if end < cutoff:
            continue
        recency = "within_window" if start >= cutoff and end <= now else "overlaps_window"
        dated.append((start, _normalized_pmid(pmid), p, d, precision, recency))
    dated.sort(key=lambda x: (x[0], x[1]), reverse=True)
    selected = dated[:limit]
    out = [{
        "publication_date": d,
        "date_precision": precision,
        "recency": recency,
        "pmid": pmid,
        "source_url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid.isdigit() else "",
        "title": p.get("title", "")[:200],
        "abstract_snippet": (p.get("abstract", "") or "")[:300],
    } for _, pmid, p, d, precision, recency in selected]
    return {"days": days, "count": len(out),
            "corpus_last_run": corpus.get("last_run", ""),
            "as_of": now.isoformat(), "window_start": cutoff.isoformat(),
            "date_basis": "publication date in saved corpus",
            "unknown_date_count": unknown, "future_date_count": future,
            "note": "Sorted by earliest possible publication date. overlaps_window means the exact date "
                    "is uncertain, not confirmed recent. Unknown and future dates are excluded. "
                    "Timezone-free timestamps are interpreted as UTC. "
                    "These dates do not establish ingestion time or full-text coverage.",
            "papers": out}


# -------- Tool registry --------------------------------------------------- #

# JSON-schema-style declarations used by both Ollama and AI Studio.
TOOLS: list[dict] = [
    {
        "name": "search_papers",
        "description": (
            "Hybrid keyword and semantic search over the HD Research Hub's knowledge base "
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
                                    "'active', 'completed'. Empty = all."),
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
            "is in an HD trial. Returns dated evidence and NCT links from the saved daily "
            "active-trial subset and historical cross-reference. Not an approval lookup."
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
            "associated compounds."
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
        "name": "get_latest_papers",
        "description": (
            "Return saved HD papers whose publication dates overlap the requested "
            "window. Partial dates carry explicit uncertainty; this does not measure "
            "ingestion freshness. Use for publication-recency questions."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "days": {"type": "integer",
                         "description": "Look-back window in days (default 30)."},
                "limit": {"type": "integer",
                          "description": "Max papers (default 8, capped at 20)."},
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
    "get_latest_papers": get_latest_papers,
}


def dispatch(name: str, args: dict | None) -> dict:
    """Execute a tool call by name. Unknown tool → returns an error dict."""
    fn = _DISPATCH.get(name)
    if fn is None:
        return {"error": f"unknown tool: {name}"}
    try:
        return fn(**(args or {}))
    except TypeError as e:
        # Tolerate extra/wrong kwargs — the model sometimes invents them.
        try:
            kwargs = {k: v for k, v in (args or {}).items()
                      if k in fn.__code__.co_varnames}
            return fn(**kwargs)
        except Exception as e2:
            return {"error": f"{name} failed: {e2}"}
    except Exception as e:
        return {"error": f"{name} failed: {e}"}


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
    for label in ("PERSONAL_MEDICAL", "RESEARCH_FIGURE", "OTHER"):
        if label in raw:
            return label
    return "OTHER"
