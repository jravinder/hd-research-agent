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


if __name__ == "__main__":
    unittest.main()
