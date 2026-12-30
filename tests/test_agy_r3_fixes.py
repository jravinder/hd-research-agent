"""agy critique round 3 regressions. Run: python3 tests/test_agy_r3_fixes.py."""
import contextlib
import io
import re
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import build_site  # noqa: E402


class DashboardScriptTests(unittest.TestCase):
    def test_every_element_a_page_script_writes_exists_or_is_guarded(self):
        # agy r3 #2: a missing #hero-kb-stats threw, and .catch showed "Unavailable".
        # The dashboard was retired on 2026-12-28, so this now checks every page
        # that still writes into its own elements.
        for page in sorted(ROOT.glob("*.html")):
            html = page.read_text()
            defined = set(re.findall(r'id="([^"]+)"', html))
            unguarded = [i for i in re.findall(r"getElementById\('([^']+)'\)\.textContent", html)
                         if i not in defined]
            self.assertEqual(unguarded, [], f"{page.name} writes to elements it does not define")

    def test_the_dashboard_is_retired_and_points_at_the_home_page(self):
        html = (ROOT / "dashboard.html").read_text()
        self.assertIn("url=index.html", html)
        self.assertIn("retired", html)
        self.assertIn("not medical advice", html)


class DailyCatalogJobTests(unittest.TestCase):
    def test_failed_job_is_reported_and_status_files_are_logged(self):
        # agy r3 #4: exit codes were ignored and the status files were dropped.
        codes = iter([0, 0, 3, 0])  # scout, refiner, experiment runner, HDinHD probe
        out = io.StringIO()
        with patch.object(build_site.subprocess, "run",
                          side_effect=lambda *a, **k: SimpleNamespace(returncode=next(codes))), \
                contextlib.redirect_stdout(out):
            self.assertEqual(build_site.run_daily_catalog_jobs(), 0)
        log = out.getvalue()
        self.assertIn("::warning::Daily catalog job exited 3:", log)
        self.assertIn("experiment_runner.py", log)
        self.assertEqual(log.count("::warning::"), 1)
        if (ROOT / "data/pipeline_component_status.json").exists():
            self.assertIn("pipeline_component_status.json:", log)


if __name__ == "__main__":
    unittest.main()
