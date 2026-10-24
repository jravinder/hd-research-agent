"""Offline homepage regressions for source provenance and refresh metadata."""

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import build_site


class SourceFreshnessTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "data").mkdir()
        (self.root / "data/experiments.json").write_text("[]")
        self.output = self.root / "preview.html"
        for name, value in (("ROOT", self.root), ("INDEX_FILE", self.output)):
            context = patch.object(build_site, name, value)
            context.start()
            self.addCleanup(context.stop)
        for name, value in (("load_hypotheses", []), ("published_experiments", [])):
            context = patch.object(build_site, name, return_value=value)
            context.start()
            self.addCleanup(context.stop)
        context = patch.object(build_site.subprocess, "run", return_value=SimpleNamespace(stdout=""))
        context.start()
        self.addCleanup(context.stop)

    def render(self, data):
        build_site.build_page(data)
        return self.output.read_text()

    def test_zero_targets_does_not_borrow_rankings_or_invent_sixteen(self):
        (self.root / "data/target_rankings.json").write_text('{"targets": [{}, {}]}')
        page = self.render({"targets": [], "stats": {"targets_count": 0}})
        self.assertIn("0 Open Targets associations", page)
        self.assertNotIn("16+", page)

    def test_target_count_comes_from_displayed_source_not_stale_stats(self):
        page = self.render({"targets": [{"symbol": "HTT"}], "stats": {"targets_count": 99}})
        self.assertIn("1 Open Targets associations", page)
        self.assertNotIn(">99</div>", page)

    def test_failed_attempt_keeps_last_success_visible(self):
        page = self.render({"last_updated": "2026-09-13T08:00:00Z", "source_status": {
            "papers": {"status": "ok", "last_attempt": "2026-09-13T08:00:00Z", "last_updated": "2026-09-13T08:00:00Z"},
            "targets": {"status": "error", "last_attempt": "2026-09-13T08:00:00Z", "last_updated": "2026-07-01T03:00:00-05:00"},
        }})
        self.assertIn("Refresh failed; cached data", page)
        self.assertIn("Last attempt: September 13, 2026 at 08:00 AM UTC", page)
        self.assertIn("Last successful refresh: July 01, 2026 at 08:00 AM UTC", page)
        self.assertIn("Refresh succeeded", page)
        self.assertNotIn("Auto-refreshed daily", page)
        self.assertNotIn("Daily refresh · running", page)

    def test_legacy_timestamp_is_not_per_source_success(self):
        page = self.render({"last_updated": "2026-07-01T08:00:00"})
        self.assertIn("Snapshot recorded: July 01, 2026 at 08:00 AM (timezone not recorded)", page)
        self.assertEqual(page.count("Source freshness unknown"), 4)
        self.assertNotIn("Last successful refresh: July", page)
        self.assertNotIn("Refreshed recently", page)

    def test_missing_or_invalid_metadata_is_honest_and_escaped(self):
        page = self.render({"last_updated": "<script>alert(1)</script>", "source_status": {
            "targets": {"status": "error", "last_updated": None},
        }})
        self.assertIn("Last successful refresh: Unknown", page)
        self.assertIn("Last attempt: Unknown", page)
        self.assertNotIn("<script>alert(1)</script>", page)

    def test_menu_contract(self):
        page = self.render({})
        self.assertTrue('<script src="shared.js"></script>' in page, 'homepage must load its menu controller')
        self.assertRegex(page, r'<button[^>]*aria-controls="mobile-nav"[^>]*aria-expanded="false"[^>]*aria-label="Open menu"')
        self.assertIn('id="mobile-nav"', page)
        self.assertNotRegex(page, r'<button[^>]*onclick=[^>]*aria-controls="mobile-nav"')
        self.assertRegex(page, r'<a href="index.html#papers"[^>]*>Papers</a>')

    def test_analytics_uses_shared_idempotent_helper(self):
        page = self.render({})
        self.assertIn('<script src="analytics.js"></script>', page)
        self.assertNotIn("googletagmanager.com/gtag/js", page)

    def test_homepage_has_skip_link_target(self):
        page = self.render({})
        self.assertRegex(page, r'<main\b[^>]*\bid="main-content"[^>]*>', 'shared skip link needs a main landmark')
        self.assertEqual(page.count('</main>'), 1)


if __name__ == "__main__":
    unittest.main()
