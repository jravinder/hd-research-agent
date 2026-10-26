#!/usr/bin/env python3
"""Opt-in one-paper PubMed -> PMC -> local retrieval acceptance, with no model calls."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def verify_sections(chunks, search, pmid):
    evidence = []
    for section in ("methods", "results"):
        candidates = [c for c in chunks if c.get("pmid") == pmid and c.get("pmcid")
                      and section in str(c.get("section", "")).casefold() and c.get("text")]
        candidates.sort(key=lambda c: str(c.get("section", "")).casefold() != section)
        if not candidates:
            raise ValueError(f"No ingested {section} passage")
        match = None
        for chunk in candidates[:3]:
            query = " ".join(re.findall(r"\w+", chunk["text"])[:12])
            for row in search(query, top_k=20)["results"]:
                excerpt = str(row.get("text", "")).removeprefix("...")
                if (row.get("pmid") == pmid and row.get("section") == chunk["section"]
                        and row.get("source_kind") == "full_text" and excerpt
                        and " ".join(excerpt.split()) in " ".join(unicodedata.normalize("NFKC", chunk["text"]).split())
                        and row.get("source_url") == f'https://pmc.ncbi.nlm.nih.gov/articles/{chunk["pmcid"]}/'):
                    match = {"section": chunk["section"], "pmid": pmid, "pmcid": chunk["pmcid"],
                             "source_url": row["source_url"], "passage_characters": len(chunk["text"]),
                             "passage_sha256": hashlib.sha256(chunk["text"].encode()).hexdigest(),
                             "retrieved_characters": len(excerpt)}
                    break
            if match:
                break
        if not match:
            raise ValueError(f"No source-matching {section} retrieval")
        evidence.append(match)
    return evidence


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Allow bounded PubMed/PMC network requests")
    parser.add_argument("--pmid", required=True)
    parser.add_argument("--output-dir", type=Path, required=True, help="New isolated directory; must not exist")
    args = parser.parse_args(argv)
    if not args.live:
        parser.error("--live is required; no network requests made")
    if not re.fullmatch(r"[1-9][0-9]{0,8}", args.pmid):
        parser.error("--pmid must be a positive PubMed identifier")
    root = args.output_dir.resolve()
    if root.exists():
        parser.error("--output-dir must not exist")
    data = root / "data"
    data.mkdir(parents=True)

    from agents import paper_scout as scout
    import knowledge_base as kb
    import chat_tools as retrieval

    # The production functions use this empty isolated corpus, never repo data.
    scout.ROOT = root
    scout.CORPUS_FILE = data / "corpus.json"
    scout.PIPELINE_LOG = data / "pipeline_log.json"
    scout.QUERIES = [f"{args.pmid}[uid]"]

    def no_model(*args, **kwargs):
        raise AssertionError("Model calls are forbidden in this probe")

    scout.ask_json = no_model
    retrieval.DATA_DIR = data
    retrieval.REPO_ROOT = root
    retrieval._CACHE.clear()
    retrieval.UPSTASH_URL = retrieval.UPSTASH_TOKEN = ""
    receipt = {"mode": "live_transport_no_model", "pmid": args.pmid,
               "started_at": datetime.now(timezone.utc).isoformat(),
               "scope": "New to an isolated corpus, not necessarily newly published; local retrieval only."}
    try:
        if scout.run(discover_only=True, lookback_days=20000) not in (None, 0):
            raise ValueError("PubMed discovery failed")
        corpus = json.loads(scout.CORPUS_FILE.read_text())
        if set(corpus["papers"]) != {args.pmid}:
            raise ValueError("Discovery did not return exactly the requested paper")
        kb.build_kb(data_dir=data, max_papers=1)
        saved = json.loads((data / "knowledge_base.json").read_text())
        receipt["evidence"] = verify_sections(saved["chunks"], retrieval.search_papers, args.pmid)
        receipt["indexing"] = saved.get("indexing")
        receipt["status"] = "passed"
    except (OSError, ValueError, KeyError, AssertionError) as exc:
        receipt["status"] = "failed"
        receipt["failure"] = str(exc)
    receipt["finished_at"] = datetime.now(timezone.utc).isoformat()
    path = root / "receipt.json"
    path.write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"{receipt['status']}: {path}")
    return 0 if receipt["status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
