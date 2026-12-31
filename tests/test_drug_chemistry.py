#!/usr/bin/env python3
"""Tests for src/chem_fetcher.py and the chemistry panel on the ideas page.

Offline. Nothing here touches ChEMBL or PubChem: the API shapes are fixtures
taken from real responses, and the session is a stub.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import chem_fetcher as cf  # noqa: E402


# --- fixtures, shaped like the real responses -------------------------------

METFORMIN = {
    "molecule_chembl_id": "CHEMBL1431",
    "pref_name": "METFORMIN",
    "molecule_type": "Small molecule",
    "max_phase": "4.0",
    "molecule_hierarchy": {"parent_chembl_id": "CHEMBL1431"},
    "molecule_properties": {
        "full_mwt": "129.17", "alogp": "-1.03", "psa": "88.99", "hbd": 4,
        "hba": 2, "rtb": 0, "aromatic_rings": 0, "num_ro5_violations": 0,
        "qed_weighted": "0.25", "full_molformula": "C4H11N5",
    },
}

PEPINEMAB = {
    "molecule_chembl_id": "CHEMBL4297884",
    "pref_name": "PEPINEMAB",
    "molecule_type": "Antibody",
    "max_phase": "2.0",
    "molecule_hierarchy": {"parent_chembl_id": "CHEMBL4297884"},
    "molecule_properties": {},
}

SALT = {
    "molecule_chembl_id": "CHEMBL9999",
    "pref_name": "VALBENAZINE TOSYLATE",
    "molecule_type": "Small molecule",
    "max_phase": "4.0",
    "molecule_hierarchy": {"parent_chembl_id": "CHEMBL3545376"},
    "molecule_properties": {"full_mwt": "590.0", "alogp": "4.0", "psa": "90.0",
                            "hbd": 1},
}

PARENT = {
    "molecule_chembl_id": "CHEMBL3545376",
    "pref_name": "VALBENAZINE",
    "molecule_type": "Small molecule",
    "max_phase": "4.0",
    "molecule_hierarchy": {"parent_chembl_id": "CHEMBL3545376"},
    "molecule_properties": {"full_mwt": "418.6", "alogp": "3.6", "psa": "68.0",
                            "hbd": 1},
}


class FakeResponse:
    def __init__(self, payload, status=200):
        self._payload = payload
        self.status_code = status

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise AssertionError("should not be reached in these tests")


class FakeSession:
    """Answers ChEMBL exact-match queries from a name to molecules mapping."""

    def __init__(self, by_name: dict, pubchem: dict | None = None):
        self.by_name = {k.lower(): v for k, v in by_name.items()}
        self.pubchem = pubchem or {}
        self.calls: list[str] = []
        self.headers: dict = {}

    def get(self, url, params=None, timeout=None):
        self.calls.append(url)
        if "pubchem" in url:
            for name, payload in self.pubchem.items():
                if cf.requests.utils.quote(name) in url:
                    return FakeResponse(payload)
            return FakeResponse({}, status=404)
        params = params or {}
        wanted = ""
        for key in ("pref_name__iexact",
                    "molecule_synonyms__molecule_synonym__iexact"):
            if key in params:
                wanted = str(params[key]).lower()
        return FakeResponse({"molecules": self.by_name.get(wanted, [])})


# --- the name parser --------------------------------------------------------

@pytest.mark.parametrize("drug,target,expected", [
    ("Metformin", "mTOR / AMPK", ["Metformin"]),
    ("Ferroptosis inhibitors (Ferrostatin-1, Liproxstatin-1, Deferiprone, "
     "GPX4 activators)", "GPX4",
     ["Ferrostatin-1", "Liproxstatin-1", "Deferiprone"]),
    ("BDNF-TrkB pathway activators (7,8-DHF, LM22A-4)", "BDNF",
     ["7,8-DHF", "LM22A-4"]),
    ("Rhes-pathway inhibitors (farnesyltransferase inhibitor lonafarnib)",
     "Rhes", ["lonafarnib"]),
    ("Low-Intensity Focused Ultrasound (LIFU) pallidal neuromodulation",
     "Globus pallidus", []),
    ("Votoplam (Novartis)", "HTT", ["Votoplam"]),
])
def test_candidate_names(drug, target, expected):
    assert cf.candidate_names(drug, target) == expected


def test_class_words_do_not_become_molecules():
    """A class name must never be looked up as if it were a compound."""
    names = cf.candidate_names("GPX4 activators / iron chelators", "GPX4")
    assert names == []


def test_border_associated_macrophage_is_not_an_amphetamine():
    """BAM in this tracker means border-associated macrophage."""
    names = cf.candidate_names(
        "Border-associated macrophage (BAM) preservation", "macrophages")
    assert "BAM" not in names


# --- the descriptor maths ---------------------------------------------------

def test_mpo_parts_follow_the_published_thresholds():
    parts = cf.mpo_parts(mw=300.0, clogp=2.0, tpsa=60.0, hbd=0)
    assert parts == {"mw": 1.0, "clogp": 1.0, "tpsa": 1.0, "hbd": 1.0}
    assert cf.mpo_score(parts) == 4.0


def test_mpo_tpsa_is_a_window_not_a_ceiling():
    """Too little polar surface is as undesirable as too much."""
    assert cf.mpo_parts(300.0, 2.0, 10.0, 0)["tpsa"] == 0.0
    assert cf.mpo_parts(300.0, 2.0, 130.0, 0)["tpsa"] == 0.0
    assert cf.mpo_parts(300.0, 2.0, 65.0, 0)["tpsa"] == 1.0


def test_mpo_score_is_none_when_a_parameter_is_missing():
    parts = cf.mpo_parts(300.0, None, 60.0, 0)
    assert cf.mpo_score(parts) is None
    assert "Not enough descriptors" in cf.mpo_verdict(None)


def test_verdict_never_claims_a_measurement():
    for score in (0.0, 2.5, 4.0):
        text = cf.mpo_verdict(score)
        assert "measure" in text or "prediction" in text or "proof" in text


# --- resolution -------------------------------------------------------------

def test_exact_match_only():
    session = FakeSession({"metformin": [METFORMIN]})
    assert cf.from_chembl("metformin", session)["database_name"] == "Metformin"
    assert cf.from_chembl("metform", session) is None


def test_parent_is_preferred_over_a_salt():
    session = FakeSession({"valbenazine": [SALT, PARENT]})
    found = cf.from_chembl("valbenazine", session)
    assert found["source_id"] == "CHEMBL3545376"


def test_an_antibody_gets_no_brain_score():
    session = FakeSession({"pepinemab": [PEPINEMAB]})
    found = cf.from_chembl("pepinemab", session)
    assert found["mpo_score"] is None
    assert "antibody" in found["verdict"]
    assert found["mpo_parts"] == {}


def test_a_busy_database_is_not_read_as_no_molecule():
    """A 503 must raise, so the run records an error instead of a false no."""
    class Busy(FakeSession):
        def get(self, url, params=None, timeout=None):
            return FakeResponse({}, status=503)

    cf.time.sleep = lambda *_: None  # keep the test instant
    with pytest.raises(cf.requests.RequestException):
        cf._get(Busy({}), "https://pubchem.ncbi.nlm.nih.gov/x")


def test_pubchem_fault_body_is_an_error_not_an_absence():
    session = FakeSession({}, pubchem={"ferrostatin-1": {
        "Fault": {"Code": "PUGREST.ServerBusy"}}})
    state: dict = {}
    with pytest.raises(cf.requests.RequestException):
        cf.from_pubchem("ferrostatin-1", session, state)
    assert state["pubchem_faults"] == 1


def test_pubchem_stops_being_asked_after_five_faults():
    session = FakeSession({})
    with pytest.raises(cf.requests.RequestException):
        cf.from_pubchem("anything", session, {"pubchem_faults": 5})
    assert session.calls == []


# --- the collected file -----------------------------------------------------

IDEAS = [
    {"id": "h003", "drug": "Metformin", "target": "AMPK"},
    {"id": "h043", "drug": "Pepinemab", "target": "SEMA4D"},
    {"id": "h030", "drug": "Focused Ultrasound neuromodulation",
     "target": "Globus pallidus"},
    {"id": "h029", "drug": "Valbenazine (INGREZZA, NBI-98854)",
     "target": "VMAT2"},
]


def collected():
    session = FakeSession({
        "metformin": [METFORMIN],
        "pepinemab": [PEPINEMAB],
        "valbenazine": [PARENT],
        "ingrezza": [PARENT],
        "nbi-98854": [PARENT],
    })
    return cf.collect(session=session, ideas=IDEAS, overrides={},
                      routes={"h003": {"bucket": "oral_unproven"}})


def test_collect_shapes_every_idea():
    out = collected()
    assert set(out["ideas"]) == {"h003", "h029", "h030", "h043"}
    assert out["ideas"]["h003"]["molecules"][0]["mpo_score"] == 3.0


def test_one_drug_named_three_ways_is_one_molecule():
    out = collected()
    molecules = out["ideas"]["h029"]["molecules"]
    assert len(molecules) == 1
    assert molecules[0]["also_known_as"] == ["INGREZZA", "NBI-98854"]


def test_a_mechanism_says_why_it_has_no_chemistry():
    out = collected()
    entry = out["ideas"]["h030"]
    assert entry["molecules"] == []
    assert "mechanism" in entry["no_chemistry_reason"]


def test_summary_counts_and_flags_route_disagreement():
    out = collected()
    summary = out["summary"]
    assert summary["ideas_total"] == 4
    assert summary["ideas_with_chemistry"] == 3
    assert summary["score_bands"]["favourable"] >= 1
    # Metformin scores 3.0, under the 3.5 bar, so a label of "unsettled"
    # is not contradicted and nothing is flagged.
    assert summary["route_disagreements"] == []


def test_method_text_admits_the_score_is_four_of_six():
    out = collected()
    assert "out of 4" in out["method"]
    assert "pKa" in out["method"]


# --- the saved file and the page -------------------------------------------

def test_saved_file_parses_and_carries_sources():
    saved = json.loads((ROOT / "data" / "drug_chemistry.json").read_text())
    assert saved["ideas"]
    for entry in saved["ideas"].values():
        for molecule in entry["molecules"]:
            assert molecule["source"] in {"ChEMBL", "PubChem"}
            assert molecule["source_url"].startswith("https://")


def test_page_shows_the_chemistry_and_calls_it_computed():
    page = (ROOT / "hypotheses.html").read_text()
    assert "Chemistry" in page
    assert "computed" in page.lower()


def test_a_brand_name_resolves_to_the_active_molecule_not_the_salt():
    """INGREZZA is sold as the tosylate; the chemistry belongs to the parent."""
    class Hierarchy(FakeSession):
        def get(self, url, params=None, timeout=None):
            if url.endswith("CHEMBL3545376.json"):
                return FakeResponse(PARENT)
            return super().get(url, params, timeout)

    session = Hierarchy({"ingrezza": [SALT]})
    found = cf.from_chembl("ingrezza", session)
    assert found["source_id"] == "CHEMBL3545376"
    assert found["database_name"] == "Valbenazine"
