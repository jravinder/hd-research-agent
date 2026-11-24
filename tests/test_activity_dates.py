"""Publication activity must not change when Git checks reports out again."""

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import build_site


class FixedDateTime(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 9, 12, 12, 0, tzinfo=tz)


class PublicationActivityTests(unittest.TestCase):
    def test_activity_synthesis_rejects_untrusted_link_schemes(self):
        (self.root / "data/preprints.json").write_text(json.dumps({"preprints": [
            {"title": "Preprint", "url": "javascript:alert(1)", "posted_date": "2026-09-12"}]}))
        output = build_site.build_live_activity({"hdbuzz": [
            {"title": "News", "link": "javascript:alert(2)",
             "pub_date": "Sat, 12 Sep 2026 12:00:00 +0000"}]})
        self.assertIn("Preprint", output)
        self.assertIn("News", output)
        self.assertNotIn('href="javascript:', output)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "data").mkdir()
        (self.root / "data/experiments.json").write_text("[]")
        for target, replacement in (
            ("ROOT", self.root),
            ("datetime", FixedDateTime),
        ):
            context = patch.object(build_site, target, replacement)
            context.start()
            self.addCleanup(context.stop)
        context = patch.object(build_site.subprocess, "run", return_value=SimpleNamespace(stdout=""))
        context.start()
        self.addCleanup(context.stop)

    def report(self, number, metadata, published_date=None, status="published"):
        path = self.root / "data" / f"experiment_{number:03d}_report.md"
        path.write_text(f"# Experiment #{number}\n\n{metadata}\n", encoding="utf-8")
        checkout_time = datetime(2026, 9, 12, 11, 52).timestamp()
        os.utime(path, (checkout_time, checkout_time))
        dates = {1: "2026-03-27", 8: "2026-06-29", 10: "2026-07-02", 11: "2026-07-15", 99: "2026-09-12"}
        registry = self.root / "data/experiments.json"
        records = json.loads(registry.read_text())
        records.append({"id": f"EXP-{number:03d}", "number": number, "status": status,
                        "published_date": published_date or dates[number]})
        registry.write_text(json.dumps(records))
        return path

    def test_checkout_time_cannot_make_old_report_look_published_today(self):
        self.report(11, "**Date:** July 15, 2026")
        output = build_site.build_live_activity({})
        self.assertIn("Experiment #011 published", output)
        self.assertIn("Jul 15", output)
        self.assertNotIn("today at", output)

    def test_latest_three_reports_are_chosen_by_publication_date(self):
        dates = {1: "March 27, 2026", 8: "June 29, 2026", 10: "July 02, 2026", 11: "July 15, 2026"}
        for number, date in dates.items():
            path = self.report(number, f"**Date:** {date}")
            os.utime(path, (number, number))
        old = self.root / "data" / "experiment_001_report.md"
        os.utime(old, (2_000_000_000, 2_000_000_000))
        output = build_site.build_live_activity({})
        self.assertNotIn("Experiment #001 published", output)
        self.assertLess(output.index("#011 published"), output.index("#010 published"))
        self.assertLess(output.index("#010 published"), output.index("#008 published"))

    def test_draft_report_is_not_counted_or_announced_as_published(self):
        self.report(99, "No publication date recorded.", status="draft")
        output = build_site.build_live_activity({})
        self.assertNotIn("Experiment #099 published", output)
        self.assertIn("Experiments shipped", output)
        self.assertIn("0</span>", output)

    def test_unregistered_report_cannot_invent_a_publication(self):
        (self.root / "data/experiment_099_report.md").write_text("**Date:** September 12, 2026")
        self.assertNotIn("Experiment #099 published", build_site.build_live_activity({}))

    def test_variants_count_as_one_experiment_but_keep_separate_catalog_records(self):
        self.report(1, "**Date:** March 27, 2026")
        path = self.root / "data/experiments.json"
        records = json.loads(path.read_text())
        records.append(dict(records[0], id="EXP-001-ALT"))
        path.write_text(json.dumps(records))
        output = build_site.build_live_activity({})
        self.assertEqual(output.count("Experiment #001 published"), 1)
        self.assertIn("1</span>", output)

    def test_legacy_inline_date_is_used(self):
        self.report(1, "*HD Research Hub - Experiment #1 | March 27, 2026*")
        output = build_site.build_live_activity({})
        self.assertIn("Mar 27", output)
        self.assertNotIn("today at", output)

    def test_data_refresh_fallback_uses_recorded_update_time(self):
        (self.root / "data" / "data.json").write_text("{}", encoding="utf-8")
        output = build_site.build_live_activity({"last_updated": "2026-07-02T08:00:00"})
        self.assertIn("Daily data refreshed", output)
        self.assertIn("Jul 2", output)
        self.assertNotIn("today at", output)

    def test_data_refresh_without_timestamp_does_not_invent_activity(self):
        (self.root / "data" / "data.json").write_text("{}", encoding="utf-8")
        output = build_site.build_live_activity({})
        self.assertNotIn("cloud_sync", output)


if __name__ == "__main__":
    unittest.main()
