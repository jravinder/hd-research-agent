"""PubMed detail responses must cover every requested search result.
(The Paper Scout checkpoint on a failed query is tested in #419.)"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]  # CI runs "python tests/<file>.py".
from unittest.mock import Mock, patch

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
    with unittest.TestCase().assertRaisesRegex(ValueError, "87654321"):
        fetch(f"<PubmedArticleSet>{ARTICLE}</PubmedArticleSet>", ["12345678", "87654321"])


def test_book_record_is_returned_not_missing():
    # Live PubMed returns the GeneReviews HD chapter for two Paper Scout queries.
    papers = fetch(f"<PubmedArticleSet>{ARTICLE}{BOOK}</PubmedArticleSet>", ["12345678", "20301482"])
    assert [p.pmid for p in papers] == ["12345678"]


if __name__ == "__main__":  # CI has no pytest; run the test functions with unittest.
    suite = unittest.TestSuite(unittest.FunctionTestCase(f) for n, f in sorted(globals().items())
                               if n.startswith("test_") and callable(f))
    raise SystemExit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
