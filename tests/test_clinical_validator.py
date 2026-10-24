"""Regression tests for the ClinicalTrials.gov reality-check (clinical_validator.py).

Term extraction is tested offline; the live ClinicalTrials.gov query runs only
as an optional smoke check. Run: python3 tests/test_clinical_validator.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import clinical_validator as cv  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_search_terms_basic():
    terms = cv.search_terms_for("Rifaximin / gut microbiome modulators (sodium butyrate, probiotics)")
    check("keeps primary drug", "Rifaximin" in terms)
    check("keeps parenthetical agent", "sodium butyrate" in terms)
    check("drops generic word", "modulators" not in terms)


def test_search_terms_chained_candidate_groups():
    # h150's real label: three chained "Name (details)" candidates. Before the
    # fix, only the text before the *first* '(' ("ML-SA1") was ever kept, so
    # a real ClinicalTrials.gov trial for "MK6-83" or "SF22" specifically
    # could exist and this validator would still report "no_trials_found".
    label = ("ML-SA1 (Mucolipin Synthetic Agonist 1) / MK6-83 (TRPML1/2 selective agonist) / "
             "SF22 (2nd-gen TRPML1 agonist, EC50 TRPML1 ~0.4 µM, 100x selectivity over TRPML2/3) "
             "— TRPML1/MCOLN1 lysosomal calcium channel agonists for HD")
    terms = cv.search_terms_for(label)
    check("keeps first candidate name", "ML-SA1" in terms)
    check("keeps second candidate name", "MK6-83" in terms)
    check("keeps third candidate name", "SF22" in terms)
    check("drops trailing rationale text", "TRPML1/MCOLN1 lysosomal calcium channel agonists for HD" not in terms)


def test_search_terms_slash_inside_parens_not_split_as_groups():
    # A '/' *inside* a single candidate's parens (units, synonyms) must not be
    # treated as a new top-level group.
    terms = cv.search_terms_for("Tominersen (RG6042 / IONIS-HTTRx) — GENERATION HD2 optimized dosing")
    check("keeps sole primary name", "Tominersen" in terms)
    check("keeps in-paren synonym", "RG6042" in terms)
    check("keeps other in-paren synonym", "IONIS-HTTRx" in terms)


def test_search_terms_drops_short_fragments():
    # h157's real label: "20(S)-hydroxycholesterol" has its own stereochemistry
    # paren, not a "details" wrapper — splitting on the first '(' leaves a
    # bare "20", which would waste a ClinicalTrials.gov query on a number.
    label = ("SAG 1.3 (Smoothened Agonist 1.3) / Purmorphamine / "
             "20(S)-hydroxycholesterol (20(S)-OHC) / GSA-10 — Sonic Hedgehog pathway SMO agonists")
    terms = cv.search_terms_for(label)
    check("drops bare numeric fragment", "20" not in terms)
    check("keeps real candidate names", {"SAG 1.3", "Purmorphamine", "GSA-10"}.issubset(set(terms)))


def test_search_terms_drops_bare_citation_year():
    # h162's real label: "... first in-vivo HD application PMID 42527584, 2026"
    # — the trailing citation year is not a drug name and would only ever
    # waste a ClinicalTrials.gov query slot (Run #287's honest note, item 3).
    label = ("ABE8e / ABE8.20 (adenine base editors, David Liu lab/Broad Institute; "
             "delivered via AAV9-PHP.eB or LNP-mRNA; base editing without double-strand "
             "DNA breaks; IND-stage tools adapted from prime editing platform; "
             "first in-vivo HD application PMID 42527584, 2026)")
    terms = cv.search_terms_for(label)
    check("drops bare citation year", "2026" not in terms)
    check("keeps real candidate names", {"ABE8e", "ABE8.20"}.issubset(set(terms)))


def test_search_terms_capped_and_deduped():
    terms = cv.search_terms_for("Metformin")
    check("no duplicate terms", len(terms) == len(set(terms)))
    check("capped at 4 terms", len(cv.search_terms_for(
        "A (a1, a2, a3) / B (b1, b2, b3) / C (c1, c2, c3) / D (d1, d2, d3)")) <= 4)


def test_live_ctgov_smoke():
    try:
        trials = cv.query_ctgov("metformin", hd_only=True)
    except Exception as e:
        print(f"SKIP live ClinicalTrials.gov query (network unavailable: {e})")
        return
    check("query returns a list", isinstance(trials, list))


if __name__ == "__main__":
    test_search_terms_basic()
    test_search_terms_chained_candidate_groups()
    test_search_terms_slash_inside_parens_not_split_as_groups()
    test_search_terms_drops_short_fragments()
    test_search_terms_drops_bare_citation_year()
    test_search_terms_capped_and_deduped()
    test_live_ctgov_smoke()
    print("\nAll clinical_validator tests passed.")
