"""Tests for the citation integrity validator.

Extraction + counting logic is tested offline (deterministic); a live PubMed
smoke check runs only when reachable so CI never flakes.
Run: python3 tests/test_citation_validator.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import citation_validator as cv  # noqa: E402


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


def test_excludes_short_and_long_numbers():
    text = "In 2026 we analyzed 34 papers; grant 123 funded it. 999999999999 is too long."
    got = cv._extract_pmids(text)
    check("ignores year 2026", "2026" not in got)
    check("ignores small numbers", "34" not in got and "123" not in got)
    check("ignores 12-digit number", "999999999999" not in got)


def test_live_validation_smoke():
    try:
        res = cv.validate_pmids(["41850723", "99999999"])  # 1 real, 1 fake-ish
    except Exception as e:
        print(f"SKIP live validation (network unavailable: {e})")
        return
    # validate_pmids() never raises on network failure — it catches the error
    # per-batch internally and marks every id in that batch None instead. So
    # "unreachable" shows up as both results being None, not as an exception;
    # treat that the same as the try/except above and skip rather than fail.
    if res.get("41850723") is None and res.get("99999999") is None:
        print("SKIP live validation (network unavailable: all results unknown)")
        return
    # Real PMID should resolve True; the fake should be False or None (never a
    # false 'True').
    check("real PMID resolves", res.get("41850723") is True)
    check("fake PMID not marked real", res.get("99999999") in (False, None))


if __name__ == "__main__":
    test_extracts_pmids()
    test_excludes_nct_ids()
    test_excludes_short_and_long_numbers()
    test_live_validation_smoke()
    print("\nAll citation_validator tests passed.")
