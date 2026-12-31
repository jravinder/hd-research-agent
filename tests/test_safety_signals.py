#!/usr/bin/env python3
"""Tests for src/safety_signals.py.

Offline. The openFDA shapes here are cut down from real responses, and the
session is a stub. The cases that matter most are the ones that would put a
warning belonging to another drug on one of ours.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import safety_signals as ss  # noqa: E402


class FakeResponse:
    def __init__(self, payload, status=200):
        self._payload = payload
        self.status_code = status

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise AssertionError("not reached in these tests")


class FakeSession:
    def __init__(self, label=None, events=None):
        self.label = label or {}
        self.events = events or {}
        self.headers: dict = {}
        self.calls: list[dict] = []

    def get(self, url, params=None, timeout=None):
        self.calls.append({"url": url, "params": params or {}})
        if "label.json" in url:
            boxed = "_exists_:boxed_warning" in (params or {}).get("search", "")
            return FakeResponse(self.label.get("boxed" if boxed else "any")
                                or {"results": []})
        return FakeResponse(self.events or {"results": []})


COMBINATION = {"openfda": {"generic_name": ["ERGOTAMINE TARTRATE AND CAFFEINE"]},
               "boxed_warning": ["WARNING Serious peripheral ischemia."]}
MULTIVITAMIN = {"openfda": {"generic_name": [
    "ASCORBIC ACID, CHOLECALCIFEROL, FOLIC ACID, BIOTIN, CALCIUM"]},
    "boxed_warning": ["WARNING Accidental overdose of iron."]}
SINGLE = {"openfda": {"generic_name": ["TETRABENAZINE"],
                      "pharm_class_epc": ["Vesicular Monoamine Transporter 2 "
                                          "Inhibitor [EPC]"]},
          "boxed_warning": ["BOXED WARNING DEPRESSION AND SUICIDALITY "
                            "Tetrabenazine can increase the risk of depression "
                            "and suicidal thoughts in patients with "
                            "Huntington's disease."]}
SALT = {"openfda": {"generic_name": ["METFORMIN HYDROCHLORIDE"]},
        "boxed_warning": ["WARNING: LACTIC ACIDOSIS"]}


# --- the guard that keeps another drug's warning off ours -------------------

def test_a_mixture_does_not_lend_its_warning():
    assert not ss.single_ingredient(COMBINATION["openfda"], "Caffeine")
    assert not ss.single_ingredient(MULTIVITAMIN["openfda"], "Biotin")


def test_a_sole_ingredient_counts():
    assert ss.single_ingredient(SINGLE["openfda"], "Tetrabenazine")


def test_a_salt_of_the_drug_still_counts():
    assert ss.single_ingredient(SALT["openfda"], "Metformin")


def test_a_different_drug_does_not_count():
    assert not ss.single_ingredient(SINGLE["openfda"], "Valbenazine")


def test_caffeine_gets_no_boxed_warning_from_an_ergotamine_tablet():
    session = FakeSession(label={"boxed": {"results": [COMBINATION]},
                                 "any": {"results": [COMBINATION]}})
    facts = ss.label_facts("Caffeine", session)
    assert facts["boxed_warning"] is None or facts["boxed_warning"] is False


def test_tetrabenazine_keeps_its_own_boxed_warning():
    session = FakeSession(label={"boxed": {"results": [COMBINATION, SINGLE]}})
    facts = ss.label_facts("Tetrabenazine", session)
    assert facts["boxed_warning"] is True
    assert "Huntington" in facts["boxed_warning_opening"]
    assert not facts["boxed_warning_opening"].startswith("BOXED WARNING")


def test_not_on_the_label_database_is_told_apart_from_no_warning():
    session = FakeSession(label={"boxed": {"results": []}, "any": {"results": []}})
    facts = ss.label_facts("Sel-120", session)
    assert facts["boxed_warning"] is None
    assert facts["on_label_database"] is False


# --- the reported reactions -------------------------------------------------

EVENTS = {"results": [
    {"term": "NAUSEA", "count": 1000},
    {"term": "DYSKINESIA", "count": 400},
    {"term": "DEPRESSION", "count": 300},
    {"term": "FALL", "count": 200},
    {"term": "HEADACHE", "count": 100},
]}


def test_reactions_huntingtons_already_produces_are_marked():
    session = FakeSession(events=EVENTS)
    facts = ss.event_facts("Tetrabenazine", session)
    assert facts["reports_found"] is True
    assert facts["huntingtons_shaped_reports"] == 900
    assert facts["huntingtons_shaped_share"] == 0.45
    assert set(facts["huntingtons_shaped"]) == {"movement", "mood and behaviour"}
    assert facts["top_reactions"][0] == {"reaction": "Nausea", "reports": 1000}


def test_no_reports_is_recorded_not_guessed():
    session = FakeSession(events={"results": []})
    assert ss.event_facts("Sel-120", session) == {"reports_found": False}


def test_a_busy_service_is_not_read_as_no_reports():
    class Busy(FakeSession):
        def get(self, url, params=None, timeout=None):
            return FakeResponse({}, status=503)

    ss.time.sleep = lambda *_: None
    with pytest.raises(ss.requests.RequestException):
        ss._get(Busy(), ss.EVENT, {})


def test_a_search_that_matches_nothing_returns_none():
    class Empty(FakeSession):
        def get(self, url, params=None, timeout=None):
            return FakeResponse({}, status=404)

    assert ss._get(Empty(), ss.EVENT, {}) is None


# --- which drugs are asked about -------------------------------------------

CHEMISTRY = {"ideas": {
    "h109": {"molecules": [{"database_name": "Tetrabenazine", "max_phase": 4.0,
                            "source_id": "CHEMBL117785"}]},
    "h029": {"molecules": [{"database_name": "Tetrabenazine", "max_phase": 4.0,
                            "source_id": "CHEMBL117785"}]},
    "h081": {"molecules": [{"database_name": "Sel-120", "max_phase": None,
                            "source_id": "CHEMBL1"}]},
}}


def test_only_approved_molecules_are_looked_up():
    drugs = ss.approved_molecules(CHEMISTRY)
    assert set(drugs) == {"Tetrabenazine"}
    assert drugs["Tetrabenazine"]["hypotheses"] == ["h109", "h029"]


def test_collect_shapes_the_file_and_warns_how_to_read_it():
    ss.time.sleep = lambda *_: None
    session = FakeSession(label={"boxed": {"results": [SINGLE]}}, events=EVENTS)
    out = ss.collect(session=session, chemistry=CHEMISTRY)
    assert out["summary"]["approved_drugs_checked"] == 1
    assert out["summary"]["with_a_boxed_warning"] == ["Tetrabenazine"]
    assert out["by_hypothesis"]["h029"] == ["Tetrabenazine"]
    text = out["how_to_read_this"]
    assert "not a rate and not a cause" in text
    # The confounder has to be stated, not left for a reader to notice.
    assert "already had them" in text


def test_a_failed_lookup_is_recorded_and_the_run_goes_on():
    class Broken(FakeSession):
        def get(self, url, params=None, timeout=None):
            raise ss.requests.RequestException("openFDA answered HTTP 500.")

    ss.time.sleep = lambda *_: None
    out = ss.collect(session=Broken(), chemistry=CHEMISTRY)
    assert out["errors"]
    assert out["drugs"]["Tetrabenazine"]["label"] == {"lookup_failed": True}


# --- the saved file and the page -------------------------------------------

def test_saved_file_parses_and_keeps_the_caveat():
    saved = json.loads((ROOT / "data" / "safety_signals.json").read_text())
    assert saved["drugs"]
    assert "not a rate and not a cause" in saved["how_to_read_this"]
    for record in saved["drugs"].values():
        assert record["hypotheses"]


def test_no_mixture_warning_reached_the_saved_file():
    """Caffeine, biotin and ascorbic acid each matched a mixture's warning
    before the guard went in. None of them may carry one now."""
    saved = json.loads((ROOT / "data" / "safety_signals.json").read_text())
    for name in ("Caffeine", "Biotin", "Ascorbic Acid", "Hyaluronidase"):
        record = saved["drugs"].get(name)
        if record:
            assert not (record.get("label") or {}).get("boxed_warning"), name


def test_page_shows_the_safety_record_with_its_caveat():
    page = (ROOT / "hypotheses.html").read_text()
    assert "boxed warning" in page.lower()
    assert "not a rate" in page.lower()
