"""Tests for the falsification scanner (adversarial hypothesis testing).

Term extraction + no-evidence handling are tested offline; the live PubMed
search runs only as an optional smoke check. Run:
    python3 tests/test_falsification_scanner.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import falsification_scanner as fx  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_primary_term():
    check("parenthetical drug wins", fx._primary_term("CYP46A1 activators (efavirenz)") == "efavirenz")
    check("plain label falls back", fx._primary_term("Metformin") == "Metformin")
    check("slash split", fx._primary_term("Rifaximin / gut modulators") == "Rifaximin")
    check("all named agents searched", fx._search_terms("TET1 activators / DNMT inhibitors (ascorbate, decitabine)") == ["ascorbate", "decitabine"])
    check("primary drug retained", fx._search_terms("Tcid (UCHL3 inhibitor)") == ["Tcid"])


def test_disconfirm_query_has_negative_terms():
    for kw in ("negative", "failed", "adverse", "no effect"):
        check(f"disconfirm query includes '{kw}'", kw in fx.DISCONFIRM)


def test_assess_handles_no_counter_evidence():
    r = fx.assess("SomeDrug", "some rationale", [])
    check("empty counter -> no_counter_evidence_found", r["verdict"] == "no_counter_evidence_found")


def test_live_esearch_smoke():
    try:
        ids, count = fx.esearch("riluzole", max_results=3)
    except Exception as e:
        print(f"SKIP live esearch (network unavailable: {e})")
        return
    check("esearch returns an int count", isinstance(count, int))
    check("esearch returns id list", isinstance(ids, list))


if __name__ == "__main__":
    test_primary_term()
    test_disconfirm_query_has_negative_terms()
    test_assess_handles_no_counter_evidence()
    test_live_esearch_smoke()
    print("\nAll falsification_scanner tests passed.")
