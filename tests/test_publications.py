"""Registry and evidence build contracts, exercised with real artifacts."""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec("publications"),
                             "The canonical publication API must exist")
        import publications
        self.api = publications
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "data").mkdir()
        self.record = {
            "id": "EXP-001", "number": 1, "status": "published", "category": "analysis",
            "title": "A literature experiment", "question": "What patterns recur?",
            "method": "Read abstracts.", "summary": "A hypothesis, not a finding.",
            "limitations": ["Not clinically validated."], "run_state": "completed",
            "published_date": "2026-03-27", "model": "test-model",
            "report": "data/experiment_001_report.md",
            "results": "data/experiment_001_results.json", "page": "experiment-1.html",
            "reviewed_sources": {},
        }
        for path, content in [(self.record["report"], "# Report\n\n**Date:** March 27, 2026\n"),
                              (self.record["results"], '{"hypotheses": []}\n'),
                              (self.record["page"], "<!doctype html><title>Report</title>")]:
            (self.root / path).write_text(content, encoding="utf-8")
            if path != self.record["page"]:
                self.record["reviewed_sources"][path] = hashlib.sha256(content.encode()).hexdigest()
        self.save([self.record])
        self.json_file("knowledge_base.json", {"papers": {"999": {}}, "stats": {"total_papers": 999},
            "chunks": [{"pmid": 12, "text": "One", "section": "Abstract"},
                       {"pmid": " 0012 ", "text": "One", "section": "abstract"},
                       {"pmid": "12", "text": "Two", "section": "Results"},
                       {"pmid": "13", "text": "One", "section": " ABSTRACT "},
                       {"pmid": "14", "text": " ", "section": "Results"},
                       {"pmid": None, "text": "No PMID", "section": "Results"}]})
        self.json_file("corpus.json", {"papers": {"12": {"pmid": 12},
            "0012": {"pmid": " 12 "}, "13": {}, "": {}, "bad": {}}})

    def json_file(self, name, value):
        (self.root / "data" / name).write_text(json.dumps(value), encoding="utf-8")

    def save(self, records):
        self.json_file("experiments.json", records)

    def test_counts_deduplicate_normalized_ids_and_passages_not_cached_stats(self):
        workspace = self.api.build_workspace(self.root)
        self.assertEqual(workspace["schema_version"], 1)
        self.assertEqual(workspace["stats"], {"experiments": 1, "publications": 1,
            "papers": 2, "full_text_papers": 1, "abstract_only_papers": 1,
            "passages": 3, "corpus_papers": 2})
        self.assertEqual(workspace["publications"][0]["question"], "What patterns recur?")
        self.assertNotIn("reviewed_sources", workspace["publications"][0])

    def test_drafts_without_artifacts_load_but_do_not_publish(self):
        draft = dict(self.record, id="EXP-012", number=12, status="draft",
                     report="data/experiment_012_report.md", results=None, page=None,
                     reviewed_sources={}, run_state="design")
        self.save([self.record, draft])
        self.assertEqual(self.api.validate_publications(self.root), [])
        self.assertEqual(len(self.api.load_publications(self.root)), 2)
        workspace = self.api.build_workspace(self.root)
        self.assertEqual(workspace["stats"]["publications"], 1)
        self.assertEqual([p["id"] for p in workspace["publications"]], ["EXP-001"])

    def test_category_is_required_even_for_drafts(self):
        for status in ("published", "draft"):
            with self.subTest(status=status):
                record = dict(self.record, status=status)
                del record["category"]
                self.save([record])
                errors = self.api.validate_publications(self.root)
                self.assertTrue(any("missing field category" in error for error in errors))
                with self.assertRaises(ValueError):
                    self.api.build_workspace(self.root)

    def test_invalid_categories_are_rejected_without_crashing(self):
        for category in (None, "", "Analysis", "completed", " analysis ", [], {}, True, 1):
            with self.subTest(category=category):
                self.save([dict(self.record, category=category)])
                errors = self.api.validate_publications(self.root)
                self.assertTrue(any("category must be" in error for error in errors))
                with self.assertRaises(ValueError):
                    self.api.build_workspace(self.root)

    def test_categories_are_exported_independently_of_run_state(self):
        for category in ("analysis", "concept", "project_note"):
            for run_state in ("completed", "design", "partial"):
                with self.subTest(category=category, run_state=run_state):
                    record = dict(self.record, category=category, run_state=run_state)
                    if run_state == "partial":
                        record["status"] = "draft"
                    self.save([record])
                    self.assertEqual(self.api.validate_publications(self.root), [])
                    if record["status"] == "published":
                        exported = self.api.build_workspace(self.root)["publications"][0]
                        self.assertEqual(exported["category"], category)
                        self.assertEqual(exported["run_state"], run_state)

    def test_category_does_not_change_canonical_lineage_selection(self):
        for category in ("analysis", "concept", "project_note"):
            with self.subTest(category=category):
                head = dict(self.record, category=category)
                rows = [head, dict(head, superseded_by="EXP-001-V2"),
                        dict(head, run_state="partial"), dict(head, status="draft")]
                self.assertEqual(self.api.canonical_publications(rows), [head])

    def test_reviewed_catalog_categories(self):
        # The originals are analysis attempts; V2 of EXP-003 audits the failure.
        analyses = {f"EXP-{number:03d}" for number in range(1, 11)}
        analyses.update({"EXP-003-GEMMA", "EXP-004-V2"})
        notes = {f"EXP-{number:03d}" for number in range(12, 27)}
        notes.add("EXP-003-V2")
        expected = {identifier: "analysis" for identifier in analyses}
        expected.update({identifier: "project_note" for identifier in notes})
        expected["EXP-011"] = "concept"
        records = self.api.load_publications(ROOT)
        self.assertEqual(len(records), 29)
        self.assertEqual({row["id"]: row.get("category") for row in records}, expected)
        self.assertEqual(self.api.validate_publications(ROOT), [])
        workspace = self.api.build_workspace(ROOT)
        self.assertEqual({row["id"]: row["category"] for row in workspace["publications"]}, expected)

    def test_distinct_reports_can_share_experiment_number_but_not_route(self):
        second = copy.deepcopy(self.record)
        second.update(id="EXP-001-GEMMA", report="data/experiment_001_gemma_report.md", page=None)
        path = self.root / second["report"]
        path.write_text("# Gemma\n**Date:** March 27, 2026\n")
        second["reviewed_sources"] = {second["report"]: hashlib.sha256(path.read_bytes()).hexdigest(),
                                      second["results"]: self.record["reviewed_sources"][second["results"]]}
        self.save([self.record, second])
        self.assertEqual(self.api.build_workspace(self.root)["stats"]["experiments"], 1)
        self.assertEqual(self.api.build_workspace(self.root)["stats"]["publications"], 2)
        second["page"] = self.record["page"]
        self.save([self.record, second])
        self.assertTrue(any("duplicate page" in e for e in self.api.validate_publications(self.root)))

    def test_duplicate_ids_and_reports_are_rejected(self):
        self.save([self.record, self.record])
        errors = self.api.validate_publications(self.root)
        self.assertTrue(any("duplicate id" in e for e in errors))
        self.assertTrue(any("duplicate report" in e for e in errors))

    def test_changed_reviewed_artifacts_block_build(self):
        for field in ("report", "results"):
            with self.subTest(field=field):
                path = self.root / self.record[field]
                original = path.read_bytes()
                path.write_bytes(original + b"changed")
                self.assertTrue(any("stale" in e for e in self.api.validate_publications(self.root)))
                with self.assertRaises(ValueError):
                    self.api.build_workspace(self.root)
                path.write_bytes(original)

    def test_missing_artifacts_and_unregistered_reports_block_build(self):
        for field in ("report", "results", "page"):
            with self.subTest(field=field):
                path = self.root / self.record[field]
                original = path.read_bytes()
                path.unlink()
                self.assertTrue(any("missing" in e for e in self.api.validate_publications(self.root)))
                path.write_bytes(original)
        (self.root / "data/experiment_099_report.md").write_text("# Forgotten report")
        self.assertTrue(any("unregistered" in e for e in self.api.validate_publications(self.root)))

    def test_invalid_fields_are_reported_without_crashing(self):
        for field, value in [("id", "<script>"), ("id", "EXP-002"), ("number", True),
                             ("number", 0), ("status", "ready"), ("run_state", "verified"),
                             ("published_date", "2026-02-30"), ("published_date", "2026-3-27"),
                             ("limitations", "none"), ("title", ""),
                             ("reviewed_sources", []), ("reviewed_sources", {}),
                             ("page", "experiment-2.html")]:
            with self.subTest(field=field, value=value):
                self.save([dict(self.record, **{field: value})])
                self.assertTrue(self.api.validate_publications(self.root))

    def test_paths_reject_traversal_external_urls_and_markup(self):
        for field in ("report", "results", "page"):
            for value in ("../escape.md", "/tmp/file.md", "https://example.com/a",
                          "data/../escape.md", "data/%2e%2e/a.md", 'data/a\".md',
                          "data/a\\b.md", "data//a.md"):
                with self.subTest(field=field, value=value):
                    self.save([dict(self.record, **{field: value})])
                    self.assertTrue(self.api.validate_publications(self.root))

    def test_symlink_escape_is_rejected(self):
        path = self.root / self.record["report"]
        path.unlink()
        path.symlink_to(ROOT / "CLAUDE.md")
        self.assertTrue(any("path" in e for e in self.api.validate_publications(self.root)))

    def test_recorded_date_must_match_report(self):
        self.save([dict(self.record, published_date="2026-03-28")])
        self.assertTrue(any("date" in e for e in self.api.validate_publications(self.root)))

    def test_report_number_cannot_silently_point_to_another_experiment(self):
        self.save([dict(self.record, report="data/experiment_002_report.md", status="draft")])
        self.assertTrue(any("report must match" in e for e in self.api.validate_publications(self.root)))

    def test_duplicate_json_keys_cannot_hide_review_hashes(self):
        (self.root / "data/experiments.json").write_text(
            '[{"id": "EXP-001", "id": "EXP-002"}]', encoding="utf-8")
        self.assertTrue(any("duplicate JSON key" in e for e in self.api.validate_publications(self.root)))

    def test_invalid_and_unexpected_review_hashes_are_rejected(self):
        for reviewed in ({self.record["report"]: "not-a-sha256"},
                         {"../outside.md": "a" * 64}):
            with self.subTest(reviewed=reviewed):
                self.save([dict(self.record, reviewed_sources=reviewed)])
                self.assertTrue(self.api.validate_publications(self.root))

    def test_draft_may_have_no_report_yet(self):
        draft = dict(self.record, id="EXP-012", number=12, status="draft",
                     report=None, results=None, page=None, reviewed_sources={})
        self.save([self.record, draft])
        self.assertEqual(self.api.validate_publications(self.root), [])

    def test_registered_draft_report_is_accounted_for_without_being_published(self):
        report = "data/experiment_012_report.md"
        (self.root / report).write_text("# Work in progress")
        draft = dict(self.record, id="EXP-012", number=12, status="draft",
                     report=report, results=None, page=None, reviewed_sources={})
        self.save([self.record, draft])
        self.assertEqual(self.api.validate_publications(self.root), [])
        self.assertEqual(self.api.build_workspace(self.root)["stats"]["experiments"], 1)

    def test_only_empty_or_invalid_chunks_produce_zero_readable_papers(self):
        self.json_file("knowledge_base.json", {"chunks": [
            {"pmid": True, "text": "Invalid", "section": "Results"},
            {"pmid": "0", "text": "Invalid", "section": "Results"},
            {"pmid": "12", "text": "", "section": "Results"}],
            "papers": {"12": {}}, "stats": {"full_text_papers": 123}})
        stats = self.api.build_workspace(self.root)["stats"]
        self.assertEqual([stats[k] for k in ("papers", "full_text_papers", "abstract_only_papers", "passages")],
                         [0, 0, 0, 0])

    def test_failed_build_leaves_existing_output_untouched(self):
        self.api.write_workspace(self.root)
        path = self.root / "data/research_workspace.json"
        original = path.read_bytes()
        (self.root / self.record["results"]).write_text("changed")
        with self.assertRaises(ValueError):
            self.api.write_workspace(self.root)
        self.assertEqual(path.read_bytes(), original)

    def test_bad_registry_shape_returns_validation_failures(self):
        for value in ({"unexpected": []}, [None], ["record"]):
            self.json_file("experiments.json", value)
            self.assertTrue(self.api.validate_publications(self.root))

    def test_cli_writes_deterministically_and_check_detects_stale_output(self):
        command = [sys.executable, str(ROOT / "scripts/build_research_workspace.py"),
                   "--root", str(self.root)]
        missing = subprocess.run(command + ["--check"], capture_output=True, text=True)
        self.assertEqual(missing.returncode, 1, missing.stderr)
        build = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(build.returncode, 0, build.stderr)
        path = self.root / "data/research_workspace.json"
        first = path.read_bytes()
        self.api.write_workspace(self.root)
        self.assertEqual(path.read_bytes(), first)
        self.assertEqual(subprocess.run(command + ["--check"], capture_output=True).returncode, 0)
        self.json_file("corpus.json", {"papers": {"15": {}}})
        self.assertEqual(subprocess.run(command + ["--check"], capture_output=True).returncode, 1)
        self.assertEqual(path.read_bytes(), first)


if __name__ == "__main__":
    unittest.main()
