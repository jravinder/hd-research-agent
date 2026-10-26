"""Offline contracts for the explicitly opt-in live ingestion probe."""
import contextlib
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("live_probe", ROOT / "scripts/check_live_ingestion.py")
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


class LiveProbeTests(unittest.TestCase):
    def test_exact_sections_precede_incidental_headings_and_normalize_unicode(self):
        incidental = [{"pmid": "123", "pmcid": "PMC456", "section": "Other methods",
                       "text": "Unrelated text"} for _ in range(3)]
        actual = [{"pmid": "123", "pmcid": "PMC456", "section": section,
                   "text": "The \ufb01nding is in this passage."} for section in ("Methods", "Results")]
        rows = [{**c, "text": "The finding is in this passage.", "source_kind": "full_text",
                 "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC456/"} for c in actual]
        result = probe.verify_sections(incidental + actual, lambda query, top_k: {"results": rows}, "123")
        self.assertEqual([r["section"] for r in result], ["Methods", "Results"])

    def test_network_requires_explicit_opt_in_and_new_directory(self):
        with tempfile.TemporaryDirectory() as parent:
            new = Path(parent) / "new"
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                probe.main(["--pmid", "123", "--output-dir", str(new)])
            self.assertFalse(new.exists())
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                probe.main(["--live", "--pmid", "123", "--output-dir", parent])
            self.assertEqual(list(Path(parent).iterdir()), [])

    def test_rejects_malformed_identifier_before_creating_output(self):
        with tempfile.TemporaryDirectory() as parent:
            new = Path(parent) / "new"
            with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                probe.main(["--live", "--pmid", "123 OR all", "--output-dir", str(new)])
            self.assertFalse(new.exists())

    def test_requires_both_actual_source_sections_and_matching_provenance(self):
        chunks = [{"pmid": "123", "pmcid": "PMC456", "section": section,
                   "text": f"Actual saved {section} passage with words from the source."}
                  for section in ("Methods", "Results")]

        def search(query, top_k):
            return {"results": [{**chunk, "source_kind": "full_text",
                                 "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC456/"}
                                for chunk in chunks]}

        evidence = probe.verify_sections(chunks, search, "123")
        self.assertEqual([row["section"] for row in evidence], ["Methods", "Results"])
        self.assertTrue(all(len(row["passage_sha256"]) == 64 for row in evidence))
        with self.assertRaisesRegex(ValueError, "results"):
            probe.verify_sections(chunks[:1], search, "123")
        for mutation in ({"text": "Invented excerpt"}, {"source_kind": "abstract"},
                         {"source_url": "https://example.org/"}, {"pmid": "999"}):
            with self.subTest(mutation=mutation), self.assertRaisesRegex(ValueError, "retrieval"):
                probe.verify_sections(chunks, lambda query, top_k: {
                    "results": [{**row, **mutation} for row in search(query, top_k)["results"]]}, "123")


if __name__ == "__main__":
    unittest.main()
