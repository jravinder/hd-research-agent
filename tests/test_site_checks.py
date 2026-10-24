"""Offline release-check regressions. Run with python3 tests/test_site_checks.py."""

import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest import mock
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_site_links as checks
import prepare_vercel_static as prepare

REVISION = "a" * 40
OLD_REVISION = "b" * 40
RUNTIME_DATA_FIXTURES = {
    "/data/data.json": {"stats": {}},
    "/data/knowledge_base.json": {"stats": {}, "chunks": []},
    "/data/hypotheses_tracker.json": {"hypotheses": []},
    "/data/clinical_validation.json": {"results": {}},
    "/data/research_workspace.json": {"schema_version": 1, "stats": {}, "publications": []},
}


class SiteChecksTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for route in checks.CRITICAL_PAGE_PATHS:
            path = checks.route_to_repo_path(self.root, route)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("<!doctype html><title>Research</title>")
        self.write("experiment-11.html", '<link href="shared.css"><img src="media/figure.png">')
        self.write("shared.css", "body { color: black; }")
        self.write("docs/METHODOLOGY_LIMITATIONS.md", "# Methodology\nUncalibrated model output.\n")
        self.write("media/figure.png", "test image")
        for route, payload in RUNTIME_DATA_FIXTURES.items():
            self.write(route.lstrip("/"), json.dumps(payload))
        self.write("data/experiments.json", "[]")
        self.write("data/corpus.json", '{"papers": {}}')
        self.write("data/research_workspace.json", prepare.workspace_bytes(prepare.build_workspace(self.root)).decode())
        for route in checks.CRITICAL_API_PATHS:
            self.write(route.lstrip("/") + ".py", "# API fixture")
        self.missing = set()
        self.posts = []
        self.post_status = 400
        self.post_body = b'{"error":"No input provided"}'
        self.post_content_type = "application/json"
        self.revisions = [REVISION]
        self.version_requests = 0
        self.version_urls = []
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def respond(self, status, content=b"", content_type="text/plain"):
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.end_headers()
                try:
                    self.wfile.write(content)
                except (BrokenPipeError, ConnectionResetError):
                    # Status-only probes can close before large JSON bodies finish.
                    pass

            def do_GET(self):
                path = urlsplit(self.path).path
                if path in owner.missing:
                    self.respond(404)
                elif path == "/version.json":
                    owner.version_requests += 1
                    owner.version_urls.append(self.path)
                    revision = owner.revisions[0]
                    if len(owner.revisions) > 1:
                        owner.revisions.pop(0)
                    self.respond(200, json.dumps({"revision": revision}).encode(), "application/json")
                else:
                    target = checks.route_to_repo_path(owner.root, path)
                    self.respond(200, target.read_bytes()) if target.is_file() else self.respond(404)

            def do_OPTIONS(self):
                self.respond(204)

            def do_POST(self):
                body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
                owner.posts.append((self.path, body, self.headers.get("Content-Type")))
                self.respond(owner.post_status, owner.post_body, owner.post_content_type)

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.addCleanup(self.stop_server)
        self.url = "http://127.0.0.1:%d" % self.server.server_port

    def stop_server(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def write(self, name, content):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)

    def run_check(self, **overrides):
        args = dict(local=self.root, base_url=self.url, paths=None, api_paths=None,
                    retries=1, retry_delay=0, timeout=2, skip_api=False,
                    source_root=self.root, expected_revision=REVISION)
        args.update(overrides)
        output = io.StringIO()
        with mock.patch.object(checks, "parse_args", return_value=argparse.Namespace(**args)):
            with contextlib.redirect_stdout(output):
                result = checks.main()
        return result, output.getvalue()

    def test_current_fixture_passes(self):
        result, output = self.run_check()
        self.assertEqual(result, 0, output)

    def test_discovers_unlinked_experiment_11(self):
        self.missing.add("/experiment-11.html")
        result, output = self.run_check()
        self.assertEqual(result, 1, output)
        self.assertIn("experiment-11.html", output)

    def test_checks_linked_assets(self):
        for path in ("/shared.css", "/media/figure.png"):
            with self.subTest(path=path):
                self.missing = {path}
                result, output = self.run_check()
                self.assertEqual(result, 1, output)
                self.assertIn(path, output)

    def test_missing_runtime_json_fails_source_validation(self):
        for route, payload in RUNTIME_DATA_FIXTURES.items():
            with self.subTest(route=route):
                path = self.root / route.lstrip("/")
                path.unlink()
                try:
                    result, output = self.run_check(base_url=None)
                    self.assertEqual(result, 1, output)
                    self.assertIn("published file missing: " + route, output)
                finally:
                    path.write_text(json.dumps(payload))

    def test_missing_runtime_json_fails_public_validation(self):
        self.build_public()
        for route, payload in RUNTIME_DATA_FIXTURES.items():
            with self.subTest(route=route):
                path = self.root / "public" / route.lstrip("/")
                path.unlink()
                try:
                    result, output = self.run_check(
                        local=self.root / "public", skip_api=True, base_url=None,
                    )
                    self.assertEqual(result, 1, output)
                    self.assertIn("published file missing: " + route, output)
                finally:
                    path.write_text(json.dumps(payload))

    def test_missing_runtime_json_fails_remote_validation(self):
        for route in RUNTIME_DATA_FIXTURES:
            with self.subTest(route=route):
                self.missing = {route}
                result, output = self.run_check(local=None)
                self.assertEqual(result, 1, output)
                self.assertIn("GET " + self.url + route + " returned 404", output)

    def test_same_origin_absolute_and_protocol_relative_links(self):
        for url in (self.url + "/missing.png", "//" + urlsplit(self.url).netloc + "/missing.png",
                    "https://hdresearch.xyz/missing.png",
                    "https://hd-research-agent.vercel.app/missing.png"):
            with self.subTest(url=url):
                self.write("experiment-11.html", '<img src="%s">' % url)
                result, output = self.run_check()
                self.assertEqual(result, 1, output)
                self.assertIn("missing.png", output)

    def test_external_assets_are_not_fetched(self):
        self.write("experiment-11.html", '<img src="https://example.invalid/external.png">')
        result, output = self.run_check()
        self.assertEqual(result, 0, output)

    def test_css_dependency_is_checked(self):
        self.write("shared.css", 'body { background: url("media/missing.png"); }')
        result, output = self.run_check()
        self.assertEqual(result, 1, output)
        self.assertIn("media/missing.png", output)

    def test_skip_api_applies_to_links_and_remote_probes(self):
        self.write("index.html", '<form action="/api/chat"></form>')
        result, output = self.run_check(skip_api=True)
        self.assertEqual(result, 0, output)
        self.assertFalse(self.posts)

    def test_broken_post_is_not_hidden_by_options(self):
        self.post_status = 500
        result, output = self.run_check()
        self.assertEqual(result, 1, output)
        self.assertIn("POST", output)
        self.assertIn("500", output)

    def test_post_only_sends_empty_json(self):
        result, output = self.run_check()
        self.assertEqual(result, 0, output)
        self.assertEqual({p[0] for p in self.posts}, set(checks.CRITICAL_API_PATHS))
        for _, body, content_type in self.posts:
            self.assertEqual(json.loads(body), {})
            self.assertEqual(content_type, "application/json")

    def test_generic_or_malformed_400_is_not_healthy(self):
        responses = [
            ("text/html", b"<h1>Bad request</h1>"),
            ("text/html", b'{"error":"WAF rejection"}'),
            ("application/json", b"not json"),
            ("application/json", b"{}"),
            ("application/json", b'{"error":""}'),
            ("application/json", b'{"error":"   "}'),
            ("application/json", b'{"error":null}'),
            ("application/json", b'{"error":123}'),
            ("application/json", b"[]"),
        ]
        for content_type, body in responses:
            with self.subTest(content_type=content_type, body=body):
                self.post_content_type, self.post_body = content_type, body
                result, output = self.run_check()
                self.assertEqual(result, 1, output)
                self.assertIn("POST", output)

    def test_stale_revision_fails(self):
        self.revisions = [OLD_REVISION]
        result, output = self.run_check()
        self.assertEqual(result, 1, output)
        self.assertIn("revision", output)
        self.assertFalse(self.posts, "Do not probe an older deployment")

    def test_missing_revision_fails_closed(self):
        self.missing.add("/version.json")
        result, output = self.run_check()
        self.assertEqual(result, 1, output)
        self.assertIn("version.json", output)

    def test_waits_for_expected_revision(self):
        self.revisions = [OLD_REVISION, REVISION]
        result, output = self.run_check(retries=2)
        self.assertEqual(result, 0, output)
        self.assertGreaterEqual(self.version_requests, 2)

    def test_revision_polling_is_bounded(self):
        self.revisions = [OLD_REVISION]
        result, output = self.run_check(retries=2)
        self.assertEqual(result, 1, output)
        self.assertEqual(self.version_requests, 2)

    def test_revision_change_during_probes_fails(self):
        self.revisions = [REVISION, OLD_REVISION]
        result, output = self.run_check()
        self.assertEqual(result, 1, output)
        self.assertIn("revision", output)

    def test_revision_requests_use_distinct_cache_busting_urls(self):
        result, output = self.run_check()
        self.assertEqual(result, 0, output)
        self.assertEqual(len(self.version_urls), 2)
        self.assertEqual(len(set(self.version_urls)), 2)

    def build_public(self):
        with mock.patch.object(prepare, "ROOT", self.root), \
             mock.patch.object(prepare, "PUBLIC", self.root / "public"), \
             mock.patch.object(prepare, "_regenerate_seo"), \
             mock.patch.dict(os.environ, {"VERCEL_GIT_COMMIT_SHA": REVISION}):
            prepare.main()

    def test_build_includes_revision(self):
        self.build_public()
        artifact = self.root / "public/version.json"
        self.assertTrue(artifact.is_file(), "Build must emit version.json")
        self.assertEqual(json.loads(artifact.read_text())["revision"], REVISION)

    def test_build_rejects_stale_workspace_before_overwriting_output(self):
        self.write("public/sentinel.txt", "prior output")
        self.write("data/research_workspace.json", '{}')
        with self.assertRaisesRegex(SystemExit, "workspace is stale"):
            self.build_public()
        self.assertEqual((self.root / "public/sentinel.txt").read_text(), "prior output")

    def test_build_rejects_unregistered_report(self):
        self.write("data/experiment_099_report.md", "# Unreviewed experiment")
        with self.assertRaisesRegex(SystemExit, "unregistered"):
            self.build_public()

    def test_build_uses_git_head_without_vercel_environment(self):
        with mock.patch.dict(os.environ, {"VERCEL_GIT_COMMIT_SHA": ""}), \
             mock.patch.object(prepare, "ROOT", self.root), \
             mock.patch.object(prepare, "PUBLIC", self.root / "public"), \
             mock.patch.object(prepare, "_regenerate_seo"), \
             mock.patch("subprocess.check_output", return_value=REVISION + "\n"):
            prepare.main()
        artifact = self.root / "public/version.json"
        self.assertTrue(artifact.is_file(), "Local builds must also emit version.json")
        self.assertEqual(json.loads(artifact.read_text())["revision"], REVISION)

    def test_build_rejects_asset_omitted_by_packaging(self):
        self.write("index.html", '<script src="additional.js"></script>')
        self.write("additional.js", "console.log('fixture');")
        self.assertEqual(checks.check_local(self.root), [])
        with self.assertRaises(SystemExit):
            self.build_public()

    def test_build_publishes_linked_methodology_document(self):
        self.write("experiment-9.html", '<a href="docs/METHODOLOGY_LIMITATIONS.md">Methodology</a>')
        self.build_public()
        self.assertEqual(
            (self.root / "public/docs/METHODOLOGY_LIMITATIONS.md").read_bytes(),
            (self.root / "docs/METHODOLOGY_LIMITATIONS.md").read_bytes(),
        )

    def test_build_from_vercel_upload_filtered_context(self):
        self.write("experiment-9.html", '<a href="docs/METHODOLOGY_LIMITATIONS.md">Methodology</a>')
        excluded = ("docs/private.md", "docs/evidence/screenshot.png",
                    "docs/nested/METHODOLOGY_LIMITATIONS.md", "public/old.html")
        for name in excluded:
            self.write(name, "Must not be uploaded")
        self.write(".gitignore", (ROOT / ".vercelignore").read_text())
        files = [path.relative_to(self.root).as_posix()
                 for path in self.root.rglob("*") if path.is_file()]
        env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
        subprocess.run(["git", "init", "-q", str(self.root)], check=True, env=env,
                       capture_output=True)
        result = subprocess.run(
            ["git", "-c", f"core.excludesFile={os.devnull}", "check-ignore",
             "--no-index", "--stdin", "-z"], cwd=self.root, env=env,
            input="\0".join(files) + "\0", text=True, capture_output=True,
        )
        self.assertIn(result.returncode, (0, 1), result.stderr)
        ignored = set(result.stdout.rstrip("\0").split("\0")) if result.stdout else set()
        self.assertTrue(set(excluded) <= ignored, "Unrelated docs and prior output stay excluded")
        expected = (self.root / "docs/METHODOLOGY_LIMITATIONS.md").read_bytes()
        with tempfile.TemporaryDirectory() as upload:
            uploaded = Path(upload)
            for name in files:
                if name not in ignored:
                    destination = uploaded / name
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(self.root / name, destination)
            with mock.patch.object(self, "root", uploaded):
                self.build_public()
            self.assertEqual((uploaded / "public/docs/METHODOLOGY_LIMITATIONS.md").read_bytes(), expected)
            self.assertEqual(checks.check_local(uploaded / "public", skip_api=True, source_root=uploaded), [])
            for name in excluded:
                self.assertFalse((uploaded / name).exists(), name)

    def test_public_validation_detects_omitted_unlinked_html(self):
        self.build_public()
        (self.root / "public/experiment-11.html").unlink()
        result, output = self.run_check(local=self.root / "public", skip_api=True, base_url=None)
        self.assertEqual(result, 1, output)
        self.assertIn("experiment-11.html", output)

    def test_current_repository_build_and_local_checks_pass(self):
        for path in ROOT.glob("*.html"):
            shutil.copy2(path, self.root / path.name)
        for name in ("shared.css", "shared.js", "analytics.js", "research-workspace.css", "research-workspace.js", "home-workspace.css", "home-workspace.js", "experiment-design.css", "favicon.svg", "og-image.svg"):
            shutil.copy2(ROOT / name, self.root / name)
        for name in ("data", "media"):
            shutil.copytree(ROOT / name, self.root / name, dirs_exist_ok=True)
        self.build_public()
        result, output = self.run_check(local=self.root / "public", skip_api=True, base_url=None)
        self.assertEqual(result, 0, output)
        result, output = self.run_check()
        self.assertEqual(result, 0, output)

        index = self.root / "index.html"
        index.write_text(index.read_text().replace("research.html?experiment=EXP-001", "experiment-1.html"))
        with self.assertRaisesRegex(SystemExit, "homepage experiment catalog is stale"):
            self.build_public()

        registry = json.loads((self.root / "data/experiments.json").read_text())
        for publication in registry:
            publication["status"] = "draft"
        self.write("data/experiments.json", json.dumps(registry))
        self.write("data/research_workspace.json", prepare.workspace_bytes(prepare.build_workspace(self.root)).decode())
        with self.assertRaisesRegex(SystemExit, "homepage experiment catalog is stale"):
            self.build_public()

    def test_remote_cli_discovers_pages_and_requires_revision(self):
        self.missing.add("/experiment-11.html")
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts/check_site_links.py"),
             "--base-url", self.url, "--source-root", str(self.root),
             "--expected-revision", REVISION, "--timeout", "2"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("experiment-11.html", result.stdout)


class ReleaseGateTest(unittest.TestCase):
    def setUp(self):
        self.run = {"id": 42, "display_title": "Tests daily-123-1", "head_sha": REVISION,
                    "event": "workflow_dispatch", "status": "completed", "conclusion": "success"}
        self.runs = [self.run]
        self.jobs = [{"name": "test", "head_sha": REVISION,
                      "status": "completed", "conclusion": "success"}]
        self.status = {"sha": REVISION, "total_count": 1,
                       "statuses": [{"context": "Vercel", "state": "success"}]}

    def api_response(self, command, **kwargs):
        endpoint = command[-1]
        if "/jobs" in endpoint:
            return json.dumps({"jobs": self.jobs})
        if "/runs?" in endpoint:
            return json.dumps({"workflow_runs": self.runs})
        if endpoint.endswith("/status"):
            return json.dumps(self.status)
        raise AssertionError("Unexpected API endpoint: " + endpoint)

    def check(self, retries=1):
        from wait_for_release_checks import wait_for_checks
        with mock.patch("subprocess.check_output", side_effect=self.api_response):
            wait_for_checks("owner/repo", REVISION, "daily-123-1", retries, 0)

    def test_exact_successful_dispatch_and_vercel_pass(self):
        self.check()

    def test_no_dispatched_run_fails_closed(self):
        self.runs = []
        with self.assertRaisesRegex(RuntimeError, "unavailable|Timed out"):
            self.check()

    def test_wrong_head_cannot_authorize_merge(self):
        self.run["head_sha"] = OLD_REVISION
        with self.assertRaises(RuntimeError):
            self.check()

    def test_old_dispatch_cannot_authorize_merge(self):
        self.run["display_title"] = "Tests daily-123-0"
        with self.assertRaises(RuntimeError):
            self.check()

    def test_approval_gated_pr_run_does_not_block_explicit_dispatch(self):
        self.runs.append(dict(self.run, id=99, event="pull_request", status="waiting",
                              conclusion=None))
        self.check()

    def test_failed_cancelled_or_skipped_dispatch_fails(self):
        for conclusion in ("failure", "cancelled", "skipped", "neutral", None):
            with self.subTest(conclusion=conclusion):
                self.run["conclusion"] = conclusion
                with self.assertRaises(RuntimeError):
                    self.check()

    def test_missing_or_skipped_test_job_fails(self):
        for jobs in ([], [dict(self.jobs[0], conclusion="skipped")]):
            with self.subTest(jobs=jobs):
                self.jobs = jobs
                with self.assertRaises(RuntimeError):
                    self.check()

    def test_missing_failed_or_pending_vercel_fails(self):
        for statuses in ([], [{"context": "Vercel", "state": "failure"}],
                         [{"context": "Vercel", "state": "pending"}],
                         [{"context": "Other", "state": "success"}]):
            with self.subTest(statuses=statuses):
                self.status["statuses"] = statuses
                self.status["total_count"] = len(statuses)
                with self.assertRaises(RuntimeError):
                    self.check()

    def test_vercel_status_for_wrong_head_fails(self):
        self.status["sha"] = OLD_REVISION
        with self.assertRaises(RuntimeError):
            self.check()

    def test_permissions_error_fails_closed(self):
        from wait_for_release_checks import wait_for_checks
        with mock.patch("subprocess.check_output", side_effect=subprocess.CalledProcessError(1, "gh")):
            with self.assertRaises(RuntimeError):
                wait_for_checks("owner/repo", REVISION, "daily-123-1", 1, 0)

    def test_pending_polling_is_bounded(self):
        from wait_for_release_checks import wait_for_checks
        self.runs = []
        with mock.patch("subprocess.check_output", side_effect=self.api_response) as request:
            with self.assertRaises(RuntimeError):
                wait_for_checks("owner/repo", REVISION, "daily-123-1", 2, 0)
        self.assertEqual(request.call_count, 2)


if __name__ == "__main__":
    unittest.main()
