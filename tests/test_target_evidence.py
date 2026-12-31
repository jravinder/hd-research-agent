"""Target evidence must stay conservative: exact matches, honest gaps.

Offline only. Every API answer here is a fixture, nothing sleeps, and the
module's own sleeper is replaced so a retry costs no time.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import target_evidence as te


def _no_sleep(_seconds):
    return None


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


class FakeSession:
    """Answers the three endpoints the module uses, from fixtures.

    ``genes`` maps a symbol to the Ensembl id the search index returns and the
    approved symbol it returns with it, so a near miss can be staged.
    """

    def __init__(self, search_hits, targets, hpa_json=None, hpa_numbers=None,
                 fail_hpa=False, fail_search=False):
        self.search_hits = search_hits
        self.targets = targets
        self.hpa_json = hpa_json or {}
        self.hpa_numbers = hpa_numbers or {}
        self.fail_hpa = fail_hpa
        self.fail_search = fail_search
        self.headers = {}
        self.posts = 0
        self.gets = []

    def post(self, url, json=None, timeout=None):
        self.posts += 1
        query = (json or {}).get("query", "")
        if "targets(ensemblIds" in query:
            ids = (json.get("variables") or {}).get("ids", [])
            rows = [self.targets[i] for i in ids if i in self.targets]
            return FakeResponse({"data": {"targets": rows}})
        if self.fail_search:
            return FakeResponse({"errors": [{"message": "upstream is down"}]},
                                status_code=500)
        # One aliased search per symbol, read back out of the query text.
        data = {}
        for line in query.splitlines():
            if not line.startswith("a"):
                continue
            alias = line.split(":", 1)[0]
            term = line.split('queryString:"', 1)[1].split('"', 1)[0]
            data[alias] = {"hits": self.search_hits.get(term, [])}
        return FakeResponse({"data": data})

    def get(self, url, timeout=None):
        self.gets.append(url)
        if self.fail_hpa:
            return FakeResponse({}, status_code=500)
        ensg = url.split("/")[-1].replace(".json", "").split("=")[-1]
        if "search_download" in url:
            ensg = url.split("search=")[1].split("&")[0]
            return FakeResponse(self.hpa_numbers.get(ensg, []))
        return FakeResponse(self.hpa_json.get(ensg, {}))


def hit(ensg, approved_symbol):
    return {"id": ensg, "object": {"id": ensg,
                                   "approvedSymbol": approved_symbol,
                                   "approvedName": approved_symbol + " gene"}}


def target_record(ensg, symbol, genetic=None, drugs=0):
    datatypes = [{"id": "literature", "score": 0.4}]
    if genetic is not None:
        datatypes.append({"id": "genetic_association", "score": genetic})
    return {
        "id": ensg,
        "approvedSymbol": symbol,
        "approvedName": symbol + " gene",
        "biotype": "protein_coding",
        "tractability": [{"modality": "SM", "label": "Approved Drug",
                          "value": True},
                         {"modality": "SM", "label": "Druggable Family",
                          "value": False}],
        "drugAndClinicalCandidates": {"count": drugs},
        "associatedDiseases": {"rows": [{
            "disease": {"id": te.HD_DISEASE_ID, "name": "Huntington disease"},
            "score": 0.3,
            "datatypeScores": datatypes,
            "datasourceScores": [{"id": "europepmc", "score": 0.4}],
        }]},
    }


class SymbolParserTests(unittest.TestCase):
    def test_reads_symbols_out_of_prose(self):
        symbols, rejected = te.gene_candidates(
            "GPX4 (glutathione peroxidase 4) / iron-driven lipid peroxidation")
        self.assertEqual(symbols, ["GPX4"])
        self.assertEqual(rejected, [])

    def test_curated_alias_and_multi_gene_name(self):
        self.assertEqual(te.gene_candidates("IL-6 / neuroinflammation")[0],
                         ["IL6"])
        self.assertEqual(te.gene_candidates("TDP-43 / GSK-3\u03b2")[0],
                         ["TARDBP", "GSK3B"])
        self.assertEqual(
            te.gene_candidates("MSH2-MSH3 (MutS\u03b2) heterodimer ATPase")[0],
            ["MSH2", "MSH3"])

    def test_pathways_and_cell_types_yield_no_gene(self):
        for prose in ["Glutamate excitotoxicity",
                      "mTOR / AMPK / autophagy",
                      "Gut-brain axis / enteric mHTT propagation"]:
            symbols, _ = te.gene_candidates(prose)
            self.assertNotIn("AMPK", symbols)
        self.assertEqual(te.gene_candidates("Glutamate excitotoxicity")[0], [])

    def test_known_non_genes_come_back_with_a_reason(self):
        symbols, rejected = te.gene_candidates(
            "Striatal projection neuron (SPN) excitability / "
            "potassium channel homeostasis")
        self.assertEqual(symbols, [])
        reasons = {r["term"].upper(): r["reason"] for r in rejected}
        self.assertIn("SPN", reasons)
        self.assertIn("striatal projection neurons", reasons["SPN"])

    def test_lower_case_prose_is_not_mistaken_for_a_symbol(self):
        # "mHTT oligomers" names the gene, "mHTT-membrane association" is
        # prose the parser declines to pull a symbol out of. Both answers are
        # better than a guess.
        self.assertEqual(
            te.gene_candidates("mHTT oligomers / lipid raft disruption")[0],
            ["HTT"])
        self.assertEqual(te.gene_candidates(
            "Membrane lipid composition / mHTT-membrane association")[0], [])


class ResolutionTests(unittest.TestCase):
    def test_exact_match_only(self):
        session = FakeSession(
            search_hits={
                "GPX4": [hit("ENSG00000167468", "GPX4")],
                # FAN1 is the first hit here, so the near miss is a real risk.
                "FAN1X": [hit("ENSG00000075618", "FSCN1"),
                          hit("ENSG00000198690", "FAN1")],
            },
            targets={})
        errors = []
        resolved, unresolved = te.resolve_symbols(
            ["GPX4", "FAN1X"], session, errors, 0, _no_sleep, 0)
        self.assertEqual(resolved, {"GPX4": "ENSG00000167468"})
        self.assertIn("FAN1X", unresolved)
        self.assertIn("FSCN1", unresolved["FAN1X"])
        self.assertEqual(errors, [])

    def test_case_difference_still_resolves(self):
        session = FakeSession(search_hits={"mTOR": [hit("ENSG1", "MTOR")]},
                              targets={})
        resolved, _ = te.resolve_symbols(["mTOR"], session, [], 0, _no_sleep, 0)
        self.assertEqual(resolved, {"mTOR": "ENSG1"})

    def test_search_failure_is_recorded_and_does_not_raise(self):
        session = FakeSession(search_hits={}, targets={}, fail_search=True)
        errors = []
        resolved, unresolved = te.resolve_symbols(
            ["GPX4"], session, errors, 0, _no_sleep, 0)
        self.assertEqual(resolved, {})
        self.assertEqual(len(errors), 1)
        self.assertIn("failed", unresolved["GPX4"])


class ExpressionVerdictTests(unittest.TestCase):
    def test_expressed_low_and_absent(self):
        self.assertEqual(te.expression_verdict(
            {"brain_basal_ganglia_ntpm": 48.5,
             "brain_cerebral_cortex_ntpm": 58.5})["status"], "expressed")
        self.assertEqual(te.expression_verdict(
            {"brain_basal_ganglia_ntpm": 2.0,
             "brain_cerebral_cortex_ntpm": 1.5})["status"], "low")
        self.assertEqual(te.expression_verdict(
            {"brain_basal_ganglia_ntpm": 0.1,
             "brain_cerebral_cortex_ntpm": 0.0})["status"],
            "no_detectable_expression")

    def test_missing_values_are_not_recorded_never_not_expressed(self):
        verdict = te.expression_verdict({"brain_basal_ganglia_ntpm": None,
                                         "brain_cerebral_cortex_ntpm": None})
        self.assertEqual(verdict["status"], "not_recorded")
        self.assertIn("not recorded", verdict["note"])
        self.assertNotIn("not expressed", verdict["note"])

    def test_the_higher_of_the_two_datasets_is_used(self):
        # LIG1 reads 0.6 in the brain atlas and 2.2 in the consensus tissue
        # set. Calling that switched off would overstate the data.
        verdict = te.expression_verdict(
            {"brain_basal_ganglia_ntpm": 0.6,
             "brain_cerebral_cortex_ntpm": 0.7,
             "consensus_basal_ganglia_ntpm": 2.2,
             "consensus_cerebral_cortex_ntpm": 2.7})
        self.assertEqual(verdict["status"], "low")
        self.assertEqual(verdict["striatum_ntpm"], 2.2)

    def test_consensus_values_fill_in_for_a_missing_brain_atlas_value(self):
        verdict = te.expression_verdict({"brain_basal_ganglia_ntpm": None,
                                         "consensus_basal_ganglia_ntpm": 9.8})
        self.assertEqual(verdict["status"], "expressed")
        self.assertEqual(verdict["striatum_ntpm"], 9.8)


class CollectTests(unittest.TestCase):
    def _session(self, **kwargs):
        return FakeSession(
            search_hits={"HTT": [hit("ENSG_HTT", "HTT")],
                         "GPX4": [hit("ENSG_GPX4", "GPX4")],
                         "SPN": [hit("ENSG_SPN", "SPN")]},
            targets={"ENSG_HTT": target_record("ENSG_HTT", "HTT",
                                               genetic=0.79, drugs=1),
                     "ENSG_GPX4": target_record("ENSG_GPX4", "GPX4")},
            hpa_json={"ENSG_HTT": {"RNA tissue specificity":
                                   "Low tissue specificity",
                                   "RNA brain regional specificity":
                                   "Low region specificity"},
                      "ENSG_GPX4": {"RNA tissue specificity":
                                    "Low tissue specificity"}},
            hpa_numbers={
                "ENSG_HTT": [{"Brain RNA - basal ganglia [nTPM]": "48.5",
                              "Brain RNA - cerebral cortex [nTPM]": "58.5"}],
                "ENSG_GPX4": [{"Brain RNA - basal ganglia [nTPM]": "0.2",
                               "Brain RNA - cerebral cortex [nTPM]": "0.4"}],
            },
            **kwargs)

    def _hypotheses(self):
        return [
            {"id": "h001", "drug": "Tominersen", "target": "HTT mRNA lowering"},
            {"id": "h002", "drug": "Ferrostatin",
             "target": "GPX4 (glutathione peroxidase 4) / ferroptosis"},
            {"id": "h003", "drug": "Nothing",
             "target": "Striatal projection neuron (SPN) excitability"},
        ]

    def test_summary_flags_expression_and_association(self):
        data = te.collect(session=self._session(),
                          hypotheses=self._hypotheses(),
                          delay=0, retries=0, sleeper=_no_sleep)
        self.assertEqual(data["errors"], [])
        summary = data["summary"]
        self.assertEqual(summary["ideas_tracked"], 3)
        self.assertEqual(summary["ideas_with_a_resolved_gene"], 2)
        self.assertEqual(summary["ideas_with_no_gene"], ["h003"])

        poor = summary["genes_poorly_expressed_in_striatum_and_cortex"]
        self.assertEqual([row["gene"] for row in poor], ["GPX4"])
        self.assertEqual(poor[0]["hypotheses"], ["h002"])

        strong = summary["genes_with_strong_hd_genetic_association"]
        self.assertEqual([row["gene"] for row in strong], ["HTT"])
        self.assertEqual(strong[0]["genetic_association_score"], 0.79)

        # SPN is a cell type here, so the idea carries a reason, not a gene.
        self.assertEqual(data["by_hypothesis"]["h003"]["genes"], [])
        self.assertTrue(data["by_hypothesis"]["h003"]["no_gene_found"])

    def test_every_value_carries_a_source_url(self):
        data = te.collect(session=self._session(),
                          hypotheses=self._hypotheses(),
                          delay=0, retries=0, sleeper=_no_sleep)
        record = data["by_gene"]["HTT"]
        for key in ("biotype", "tractability", "hd_association", "expression"):
            self.assertIn(key, record["source_urls"])
        self.assertIn("ENSG_HTT", record["source_urls"]["biotype"])
        self.assertIn("proteinatlas.org", record["source_urls"]["expression"])

    def test_protein_atlas_failure_keeps_the_run_alive(self):
        data = te.collect(session=self._session(fail_hpa=True),
                          hypotheses=self._hypotheses(),
                          delay=0, retries=0, sleeper=_no_sleep)
        self.assertTrue(data["errors"])
        self.assertIn("HTT", data["by_gene"])
        verdict = data["by_gene"]["HTT"]["expression_verdict"]
        self.assertEqual(verdict["status"], "not_recorded")
        self.assertEqual([row["gene"] for row in
                          data["summary"]["genes_with_no_expression_recorded"]],
                         ["GPX4", "HTT"])


class CheckTests(unittest.TestCase):
    def _run_main(self, saved, fresh_hypotheses, argv):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "target_evidence.json"
            if saved is not None:
                output.write_text(json.dumps(saved, indent=2) + "\n")
            session = CollectTests()._session()
            real_collect = te.collect

            def offline_collect():
                return real_collect(session=session,
                                   hypotheses=fresh_hypotheses,
                                   delay=0, retries=0, sleeper=_no_sleep)

            with patch.object(te, "OUTPUT", output), \
                 patch.object(te, "ROOT", Path(directory)), \
                 patch.object(sys, "argv", argv), \
                 patch.object(te, "collect", offline_collect):
                code = te.main()
            text = output.read_text() if output.exists() else ""
        return code, text

    def test_check_passes_when_facts_match_and_only_the_time_differs(self):
        hypotheses = CollectTests()._hypotheses()
        fresh = te.collect(session=CollectTests()._session(),
                           hypotheses=hypotheses, delay=0, retries=0,
                           sleeper=_no_sleep)
        saved = dict(fresh, fetched_at="2000-01-01T00:00:00Z")
        code, _ = self._run_main(saved, hypotheses, ["prog", "--check"])
        self.assertEqual(code, 0)

    def test_check_fails_when_the_facts_moved(self):
        hypotheses = CollectTests()._hypotheses()
        fresh = te.collect(session=CollectTests()._session(),
                           hypotheses=hypotheses, delay=0, retries=0,
                           sleeper=_no_sleep)
        stale = json.loads(json.dumps(fresh))
        stale["by_gene"]["HTT"]["hd_association"]["score"] = 0.01
        code, _ = self._run_main(stale, hypotheses, ["prog", "--check"])
        self.assertEqual(code, 1)

    def test_check_fails_when_the_file_is_missing(self):
        code, _ = self._run_main(None, CollectTests()._hypotheses(),
                                 ["prog", "--check"])
        self.assertEqual(code, 1)

    def test_write_produces_indent_two_and_a_trailing_newline(self):
        code, text = self._run_main(None, CollectTests()._hypotheses(),
                                    ["prog"])
        self.assertEqual(code, 0)
        self.assertTrue(text.endswith("}\n"))
        self.assertIn('\n  "what_this_is"', text)
        self.assertEqual(json.loads(text)["disease"]["id"], te.HD_DISEASE_ID)


if __name__ == "__main__":
    unittest.main()
