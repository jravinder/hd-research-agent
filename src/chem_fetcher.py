#!/usr/bin/env python3
"""Chemistry for the tracked drug ideas: what each molecule actually is.

The drug ideas tracker carries 111 candidates and ``data/hypothesis_routes.json``
sorts them by how a drug would reach the brain. That sort is our own reading of
each drug's class. This fills the gap underneath it with measured structure and
computed descriptors from public chemistry databases, so "a pill, but brain
exposure is unsettled" stops being an opinion and starts carrying numbers a
reader can check.

For every molecule named in a tracked idea it records, where the databases hold
one: molecular weight, calculated logP, topological polar surface area, hydrogen
bond donors and acceptors, rotatable bonds, Lipinski violations, what kind of
molecule it is (small molecule, antibody, oligonucleotide, protein) and how far
it has travelled clinically. From four of those it computes a CNS-MPO style
score.

Two honesty rules the rest of the file keeps:

* **A computed descriptor is a prediction, never a measurement.** logP here is
  calculated from the structure; nobody put the compound in octanol and water.
  Every number carries its source and the page says which are computed.
* **A name is only matched when it matches exactly.** ChEMBL is asked for an
  exact preferred-name or synonym match, case ignored. Nothing is guessed from a
  near miss, so a tracked idea that names a mechanism rather than a molecule
  comes back with no chemistry, which is the true answer.

Public APIs, no key, no model, so this belongs on the Jetson with the other
fetching.

Run:  python3 src/chem_fetcher.py            # write data/drug_chemistry.json
      python3 src/chem_fetcher.py --check    # fail if the saved file is stale
      python3 src/chem_fetcher.py --names    # print the molecule names parsed out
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
DATA = ROOT / "data"
TRACKER = DATA / "hypotheses_tracker.json"
OVERRIDES = DATA / "molecule_overrides.json"
ROUTES = DATA / "hypothesis_routes.json"
OUTPUT = DATA / "drug_chemistry.json"

CHEMBL = "https://www.ebi.ac.uk/chembl/api/data/molecule"
CHEMBL_PAGE = "https://www.ebi.ac.uk/chembl/compound_report_card/{cid}/"
PUBCHEM = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound"
PUBCHEM_PAGE = "https://pubchem.ncbi.nlm.nih.gov/compound/{cid}"
TIMEOUT = 30

# Words that mark a token as a class of drugs rather than one molecule. A
# tracked idea like "Ferroptosis inhibitors (Ferrostatin-1, Deferiprone)" should
# yield the two molecules and not the phrase around them.
CLASS_WORDS = {
    "inhibitor", "inhibitors", "agonist", "agonists", "antagonist",
    "antagonists", "modulator", "modulators", "activator", "activators",
    "blocker", "blockers", "opener", "openers", "enhancer", "enhancers",
    "restorer", "restorers", "stabilizer", "stabilizers", "stabiliser",
    "stabilisers", "inducer", "inducers", "analog", "analogs", "analogue",
    "analogues", "mimetic", "mimetics", "chelator", "chelators", "disruptor",
    "disruptors", "reducer", "reducers", "protector", "protectors",
    "neutralizing", "neutralising", "selective", "targeting", "mediated",
    "therapy", "therapies", "therapeutic", "therapeutics", "treatment",
    "pathway", "pathways", "axis", "cascade", "complex", "circuit", "series",
    "class", "compound", "compounds", "derivative", "derivatives", "agent",
    "agents", "delivery", "editing", "silencing", "lowering", "replacement",
    "training", "approach", "approaches", "support", "preservation",
    "modulation", "repair", "rescue", "masking", "contraction", "restoration",
    "fidelity", "expression", "receptor", "receptors", "protein", "proteins",
    "gene", "genes", "cell", "cells", "vesicle", "vesicles", "exosome",
    "exosomes", "antibody", "antibodies", "mab", "mabs", "aso", "asos",
    "sirna", "mirna", "oligonucleotide", "oligonucleotides", "probiotic",
    "probiotics", "nanoparticle", "nanoparticles", "capsid", "ultrasound",
    "neuromodulation", "physiotherapy", "cueing", "app", "device", "surgery",
    "transplant", "transplants", "stem", "ipsc", "aav", "crispr", "cas9",
    "cas13", "nickase", "protac", "protacs", "peptide", "peptides",
    "hormone", "hormones", "secretome", "hepatokine", "hepatokines",
    "intrabody", "glycopeptide", "glycoconjugate", "vitamin", "cofactor",
    "dosing", "optimized", "candidate", "candidates", "platform", "tool",
    "high", "dose", "soluble", "recombinant", "engineered", "synthetic",
    "artificial", "divalent", "stereopure", "isozyme", "subunit", "domain",
    "model", "models", "flag", "caution", "sparing", "immunomodulation",
    "depletion", "knockdown", "co", "like", "oral", "intranasal", "pallidal",
    "regulator", "regulators", "binder", "binders", "pam", "pams", "nam",
    "macrophage", "flavonoids", "statins", "serms", "rnai", "module",
    "discrimination", "amplifier", "inducer", "co-inducer", "crystallin",
    "trafficking", "repression", "as", "for", "non-pharmacological",
    "fda-approved", "atypical", "antipsychotic", "nuclease",
}

# Companies and sponsors named inside a drug field. None of them is a molecule.
SPONSORS = {
    "novartis", "roche", "bayer", "askbio", "sarepta", "alnylam", "uniqure",
    "spark therapeutics", "som biotech", "vico therapeutics", "rgenta",
    "rgenta therapeutics", "ionis", "wave", "ntrc", "hoffmann-la roche",
    "exorna", "sarepta therapeutics", "pfizer", "takeda", "biogen",
}

# Tokens that are a database's name for something else, or too generic to match
# safely. Matching any of these by name returns a real but wrong molecule.
STOP_NAMES = {
    "nac", "ps", "ev", "evs", "cst14", "cst17", "cp2", "lbgp", "rkl", "bbm",
    "rac", "lifu", "ara", "araa", "tfp5", "c2-8", "iox3", "sm", "ab", "pna",
    "ir", "hd", "htt", "mpo", "tca", "bdnf", "trkb", "pde10a", "gpx4",
    # BAM here means border-associated macrophage. ChEMBL reads it as
    # N-benzylamphetamine, which has nothing to do with the idea.
    "bam",
}

USER_AGENT = "hd-research-hub/1.0 (https://hdresearch.xyz)"

# Wager's CNS-MPO reads six properties. Two of them, logD at pH 7.4 and the most
# basic pKa, are not in either public database for most of these molecules, so
# this computes the other four and says so everywhere it is shown. A score is
# out of 4, not out of 6, and the two are not comparable.
MPO_PARAMETERS = ["mw", "clogp", "tpsa", "hbd"]
MPO_MAX = 4.0


def _ramp(value: float, good: float, bad: float) -> float:
    """1.0 at the desirable end, 0.0 past the undesirable end, linear between."""
    if good < bad:
        if value <= good:
            return 1.0
        if value >= bad:
            return 0.0
        return (bad - value) / (bad - good)
    if value >= good:
        return 1.0
    if value <= bad:
        return 0.0
    return (value - bad) / (good - bad)


def mpo_parts(mw, clogp, tpsa, hbd) -> dict:
    """Wager desirability for the four parameters both databases carry.

    Thresholds follow Wager et al. 2010, ACS Chem. Neurosci. 1:435: molecular
    weight desirable at or under 360 and worthless past 500, calculated logP
    desirable at or under 3 and worthless past 5, polar surface area desirable
    between 40 and 90, hydrogen bond donors desirable at or under 0.5 and
    worthless past 3.5.
    """
    parts: dict[str, float | None] = {}
    parts["mw"] = None if mw is None else round(_ramp(mw, 360.0, 500.0), 2)
    parts["clogp"] = None if clogp is None else round(_ramp(clogp, 3.0, 5.0), 2)
    if tpsa is None:
        parts["tpsa"] = None
    elif 40.0 <= tpsa <= 90.0:
        parts["tpsa"] = 1.0
    elif tpsa < 40.0:
        parts["tpsa"] = round(_ramp(tpsa, 40.0, 20.0), 2)
    else:
        parts["tpsa"] = round(_ramp(tpsa, 90.0, 120.0), 2)
    parts["hbd"] = None if hbd is None else round(_ramp(float(hbd), 0.5, 3.5), 2)
    return parts


def mpo_score(parts: dict) -> float | None:
    values = [parts.get(k) for k in MPO_PARAMETERS]
    if any(v is None for v in values):
        return None
    return round(sum(values), 2)


def mpo_verdict(score: float | None) -> str:
    """One sentence a non-chemist can act on, hedged as a prediction."""
    if score is None:
        return ("Not enough descriptors in the public databases to score this "
                "molecule.")
    if score >= 3.0:
        return ("Size, greasiness, polar surface and hydrogen bond donors are "
                "all in the range that tends to cross into the brain. That is "
                "a structural prediction, not a measurement in people.")
    if score >= 2.0:
        return ("Borderline on structure. Some properties favour crossing into "
                "the brain and some work against it, so brain exposure has to "
                "be measured rather than assumed.")
    return ("Structure works against crossing into the brain. A molecule can "
            "still get in despite this, through a transporter or at high dose, "
            "but the burden of proof sits here.")


# Molecule types the chemistry descriptors do not apply to. A 150 kDa antibody
# has no useful logP, and reporting one would be worse than reporting nothing.
NON_SMALL = {
    "Antibody": "an antibody, far too large to cross on its own",
    "Oligonucleotide": "an oligonucleotide, which needs injection into the "
                       "spinal fluid or a delivery vehicle",
    "Protein": "a protein, far too large to cross on its own",
    "Enzyme": "an enzyme, far too large to cross on its own",
    "Cell": "a cell therapy",
    "Gene": "a gene therapy",
    "Unknown": "of an unrecorded type",
}


def candidate_names(drug: str, target: str = "") -> list[str]:
    """Molecule names parsed out of a tracker ``drug`` field.

    The field is prose: "Ferroptosis inhibitors (Ferrostatin-1, Liproxstatin-1,
    Deferiprone, GPX4 activators)". Split it into the part before the brackets
    and each bracketed list, then keep only the tokens that look like one
    molecule's name rather than a class of them.
    """
    text = str(drug or "")
    segments = []
    depth = 0
    buf = ""
    for ch in text:
        if ch in "([":
            if depth == 0:
                segments.append(buf)
                buf = ""
            else:
                buf += ch
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
            if depth == 0:
                segments.append(buf)
                buf = ""
            else:
                buf += ch
        else:
            buf += ch
    segments.append(buf)

    target_words = {w.lower() for w in re.findall(r"[A-Za-z0-9-]+", target or "")}
    names: list[str] = []

    def keep(token: str) -> None:
        if token and token not in names:
            names.append(token)

    def usable(token: str, words: list[str]) -> bool:
        if not token or len(token) < 3:
            return False
        if token.lower() in STOP_NAMES or token.lower() in SPONSORS:
            return False
        # A name is three letters together (deferiprone), or letters with a
        # number (LM22A-4, SCH-58261, H-151). Anything else is not a name.
        if not (re.search(r"[A-Za-z]{3}", token)
                or re.search(r"[A-Za-z]{2}.*\d", token)
                or re.match(r"^[A-Za-z]{1,4}[- ]?\d{2,}$", token)):
            return False
        # A bare gene or target name from the same row is not a drug.
        if len(words) == 1 and token.lower() in target_words and token.isupper():
            return False
        return True

    for segment in segments:
        # Split on the list separators, but not on a comma inside a number such
        # as the 7,8 of 7,8-DHF.
        for raw in re.split(r"[/;]|,(?!\s*\d)| and | or | \+ ", segment):
            token = raw.strip().strip(".\u2014-\u2013 ").strip()
            token = re.sub(r"^(e\.g\.|such as|including|i\.e\.)\s+", "", token,
                           flags=re.I).strip()
            words = token.split()
            if len(words) > 3 or not words:
                continue
            lowered = [w.lower().strip("()-") for w in words]
            if any(w in CLASS_WORDS for w in lowered):
                # "farnesyltransferase inhibitor lonafarnib" names a class and
                # then the molecule. Keep the trailing word when it is a name in
                # its own right; drop "GPX4 activators", whose trailing word is
                # the class itself.
                last = words[-1].strip("()")
                if (len(words) > 1 and last.lower() not in CLASS_WORDS
                        and len(last) >= 5 and usable(last, [last])):
                    keep(last)
                continue
            if usable(token, words):
                keep(token)
    return names


def _get(session: requests.Session, url: str, params: dict | None = None,
         attempts: int = 3) -> dict | None:
    """One GET with backoff.

    Returns None only for a 404, which means the database genuinely has no
    such record. Anything else raises once the retries are spent, because a
    database that is busy must never be read as a database that says no.
    """
    last = "no answer"
    for attempt in range(attempts):
        try:
            response = session.get(url, params=params, timeout=TIMEOUT)
            if response.status_code == 404:
                return None
            if response.status_code in (429, 500, 502, 503, 504):
                last = f"HTTP {response.status_code}"
                time.sleep(1.5 * (attempt + 1))
                continue
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as exc:
            last = type(exc).__name__
            if attempt == attempts - 1:
                break
            time.sleep(1.5 * (attempt + 1))
    raise requests.RequestException(f"{url.split('/')[2]} answered {last}.")


def _number(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def from_chembl(name: str, session: requests.Session) -> dict | None:
    """Look a name up in ChEMBL, exact match on preferred name or synonym."""
    for field in ("pref_name__iexact", "molecule_synonyms__molecule_synonym__iexact"):
        payload = _get(session, CHEMBL, {field: name, "format": "json", "limit": 5})
        molecules = (payload or {}).get("molecules") or []
        if not molecules:
            continue
        molecules.sort(key=lambda m: (
            0 if (m.get("molecule_hierarchy") or {}).get("parent_chembl_id")
            == m.get("molecule_chembl_id") else 1,
            -(_number(m.get("max_phase")) or 0),
        ))
        molecule = molecules[0]
        # A brand name often resolves to the salt that is sold rather than to
        # the active molecule. Follow the hierarchy to the parent, so that
        # "INGREZZA" and "valbenazine" are one record with one set of numbers.
        parent = (molecule.get("molecule_hierarchy") or {}).get("parent_chembl_id")
        if parent and parent != molecule.get("molecule_chembl_id"):
            payload = _get(session, f"{CHEMBL}/{parent}.json")
            if payload and payload.get("molecule_chembl_id"):
                molecule = payload
        return shape_chembl(name, molecule)
    return None


def shape_chembl(name: str, molecule: dict) -> dict:
    props = molecule.get("molecule_properties") or {}
    cid = molecule.get("molecule_chembl_id")
    mw = _number(props.get("full_mwt"))
    clogp = _number(props.get("alogp"))
    tpsa = _number(props.get("psa"))
    hbd = _int(props.get("hbd"))
    record = {
        "name": name,
        "database_name": (molecule.get("pref_name") or name).title(),
        "molecule_type": molecule.get("molecule_type") or "Unknown",
        "max_phase": _number(molecule.get("max_phase")),
        "formula": props.get("full_molformula"),
        "mw": mw,
        "clogp": clogp,
        "tpsa": tpsa,
        "hbd": hbd,
        "hba": _int(props.get("hba")),
        "rotatable_bonds": _int(props.get("rtb")),
        "aromatic_rings": _int(props.get("aromatic_rings")),
        "lipinski_violations": _int(props.get("num_ro5_violations")),
        "qed": _number(props.get("qed_weighted")),
        "source": "ChEMBL",
        "source_id": cid,
        "source_url": CHEMBL_PAGE.format(cid=cid) if cid else None,
    }
    return finish(record)


def from_pubchem(name: str, session: requests.Session,
                 state: dict | None = None) -> dict | None:
    """PubChem fallback, for molecules ChEMBL does not name.

    Tool compounds like ferrostatin-1 and natural products like urolithin A are
    in PubChem and not in ChEMBL under that name. PubChem's descriptor set
    covers the four CNS-MPO parameters, so the score stays comparable.
    """
    state = state if state is not None else {}
    # PubChem rate-limits by address. From a shared address every call can come
    # back busy, and retrying each of a hundred names turns a two minute run
    # into twenty. After five faults in a row, stop asking for this run.
    if state.get("pubchem_faults", 0) >= 5:
        raise requests.RequestException(
            "PubChem answered busy five times in a row, so the rest of the run "
            "used ChEMBL only. Molecules only PubChem carries are missing from "
            "this file.")
    props = ("MolecularWeight,XLogP,TPSA,HBondDonorCount,HBondAcceptorCount,"
             "RotatableBondCount,MolecularFormula")
    try:
        payload = _get(session, f"{PUBCHEM}/name/{requests.utils.quote(name)}"
                                f"/property/{props}/JSON")
    except requests.RequestException:
        state["pubchem_faults"] = state.get("pubchem_faults", 0) + 1
        raise
    if payload and payload.get("Fault"):
        # PubChem answers a shared or busy address with a Fault body rather
        # than an error status. Treat it as no answer, never as no molecule.
        state["pubchem_faults"] = state.get("pubchem_faults", 0) + 1
        raise requests.RequestException(
            f"PubChem answered "
            f"{(payload['Fault'] or {}).get('Code') or 'with a fault'} rather "
            f"than a molecule record.")
    rows = ((payload or {}).get("PropertyTable") or {}).get("Properties") or []
    if not rows:
        return None
    state["pubchem_faults"] = 0
    row = rows[0]
    cid = row.get("CID")
    record = {
        "name": name,
        "database_name": name.title(),
        # PubChem does not classify a molecule the way ChEMBL does. Everything
        # it answers for by name with these descriptors is a defined structure.
        "molecule_type": "Small molecule",
        "max_phase": None,
        "formula": row.get("MolecularFormula"),
        "mw": _number(row.get("MolecularWeight")),
        "clogp": _number(row.get("XLogP")),
        "tpsa": _number(row.get("TPSA")),
        "hbd": _int(row.get("HBondDonorCount")),
        "hba": _int(row.get("HBondAcceptorCount")),
        "rotatable_bonds": _int(row.get("RotatableBondCount")),
        "aromatic_rings": None,
        "lipinski_violations": None,
        "qed": None,
        "source": "PubChem",
        "source_id": str(cid) if cid else None,
        "source_url": PUBCHEM_PAGE.format(cid=cid) if cid else None,
    }
    return finish(record)


def finish(record: dict) -> dict:
    """Add the computed score and the plain-language verdict to a record."""
    kind = record.get("molecule_type") or "Unknown"
    if kind in NON_SMALL:
        record["mpo_parts"] = {}
        record["mpo_score"] = None
        record["verdict"] = (
            f"Not a small molecule: this is {NON_SMALL[kind]}. Size and polarity "
            "descriptors do not apply, and the route into the brain is the whole "
            "question for it.")
        return record
    parts = mpo_parts(record.get("mw"), record.get("clogp"),
                      record.get("tpsa"), record.get("hbd"))
    score = mpo_score(parts)
    record["mpo_parts"] = parts
    record["mpo_score"] = score
    record["verdict"] = mpo_verdict(score)
    return record


def load(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text())


def collect(session: requests.Session | None = None,
            ideas: list[dict] | None = None,
            overrides: dict | None = None,
            routes: dict | None = None) -> dict:
    own = session is None
    session = session or requests.Session()
    if own:
        session.headers["User-Agent"] = USER_AGENT
    if ideas is None:
        ideas = load(TRACKER).get("hypotheses") or []
    if overrides is None:
        overrides = load(OVERRIDES).get("ideas") or {}
    if routes is None:
        routes = (load(ROUTES).get("routes") or {})

    resolved: dict[str, dict | None] = {}
    out_ideas: dict[str, dict] = {}
    errors: list[str] = []
    state: dict = {}

    for idea in ideas:
        hid = str(idea.get("id") or "")
        if not hid:
            continue
        override = overrides.get(hid) or {}
        if override.get("skip"):
            out_ideas[hid] = {
                "drug": idea.get("drug"),
                "molecules": [],
                "no_chemistry_reason": override["skip"],
            }
            continue
        names = override.get("names")
        if names is None:
            names = candidate_names(idea.get("drug", ""), idea.get("target", ""))
        molecules: list[dict] = []
        seen: dict[str, dict] = {}
        for name in names:
            key = name.lower()
            if key not in resolved:
                try:
                    found = (from_chembl(name, session)
                             or from_pubchem(name, session, state))
                except Exception as exc:  # one bad name must not lose the rest
                    errors.append(f"{exc or type(exc).__name__}")
                    found = None
                resolved[key] = found
            found = resolved[key]
            if not found:
                continue
            # A tracked idea often names one drug three times: the generic
            # name, the brand and the development code. Keep one record and
            # list the other names on it rather than repeating the chemistry.
            ident = str(found.get("source_id") or found.get("database_name"))
            if ident in seen:
                also = seen[ident].setdefault("also_known_as", [])
                if name not in also and name != seen[ident]["name"]:
                    also.append(name)
                continue
            record = dict(found)
            seen[ident] = record
            molecules.append(record)
        entry = {"drug": idea.get("drug"), "molecules": molecules}
        if not molecules:
            if override.get("reason"):
                entry["no_chemistry_reason"] = override["reason"]
            elif names:
                entry["no_chemistry_reason"] = (
                    "The compounds this idea names are not in ChEMBL or "
                    "PubChem under those names. That is usual for gene and "
                    "cell therapies and for development codes that have not "
                    "been published with a structure.")
            else:
                entry["no_chemistry_reason"] = (
                    "This idea names a mechanism, a pathway or a procedure "
                    "rather than one compound, so there is no structure to "
                    "look up.")
            entry["names_tried"] = names
        out_ideas[hid] = entry

    return {
        "what_this_is":
            "Measured structure and computed descriptors for every molecule "
            "named in a tracked drug idea, from ChEMBL and PubChem. The "
            "descriptors are computed from the structure, so they are "
            "predictions about how a molecule behaves, not measurements in "
            "people or animals.",
        "method":
            "Molecule names are parsed out of each idea and looked up by exact "
            "name, case ignored, in ChEMBL first and PubChem second. Nothing is "
            "matched on a near miss, so an idea that names a mechanism rather "
            "than a compound carries no chemistry. The brain-likeness score is "
            "the Wager CNS-MPO desirability sum over the four parameters both "
            "databases hold, out of 4: molecular weight, calculated logP, polar "
            "surface area and hydrogen bond donors. The published six-parameter "
            "score also uses logD at pH 7.4 and the most basic pKa, which are "
            "not available for most of these molecules, so a score here is not "
            "comparable with a published CNS-MPO.",
        "sources": [
            {"name": "ChEMBL", "url": "https://www.ebi.ac.uk/chembl/",
             "licence": "CC BY-SA 3.0"},
            {"name": "PubChem", "url": "https://pubchem.ncbi.nlm.nih.gov/",
             "licence": "public domain"},
            {"name": "Wager et al. 2010, ACS Chem. Neurosci. 1:435, CNS-MPO",
             "url": "https://pubmed.ncbi.nlm.nih.gov/22860217/"},
        ],
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        # The same fault repeated once per name says one thing, not seventy.
        "errors": [f"{reason} ({count} names)" if count > 1 else reason
                   for reason, count in sorted(
                       {e: errors.count(e) for e in errors}.items())],
        "ideas": dict(sorted(out_ideas.items())),
        "summary": summarise(out_ideas, routes),
    }


def summarise(out_ideas: dict, routes: dict) -> dict:
    """Counts, and the ideas where the chemistry argues with the route label.

    This is the point of the whole file. ``hypothesis_routes.json`` calls 30
    ideas a pill that reaches the brain and 49 a pill whose brain exposure is
    unsettled, from our reading of each drug's class. Where a molecule's own
    structure disagrees with that reading, the disagreement is worth more than
    either label on its own.
    """
    scored = []
    with_chemistry = 0
    disagreements = []
    for hid, entry in out_ideas.items():
        molecules = entry.get("molecules") or []
        if molecules:
            with_chemistry += 1
        bucket = (routes.get(hid) or {}).get("bucket")
        best = None
        for molecule in molecules:
            score = molecule.get("mpo_score")
            if score is None:
                continue
            scored.append(score)
            if best is None or score > best[0]:
                best = (score, molecule)
        if best is None or bucket is None:
            continue
        score, molecule = best
        if bucket == "oral_proven" and score < 2.0:
            disagreements.append({
                "id": hid, "bucket": bucket, "molecule": molecule["database_name"],
                "mpo_score": score,
                "note": ("Labelled a pill that reaches the brain, but the best "
                         "structure in it scores poorly for crossing. Worth "
                         "re-reading the evidence behind the label."),
            })
        if bucket == "oral_unproven" and score >= 3.5:
            disagreements.append({
                "id": hid, "bucket": bucket, "molecule": molecule["database_name"],
                "mpo_score": score,
                "note": ("Labelled unsettled, but the structure is strongly "
                         "brain-like. A measured exposure study would probably "
                         "settle it."),
            })
    bands = {"favourable": 0, "borderline": 0, "unfavourable": 0}
    for score in scored:
        if score >= 3.0:
            bands["favourable"] += 1
        elif score >= 2.0:
            bands["borderline"] += 1
        else:
            bands["unfavourable"] += 1
    return {
        "ideas_total": len(out_ideas),
        "ideas_with_chemistry": with_chemistry,
        "molecules_scored": len(scored),
        "score_bands": bands,
        "route_disagreements": disagreements,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="fail if the saved chemistry is stale")
    ap.add_argument("--names", action="store_true",
                    help="print the molecule names parsed out of each idea")
    args = ap.parse_args()

    if args.names:
        for idea in load(TRACKER).get("hypotheses") or []:
            names = candidate_names(idea.get("drug", ""), idea.get("target", ""))
            print(f"{idea.get('id')}: {names}")
        return 0

    fresh = collect()
    for error in fresh["errors"]:
        print(f"  {error}", file=sys.stderr)

    if args.check:
        if not OUTPUT.exists():
            print("data/drug_chemistry.json is missing. Run src/chem_fetcher.py.",
                  file=sys.stderr)
            return 1
        saved = load(OUTPUT)
        if saved.get("ideas") != fresh["ideas"]:
            print("Drug chemistry has changed. Run src/chem_fetcher.py.",
                  file=sys.stderr)
            return 1
        print("Drug chemistry is up to date.")
        return 0

    if not fresh["summary"]["ideas_with_chemistry"]:
        print("No molecule resolved at all. Keeping the saved file.",
              file=sys.stderr)
        return 1

    OUTPUT.write_text(json.dumps(fresh, indent=2, ensure_ascii=False) + "\n")
    summary = fresh["summary"]
    print(f"Wrote {OUTPUT.relative_to(ROOT)} "
          f"({summary['ideas_with_chemistry']} of {summary['ideas_total']} ideas, "
          f"{summary['molecules_scored']} molecules scored, "
          f"{len(summary['route_disagreements'])} disagree with their route label)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
