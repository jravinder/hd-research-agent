"""Offline regression for citations in generated weekly digests."""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]  # CI runs "python tests/<file>.py".
from unittest.mock import patch

from src.agents import digest_writer


PAPERS = [{"pmid": "12345678", "title": "HD paper", "analysis": {"finding": "Finding"}}]


def test_rejects_fabricated_pmid():
    for reply in ("Reported result [99999999].", "Reported result PMID: 99999999."):
        with patch.object(digest_writer, "ask", return_value=reply):
            try:
                digest_writer.write_digest(PAPERS, {}, {})
            except ValueError as exc:
                assert "99999999" in str(exc)
            else:
                raise AssertionError("Fabricated PMID was accepted")


def test_accepts_supplied_pmid():
    with patch.object(digest_writer, "ask", return_value="Reported result [12345678]."):
        assert digest_writer.write_digest(PAPERS, {}, {}) == "Reported result [12345678]."


def test_rejects_uncited_paper_claim():
    with patch.object(digest_writer, "ask", return_value="A new paper proves the drug works."):
        try:
            digest_writer.write_digest(PAPERS, {}, {})
        except ValueError as exc:
            assert "omits citations" in str(exc)
        else:
            raise AssertionError("Uncited paper claim was accepted")


def test_rejects_empty_digest_when_there_are_no_new_papers():
    with patch.object(digest_writer, "ask", return_value="  \n"):
        try:
            digest_writer.write_digest([], {"hypotheses": [{"drug": "Example", "target": "HTT", "scores": [50]}]}, {})
        except ValueError as exc:
            assert "empty" in str(exc).lower()
        else:
            raise AssertionError("Empty model output was accepted as a weekly digest")


def test_rejects_fabricated_pmid_in_a_group():
    for reply in ("Two results [12345678, 99999999].", "See PMIDs 12345678 and 99999999."):
        with patch.object(digest_writer, "ask", return_value=reply):
            try:
                digest_writer.write_digest(PAPERS, {}, {})
            except ValueError as exc:
                assert "99999999" in str(exc)
            else:
                raise AssertionError(f"Fabricated PMID was accepted: {reply}")


def test_year_in_brackets_is_not_a_citation():
    with patch.object(digest_writer, "ask", return_value="As reported [2026], see [12345678]."):
        assert digest_writer.write_digest(PAPERS, {}, {})


def test_allowed_pmids_are_the_ones_listed_in_the_prompt():
    # The check follows the prompt, so it stays right when #417 lists unanalyzed papers.
    papers = PAPERS + [{"pmid": "23456789", "title": "Not analyzed", "analysis": None}]
    prompts = []

    def ask(prompt, **kwargs):
        prompts.append(prompt)
        return "Result [23456789]."

    with patch.object(digest_writer, "ask", side_effect=ask):
        try:
            digest_writer.write_digest(papers, {}, {})
            accepted = True
        except ValueError:
            accepted = False
    assert accepted == ("[23456789]" in prompts[0])


if __name__ == "__main__":  # CI has no pytest; run the test functions with unittest.
    suite = unittest.TestSuite(unittest.FunctionTestCase(f) for n, f in sorted(globals().items())
                               if n.startswith("test_") and callable(f))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
