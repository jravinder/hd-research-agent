"""Offline regression for citations in generated weekly digests."""

from unittest.mock import patch

from src.agents import digest_writer


def test_digest_rerun_preserves_previous_output(tmp_path, monkeypatch):
    monkeypatch.setattr(digest_writer, "DIGESTS_DIR", tmp_path)
    monkeypatch.setattr(digest_writer, "load_json", lambda path: {"hypotheses": [{}]})
    monkeypatch.setattr(digest_writer, "get_recent_papers", lambda corpus, days=7: [])
    outputs = iter(("First research digest", "Revised research digest"))
    monkeypatch.setattr(digest_writer, "write_digest", lambda *args: next(outputs))

    digest_writer.run()
    digest_writer.run()

    files = list(tmp_path.glob("digest-*.md"))
    assert len(files) == 2
    assert any("First research digest" in path.read_text() for path in files)
    assert any("Revised research digest" in path.read_text() for path in files)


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
