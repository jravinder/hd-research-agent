"""Round 10 regressions for publishing and research evidence boundaries."""

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from agents import preprint_scout
import build_site
import chat_tools
import clinical_validator
import vector_upstash


class Round10Regressions(unittest.TestCase):
    def test_site_build_does_not_publish(self):
        with patch.object(build_site, "load_data", return_value={}), \
             patch.object(build_site, "write_workspace"), \
             patch.object(build_site, "build_page"), \
             patch.object(build_site.subprocess, "run") as run:
            build_site.main([])
        run.assert_not_called()

    def test_clinical_search_requires_matching_intervention(self):
        studies = [{"protocolSection": {
            "identificationModule": {"nctId": "NCT1", "briefTitle": "Vaccine trial"},
            "armsInterventionsModule": {"interventions": [{"name": "TCID50 Vaccine"}]},
        }}, {"protocolSection": {
            "identificationModule": {"nctId": "NCT2", "briefTitle": "Drug trial"},
            "armsInterventionsModule": {"interventions": [{"name": "Tcid"}]},
        }}]
        response = SimpleNamespace(ok=True, json=lambda: {"studies": studies})
        with patch.object(clinical_validator.requests, "get", return_value=response) as get:
            rows = clinical_validator.query_ctgov("Tcid", hd_only=False)
        self.assertEqual([r["nct_id"] for r in rows], ["NCT2"])
        self.assertNotIn("fields", get.call_args.kwargs["params"])

    def test_clinical_search_keeps_real_trial_with_longer_intervention_name(self):
        # NCT06853743 is a real HD trial; ClinicalTrials.gov names its arm
        # "Nicotinamide Riboside (NR)". Other names count too.
        studies = [{"protocolSection": {
            "identificationModule": {"nctId": "NCT06853743", "briefTitle": "NR in HD"},
            "armsInterventionsModule": {"interventions": [
                {"name": "Nicotinamide Riboside (NR)"}, {"name": "Placebo"}]},
        }}, {"protocolSection": {
            "identificationModule": {"nctId": "NCT3", "briefTitle": "Sirolimus trial"},
            "armsInterventionsModule": {"interventions": [
                {"name": "Sirolimus 0.2%", "otherNames": ["Rapamycin"]}]},
        }}]
        response = SimpleNamespace(ok=True, json=lambda: {"studies": studies, "totalCount": len(studies)})
        with patch.object(clinical_validator.requests, "get", return_value=response):
            self.assertEqual([r["nct_id"] for r in clinical_validator.query_ctgov(
                "Nicotinamide Riboside", hd_only=True)], ["NCT06853743"])
            self.assertEqual([r["nct_id"] for r in clinical_validator.query_ctgov(
                "Rapamycin", hd_only=False)], ["NCT3"])

    def test_known_unrelated_trials_are_not_presented_as_drug_evidence(self):
        validation = json.loads((Path(__file__).resolve().parents[1] / "data" /
                                 "clinical_validation.json").read_text())
        # The point is that neither is presented as having drug evidence. The
        # exact wording of a negative verdict has changed with the validator
        # ("not_verified" became "no_trials_found" / "not_checked"), so pin the
        # property, not the string: never a verdict that claims trials, and
        # never an unrelated trial listed against the idea.
        for hid in ("h010", "h011"):
            verdict = validation["results"][hid]["verdict"]
            self.assertNotIn(verdict, ("in_hd_trials", "drug_in_other_trials"))
            self.assertEqual(validation["results"][hid]["other_trials"], [])

    def test_completed_trials_are_reported_unavailable(self):
        with patch.object(chat_tools, "_CACHE", {"data.json": {"trials": [
            {"nct_id": "NCT1", "status": "RECRUITING"}]}}):
            result = chat_tools.get_clinical_trials("completed")
        self.assertTrue(result["unavailable"])
        self.assertIsNone(result["count"])
        self.assertIn("active", result["reason"].lower())

    def test_stale_vector_falls_back_to_current_knowledge_base(self):
        with tempfile.TemporaryDirectory() as tmp:
            data_dir = Path(tmp)
            (data_dir / "knowledge_base.json").write_text(json.dumps({"chunks": [
                {"pmid": "7", "title": "Fresh", "section": "Results", "text": "current assay"}]}))
            payload = {"result": [{"metadata": {"kb_build_id": "old", "pmid": "8",
                                                 "text": "stale assay"}}]}
            with patch.object(chat_tools, "DATA_DIR", data_dir), \
                 patch.object(chat_tools, "_CACHE", {}), \
                 patch.object(chat_tools, "UPSTASH_URL", "https://vector.test"), \
                 patch.object(chat_tools, "UPSTASH_TOKEN", "test"), \
                 patch.object(chat_tools.urllib.request, "urlopen",
                              return_value=io.BytesIO(json.dumps(payload).encode())):
                rows = chat_tools.search_papers("assay")["results"]
        self.assertEqual([r["pmid"] for r in rows], ["7"])

    def test_vector_builder_marks_current_knowledge_base_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            kb = Path(tmp) / "knowledge_base.json"
            kb.write_text(json.dumps({"chunks": [{"pmid": "7", "text": "assay"}]}))
            index = SimpleNamespace(upsert=lambda **kwargs: batches.append(kwargs["vectors"]))
            batches = []
            with patch.object(vector_upstash, "KB_FILE", kb), \
                 patch.object(vector_upstash, "get_upstash_client", return_value=index), \
                 patch.object(vector_upstash, "get_embedding", return_value=[0.1]), \
                 patch.object(vector_upstash.time, "sleep"):
                vector_upstash.build()
            self.assertEqual(batches[0][0]["metadata"]["kb_build_id"],
                             __import__("hashlib").sha256(kb.read_bytes()).hexdigest())

    def test_preprint_revision_replaces_old_version(self):
        doi = "10.1101/2026.01.01.123456"
        old = {"doi": doi, "version": 1, "title": "Huntington old",
               "ingested_at": "2026-01-01", "url": f"https://www.biorxiv.org/content/{doi}v1"}
        state = {"preprints": {doi: old}, "total_preprints": 1}
        newer = {"doi": doi, "version": "2", "title": "Huntington revised",
                 "abstract": "Huntington evidence", "date": "2026-01-02"}
        saved = []
        def fetch(server, *_):
            return iter([newer] if server == "biorxiv" else [])
        with patch.object(preprint_scout, "load_preprints", return_value=state), \
             patch.object(preprint_scout, "load_corpus_titles", return_value=set()), \
             patch.object(preprint_scout, "fetch_server_window", side_effect=fetch), \
             patch.object(preprint_scout, "save_preprints", side_effect=saved.append), \
             patch.object(preprint_scout.time, "sleep"):
            preprint_scout.run()
        record = saved[0]["preprints"][doi]
        self.assertEqual(record["version"], 2)
        self.assertTrue(record["url"].endswith("v2"))
        self.assertEqual(record["title"], "Huntington revised")
        self.assertEqual(record["ingested_at"], "2026-01-01")
        self.assertEqual(saved[0]["total_preprints"], 1)


if __name__ == "__main__":
    unittest.main()
