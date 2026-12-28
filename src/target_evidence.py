#!/usr/bin/env python3
"""What the public databases say about the genes our drug ideas aim at.

The hypothesis tracker names a target for every idea, but it names it in prose
("GPX4 (glutathione peroxidase 4) / iron-driven lipid peroxidation"), and
nothing in the repo checks that the gene behind the prose is even expressed in
the part of the brain Huntington's disease damages. The striatum, caudate and
putamen, is where HD kills medium spiny neurons, so "is this gene switched on in
striatum and cortex at all" is a fair first question to ask of any idea, and
"does human genetics tie this gene to Huntington's disease" is the second.

This reads the target prose out of ``data/hypotheses_tracker.json``, pulls the
gene symbols out of it conservatively, resolves each symbol against the Open
Targets search index, and keeps the resolution only when the approved symbol
matches the parsed symbol exactly. A target that names a pathway, a cell type or
a protein complex rather than a single gene comes back with no gene, which is
the right answer, recorded with a reason. Nothing is guessed.

For each gene it then writes the Open Targets target facts (biotype,
tractability, drug and clinical candidate count, and the association score with
Huntington disease with its datatype breakdown) and the Human Protein Atlas
brain numbers for basal ganglia and cerebral cortex.

Two honesty rules run through the whole file. A missing Protein Atlas value is
"not recorded", never "not expressed". An association score is a measure of how
much evidence has been published, not a measure of whether a drug will work.

Public databases only. No model, no key, so this belongs on the Jetson with the
other fetching.

Run:  python3 src/target_evidence.py            # write data/target_evidence.json
      python3 src/target_evidence.py --check    # fail if the saved file is stale
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
TRACKER = ROOT / "data" / "hypotheses_tracker.json"
OUTPUT = ROOT / "data" / "target_evidence.json"

OPEN_TARGETS = "https://api.platform.opentargets.org/api/v4/graphql"
OPEN_TARGETS_PAGE = "https://platform.opentargets.org/target/{ensg}"
HPA_JSON = "https://www.proteinatlas.org/{ensg}.json"
HPA_PAGE = "https://www.proteinatlas.org/{ensg}"
# The per-gene Protein Atlas JSON carries the specificity words but not the
# regional numbers, so the numbers come from the search download endpoint.
HPA_NUMBERS = ("https://www.proteinatlas.org/api/search_download.php"
               "?search={ensg}&format=json&compress=no&columns="
               "g,eg,brain_RNA_basal_ganglia,brain_RNA_cerebral_cortex,"
               "t_RNA_basal_ganglia,t_RNA_cerebral_cortex")

# Open Targets answers with an empty row list for EFO_0000199 and with the real
# association for MONDO_0007739, so Huntington disease is addressed by the MONDO
# id here. Checked against the live API, not assumed.
HD_DISEASE_ID = "MONDO_0007739"

TIMEOUT = 60
BATCH = 20            # targets per Open Targets query
SEARCH_BATCH = 25     # aliased search queries per Open Targets query

# nTPM thresholds. The Protein Atlas counts a transcript as detected from about
# 1 nTPM, so below that is "no detectable expression recorded" and the band up
# to 5 is low but real.
DETECTED_NTPM = 1.0
LOW_NTPM = 5.0
# An Open Targets genetic association datatype score at or above this is worth
# calling out on the page. The number is a reporting cut-off we chose, not
# something the database asserts.
STRONG_GENETIC = 0.5

# Gene symbols are read out of free prose, so the parser only accepts tokens
# that are already written like a symbol (upper case letters and digits, at
# most one hyphen).
SYMBOL_RE = re.compile(r"^[A-Z][A-Z0-9]{1,11}(-[A-Z0-9]{1,8})?$")
SPLIT_RE = re.compile(r"[/;,()\[\]+]|\u2014|\u2013|\u2192|->|:")

# Hand-curated exceptions, kept here rather than in a data file because they are
# judgements about wording and belong with the parser that uses them.
#
# ALIASES: a name the tracker uses for a gene whose approved symbol is spelled
# differently. Each one is a plain synonym, never a guess about which member of
# a family was meant.
ALIASES: dict[str, list[str]] = {
    "il-6": ["IL6"],
    "il-1\u03b2": ["IL1B"],
    "il-18": ["IL18"],
    "mtor": ["MTOR"],
    "gsk-3\u03b2": ["GSK3B"],
    "gsk-3b": ["GSK3B"],
    "tdp-43": ["TARDBP"],
    "msh3": ["MSH3"],
    "msh2": ["MSH2"],
    "smarca4": ["SMARCA4"],
    "crym": ["CRYM"],
    "vmat2": ["SLC18A2"],
    "vmat1": ["SLC18A1"],
    "rhes": ["RASD2"],
    "miro1": ["RHOT1"],
    "hip14": ["ZDHHC17"],
    "nrf2": ["NFE2L2"],
    "lsd1": ["KDM1A"],
    "cbp": ["CREBBP"],
    "kat3a": ["CREBBP"],
    "s1r": ["SIGMAR1"],
    "sigma-1 receptor": ["SIGMAR1"],
    "pgc-1\u03b1": ["PPARGC1A"],
    "pol\u03b2": ["POLB"],
    "trkb": ["NTRK2"],
    "trkb receptor": ["NTRK2"],
    "darpp-32": ["PPP1R1B"],
    "klotho": ["KL"],
    "cgas": ["CGAS"],
    "sting": ["STING1"],
    "src": ["SRC"],
    "mhtt": ["HTT"],
    "htt1a": ["HTT"],
    "er\u03b2": ["ESR2"],
    "estrogen receptor beta": ["ESR2"],
    "glp-1 receptor": ["GLP1R"],
    "psd-95": ["DLG4"],
    "drp1": ["DNM1L"],
    "waf1": ["CDKN1A"],
    # Named pairs and trios where every member is unambiguous.
    "msh2-msh3": ["MSH2", "MSH3"],
    "mlh1-pms1": ["MLH1", "PMS1"],
    "mlh1-mlh3": ["MLH1", "MLH3"],
    "pink1-parkin": ["PINK1", "PRKN"],
    "parp1-sirt1": ["PARP1", "SIRT1"],
    "mdm2-p53": ["MDM2", "TP53"],
    "hspb8-bag3-hsc70": ["HSPB8", "BAG3", "HSPA8"],
}

# NOT_GENES: a token that would resolve to a real approved symbol, or that reads
# like one, but does not mean that gene here. Each gets a reason that is shown
# with the record.
NOT_GENES: dict[str, str] = {
    "spn": "names striatal projection neurons, not the SPN gene",
    "chat": "names cholinergic interneurons in this entry, not the CHAT gene alone",
    "pkc": "names the protein kinase C family, not one gene",
    "hdac": "names the HDAC family, not one gene",
    "rab11": "names the RAB11 family, RAB11A and RAB11B, not one gene",
    "ampk": "names a three-subunit complex, not one gene",
    "hsp70": "names a chaperone family, not one gene",
    "c1q": "names the C1q complex, C1QA, C1QB and C1QC, not one gene",
    "nf-kb": "names a transcription factor complex, not one gene",
    "nf-\u03bab": "names a transcription factor complex, not one gene",
    "tam": "names the TAM receptor family, which the entry lists by gene anyway",
    "mef2": "names the MEF2 family, not one gene",
    "creb": "names the CREB family, not one gene",
    "pdgfr": "names the PDGF receptor family, not one gene",
    "vegfr1-3": "names three VEGF receptors, not one gene",
    "sstr1-5": "names five somatostatin receptors, not one gene",
    "gaba-a": "names the GABA-A receptor, a multi-subunit channel, not one gene",
    "ii": "names mitochondrial Complex II, not a gene",
    "are": "names the antioxidant response element, not a gene",
    "re1": "names the RE1 DNA element, not a gene",
    "rem": "names REM sleep, not a gene",
    "casa": "names chaperone-assisted selective autophagy, not a gene",
    "nadh": "names a metabolite, not a gene",
    "kyna": "names kynurenic acid, a metabolite, not a gene",
    "h3k27": "names a histone residue, not a gene",
    "h3k4": "names a histone residue, not a gene",
    "gmp-amp": "part of the full name of cyclic GMP-AMP synthase, gene CGAS",
    "glp-1": "names the GLP-1 peptide; the target here is the receptor GLP1R",
    "d2": "names dopamine D2 receptor pharmacology, whose gene is DRD2",
    "a2a": "names the adenosine A2A receptor, whose gene is ADORA2A",
    "sid1": "part of the full name of SIDT2, which the entry also gives",
    "rg6042": "a drug code, not a gene",
    "spk-10001": "a drug code, not a gene",
}

# Generic abbreviations that look like symbols but never mean a gene here.
STOP_TOKENS = {
    "DNA", "RNA", "MRNA", "CAG", "HD", "CNS", "BBB", "CSF", "ROS", "TCA", "ER",
    "AAV", "AAV5", "ASO", "SNP", "MMR", "ISR", "ALP", "GABA", "NMDA", "NAD",
    "ATP", "RISC", "BAF", "UPS", "SI", "QUIN", "MSN", "MSNS", "PS", "IL",
    "BDNF-TRKB", "US", "UK", "EU", "AB", "SM", "PR", "CSF-1",
}


def _clean(word: str) -> str:
    return word.strip(" .,;:'\"\u2019+*\u2192-")


def gene_candidates(prose: str) -> tuple[list[str], list[dict]]:
    """Gene symbols named in a target description, plus what was turned down.

    Returns (symbols, rejected). Conservative on purpose: anything that is not
    already written like a symbol, or that the curated lists rule out, is left
    out and reported.
    """
    symbols: list[str] = []
    rejected: list[dict] = []

    def add(symbol: str) -> None:
        if symbol not in symbols:
            symbols.append(symbol)

    def note(term: str, reason: str) -> None:
        if not any(r["term"].lower() == term.lower() for r in rejected):
            rejected.append({"term": term, "reason": reason})

    for fragment in SPLIT_RE.split(prose or ""):
        fragment = fragment.strip()
        if not fragment:
            continue
        key = _clean(fragment).lower()
        if key in ALIASES:
            for symbol in ALIASES[key]:
                add(symbol)
            continue
        if key in NOT_GENES:
            note(fragment.strip(), NOT_GENES[key])
            continue
        for word in fragment.split():
            token = _clean(word)
            if not token:
                continue
            low = token.lower()
            if low in ALIASES:
                for symbol in ALIASES[low]:
                    add(symbol)
            elif low in NOT_GENES:
                note(token, NOT_GENES[low])
            elif token.upper() in STOP_TOKENS:
                note(token, "a general abbreviation, not a gene symbol")
            elif SYMBOL_RE.match(token):
                add(token.upper())
    return symbols, rejected


def _post(session: requests.Session, query: str, variables: dict | None,
          retries: int, sleeper) -> dict:
    """One Open Targets POST, retried on 429 and on server errors."""
    body: dict = {"query": query}
    if variables:
        body["variables"] = variables
    last = None
    for attempt in range(retries + 1):
        try:
            response = session.post(OPEN_TARGETS, json=body, timeout=TIMEOUT)
            if response.status_code == 429 or response.status_code >= 500:
                last = RuntimeError(f"HTTP {response.status_code}")
            else:
                response.raise_for_status()
                payload = response.json()
                if payload.get("errors"):
                    raise ValueError(f"GraphQL errors: {payload['errors']}")
                return payload["data"]
        except Exception as exc:  # retried below, raised when attempts run out
            last = exc
        if attempt < retries:
            sleeper(2 ** attempt)
    raise last if last else RuntimeError("Open Targets call failed")


def _get_json(session: requests.Session, url: str, retries: int, sleeper):
    last = None
    for attempt in range(retries + 1):
        try:
            response = session.get(url, timeout=TIMEOUT)
            if response.status_code == 429 or response.status_code >= 500:
                last = RuntimeError(f"HTTP {response.status_code}")
            else:
                response.raise_for_status()
                return response.json()
        except Exception as exc:
            last = exc
        if attempt < retries:
            sleeper(2 ** attempt)
    raise last if last else RuntimeError("Protein Atlas call failed")


SEARCH_FIELDS = ("hits{ id object{ ... on Target "
                 "{ id approvedSymbol approvedName } } }")

TARGET_QUERY = """
query($ids:[String!]!, $efos:[String!]){
  targets(ensemblIds:$ids){
    id approvedSymbol approvedName biotype
    tractability{ modality label value }
    drugAndClinicalCandidates{ count }
    associatedDiseases(Bs:$efos, page:{index:0,size:1}){
      rows{ disease{ id name } score datatypeScores{ id score }
            datasourceScores{ id score } }
    }
  }
}"""


def resolve_symbols(symbols: list[str], session: requests.Session,
                    errors: list[str], retries: int, sleeper,
                    delay: float) -> tuple[dict[str, str], dict[str, str]]:
    """Symbol -> Ensembl gene id, keeping exact approved-symbol matches only.

    Returns (resolved, unresolved_reasons). A near miss, say FSCN1 coming back
    for FAN1, is never kept: the search index is only trusted when the approved
    symbol equals the symbol we asked for.
    """
    resolved: dict[str, str] = {}
    unresolved: dict[str, str] = {}
    for start in range(0, len(symbols), SEARCH_BATCH):
        chunk = symbols[start:start + SEARCH_BATCH]
        parts = []
        for index, symbol in enumerate(chunk):
            escaped = json.dumps(symbol)
            parts.append(f'a{index}: search(queryString:{escaped}, '
                         f'entityNames:["target"], page:{{index:0,size:5}})'
                         f'{{ {SEARCH_FIELDS} }}')
        query = "query{\n" + "\n".join(parts) + "\n}"
        try:
            data = _post(session, query, None, retries, sleeper)
        except Exception as exc:
            errors.append(f"search {chunk[0]}..{chunk[-1]}: "
                          f"{type(exc).__name__}: {exc}")
            for symbol in chunk:
                unresolved[symbol] = "the Open Targets search call failed"
            continue
        for index, symbol in enumerate(chunk):
            hits = (data.get(f"a{index}") or {}).get("hits") or []
            match = None
            for hit in hits:
                obj = hit.get("object") or {}
                approved = obj.get("approvedSymbol") or ""
                if approved.lower() == symbol.lower():
                    match = obj.get("id")
                    break
            if match:
                resolved[symbol] = match
            else:
                near = sorted({(h.get("object") or {}).get("approvedSymbol")
                               for h in hits
                               if (h.get("object") or {}).get("approvedSymbol")})
                unresolved[symbol] = (
                    "no gene in Open Targets carries this approved symbol"
                    + (f"; nearest search hits were {', '.join(near)}"
                       if near else ""))
        if delay:
            sleeper(delay)
    return resolved, unresolved


def _tractability(rows: list[dict]) -> dict:
    """The tractability buckets that are true, grouped by modality."""
    modalities = {"SM": "small_molecule", "AB": "antibody", "PR": "protac",
                  "OC": "other_clinical"}
    out: dict[str, list[str]] = {}
    for row in rows or []:
        if not row.get("value"):
            continue
        key = modalities.get(row.get("modality"), row.get("modality") or "other")
        out.setdefault(key, []).append(row.get("label") or "")
    return {k: sorted(v) for k, v in sorted(out.items())}


def fetch_targets(ensgs: list[str], session: requests.Session,
                  errors: list[str], retries: int, sleeper,
                  delay: float) -> dict[str, dict]:
    """Open Targets facts for each Ensembl gene id, in batches."""
    found: dict[str, dict] = {}
    for start in range(0, len(ensgs), BATCH):
        chunk = ensgs[start:start + BATCH]
        try:
            data = _post(session, TARGET_QUERY,
                         {"ids": chunk, "efos": [HD_DISEASE_ID]},
                         retries, sleeper)
        except Exception as exc:
            errors.append(f"targets {chunk[0]}..{chunk[-1]}: "
                          f"{type(exc).__name__}: {exc}")
            continue
        for target in data.get("targets") or []:
            if not target or not target.get("id"):
                continue
            rows = ((target.get("associatedDiseases") or {}).get("rows")) or []
            row = rows[0] if rows else None
            association = {
                "disease_id": HD_DISEASE_ID,
                "score": None,
                "datatype_scores": {},
                "datasource_scores": {},
            }
            if row:
                association["score"] = row.get("score")
                association["datatype_scores"] = {
                    d["id"]: d["score"] for d in row.get("datatypeScores") or []}
                association["datasource_scores"] = {
                    d["id"]: d["score"] for d in row.get("datasourceScores") or []}
            found[target["id"]] = {
                "symbol": target.get("approvedSymbol"),
                "approved_name": target.get("approvedName"),
                "biotype": target.get("biotype"),
                "tractability": _tractability(target.get("tractability")),
                "drug_and_clinical_candidates":
                    (target.get("drugAndClinicalCandidates") or {}).get("count"),
                "hd_association": association,
            }
        for missing in chunk:
            if missing not in found:
                errors.append(f"targets {missing}: Open Targets returned no "
                              f"record for this gene id")
        if delay:
            sleeper(delay)
    return found


def _to_float(value) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def fetch_expression(ensg: str, session: requests.Session, errors: list[str],
                     retries: int, sleeper, delay: float) -> dict:
    """Protein Atlas brain fields for one gene.

    Every value defaults to None, which the output reports as not recorded. An
    absent number never becomes a claim that the gene is switched off.
    """
    record = {
        "rna_tissue_specificity": None,
        "rna_tissue_distribution": None,
        "rna_brain_regional_specificity": None,
        "rna_brain_regional_distribution": None,
        "brain_expression_cluster": None,
        "brain_basal_ganglia_ntpm": None,
        "brain_cerebral_cortex_ntpm": None,
        "consensus_basal_ganglia_ntpm": None,
        "consensus_cerebral_cortex_ntpm": None,
    }
    try:
        page = _get_json(session, HPA_JSON.format(ensg=ensg), retries, sleeper)
        if isinstance(page, dict):
            record["rna_tissue_specificity"] = page.get("RNA tissue specificity")
            record["rna_tissue_distribution"] = page.get("RNA tissue distribution")
            record["rna_brain_regional_specificity"] = page.get(
                "RNA brain regional specificity")
            record["rna_brain_regional_distribution"] = page.get(
                "RNA brain regional distribution")
            record["brain_expression_cluster"] = page.get(
                "Brain expression cluster")
    except Exception as exc:
        errors.append(f"protein atlas {ensg}: {type(exc).__name__}: {exc}")
    if delay:
        sleeper(delay)
    try:
        rows = _get_json(session, HPA_NUMBERS.format(ensg=ensg), retries, sleeper)
        row = rows[0] if isinstance(rows, list) and rows else {}
        record["brain_basal_ganglia_ntpm"] = _to_float(
            row.get("Brain RNA - basal ganglia [nTPM]"))
        record["brain_cerebral_cortex_ntpm"] = _to_float(
            row.get("Brain RNA - cerebral cortex [nTPM]"))
        record["consensus_basal_ganglia_ntpm"] = _to_float(
            row.get("Tissue RNA - basal ganglia [nTPM]"))
        record["consensus_cerebral_cortex_ntpm"] = _to_float(
            row.get("Tissue RNA - cerebral cortex [nTPM]"))
    except Exception as exc:
        errors.append(f"protein atlas numbers {ensg}: "
                      f"{type(exc).__name__}: {exc}")
    if delay:
        sleeper(delay)
    return record


def expression_verdict(expression: dict) -> dict:
    """Turn the two brain numbers into one careful sentence.

    The Protein Atlas brain atlas groups caudate, putamen and nucleus accumbens
    together as basal ganglia, so that is the closest public read-out for the
    striatum. When no number is recorded the verdict says so and claims nothing.
    """
    def highest(*keys):
        values = [expression.get(k) for k in keys]
        values = [v for v in values if v is not None]
        return max(values) if values else None

    # The brain atlas and the consensus tissue set do not always agree, so the
    # higher of the two is used. Reporting a gene as switched off because one
    # of two datasets reads low would overstate what the data says.
    striatum = highest("brain_basal_ganglia_ntpm",
                       "consensus_basal_ganglia_ntpm")
    cortex = highest("brain_cerebral_cortex_ntpm",
                     "consensus_cerebral_cortex_ntpm")

    if striatum is None and cortex is None:
        return {"status": "not_recorded",
                "striatum_ntpm": None,
                "cortex_ntpm": None,
                "note": ("The Human Protein Atlas has no brain RNA value for "
                         "this gene, so expression in striatum and cortex is "
                         "not recorded. That is a gap in the data, not a "
                         "finding.")}
    highest = max(v for v in (striatum, cortex) if v is not None)
    if highest < DETECTED_NTPM:
        status, note = "no_detectable_expression", (
            "No Protein Atlas reading for striatum or cortex reaches the level "
            "the atlas treats as detected, so no expression is recorded there.")
    elif highest < LOW_NTPM:
        status, note = "low", (
            "The brain readings are low but above the detection level, so the "
            "gene is present in striatum or cortex in small amounts.")
    else:
        status, note = "expressed", (
            "The gene is expressed in striatum or cortex at a level the "
            "Protein Atlas reports plainly.")
    return {"status": status, "striatum_ntpm": striatum,
            "cortex_ntpm": cortex, "note": note}


def tracked_targets(hypotheses: list[dict] | None = None) -> list[dict]:
    """Every tracked idea with the target prose we have to read."""
    if hypotheses is None:
        hypotheses = json.loads(TRACKER.read_text()).get("hypotheses", [])
    rows = []
    for item in hypotheses:
        if not item.get("id"):
            continue
        rows.append({"id": item["id"], "drug": item.get("drug", ""),
                     "target": item.get("target", "")})
    return rows


def _summarise(by_gene: dict, by_hypothesis: dict) -> dict:
    retire: list[dict] = []
    not_recorded: list[dict] = []
    strong: list[dict] = []
    for symbol, record in sorted(by_gene.items()):
        verdict = record["expression_verdict"]
        entry = {"gene": symbol,
                 "hypotheses": record["hypotheses"],
                 "striatum_ntpm": verdict["striatum_ntpm"],
                 "cortex_ntpm": verdict["cortex_ntpm"]}
        if verdict["status"] in {"no_detectable_expression", "low"}:
            retire.append(dict(entry, expression=verdict["status"]))
        elif verdict["status"] == "not_recorded":
            not_recorded.append(entry)
        genetic = (record["hd_association"]["datatype_scores"]
                   .get("genetic_association"))
        if genetic is not None and genetic >= STRONG_GENETIC:
            strong.append({"gene": symbol,
                           "hypotheses": record["hypotheses"],
                           "genetic_association_score": genetic,
                           "overall_association_score":
                               record["hd_association"]["score"]})
    strong.sort(key=lambda r: r["genetic_association_score"], reverse=True)

    with_gene = [h for h, row in by_hypothesis.items() if row["genes"]]
    return {
        "ideas_tracked": len(by_hypothesis),
        "ideas_with_a_resolved_gene": len(with_gene),
        "ideas_with_no_gene": sorted(set(by_hypothesis) - set(with_gene)),
        "genes_resolved": len(by_gene),
        "genes_poorly_expressed_in_striatum_and_cortex": retire,
        "genes_with_no_expression_recorded": not_recorded,
        "genes_with_strong_hd_genetic_association": strong,
        "how_to_read_this": (
            "A gene in the poorly expressed list is a candidate for a second "
            "look, because a drug that acts on a gene the striatum and cortex "
            "barely switch on has further to travel to help. It is a prompt to "
            "check, not a verdict: bulk RNA misses small cell populations, and "
            "some targets act from outside the brain. A gene in the no "
            "expression recorded list has no Protein Atlas brain reading at "
            "all, which says nothing either way. A strong genetic association "
            "score means human genetic evidence linking the gene to "
            "Huntington's disease has been published and curated, not that a "
            "drug against it will work."),
    }


def collect(session: requests.Session | None = None,
            hypotheses: list[dict] | None = None,
            delay: float = 0.2,
            retries: int = 3,
            sleeper=time.sleep) -> dict:
    own = session is None
    session = session or requests.Session()
    if own:
        session.headers["User-Agent"] = "hd-research-hub/1.0"

    errors: list[str] = []
    ideas = tracked_targets(hypotheses)

    # 1. Read the prose.
    parsed: dict[str, dict] = {}
    wanted: list[str] = []
    for idea in ideas:
        symbols, rejected = gene_candidates(idea["target"])
        parsed[idea["id"]] = {"drug": idea["drug"], "target": idea["target"],
                              "parsed_symbols": symbols, "not_genes": rejected}
        for symbol in symbols:
            if symbol not in wanted:
                wanted.append(symbol)

    # 2. Resolve symbols to gene ids, exact approved symbol only.
    resolved, unresolved = resolve_symbols(sorted(wanted), session, errors,
                                           retries, sleeper, delay)

    # 3. Open Targets facts, then Protein Atlas brain numbers.
    facts = fetch_targets(sorted(set(resolved.values())), session, errors,
                          retries, sleeper, delay)
    expression = {ensg: fetch_expression(ensg, session, errors, retries,
                                         sleeper, delay)
                  for ensg in sorted(facts)}

    by_gene: dict[str, dict] = {}
    for symbol, ensg in sorted(resolved.items()):
        fact = facts.get(ensg)
        if not fact:
            continue
        expr = expression.get(ensg, {})
        by_gene[symbol] = {
            "symbol": fact["symbol"] or symbol,
            "ensembl_id": ensg,
            "approved_name": fact["approved_name"],
            "biotype": fact["biotype"],
            "tractability": fact["tractability"],
            "drug_and_clinical_candidates": fact["drug_and_clinical_candidates"],
            "hd_association": fact["hd_association"],
            "expression": expr,
            "expression_verdict": expression_verdict(expr),
            "hypotheses": [],
            "source_urls": {
                "biotype": OPEN_TARGETS_PAGE.format(ensg=ensg),
                "tractability": OPEN_TARGETS_PAGE.format(ensg=ensg),
                "drug_and_clinical_candidates":
                    OPEN_TARGETS_PAGE.format(ensg=ensg),
                "hd_association": OPEN_TARGETS_PAGE.format(ensg=ensg),
                "expression": HPA_PAGE.format(ensg=ensg),
                "expression_verdict": HPA_PAGE.format(ensg=ensg),
            },
        }

    by_hypothesis: dict[str, dict] = {}
    for idea in ideas:
        row = parsed[idea["id"]]
        genes = [s for s in row["parsed_symbols"] if s in by_gene]
        missing = [{"term": s, "reason": unresolved.get(
            s, "resolved to a gene the databases had no record for")}
            for s in row["parsed_symbols"] if s not in by_gene]
        by_hypothesis[idea["id"]] = {
            "drug": row["drug"],
            "target": row["target"],
            "genes": genes,
            "no_gene_found": row["not_genes"] + missing,
        }
        for symbol in genes:
            by_gene[symbol]["hypotheses"].append(idea["id"])

    return {
        "what_this_is": (
            "Public target-level evidence for the genes our tracked drug ideas "
            "aim at: whether the gene is expressed in the striatum and cortex, "
            "the parts of the brain Huntington's disease damages, and how much "
            "published evidence ties it to Huntington's disease."),
        "method": (
            "Gene symbols are read out of the target prose in "
            "data/hypotheses_tracker.json conservatively, then resolved with "
            "the Open Targets search index. A resolution is kept only when the "
            "approved symbol matches the parsed symbol exactly, so a near miss "
            "is dropped rather than guessed at. Target facts and the "
            "Huntington disease association come from Open Targets, addressed "
            "by the MONDO id, and the brain RNA numbers come from the Human "
            "Protein Atlas. The Protein Atlas brain atlas reports caudate, "
            "putamen and nucleus accumbens together as basal ganglia, so that "
            "is the closest public read-out for the striatum. A value the "
            "Protein Atlas does not carry is recorded as not recorded, which "
            "is not the same as not expressed."),
        "sources": [
            {"name": "Open Targets Platform",
             "url": "https://platform.opentargets.org/",
             "licence": "CC0 1.0"},
            {"name": "Human Protein Atlas",
             "url": "https://www.proteinatlas.org/",
             "licence": "CC BY-SA 3.0, attribution required"},
            {"name": "HD Research Hub hypothesis tracker",
             "url": "https://hdresearch.xyz/hypotheses.html",
             "licence": "this repository"},
        ],
        "disease": {"id": HD_DISEASE_ID, "name": "Huntington disease"},
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "errors": errors,
        "by_gene": by_gene,
        "by_hypothesis": by_hypothesis,
        "summary": _summarise(by_gene, by_hypothesis),
    }


def facts_only(data: dict) -> dict:
    """The parts worth comparing, with the timestamp and the errors left out."""
    return {"by_gene": data.get("by_gene"),
            "by_hypothesis": data.get("by_hypothesis"),
            "summary": data.get("summary")}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="fail if the saved target evidence is stale")
    args = ap.parse_args()

    fresh = collect()
    for error in fresh["errors"]:
        print(f"  {error}", file=sys.stderr)

    if args.check:
        if not OUTPUT.exists():
            print("data/target_evidence.json is missing.", file=sys.stderr)
            return 1
        saved = json.loads(OUTPUT.read_text())
        # Compare the facts, not the timestamp.
        if facts_only(saved) != facts_only(fresh):
            print("Target evidence has changed. Run src/target_evidence.py.",
                  file=sys.stderr)
            return 1
        print("Target evidence is up to date.")
        return 0

    if not fresh["by_gene"]:
        print("No gene resolved at all. Keeping the saved file.",
              file=sys.stderr)
        return 1

    OUTPUT.write_text(json.dumps(fresh, indent=2, ensure_ascii=False) + "\n")
    summary = fresh["summary"]
    print(f"Wrote {OUTPUT.relative_to(ROOT)} "
          f"({summary['genes_resolved']} genes from "
          f"{summary['ideas_with_a_resolved_gene']} of "
          f"{summary['ideas_tracked']} ideas)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
