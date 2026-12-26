"""EXP-010 must resolve PubMed IDs before requesting PMC full text."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import knowledge_base, run_experiment_10_nad_metabolic as experiment


class PmcIdTests(unittest.TestCase):
    def test_full_text_request_uses_converted_pmcid(self):
        paper = {"pmid": "42109206", "title": "HD study", "abstract": "Abstract"}
        with tempfile.TemporaryDirectory() as directory:
            with (patch.object(experiment, "DATA_DIR", Path(directory)),
                  patch.object(experiment, "search_pubmed", return_value=[paper["pmid"]]),
                  patch.object(experiment, "fetch_abstracts", return_value=[paper]),
                  patch.object(knowledge_base, "get_pmc_ids", return_value={paper["pmid"]: "PMC98765"}) as convert,
                  patch.object(experiment, "fetch_full_text_pmc", return_value="Full text " * 30) as fetch,
                  patch.object(experiment, "analyze_paper", return_value={"relevance": 80}),
                  patch.object(experiment, "synthesize_hypotheses", return_value={"hypotheses": []}),
                  patch.object(experiment.time, "sleep")):
                result = experiment.run_experiment()

        convert.assert_called_once_with([paper["pmid"]])
        fetch.assert_called_once_with("PMC98765")
        self.assertIn("FULL TEXT:", result["papers_analyzed"][0]["abstract"])


if __name__ == "__main__":
    unittest.main()
