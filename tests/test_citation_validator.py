"""Tests for the citation integrity validator.

Extraction + counting logic is tested offline (deterministic); a live PubMed
smoke check runs only when reachable so CI never flakes.
Run: python3 tests/test_citation_validator.py
"""

import sys
import json
import tempfile
from unittest.mock import patch
from pathlib import Path
from unittest.mock import patch

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import citation_validator as cv  # noqa: E402


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return json.dumps(self.payload).encode()


def test_incomplete_pubmed_response_is_unknown():
    pmids = ["41850723", "39331414", "99999999"]
    payload = {"result": {
        "41850723": {"title": "A real paper"},
        "99999999": {"error": "cannot get document summary"},
    }}
    with patch.object(cv.urllib.request, "urlopen", return_value=FakeResponse(payload)), \
            patch.object(cv.time, "sleep"):
        resolved = cv.validate_pmids(pmids)
    assert resolved == {"41850723": True, "39331414": None, "99999999": False}


def test_malformed_pubmed_response_is_unknown():
    with patch.object(cv.urllib.request, "urlopen", return_value=FakeResponse({"error": "temporary failure"})), \
            patch.object(cv.time, "sleep"):
        assert cv.validate_pmids(["41850723"]) == {"41850723": None}


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_extracts_pmids():
    text = "See [41850723] and PMID: 39331414 for details."
    got = cv._extract_pmids(text)
    check("finds bracketed PMID", "41850723" in got)
    check("finds labelled PMID", "39331414" in got)


def test_excludes_nct_ids():
    text = "The NAD-HD trial NCT06853743 studies nicotinamide riboside."
    got = cv._extract_pmids(text)
    check("does not treat NCT digits as a PMID", "06853743" not in got and "6853743" not in got)


def test_excludes_unlabelled_numeric_ids():
    text = "Grant 12345678 supported sample 87654321; PMID 41850723 is cited."
    check("numeric IDs are not citations", cv._extract_pmids(text) == {"41850723"})


def test_extracts_grouped_and_saved_field_citations():
    # r20 review: these forms are real citations in the checked-in reports.
    text = ('Decline (41648569, 40730592) and integrity (40284169); '
            '"based_on_papers": ["38267530", "40368883"]; KMO (CHDI-00340246) is a compound.')
    check("grouped and field citations are extracted, compound IDs are not",
          cv._extract_pmids(text) == {"41648569", "40730592", "40284169", "38267530", "40368883"})


def test_extracts_explicit_pubmed_url_and_pmid_list():
    text = "PMIDs attempted: 40522761, 40650880. https://pubmed.ncbi.nlm.nih.gov/41850723/"
    check("explicit PMID formats are extracted",
          cv._extract_pmids(text) == {"40522761", "40650880", "41850723"})


def test_excludes_short_and_long_numbers():
    text = "In 2026 we analyzed 34 papers; grant 123 funded it. 999999999999 is too long."
    got = cv._extract_pmids(text)
    check("ignores year 2026", "2026" not in got)
    check("ignores small numbers", "34" not in got and "123" not in got)
    check("ignores 12-digit number", "999999999999" not in got)


def test_failed_report_replace_preserves_last_valid_report():
    with tempfile.TemporaryDirectory() as directory:
        report = Path(directory) / "citation_validation.json"
        previous = {"integrity_pct": 75.0, "checked_at": "previous successful check"}
        report.write_text(json.dumps(previous))
        with patch.object(cv, "OUT", report), \
             patch.object(cv, "collect_cited", return_value=({"41850723"}, ["report.md"])), \
             patch.object(cv, "validate_pmids", return_value={"41850723": True}), \
             patch("os.replace", side_effect=OSError("simulated storage failure")):
            with pytest.raises(OSError, match="simulated storage failure"):
                cv.main()
        assert json.loads(report.read_text()) == previous
        assert list(Path(directory).glob(".data-*.json")) == []


def test_live_validation_smoke():
    try:
        res = cv.validate_pmids(["41850723", "99999999"])  # 1 real, 1 fake-ish
    except Exception as e:
        print(f"SKIP live validation (network unavailable: {e})")
        return
    if all(v is None for v in res.values()):
        # validate_pmids() swallows network errors internally and maps every
        # id to None rather than raising, so an unreachable PubMed shows up
        # here, not in the try/except above.
        print("SKIP live validation (network unavailable: all results None)")
        return
    # Real PMID should resolve True; the fake should be False or None (never a
    # false 'True').
    check("real PMID resolves", res.get("41850723") is True)
    check("fake PMID not marked real", res.get("99999999") in (False, None))


if __name__ == "__main__":
    test_extracts_pmids()
    test_excludes_nct_ids()
    test_excludes_short_and_long_numbers()
    test_excludes_unlabelled_numeric_ids()
    test_extracts_explicit_pubmed_url_and_pmid_list()
    test_extracts_grouped_and_saved_field_citations()
    test_live_validation_smoke()
    print("\nAll citation_validator tests passed.")
