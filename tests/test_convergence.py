"""Regression tests for the cross-experiment convergence analyzer.

Run: python3 tests/test_convergence.py
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))
import convergence_analyzer as ca  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_search_terms_extraction():
    terms = ca._search_terms("Rifaximin / gut microbiome modulators (sodium butyrate, probiotics)")
    check("keeps primary drug", "Rifaximin" in terms)
    check("keeps parenthetical agent", "sodium butyrate" in terms)
    check("drops generic word", "modulators" not in terms)


def test_search_terms_chained_candidate_groups():
    # h150's real label: three chained "Name (details)" candidates. Before the
    # fix, only the text before the *first* '(' ("ML-SA1") was ever kept as a
    # primary term — "MK6-83" and "SF22" were silently dropped, so a report
    # naming only one of them by name (not its shared target, TRPML1) would
    # never count as convergence for h150.
    label = ("ML-SA1 (Mucolipin Synthetic Agonist 1) / MK6-83 (TRPML1/2 selective agonist) / "
             "SF22 (2nd-gen TRPML1 agonist, EC50 TRPML1 ~0.4 µM, 100x selectivity over TRPML2/3) "
             "— TRPML1/MCOLN1 lysosomal calcium channel agonists for HD")
    terms = ca._search_terms(label)
    check("keeps first candidate name", "ML-SA1" in terms)
    check("keeps second candidate name", "MK6-83" in terms)
    check("keeps third candidate name", "SF22" in terms)
    check("drops trailing rationale text", "TRPML1/MCOLN1 lysosomal calcium channel agonists for HD" not in terms)


def test_search_terms_slash_inside_parens_not_split_as_groups():
    # A '/' *inside* a single candidate's parens (units, synonyms) must not be
    # treated as a new top-level group.
    terms = ca._search_terms("Tominersen (RG6042 / IONIS-HTTRx) — GENERATION HD2 optimized dosing")
    check("keeps sole primary name", "Tominersen" in terms)
    check("keeps in-paren synonym", "RG6042" in terms)
    check("keeps other in-paren synonym", "IONIS-HTTRx" in terms)


def test_search_terms_drops_bare_citation_year():
    # h162's real label ends "... first in-vivo HD application PMID 42527584,
    # 2026)" — the trailing citation year is not a drug name and would only
    # ever match other reports' citation years, manufacturing false
    # convergence (Run #287's honest note, item 3, ported to this file too
    # since it shares the identical `len(t) < 3` gap with no year guard).
    label = ("ABE8e / ABE8.20 (adenine base editors, David Liu lab/Broad Institute; "
             "delivered via AAV9-PHP.eB or LNP-mRNA; base editing without double-strand "
             "DNA breaks; IND-stage tools adapted from prime editing platform; "
             "first in-vivo HD application PMID 42527584, 2026)")
    terms = ca._search_terms(label)
    check("drops bare citation year", "2026" not in terms)
    check("keeps real candidate names", {"ABE8e", "ABE8.20"}.issubset(set(terms)))


def test_analyze_writes_ranked_output():
    ca.analyze()
    out = json.load(open(ROOT / "data" / "convergence.json"))
    check("has ranked list", isinstance(out.get("ranked"), list) and out["ranked"])
    check("method documented", "convergence" in out.get("method", "").lower())
    top = out["ranked"][0]
    for key in ("drug", "convergence_score", "experiment_count", "clinical_verdict"):
        check(f"entry has {key}", key in top)


def test_sorted_descending():
    out = json.load(open(ROOT / "data" / "convergence.json"))
    scores = [r["convergence_score"] for r in out["ranked"]]
    check("sorted descending", scores == sorted(scores, reverse=True))


def test_trial_bonus_monotonic():
    check("HD-trial bonus > other", ca.TRIAL_BONUS["in_hd_trials"] > ca.TRIAL_BONUS["drug_in_other_trials"])
    check("other > none", ca.TRIAL_BONUS["drug_in_other_trials"] > ca.TRIAL_BONUS["no_trials_found"])


if __name__ == "__main__":
    test_search_terms_extraction()
    test_search_terms_chained_candidate_groups()
    test_search_terms_slash_inside_parens_not_split_as_groups()
    test_search_terms_drops_bare_citation_year()
    test_analyze_writes_ranked_output()
    test_sorted_descending()
    test_trial_bonus_monotonic()
    print("\nAll convergence tests passed.")
