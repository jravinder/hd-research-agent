"""Offline regression for citations in generated weekly digests."""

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
