"""Does the cited paper actually support the sentence it is cited on?

The hub already checked that every cited PMID came back from a search. That is
a retrieval check, and it passes even when the citation is wrong. Asked how
AMT-130 is given, the chat cited a CRISPR nuclease paper; asked how antisense
oligonucleotides work, it cited an AAV-CRISPR paper and a mouse aggregation
paper for a sentence about tominersen trial outcomes. Every one of those PMIDs
was in the search results, so every one passed.

This is the other check: for each sentence that carries a citation, read the
section of the paper that was actually retrieved and say whether that text
supports that sentence.

Three verdicts, and only one of them changes the answer:

  supported    the retrieved text backs the sentence. Keep it.
  unclear      the retrieved text is on topic but does not contain the claim.
               Keep the citation. We retrieve one section of up to 600
               characters, so "not in this excerpt" is usually a limit of what
               we fetched, not proof the paper is wrong.
  unsupported  the retrieved text is about something else. The paper cannot
               be what this sentence rests on. Strip the citation.

Stripping only on `unsupported` is deliberate. A reader who sees a citation
disappear has lost nothing; a reader who trusts a wrong citation has been
misled. But stripping on thin evidence would quietly empty the answers, which
is the failure we already have in the other direction.

With no model available the gate does nothing and reports `checked: false`.
It never guesses a verdict.
"""

from __future__ import annotations

import json
import os
import re
from typing import Any

try:  # the chat function and the pipeline import this from different roots
    from llm import ask, _strip_code_fence  # type: ignore
except ImportError:  # pragma: no cover
    from src.llm import ask, _strip_code_fence  # type: ignore

# A citation as the assistant writes it: [41295902] or [PMID: 41295902].
CITATION_RE = re.compile(r"\[(?:PMID\s*:?\s*)?(\d{4,9})(?:\s*,\s*(?:PMID\s*:?\s*)?\d{4,9})*\]", re.I)
PMID_IN_CITATION_RE = re.compile(r"\d{4,9}")

# Enough of a sentence for a judge to work with. Shorter than this is a heading
# or a fragment, not a claim.
MIN_CLAIM_CHARS = 25

MAX_PAIRS = int(os.environ.get("HD_SUPPORT_MAX_PAIRS", "24"))
EXCERPT_CHARS = int(os.environ.get("HD_SUPPORT_EXCERPT_CHARS", "700"))

SYSTEM = """You check citations in a research summary about Huntington's disease.

For each item you are given one SENTENCE from the summary and one PAPER: its title, the section that was retrieved, and the text of that section.

Decide whether that paper, as shown, is a sound citation for that sentence.

- "supported": the retrieved text states or clearly implies what the sentence says.
- "unclear": the paper is on the same subject as the sentence, but the retrieved text does not itself contain the claim. Only part of each paper was retrieved, so this is the right verdict whenever the paper is plausibly about the claim but the excerpt does not show it.
- "unsupported": the paper is about a different subject, method, molecule or modality than the sentence. A paper on one delivery method cited for a different one, or a mouse pathology paper cited for a clinical trial outcome, is unsupported.

Judge the paper against the sentence only. Do not judge whether the sentence is true.

Reply with JSON only: {"verdicts": [{"id": <number>, "verdict": "supported|unclear|unsupported", "why": "<at most 15 words>"}]}
Return one entry for every id you were given."""


def split_claims(text: str) -> list[dict]:
    """Sentences that carry a citation, with the PMIDs cited on each.

    Sentences are split on line breaks and full stops. Bullet lists are the
    common shape, and a bullet is one claim, so line breaks come first.
    """
    claims: list[dict] = []
    for line in (text or "").splitlines():
        line = line.strip()
        if not line:
            continue
        # Split a multi-sentence line, keeping each sentence with its own cites.
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z(\[])", line):
            sentence = sentence.strip()
            pmids: list[str] = []
            for match in CITATION_RE.finditer(sentence):
                pmids.extend(str(int(p)) for p in PMID_IN_CITATION_RE.findall(match.group(0)))
            if not pmids:
                continue
            bare = CITATION_RE.sub("", sentence)
            bare = re.sub(r"^\s*[*\-\u2022]+\s*", "", bare).strip()
            if len(bare) < MIN_CLAIM_CHARS:
                continue
            claims.append({"sentence": sentence, "text": bare,
                           "pmids": sorted(set(pmids), key=pmids.index)})
    return claims


def _evidence_for(pmid: str, sources: list[dict]) -> dict | None:
    """Everything retrieved for one paper, with its sections joined."""
    rows = [s for s in sources if str(s.get("pmid") or "") == pmid]
    if not rows:
        return None
    title = next((str(r.get("title") or "") for r in rows if r.get("title")), f"PubMed {pmid}")
    parts, sections = [], []
    for r in rows:
        section = str(r.get("section") or "").strip()
        excerpt = str(r.get("excerpt") or "").strip()
        if section:
            sections.append(section)
        if excerpt:
            parts.append(f"[{section or 'section'}] {excerpt}")
    joined = "\n".join(parts)[:EXCERPT_CHARS]
    return {"pmid": pmid, "title": title[:200],
            "sections": "; ".join(dict.fromkeys(sections))[:200], "text": joined}


def _prompt(pairs: list[dict]) -> str:
    blocks = []
    for pair in pairs:
        ev = pair["evidence"]
        blocks.append(
            f"ITEM {pair['id']}\n"
            f"SENTENCE: {pair['claim']['text']}\n"
            f"PAPER: PMID {ev['pmid']} — {ev['title']}\n"
            f"SECTIONS RETRIEVED: {ev['sections'] or '(unnamed)'}\n"
            f"TEXT: {ev['text'] or '(no text was retrieved for this paper)'}"
        )
    return "Check these citations.\n\n" + "\n\n".join(blocks)


def check(text: str, sources: list[dict], *, tier: str = "judge",
          timeout: float | None = None) -> dict:
    """Judge every (sentence, cited paper) pair in an answer.

    Returns:
      {checked, reason, pairs, verdicts: [...], unsupported: {pmid: [claims]},
       counts: {supported, unclear, unsupported}}
    """
    claims = split_claims(text)
    pairs: list[dict] = []
    missing: list[dict] = []
    for claim in claims:
        for pmid in claim["pmids"]:
            evidence = _evidence_for(pmid, sources)
            if evidence is None:
                # Cited but never retrieved. The old check already catches this
                # and it needs no model to decide.
                missing.append({"pmid": pmid, "claim": claim["text"],
                                "verdict": "unsupported",
                                "why": "cited paper was not in the retrieved evidence"})
                continue
            pairs.append({"id": len(pairs) + 1, "claim": claim, "evidence": evidence})

    result: dict[str, Any] = {
        "checked": False, "reason": "", "pairs": len(pairs) + len(missing),
        "verdicts": list(missing), "unsupported": {},
        "counts": {"supported": 0, "unclear": 0, "unsupported": len(missing)},
    }

    if not pairs:
        result["checked"] = bool(missing)
        result["reason"] = "no retrieved citations to check" if not missing else "retrieval check only"
        _index(result)
        return result

    if len(pairs) > MAX_PAIRS:
        pairs = pairs[:MAX_PAIRS]
        result["reason"] = f"checked the first {MAX_PAIRS} citations"

    try:
        raw = ask(_prompt(pairs), system=SYSTEM, tier=tier, timeout=timeout,
                  label="citation support check")
        data = json.loads(_strip_code_fence(raw))
        verdicts = data.get("verdicts")
        if not isinstance(verdicts, list):
            raise ValueError("response had no verdicts list")
    except Exception as exc:
        result["reason"] = f"support check did not run ({type(exc).__name__})"
        _index(result)
        return result

    by_id = {}
    for entry in verdicts:
        if not isinstance(entry, dict):
            continue
        try:
            by_id[int(entry.get("id"))] = entry
        except (TypeError, ValueError):
            continue

    for pair in pairs:
        entry = by_id.get(pair["id"], {})
        verdict = str(entry.get("verdict") or "").strip().lower()
        if verdict not in ("supported", "unclear", "unsupported"):
            # No usable verdict is not a licence to strip a citation.
            verdict = "unclear"
        result["verdicts"].append({
            "pmid": pair["evidence"]["pmid"], "claim": pair["claim"]["text"],
            "verdict": verdict, "why": str(entry.get("why") or "")[:160],
        })
        result["counts"][verdict] = result["counts"].get(verdict, 0) + 1

    result["checked"] = True
    _index(result)
    return result


def _index(result: dict) -> None:
    """Group the unsupported verdicts by paper, for the caller and the logs."""
    grouped: dict[str, list[str]] = {}
    for v in result["verdicts"]:
        if v.get("verdict") == "unsupported":
            grouped.setdefault(v["pmid"], []).append(v["claim"])
    result["unsupported"] = grouped


def apply_verdicts(text: str, result: dict) -> tuple[str, int]:
    """Remove citations judged unsupported, sentence by sentence.

    A PMID is only dropped from the sentences it was wrong on. The same paper
    can be a sound citation elsewhere in the same answer, and often is.
    """
    unsupported = {(v["pmid"], v["claim"]) for v in result.get("verdicts", [])
                   if v.get("verdict") == "unsupported"}
    if not unsupported:
        return text, 0

    removed = 0
    out_lines = []
    for line in (text or "").splitlines():
        rebuilt = line
        for sentence_claim in {claim for _pmid, claim in unsupported}:
            if sentence_claim and sentence_claim in CITATION_RE.sub("", line):
                drop = {pmid for pmid, claim in unsupported if claim == sentence_claim}

                def _edit(match: re.Match) -> str:
                    nonlocal removed
                    ids = [str(int(p)) for p in PMID_IN_CITATION_RE.findall(match.group(0))]
                    kept = [p for p in ids if p not in drop]
                    removed += len(ids) - len(kept)
                    if not kept:
                        return ""
                    return "[" + ", ".join(kept) + "]"

                rebuilt = CITATION_RE.sub(_edit, rebuilt)
        out_lines.append(re.sub(r"[ \t]+([.;,])", r"\1", rebuilt).rstrip())
    return "\n".join(out_lines), removed


def summary_line(result: dict) -> str:
    """One line for a log or a report."""
    if not result.get("checked"):
        return f"citation support: not checked ({result.get('reason') or 'no model'})"
    c = result["counts"]
    return (f"citation support: {c.get('supported', 0)} supported, "
            f"{c.get('unclear', 0)} unclear, {c.get('unsupported', 0)} unsupported "
            f"of {result['pairs']} checked")
