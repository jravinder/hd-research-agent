"""Tests for the falsification scanner (adversarial hypothesis testing).

Term extraction + no-evidence handling are tested offline; the live PubMed
search runs only as an optional smoke check. Run:
    python3 tests/test_falsification_scanner.py
"""

import sys
import json
import tempfile
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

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


def test_failed_save_preserves_previous_falsification_report():
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        (root / "hypotheses_tracker.json").write_text(json.dumps({"hypotheses": [{
            "id": "h001", "drug": "TestDrug", "scores": [10], "rationale": "test"
        }]}))
        report = root / "falsification_report.json"
        prior = '{"results": [{"id": "prior"}]}\n'
        report.write_text(prior)
        markdown = root / "falsification_report.md"
        markdown.write_text("Prior report\n")

        def fail_during_save(value, handle, **kwargs):
            handle.write('{"results":')
            raise OSError("disk full")

        with (patch.object(fx, "DATA", root), patch.object(fx, "OUT_JSON", report),
              patch.object(fx, "OUT_MD", markdown), patch.object(fx, "_llm_available", return_value=False),
              patch.object(fx, "esearch", return_value=([], 0)),
              patch.object(fx, "fetch_abstracts", return_value=[]),
              patch.object(fx.time, "sleep"), patch.object(json, "dump", side_effect=fail_during_save)):
            try:
                fx.run()
            except OSError as exc:
                check("write failure propagated", str(exc) == "disk full")
            else:
                raise AssertionError("expected failed report save")

        check("published JSON remains readable and unchanged", report.read_text() == prior)
        check("published markdown remains unchanged", markdown.read_text() == "Prior report\n")
        check("temporary JSON removed", list(root.glob(".data-*.json")) == [])
def test_partial_pubmed_details_fail_closed():
    # A 200 response with valid XML can still omit a requested paper. Treating
    # the subset as complete could publish a false "survives" verdict.
    xml = b"<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>1</PMID>"
    xml += b"<Article><ArticleTitle>First paper</ArticleTitle></Article>"
    xml += b"</MedlineCitation></PubmedArticle></PubmedArticleSet>"
    with patch.object(fx.urllib.request, "urlopen", return_value=BytesIO(xml)):
        try:
            fx.fetch_abstracts(["1", "2"])
        except RuntimeError as exc:
            check("missing selected paper rejects report", "incomplete" in str(exc).lower())
        else:
            raise AssertionError("partial PubMed details were accepted")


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
    test_failed_save_preserves_previous_falsification_report()
    test_partial_pubmed_details_fail_closed()
    test_live_esearch_smoke()
    print("\nAll falsification_scanner tests passed.")
