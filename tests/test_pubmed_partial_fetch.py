"""PubMed detail responses must cover every requested search result.
(The Paper Scout checkpoint on a failed query is tested in #419.)"""

from unittest.mock import Mock, patch

import pytest

from src import literature_agent

ARTICLE = """<PubmedArticle><MedlineCitation>
<PMID>12345678</PMID><Article><ArticleTitle>HD study</ArticleTitle></Article>
</MedlineCitation></PubmedArticle>"""
BOOK = """<PubmedBookArticle><BookDocument><PMID>20301482</PMID>
<ArticleTitle>Huntington Disease</ArticleTitle></BookDocument></PubmedBookArticle>"""


def fetch(xml, pmids):
    with patch.object(literature_agent, "_pubmed_get", return_value=Mock(text=xml)):
        return literature_agent.fetch_papers(pmids)


def test_partial_efetch_response_is_an_error():
    with pytest.raises(ValueError, match="87654321"):
        fetch(f"<PubmedArticleSet>{ARTICLE}</PubmedArticleSet>", ["12345678", "87654321"])


def test_book_record_is_returned_not_missing():
    # Live PubMed returns the GeneReviews HD chapter for two Paper Scout queries.
    papers = fetch(f"<PubmedArticleSet>{ARTICLE}{BOOK}</PubmedArticleSet>", ["12345678", "20301482"])
    assert [p.pmid for p in papers] == ["12345678"]
