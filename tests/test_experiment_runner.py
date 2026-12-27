"""Runner portability checks use fixtures, never real model-generated findings."""

import importlib.util
import json
import os
import tempfile
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

SCRIPT = Path(__file__).resolve().parents[1] / "src/run_experiment.py"


def load_runner(env=None):
    # The runner imports its sibling data_store, so src/ has to be importable.
    if str(SCRIPT.parent) not in sys.path:
        sys.path.insert(0, str(SCRIPT.parent))
    spec = importlib.util.spec_from_file_location("experiment_runner_test", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(os.environ, env or {}, clear=True):
        spec.loader.exec_module(module)
    return module


class ExperimentRunnerTests(unittest.TestCase):
    def setUp(self):
        self.runner = load_runner()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.papers = self.root / "papers.json"
        self.papers.write_text(json.dumps([{"pmid": "123", "title": "Fixture paper",
            "abstract": "Synthetic test input", "journal": "Fixture", "date": "2026"}]))

    def test_defaults_are_local_and_historical_model_is_explicit(self):
        self.assertEqual(self.runner.OLLAMA_BASE, "http://localhost:11434")
        self.assertEqual(self.runner.MODEL, "llama3.1:8b")

    def test_environment_overrides_endpoint_and_model(self):
        runner = load_runner({"OLLAMA_BASE_URL": "http://127.0.0.1:9999/", "HD_AGENT_MODEL": "fixture:test"})
        self.assertEqual(runner.OLLAMA_BASE, "http://127.0.0.1:9999")
        self.assertEqual(runner.MODEL, "fixture:test")

    def test_preflight_checks_installed_model_without_inference(self):
        response = Mock()
        response.json.return_value = {"models": [{"name": "llama3.1:8b"}]}
        with patch.object(self.runner.requests, "get", return_value=response) as get, \
                patch.object(self.runner.requests, "post") as post:
            self.runner.preflight()
        get.assert_called_once_with("http://localhost:11434/api/tags", timeout=10)
        post.assert_not_called()

    def test_preflight_rejects_missing_model(self):
        response = Mock()
        response.json.return_value = {"models": []}
        with patch.object(self.runner.requests, "get", return_value=response):
            with self.assertRaisesRegex(RuntimeError, "llama3.1:8b"):
                self.runner.preflight()

    def test_new_run_is_separate_and_reports_configured_model(self):
        archive = self.root / "data"
        archive.mkdir()
        original = archive / "experiment_001_results.json"
        original.write_text("archived results")
        analysis = {"finding": "Fixture finding", "targets": [], "compounds": [], "relevance": "low"}
        with patch.object(self.runner, "ROOT", self.root), patch.object(self.runner, "DATA_DIR", archive), \
                patch.object(self.runner, "MODEL", "fixture:test"), \
                patch.object(self.runner, "analyze_paper", return_value=analysis), \
                patch.object(self.runner, "generate_hypotheses", return_value=[]), \
                patch.object(self.runner.time, "sleep"):
            self.runner.run(papers_file=self.papers, limit=1)
        output = next((archive / "runs").iterdir())
        self.assertEqual(original.read_text(), "archived results")
        result = json.loads((output / "experiment_001_results.json").read_text())
        self.assertEqual(result["model"], "fixture:test")
        report = (output / "experiment_001_report.md").read_text()
        self.assertIn("fixture:test", report)
        self.assertNotIn("NVIDIA Jetson", report)

    def test_existing_output_directory_is_never_overwritten(self):
        with patch.object(self.runner, "analyze_paper") as analyze:
            with self.assertRaises(FileExistsError):
                self.runner.run(papers_file=self.papers, output_dir=self.root)
        analyze.assert_not_called()

    def test_invalid_paper_fails_before_output_or_inference(self):
        self.papers.write_text(json.dumps([{"title": "Incomplete", "abstract": "Fixture"}]))
        output = self.root / "invalid"
        with patch.object(self.runner, "analyze_paper") as analyze:
            with self.assertRaises(ValueError):
                self.runner.run(papers_file=self.papers, output_dir=output)
        self.assertFalse(output.exists())
        analyze.assert_not_called()

    def test_blank_findings_are_recorded_as_failures(self):
        paper = json.loads(self.papers.read_text())[0]
        with patch.object(self.runner, "ask_json", return_value={"finding": "   "}):
            self.assertIn("error", self.runner.analyze_paper(paper))

    def test_empty_saved_abstract_is_reported_without_inference(self):
        paper = json.loads(self.papers.read_text())[0]
        paper["abstract"] = ""
        with patch.object(self.runner, "ask_json") as inference:
            self.assertIn("error", self.runner.analyze_paper(paper))
        inference.assert_not_called()

    def test_invalid_hypothesis_fields_are_recorded_as_failures(self):
        with patch.object(self.runner, "ask_json", return_value=[{"drug": "fixture", "rationale": None}]):
            self.assertIn("error", self.runner.generate_hypotheses("Fixture finding")[0])

    def test_failed_analysis_has_failure_status_and_skips_hypotheses(self):
        output = self.root / "failed-run"
        with patch.object(self.runner, "analyze_paper", return_value={"error": "fixture failure"}), \
                patch.object(self.runner, "generate_hypotheses") as hypotheses, \
                patch.object(self.runner.time, "sleep"):
            status = self.runner.run(papers_file=self.papers, output_dir=output)
        self.assertEqual(status, 1)
        hypotheses.assert_not_called()
        result = json.loads((output / "experiment_001_results.json").read_text())
        self.assertEqual(result["run_status"], "failed_or_partial")

    def test_real_cli_against_local_test_server(self):
        calls = []
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass
            def reply(self, body):
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(body).encode())
            def do_GET(self):
                self.reply({"models": [{"name": "fixture:test"}]})
            def do_POST(self):
                payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                calls.append(payload)
                result = {"finding": "Synthetic fixture", "targets": [], "compounds": []} if len(calls) == 1 else []
                self.reply({"message": {"content": json.dumps(result)}})
        server = HTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            env = {**os.environ, "OLLAMA_BASE_URL": f"http://127.0.0.1:{server.server_port}",
                   "HD_AGENT_MODEL": "fixture:test", "NO_PROXY": "127.0.0.1"}
            check = subprocess.run([sys.executable, str(SCRIPT), "--check"], env=env,
                                   capture_output=True, text=True, timeout=20)
            self.assertEqual(check.returncode, 0, check.stderr)
            self.assertEqual(calls, [])
            output = self.root / "cli-run"
            result = subprocess.run([sys.executable, str(SCRIPT), "--input", str(self.papers),
                "--limit", "1", "--output-dir", str(output)], env=env,
                capture_output=True, text=True, timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(len(calls), 2)
            self.assertTrue(all(call["model"] == "fixture:test" for call in calls))
            self.assertTrue((output / "experiment_001_report.md").exists())
        finally:
            server.shutdown()
            thread.join()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
