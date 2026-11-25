"""Offline regressions for mixed timestamps in the daily site's activity panel."""
import json
import os
import sys
import tempfile
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import build_site


class FixedDateTime(datetime):
    @classmethod
    def now(cls, tz=None):
        return cls(2026, 10, 13, 12, tzinfo=tz)


class ActivityTimezoneTests(unittest.TestCase):
    def test_label_does_not_depend_on_build_day(self):
        # Critique #5: a page built on Nov 8 must not say 'today' on Nov 23.
        self.assertEqual(build_site._activity_stamp('2026-09-29T15:06:47'), 'Sep 29, 15:06 UTC')

    def setUp(self):
        clock = patch.object(build_site, 'datetime', FixedDateTime)
        clock.start()
        self.addCleanup(clock.stop)

    def test_equivalent_instants_have_utc_labels(self):
        for value in ('2026-10-13T09:41:00Z', '2026-10-13T09:41:00+00:00',
                      '2026-10-13T15:11:00+05:30', '2026-10-13T02:41:00-07:00',
                      '2026-10-13T09:41:00', datetime(2026, 10, 13, 9, 41),
                      datetime(2026, 10, 13, 9, 41, tzinfo=timezone.utc),
                      datetime(2026, 10, 13, 9, 41, tzinfo=timezone.utc).timestamp()):
            with self.subTest(value=value):
                self.assertEqual(build_site._activity_stamp(value), 'Oct 13, 09:41 UTC')

    def test_offset_crosses_utc_date_boundary(self):
        self.assertEqual(build_site._activity_stamp('2026-10-14T01:00:00+14:00'), 'Oct 13, 11:00 UTC')
        self.assertEqual(build_site._activity_stamp('2026-10-12T01:00:00+14:00'), 'Oct 11, 11:00 UTC')

    def test_legacy_labels_and_invalid_input(self):
        for value, expected in [('2026-10-13', 'Oct 13, 00:00 UTC'),
                                ('2026-10-12T10:00:00', 'Oct 12, 10:00 UTC'),
                                ('2026-10-01', 'Oct 1, 00:00 UTC'),
                                ('2026-09-01', 'Sep 1, 00:00 UTC'),
                                ('<bad>', '&lt;bad&gt;'), (None, 'None')]:
            with self.subTest(value=value):
                self.assertEqual(build_site._activity_stamp(value), expected)

    @unittest.skipUnless(hasattr(time, 'tzset'), 'requires process timezone support')
    def test_epoch_is_independent_of_host_timezone(self):
        previous = os.environ.get('TZ')
        try:
            os.environ['TZ'] = 'America/Los_Angeles'
            time.tzset()
            stamp = datetime(2026, 10, 13, 9, 41, tzinfo=timezone.utc).timestamp()
            self.assertEqual(build_site._activity_stamp(stamp), 'Oct 13, 09:41 UTC')
        finally:
            if previous is None:
                os.environ.pop('TZ', None)
            else:
                os.environ['TZ'] = previous
            time.tzset()

    def test_full_page_with_mixed_activity_sources(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'data').mkdir()
            fixtures = {
                'pipeline_log.json': [{'timestamp': '2026-10-13T09:00:00+00:00', 'results': {'scout': 'ok'}}],
                'preprints.json': {'last_run': '2026-10-13T13:00:00+05:30', 'total_preprints': 1,
                                   'preprints': {'d1': {'title': 'Huntingtin lowering', 'server': 'biorxiv'}}},
                'hypotheses_tracker.json': {'last_run': '2026-10-13T08:00:00', 'hypotheses': []},
            }
            for name, data in fixtures.items():
                (root / 'data' / name).write_text(json.dumps(data))
            output = root / 'index.html'
            with patch.object(build_site, 'ROOT', root), patch.object(build_site, 'INDEX_FILE', output), \
                 patch.object(build_site, 'load_hypotheses', return_value=[]), \
                 patch.object(build_site, 'published_experiments', return_value=[]), \
                 patch.object(build_site.subprocess, 'run', return_value=SimpleNamespace(stdout='')):
                build_site.build_page({'last_updated': '2026-10-13T03:30:00-07:00'})
            page = output.read_text()
            titles = ['Daily data refreshed', 'Full pipeline run', 'Hypothesis refiner reviewed', 'Preprint scout indexed']
            positions = [page.index(title) for title in titles]
            self.assertEqual(positions, sorted(positions))
            for label in ['10:30', '09:00', '08:00', '07:30']:
                self.assertIn(f'Oct 13, {label} UTC', page)
            self.assertNotIn('today at', page)
            self.assertNotIn('yesterday', page)


if __name__ == '__main__':
    unittest.main()
