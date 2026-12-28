"""A scheduled refresh must not move a published drug score."""
import os, subprocess, sys, unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]


class SkipRescoreTests(unittest.TestCase):
    def test_the_daily_script_asks_for_no_rescoring(self):
        script = (ROOT / "scripts" / "mac_daily_refresh.sh").read_text()
        self.assertIn("export HD_SKIP_RESCORE=1", script)
        # It has to be set before the step that would rescore.
        self.assertLess(script.index("export HD_SKIP_RESCORE=1"),
                        script.index("src/build_site.py --no-deploy --refresh-data"))

    def test_the_refiner_is_not_launched_when_rescoring_is_skipped(self):
        code = (
            "import os, sys, types; sys.path.insert(0, %r);"
            "os.environ['HD_SKIP_RESCORE'] = '1';"
            "import build_site;"
            "calls = [];"
            "build_site.subprocess.run = lambda args, **kw: calls.append(args) or "
            "types.SimpleNamespace(returncode=0);"
            "build_site.run_daily_catalog_jobs();"
            "print(any('hypothesis_refiner.py' in ' '.join(map(str, c)) for c in calls))"
        ) % str(ROOT / "src")
        out = subprocess.run([sys.executable, "-c", code], cwd=str(ROOT),
                             capture_output=True, text=True)
        self.assertEqual(out.stdout.strip().splitlines()[-1], "False", out.stderr[-800:])

    def test_the_refiner_still_runs_without_the_switch(self):
        code = (
            "import os, sys, types; sys.path.insert(0, %r);"
            "os.environ.pop('HD_SKIP_RESCORE', None);"
            "import build_site;"
            "calls = [];"
            "build_site.subprocess.run = lambda args, **kw: calls.append(args) or "
            "types.SimpleNamespace(returncode=0);"
            "build_site.run_daily_catalog_jobs();"
            "print(any('hypothesis_refiner.py' in ' '.join(map(str, c)) for c in calls))"
        ) % str(ROOT / "src")
        out = subprocess.run([sys.executable, "-c", code], cwd=str(ROOT),
                             capture_output=True, text=True)
        self.assertEqual(out.stdout.strip().splitlines()[-1], "True", out.stderr[-800:])


class LocalOnlyTests(unittest.TestCase):
    """The fetch jobs run on Ravinder's own machines and the local model is the
    floor: free public data sources, GitHub and Vercel, and nothing hosted that
    was not deliberately switched on.

    Since the frontier tier landed there is one deliberate exception: with an
    ANTHROPIC_API_KEY present, paper triage and the published hypothesis
    reasoning go to Claude. That is key-gated, so a machine without a key still
    runs entirely on its own model at no cost. These tests pin both halves:
    the hosted *fallback* backend is still refused, and the frontier tier is
    still reachable only through a key."""

    script = (ROOT / "scripts" / "mac_daily_refresh.sh").read_text()

    def test_a_hosted_fallback_backend_stops_the_run(self):
        self.assertIn("the fallback backend for a scheduled refresh is the local model",
                      self.script)
        self.assertIn('case "$HD_LLM_BACKEND" in', self.script)

    def test_the_frontier_tier_is_reached_only_through_a_key(self):
        self.assertIn('if [ -n "${ANTHROPIC_API_KEY:-}" ]; then', self.script)
        self.assertIn("every model step runs on the local model at no cost", self.script)

    def test_the_run_reports_what_it_spent(self):
        self.assertIn("HD_MODEL_USAGE_LOG=", self.script)
        self.assertIn("src/model_router.py --report", self.script)
        self.assertIn("data/model_usage.json", self.script)

    def test_a_keyless_router_never_reaches_a_hosted_backend(self):
        code = (
            "import os, sys; sys.path.insert(0, %r);"
            "[os.environ.pop(k, None) for k in "
            "('ANTHROPIC_API_KEY','GEMINI_API_KEY','GOOGLE_API_KEY','HD_MODEL_TIERS')];"
            "os.environ['HD_LLM_BACKEND'] = 'ollama';"
            "import model_router as m;"
            "print(sorted({c.backend for t in ('triage','synthesis','judge') "
            "for c in m.chain(t)}))"
        ) % str(ROOT / "src")
        out = subprocess.run([sys.executable, "-c", code], cwd=str(ROOT),
                             capture_output=True, text=True)
        self.assertEqual(out.stdout.strip().splitlines()[-1], "['ollama']",
                         out.stderr[-800:])

    def test_the_model_is_never_sent_to_another_machine(self):
        # Ravinder asked for no model work on the Jetson, so the script must not
        # point a model call anywhere but this Mac's own Ollama.
        self.assertNotIn("HD_JETSON_OLLAMA", self.script)
        self.assertNotIn("100.117.118.119", self.script)
        self.assertNotIn("192.168.4.124", self.script)
        self.assertEqual(self.script.count("export OLLAMA_BASE_URL="), 1)

    def test_no_pipeline_module_calls_a_hosted_ai_service(self):
        hosted = ("generativelanguage", "api.openai.com", "api.anthropic.com",
                  "UPSTASH_VECTOR", "SARVAM")
        offenders = []
        for path in sorted((ROOT / "src").rglob("*.py")) + sorted((ROOT / "scripts").glob("*.py")):
            # src/llm.py holds the hosted backend the live chat uses, and the
            # rest are the chat's own helpers (its vector search and translation).
            # A fetch or analysis job imports none of them.
            if path.name in {"llm.py", "vector_upstash.py", "sarvam_translate.py",
                             "cloud_run_server.py", "chat_tools.py"}:
                continue
            text = path.read_text(errors="ignore")
            if any(term in text for term in hosted):
                offenders.append(str(path.relative_to(ROOT)))
        self.assertEqual(offenders, [])


if __name__ == "__main__":
    unittest.main()
