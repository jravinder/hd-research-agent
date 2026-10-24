# Discovery to searchable passages

Issue #366, integration PR #363. The verified pre-change gap was that daily discovery updated the corpus, but never called the PMC passage builder or staged `knowledge_base.json`. Abstract retrieval worked independently; it did not prove new Methods/Results ingestion.

## Intended contract

- Daily discovery precedes bounded passage indexing, which precedes workspace/homepage generation.
- The daily batch attempts at most 20 selected papers and has a 900-second subprocess timeout.
- New/unindexed papers take priority. Cached full text is retained on upstream failure rather than replaced with abstracts.
- Bounded selection rotates by UTC day across stale clean-runner state, including unequal retry ages. A one-paper mixed batch alternates discovery/retry days. This avoids permanently repeating an entirely failed batch whose metadata cannot be published; it is not an immediate retry guarantee.
- Corpus, KB and generated workspace are staged together through the existing PR/exact-head release workflow. Unrelated or archived scientific artifacts are not staged.
- Indexing attempt metadata is separate from the last KB content change. Transport failure is not proof that full text is unavailable.
- Partial success publishes valid progress with explicit failure counts. Total failure, corrupt inputs, and timeout stop publication.
- Local passage indexing does not update the optional remote semantic index. Hybrid retrieval must continue to use the saved local KB.

## Verification scope

Offline acceptance must exercise real scout, builder, parser and retrieval functions with synthetic transport, not stub the pipeline itself. It covers source-section provenance, abstract-only papers, outages, cached retention, repeated ingestion and packaged-data retrieval.

The opt-in `scripts/check_live_ingestion.py` probe uses real PubMed/PMC transport with an empty isolated corpus and no model calls. It refuses existing output directories. It checks a specific PMID's Methods and Results against saved passage text and provenance. A pass proves that one paper, newly added to the isolated corpus, can reach local retrieval; it does not prove broad coverage, scientific validity, semantic-index freshness or deployed scheduled execution.

Live probe passed on 2026-10-24 for PMID 41639620 / PMC12964631: 36 sections, 230 chunks; actual Methods and Results retrieved with matching source text and provenance. See `live-receipt.json`. The first probe exposed a verifier bug: incidental headings containing "methods" preceded the actual Methods heading. Exact headings now take priority and source comparisons use the retriever's Unicode normalization; a regression covers both.

Final command: `python3 scripts/check_live_ingestion.py --live --pmid 41639620 --output-dir /private/tmp/hd-ingestion-366-20261024-final`.

Production data was not modified. No model calls were made. The downloaded corpus remains outside the repository. Packaged homepage browser checks passed at 320, 390, 768, and 1440 pixels, including filtering, history, keyboard navigation and no-JavaScript content.

Final verification: `python3 -m unittest discover -s tests -p 'test_*.py'` passed all 395 tests in 95.778 seconds. `python3 scripts/check_site_links.py --local public --skip-api` and `git diff --check` passed. Independent review found retry starvation, malformed cached provenance, and converter-recovery accounting; all three have regression coverage. Focused status screenshots were visually checked at 390 and 1440 pixels. This is draft-PR evidence, not a production deployment receipt.
