"""PubMed detail responses must cover every requested search result."""

from unittest.mock import Mock, patch

import pytest

from src import literature_agent
from src.agents import paper_scout


def test_partial_efetch_response_is_an_error():
    xml = """<PubmedArticleSet><PubmedArticle><MedlineCitation>
    <PMID>12345678</PMID><Article><ArticleTitle>HD study</ArticleTitle></Article>
    </MedlineCitation></PubmedArticle></PubmedArticleSet>"""
    with patch.object(literature_agent, "_pubmed_get", return_value=Mock(text=xml)):
        with pytest.raises(ValueError, match="87654321"):
            literature_agent.fetch_papers(["12345678", "87654321"])


def test_scout_keeps_checkpoint_when_one_query_fails():
    corpus = {"papers": {}, "last_run": "2026-11-01T00:00:00", "total_runs": 1}
    paper = literature_agent.Paper("12345678", "HD study", "Abstract", "A", "Journal", "2026", [])
    with patch.object(paper_scout, "QUERIES", ["good", "partial"]), \
         patch.object(paper_scout, "load_corpus", return_value=corpus), \
         patch.object(paper_scout, "search_pubmed", side_effect=[["12345678"], ["87654321"]]), \
         patch.object(paper_scout, "fetch_papers", side_effect=[[paper], ValueError("omitted")]), \
         patch.object(paper_scout, "save_corpus") as save, \
         patch.object(paper_scout.time, "sleep"):
        assert paper_scout.run(discover_only=True) == 1
    assert save.call_count == 1
    assert save.call_args.args[0]["last_run"] == "2026-11-01T00:00:00"
