"""Knowledge Base Builder - pulls full text from PMC, chunks it, builds searchable KB.

Goes beyond abstracts. For papers available on PubMed Central (open access),
downloads the full text, splits into semantic chunks, and indexes for RAG.

The chatbot uses this for grounded, detailed answers with section-level citations.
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

sys.path.insert(0, str(Path(__file__).parent))
from hd_relevance import is_hd_paper  # noqa: E402
from data_store import data_file_lock  # noqa: E402

ROOT = Path(__file__).parent.parent
DATA_DIR = ROOT / "data"
KB_FILE = DATA_DIR / "knowledge_base.json"
CORPUS_FILE = DATA_DIR / "corpus.json"

PMC_ID_CONV = "https://www.ncbi.nlm.nih.gov/pmc/utils/idconv/v1.0/"
PMC_FETCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

# Europe PMC is a second chance at full text, asked only where NCBI gave nothing.
EUROPE_PMC_SEARCH = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
EUROPE_PMC_FULLTEXT = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"


def get_pmc_ids(pmids):
    """Convert PMIDs to PMCIDs (only open access papers have these)."""
    pmc_map = {}
    batch_size = 20
    for i in range(0, len(pmids), batch_size):
        batch = pmids[i:i+batch_size]
        try:
            resp = requests.get(PMC_ID_CONV, params={
                "ids": ",".join(batch), "format": "json"
            }, timeout=15)
            if resp.ok:
                for rec in resp.json().get("records", []):
                    if rec.get("pmcid"):
                        pmc_map[str(rec.get("pmid", ""))] = rec["pmcid"]  # The API returns pmid as a number.
        except Exception as e:
            print(f"  ID conversion error: {e}")
        time.sleep(0.5)
    return pmc_map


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


def get_europepmc_ids(pmids, batch_size=20, page_size=100, delay=0.5):
    """Look up PMCIDs on Europe PMC for PMIDs that NCBI's idconv did not resolve.

    Only records Europe PMC marks as held there (inEPMC "Y") or open access
    (isOpenAccess "Y") are accepted, because any other record has no full text
    to fetch. A failed batch is reported and skipped: the run carries on.
    """
    pmc_map = {}
    pmids = [str(p) for p in pmids if str(p).strip()]
    for i in range(0, len(pmids), batch_size):
        batch = pmids[i:i+batch_size]
        query = " OR ".join(f"EXT_ID:{pmid}" for pmid in batch)
        try:
            resp = requests.get(EUROPE_PMC_SEARCH, params={
                "query": query, "format": "json",
                "resultType": "core", "pageSize": str(page_size),
            }, timeout=15)
            if resp.ok:
                results = (resp.json().get("resultList") or {}).get("result") or []
                for rec in results:
                    pmid = str(rec.get("pmid") or "")
                    pmcid = rec.get("pmcid")
                    available = (rec.get("inEPMC") == "Y" or rec.get("isOpenAccess") == "Y")
                    if pmid in batch and pmcid and available:
                        pmc_map[pmid] = pmcid
            else:
                print(f"  Europe PMC search returned {resp.status_code} for {len(batch)} ids")
        except Exception as e:
            print(f"  Europe PMC ID lookup error: {e}")
        time.sleep(delay)
    return pmc_map


def fetch_europepmc_full_text(pmcid):
    """Fetch full text XML from Europe PMC. Returns None when there is none.

    Europe PMC answers 500 with a JSON error body for an article it holds no
    full text for, so anything that is not XML is treated as no full text.
    """
    if not pmcid:
        return None
    try:
        resp = requests.get(EUROPE_PMC_FULLTEXT.format(pmcid=pmcid), timeout=30)
        if resp.ok and resp.text.lstrip().startswith("<"):
            return resp.text
        if not resp.ok:
            print(f"  Europe PMC has no full text for {pmcid} (HTTP {resp.status_code})")
    except Exception as e:
        print(f"  Europe PMC fetch error for {pmcid}: {e}")
    return None


def parse_pmc_xml(xml_text):
    """Parse PMC XML into sections with text."""
    sections = []

    def section_paragraphs(element):
        for child in element:
            if child.tag == "sec":
                continue
            if child.tag == "p":
                yield child
            else:
                yield from section_paragraphs(child)

    try:
        root = ET.fromstring(xml_text)
        body = root.find(".//body")
        if body is None:
            return sections

        for sec in body.findall(".//sec"):
            title_el = sec.find("title")
            title = title_el.text if title_el is not None and title_el.text else "Untitled"

            paragraphs = []
            # Keep wrapped paragraphs but attribute nested sections separately.
            for p in section_paragraphs(sec):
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
    if max_chunk <= 0:
        raise ValueError("max_chunk must be positive")
    chunks = []
    for sec in sections:
        text = sec["text"]
        section_name = sec["section"]
        current_chunk = ""
        for original in text.split("\n\n"):
            para = original.strip()
            while para:
                separator = "\n\n" if current_chunk else ""
                if len(current_chunk) + len(separator) + len(para) <= max_chunk:
                    current_chunk += separator + para
                    break
                if current_chunk:
                    chunks.append({"section": section_name, "text": current_chunk})
                    current_chunk = ""
                    continue
                cut = para.rfind(" ", 1, max_chunk + 1)
                if cut <= 0:
                    cut = max_chunk
                chunks.append({"section": section_name, "text": para[:cut].strip()})
                para = para[cut:].lstrip()
        if current_chunk:
            chunks.append({"section": section_name, "text": current_chunk})
    return chunks


def build_kb(max_new=None):
    """Build the knowledge base from corpus + PMC full texts.

    max_new: when set, only HD papers not yet in the KB are fetched, at most
    max_new per run. This keeps the daily job bounded; cached papers stay.
    """
    print(f"\n{'='*50}")
    print(f"  Knowledge Base Builder")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*50}\n")

    # Load corpus
    if not CORPUS_FILE.exists():
        print("No corpus.json found. Run paper_scout first.")
        return

    with open(CORPUS_FILE) as f:
        corpus = json.load(f)

    papers = corpus.get("papers", {})
    papers = {k: v for k, v in papers.items() if is_hd_paper(v.get("title"), v.get("abstract"))}
    print(f"Corpus: {len(papers)} papers")

    # Read the cache before network work. An unreadable cache must not be erased.
    previous_bytes = KB_FILE.read_bytes() if KB_FILE.exists() else None
    previous = json.loads(previous_bytes) if previous_bytes is not None else {}
    kb = dict(previous)
    # An empty source can be a failed refresh, so retain the last usable KB.
    # A nonempty corpus is authoritative about which PMIDs still belong here.
    # Compare as text: saved chunks hold most PMIDs as numbers (1,526 of 1,571).
    active_pmids = ({str(p) for p in papers} if papers else
                    {str(p) for p in previous.get("papers", {})} |
                    {str(chunk["pmid"]) for chunk in previous.get("chunks", [])})
    kb["papers"] = {pmid: info for pmid, info in previous.get("papers", {}).items()
                    if str(pmid) in active_pmids}
    chunks_by_pmid = {}
    for chunk in previous.get("chunks", []):
        pmid = str(chunk["pmid"])
        if pmid in active_pmids:
            # Older KB exports used integer PMIDs. Corpus and paper metadata
            # use strings; mixing the two creates a second abstract bucket
            # when a full-text refresh fails.
            chunks_by_pmid.setdefault(pmid, []).append({**chunk, "pmid": pmid})

    # Some older exports contain full-text chunks without paper metadata.
    # Preserve these as indexed papers so the bounded daily refresh does not
    # mistake them for new papers and append an abstract alongside full text.
    for pmid, cached_chunks in chunks_by_pmid.items():
        if pmid in kb["papers"] or not any(c.get("pmcid") for c in cached_chunks):
            continue
        source = papers.get(pmid, {})
        first = cached_chunks[0]
        kb["papers"][pmid] = {
            "pmid": pmid,
            "pmcid": next(c["pmcid"] for c in cached_chunks if c.get("pmcid")),
            "title": source.get("title") or first.get("title", ""),
            "journal": source.get("journal", ""),
            "date": source.get("date", ""),
            "sections": list(dict.fromkeys(c.get("section", "") for c in cached_chunks)),
            "chunk_count": len(cached_chunks),
            # Older exports predate text_source; their full text came from PMC.
            "text_source": next((c["text_source"] for c in cached_chunks
                                 if c.get("text_source")), "pmc"),
        }

    if max_new is not None:
        new_papers = dict(list({k: v for k, v in papers.items() if k not in kb["papers"]}.items())[:max_new])
        # Abstracts are a fallback for an unavailable PMC article. Recheck
        # them on later daily runs without letting unavailable articles consume
        # the budget for genuinely new papers.
        abstract_only = {k: v for k, v in papers.items() if k in kb["papers"]
                         and not kb["papers"][k].get("pmcid")
                         and not any(c.get("pmcid") for c in chunks_by_pmid.get(k, []))}
        lookup_pmids = list(new_papers) + list(abstract_only)
    else:
        lookup_pmids = list(papers)

    # Find which have full text on PMC
    print("Checking PMC for full text availability...")
    pmc_map = get_pmc_ids(lookup_pmids)
    # Europe PMC is asked only about the PMIDs NCBI could not resolve.
    unresolved = [pmid for pmid in lookup_pmids if pmid not in pmc_map]
    europepmc_map = get_europepmc_ids(unresolved) if unresolved else {}
    if europepmc_map:
        print(f"Europe PMC added {len(europepmc_map)} PMCID(s) NCBI did not return")
    pmc_map.update(europepmc_map)
    if max_new is not None:
        upgrades = {k: v for k, v in abstract_only.items() if k in pmc_map}
        papers = {**new_papers, **dict(list(upgrades.items())[:max_new])}
    print(f"Papers to process this run: {len(papers)}")
    print(f"Full text available: {len(pmc_map)}/{len(lookup_pmids)}")

    for pmid, paper_info in papers.items():
        cached_info = kb["papers"].get(pmid, {})
        pmcid = pmc_map.get(pmid) or cached_info.get("pmcid")
        title = paper_info.get("title", "")[:80]
        print(f"\n  [{pmcid or pmid}] {title}")
        xml_text = fetch_full_text(pmcid) if pmcid else None
        sections = parse_pmc_xml(xml_text) if xml_text else []
        text_source = "pmc" if sections else None
        if not sections and pmcid:
            # Second chance: NCBI returned nothing usable for this PMCID.
            europepmc_xml = fetch_europepmc_full_text(pmcid)
            europepmc_sections = parse_pmc_xml(europepmc_xml) if europepmc_xml else []
            if europepmc_sections:
                print(f"    Full text from Europe PMC for {pmcid}")
                sections = europepmc_sections
                text_source = "europepmc"
        chunks = chunk_sections(sections)

        if chunks:
            print(f"    {len(sections)} sections -> {len(chunks)} chunks")
            kb["papers"][pmid] = {
                "pmid": pmid,
                "pmcid": pmcid,
                "title": paper_info.get("title", ""),
                "journal": paper_info.get("journal", ""),
                "date": paper_info.get("date", ""),
                "sections": [s["section"] for s in sections],
                "chunk_count": len(chunks),
                "text_source": text_source,
            }
            chunks_by_pmid[pmid] = [{
                "pmid": pmid,
                "pmcid": pmcid,
                "section": chunk["section"],
                "text": chunk["text"],
                "title": paper_info.get("title", ""),
                "text_source": text_source,
            } for chunk in chunks]
            time.sleep(1)  # Rate limit PMC
            continue

        cached_chunks = chunks_by_pmid.get(pmid, [])
        if any(c.get("pmcid") for c in cached_chunks):
            print("    No new full text ingested; retaining cached full text")
            continue

        # Availability is not ingestion: failed downloads still need an abstract.
        abstract = paper_info.get("abstract", "")
        if abstract and abstract.strip():
            chunks_by_pmid[pmid] = [{
                "pmid": pmid,
                "pmcid": None,
                "section": "Abstract",
                "text": abstract,
                "title": paper_info.get("title", ""),
                "text_source": "abstract",
            }]
            kb["papers"][pmid] = {
                "pmid": pmid,
                "pmcid": None,
                "title": paper_info.get("title", ""),
                "journal": paper_info.get("journal", ""),
                "date": paper_info.get("date", ""),
                "sections": ["Abstract"],
                "chunk_count": 1,
                "text_source": "abstract",
            }

    kb["chunks"] = [chunk for chunks in chunks_by_pmid.values() for chunk in chunks]
    indexed_pmids = {c["pmid"] for c in kb["chunks"]}
    full_text_pmids = {c["pmid"] for c in kb["chunks"] if c.get("pmcid")}
    total_chunks = len(kb["chunks"])
    total_chars = sum(len(c["text"]) for c in kb["chunks"])
    changed = (kb["chunks"] != previous.get("chunks", [])
               or kb["papers"] != previous.get("papers", {}))
    kb["built"] = datetime.now().isoformat() if changed else previous.get("built")
    kb["stats"] = {
        "total_papers": len(indexed_pmids),
        "full_text_papers": len(full_text_pmids),
        "abstract_only_papers": len(indexed_pmids - full_text_pmids),
        "total_chunks": total_chunks,
        "total_characters": total_chars,
        "full_text_sources": {
            source: len({c["pmid"] for c in kb["chunks"]
                         if c.get("pmcid") and (c.get("text_source") or "pmc") == source})
            for source in ("pmc", "europepmc")
        },
    }

    # Replace only after the complete merged KB has been serialized successfully.
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=KB_FILE.parent,
                                         prefix=".kb-", suffix=".json", delete=False) as f:
            temporary = Path(f.name)
            json.dump(kb, f, indent=2, default=str)
        with data_file_lock(KB_FILE):
            current_bytes = KB_FILE.read_bytes() if KB_FILE.exists() else None
            if current_bytes != previous_bytes:
                raise RuntimeError("Knowledge base changed during build; refusing to replace newer data")
            os.replace(temporary, KB_FILE)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)

    print(f"\n{'='*50}")
    print(f"  Knowledge Base built:")
    print(f"  Full text papers: {kb['stats']['full_text_papers']}")
    print(f"  Abstract-only: {kb['stats']['abstract_only_papers']}")
    print(f"  Total chunks: {total_chunks}")
    print(f"  Total characters: {total_chars:,}")
    print(f"  Saved to: {KB_FILE}")
    print(f"{'='*50}\n")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-new", type=int, default=None,
                        help="only fetch up to N HD papers not yet in the KB")
    build_kb(parser.parse_args().max_new)
