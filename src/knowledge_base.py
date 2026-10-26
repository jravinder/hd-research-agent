"""Knowledge Base Builder - pulls full text from PMC, chunks it, builds searchable KB.

Goes beyond abstracts. For papers available on PubMed Central (open access),
downloads the full text, splits into semantic chunks, and indexes for RAG.

The chatbot uses this for grounded, detailed answers with section-level citations.
"""

import argparse
import json
import os
import re
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
KB_FILE = DATA_DIR / "knowledge_base.json"
CORPUS_FILE = DATA_DIR / "corpus.json"

PMC_ID_CONV = "https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/"
PMC_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"


def _valid_pmcid(value):
    return isinstance(value, str) and re.fullmatch(r"PMC[1-9][0-9]*", value) is not None


def get_pmc_ids(pmids, *, with_failures=False):
    """Look up PMC availability; a mapping does not guarantee readable full text."""
    pmc_map = {}
    failed = set()
    batch_size = 20
    for i in range(0, len(pmids), batch_size):
        batch = pmids[i:i+batch_size]
        try:
            resp = requests.get(PMC_ID_CONV, params={
                "ids": ",".join(batch), "format": "json"
            }, timeout=15)
            resp.raise_for_status()
            payload = resp.json()
            if (not isinstance(payload, dict) or payload.get("error") or payload.get("status") == "error"
                    or not isinstance(payload.get("records"), list)):
                raise ValueError("Invalid PMC conversion response")
            batch_map = {}
            for rec in payload["records"]:
                if not isinstance(rec, dict) or not (rec.get("pmid") or rec.get("requested-id")):
                    raise ValueError("Invalid PMC conversion record")
                if rec.get("pmcid"):
                    if not _valid_pmcid(rec["pmcid"]):
                        raise ValueError("Invalid PMCID")
                    pmid = str(rec.get("pmid", ""))
                    if pmid in batch:
                        batch_map[pmid] = rec["pmcid"]
            pmc_map.update(batch_map)
        except (requests.RequestException, ValueError) as e:
            failed.update(batch)
            print(f"  ID conversion error: {e}")
        time.sleep(0.5)
    return (pmc_map, failed) if with_failures else pmc_map


def fetch_full_text(pmcid):
    """Fetch full text XML from PMC."""
    try:
        resp = requests.get(PMC_FETCH, params={
            "db": "pmc", "id": pmcid, "retmode": "xml"
        }, timeout=30)
        if resp.ok:
            return resp.text
    except Exception as e:
        print(f"  Fetch error for {pmcid}: {e}")
    return None


def parse_pmc_xml(xml_text):
    """Parse PMC XML into sections with text."""
    sections = []
    try:
        root = ET.fromstring(xml_text)
        body = root.find(".//body")
        if body is None:
            return sections

        for sec in body.findall(".//sec"):
            title_el = sec.find("title")
            title = (title_el.text or "").strip() if title_el is not None else ""
            title = title or "Untitled"

            paragraphs = []
            for p in sec.findall(".//p"):
                text = ET.tostring(p, encoding="unicode", method="text").strip()
                if text and len(text) > 50:
                    paragraphs.append(text)

            if paragraphs:
                sections.append({
                    "section": title,
                    "text": "\n\n".join(paragraphs),
                    "char_count": sum(len(p) for p in paragraphs),
                })
    except ET.ParseError:
        pass
    return sections


def chunk_sections(sections, max_chunk=1500):
    """Split long sections into smaller chunks for RAG."""
    chunks = []
    for sec in sections:
        text = sec["text"]
        section_name = sec["section"]

        if len(text) <= max_chunk:
            chunks.append({
                "section": section_name,
                "text": text,
            })
        else:
            # Split by paragraphs
            paragraphs = text.split("\n\n")
            current_chunk = ""
            for para in paragraphs:
                if len(current_chunk) + len(para) > max_chunk and current_chunk:
                    chunks.append({
                        "section": section_name,
                        "text": current_chunk.strip(),
                    })
                    current_chunk = para
                else:
                    current_chunk += "\n\n" + para if current_chunk else para

            if current_chunk.strip():
                chunks.append({
                    "section": section_name,
                    "text": current_chunk.strip(),
                })
    return chunks


def build_kb(*, max_papers=None, data_dir=None):
    """Merge indexed evidence atomically; bounded runs skip cached full text.

    Return the persisted indexing summary. Transport failures are recorded even
    when local abstracts can be added. Omit max_papers for an explicit full
    refresh. Omit data_dir to retain the module's patchable file-path globals.
    """
    if max_papers is not None and (type(max_papers) is not int or max_papers < 1):
        raise ValueError("max_papers must be a positive integer or None")
    kb_file = Path(data_dir) / "knowledge_base.json" if data_dir is not None else KB_FILE
    corpus_file = Path(data_dir) / "corpus.json" if data_dir is not None else CORPUS_FILE
    print(f"\n{'='*50}")
    print(f"  Knowledge Base Builder")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*50}\n")

    # Load corpus
    with open(corpus_file) as f:
        corpus = json.load(f)
    if not isinstance(corpus, dict) or not isinstance(corpus.get("papers"), dict):
        raise ValueError("corpus papers must be an object")
    papers = corpus["papers"]
    if any(not isinstance(p, dict) or any(not isinstance(p.get(k, ""), str)
           for k in ("title", "abstract", "journal", "date")) for p in papers.values()):
        raise ValueError("corpus papers must contain text metadata")
    pmids = list(papers.keys())
    print(f"Corpus: {len(pmids)} papers")

    # Read the cache before network work. An unreadable cache must not be erased.
    previous = {}
    if kb_file.exists():
        with open(kb_file) as f:
            previous = json.load(f)
        if (not isinstance(previous, dict) or not isinstance(previous.get("papers"), dict)
                or not isinstance(previous.get("chunks"), list)
                or any(not isinstance(p, dict) for p in previous["papers"].values())
                or any(not isinstance(c, dict) or not isinstance(c.get("pmid"), str)
                       or not isinstance(c.get("text"), str) for c in previous["chunks"])):
            raise ValueError("Invalid knowledge base cache; refusing to overwrite")
    attempts = previous.get("indexing_attempts", {})
    if not isinstance(attempts, dict) or any(
        not isinstance(a, dict) or not isinstance(a.get("attempted_at"), str)
        or not isinstance(a.get("status"), str) for a in attempts.values()
    ):
        raise ValueError("Invalid indexing attempt metadata")
    previous_indexing = previous.get("indexing", {})
    if (not isinstance(previous_indexing, dict)
            or type(previous_indexing.get("retry_papers", 0)) is not int
            or previous_indexing.get("retry_papers", 0) < 0):
        raise ValueError("Invalid indexing summary metadata")
    kb = dict(previous)
    kb["papers"] = dict(previous.get("papers", {}))
    kb["indexing_attempts"] = dict(attempts)
    chunks_by_pmid = {}
    for chunk in previous.get("chunks", []):
        chunks_by_pmid.setdefault(chunk["pmid"], []).append(chunk)

    def readable(pmid):
        return [c for c in chunks_by_pmid.get(pmid, []) if c["text"].strip()]

    def full_text(pmid):
        return any(_valid_pmcid(c.get("pmcid")) and isinstance(c.get("section"), str)
                   and c["section"].strip() and c["section"].strip().casefold() != "abstract"
                   for c in readable(pmid))

    now = datetime.now(timezone.utc)

    def rotate_daily(ids):
        if max_papers is None or not ids:
            return ids
        # Failed batches are not published. Advance one place per UTC day so
        # clean runners reach every member of a fixed category without state.
        day = now.date().toordinal()
        # Mixed one-paper runs visit each category every other day.
        offset = (day // 2 if max_papers == 1 and new and retries else day) % len(ids)
        return ids[offset:] + ids[:offset]

    def retry_priority(pmid):
        return (attempts.get(pmid, {}).get("attempted_at", ""), bool(readable(pmid)))

    def attempted_today(pmid):
        try:
            stamp = datetime.fromisoformat(attempts.get(pmid, {}).get("attempted_at", ""))
            return stamp.tzinfo is not None and stamp.astimezone(timezone.utc).date() == now.date()
        except ValueError:
            return False

    eligible = [p for p in pmids if max_papers is None or not full_text(p)]
    new = sorted(p for p in eligible if not readable(p) and p not in attempts)
    retries = sorted((p for p in eligible if p not in new),
                     key=lambda p: (*retry_priority(p), p))
    new = rotate_daily(new)
    # Persisted progress today keeps oldest-first retries; stale clean-runner
    # state needs calendar rotation because failed output never reaches git.
    if not any(attempted_today(p) for p in retries):
        retries = rotate_daily(retries)
    selected = (new + retries) if max_papers is None else (new + retries)[:max_papers]
    if max_papers is not None and new and retries and len(new) >= max_papers:
        # Keep a retry slot even under a stream of new discoveries. With a
        # one-paper budget alternate categories by UTC day, not unpublished state.
        if max_papers > 1 or now.date().toordinal() % 2 == 0:
            selected[-1] = retries[0]
    attempted_at = now.isoformat()
    summary = {"attempted_at": attempted_at, "status": "no_work",
               "attempted_papers": len(selected), "full_text_ingested": 0,
               "abstracts_ingested": 0, "failed_papers": 0,
               "deferred_papers": len(eligible) - len(selected),
               "retry_papers": sum(p in retries for p in selected)}

    # Convert only selected IDs; transport failure is not absence of a mapping.
    print("Checking PMC for full text availability...")
    pmc_map, conversion_failures = get_pmc_ids(selected, with_failures=True)
    summary["conversion_failed_papers"] = len(conversion_failures)
    print(f"PMC mappings: {len(pmc_map)}/{len(selected)} selected papers")

    for pmid in selected:
        paper_info = papers[pmid]
        cached_info = kb["papers"].get(pmid, {})
        pmcid = pmc_map.get(pmid)
        if not _valid_pmcid(pmcid):
            cached_pmcid = cached_info.get("pmcid")
            pmcid = cached_pmcid if _valid_pmcid(cached_pmcid) else None
        failure = "conversion_error" if pmid in conversion_failures else None
        title = paper_info.get("title", "")[:80]
        print(f"\n  [{pmcid or pmid}] {title}")
        xml_text = fetch_full_text(pmcid) if pmcid else None
        sections = parse_pmc_xml(xml_text) if xml_text else []
        chunks = chunk_sections(sections)
        # A successful fetch through a cached ID recovers a conversion outage.
        # Preserve the upstream warning separately from the evidence outcome.
        if chunks:
            failure = None
        if pmcid and not chunks and not failure:
            failure = "fetch_error"
        if failure:
            summary["failed_papers"] += 1
        outcome = failure or ("full_text" if chunks else "abstract_only")
        kb["indexing_attempts"][pmid] = {"attempted_at": attempted_at, "status": outcome}
        if pmid in conversion_failures:
            kb["indexing_attempts"][pmid]["warnings"] = ["conversion_error"]

        if chunks:
            print(f"    {len(sections)} sections -> {len(chunks)} chunks")
            info = {
                "pmid": pmid,
                "pmcid": pmcid,
                "title": paper_info.get("title", ""),
                "journal": paper_info.get("journal", ""),
                "date": paper_info.get("date", ""),
                "sections": [s["section"] for s in sections],
                "chunk_count": len(chunks),
            }
            new_chunks = [{
                "pmid": pmid,
                "pmcid": pmcid,
                "section": chunk["section"],
                "text": chunk["text"],
                "title": paper_info.get("title", ""),
            } for chunk in chunks]
            if info != cached_info or new_chunks != chunks_by_pmid.get(pmid, []):
                summary["full_text_ingested"] += 1
            kb["papers"][pmid] = info
            chunks_by_pmid[pmid] = new_chunks
            time.sleep(1)  # Rate limit PMC
            continue

        cached_chunks = chunks_by_pmid.get(pmid, [])
        if full_text(pmid):
            print("    No new full text ingested; retaining cached full text")
            continue

        # Availability is not ingestion: failed downloads still need an abstract.
        abstract = paper_info.get("abstract", "")
        if abstract and abstract.strip():
            new_chunks = [{
                "pmid": pmid,
                "pmcid": None,
                "section": "Abstract",
                "text": abstract,
                "title": paper_info.get("title", ""),
            }]
            info = {
                "pmid": pmid,
                "pmcid": None,
                "title": paper_info.get("title", ""),
                "journal": paper_info.get("journal", ""),
                "date": paper_info.get("date", ""),
                "sections": ["Abstract"],
                "chunk_count": 1,
            }
            if info != cached_info or new_chunks != cached_chunks:
                summary["abstracts_ingested"] += 1
            kb["papers"][pmid] = info
            chunks_by_pmid[pmid] = new_chunks
        elif not readable(pmid) and not failure:
            summary["failed_papers"] += 1
            kb["indexing_attempts"][pmid]["status"] = "no_text"

    kb["chunks"] = [chunk for chunks in chunks_by_pmid.values() for chunk in chunks]
    indexed_pmids = {pmid for pmid in chunks_by_pmid if readable(pmid)}
    full_text_pmids = {pmid for pmid in indexed_pmids if full_text(pmid)}
    total_chunks = len(kb["chunks"])
    total_chars = sum(len(c["text"]) for c in kb["chunks"])
    changed = (kb["chunks"] != previous.get("chunks", [])
               or kb["papers"] != previous.get("papers", {}))
    kb["built"] = attempted_at if changed else previous.get("built")
    if selected:
        summary["status"] = ("error" if summary["failed_papers"] == len(selected)
                             else "partial" if summary["failed_papers"] else "ok")
    kb["indexing"] = summary
    kb["stats"] = {
        "total_papers": len(indexed_pmids),
        "full_text_papers": len(full_text_pmids),
        "abstract_only_papers": len(indexed_pmids - full_text_pmids),
        "total_chunks": total_chunks,
        "total_characters": total_chars,
    }

    # Replace only after the complete merged KB has been serialized successfully.
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=kb_file.parent,
                                         prefix=".kb-", suffix=".json", delete=False) as f:
            temporary = Path(f.name)
            json.dump(kb, f, indent=2, default=str)
        os.replace(temporary, kb_file)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

    print(f"\n{'='*50}")
    print(f"  Indexing outcome: {summary['status']}")
    print(f"  Full text papers: {kb['stats']['full_text_papers']}")
    print(f"  Abstract-only: {kb['stats']['abstract_only_papers']}")
    print(f"  Total chunks: {total_chunks}")
    print(f"  Total characters: {total_chars:,}")
    print(f"  Saved to: {kb_file}")
    print(f"{'='*50}\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-papers", type=int, default=None)
    parser.add_argument("--data-dir", type=Path, default=None)
    args = parser.parse_args()
    try:
        result = build_kb(max_papers=args.max_papers, data_dir=args.data_dir)
    except (OSError, ValueError) as exc:
        print(f"Indexing failed: {exc}", file=sys.stderr)
        sys.exit(1)
    sys.exit(1 if result["status"] == "error" else 0)
