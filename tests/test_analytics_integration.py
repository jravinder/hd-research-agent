"""Keep every published page on the same privacy-bounded analytics loader."""
import unittest
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class AnalyticsIntegrationTests(unittest.TestCase):
    def test_pages_do_not_initialize_google_analytics_directly(self):
        for page in ROOT.glob('*.html'):
            with self.subTest(page=page.name):
                self.assertFalse('googletagmanager.com/gtag/js' in page.read_text(), page.name)
                self.assertFalse("gtag('config'" in page.read_text(), page.name)

    def test_packager_includes_analytics_loader(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        from public_assets import PUBLIC_ROOT_ASSETS
        self.assertIn("analytics.js", PUBLIC_ROOT_ASSETS)


if __name__ == '__main__':
    unittest.main()
