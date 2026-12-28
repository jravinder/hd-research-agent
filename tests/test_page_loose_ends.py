"""Guards for the faults found in the 2026-12-28 page-by-page audit."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "src"), str(ROOT / "scripts")]

import build_hypotheses  # noqa: E402
import build_site  # noqa: E402
from public_assets import PUBLIC_HTML_FILES  # noqa: E402


class LooseEnds(unittest.TestCase):
    def test_compound_codes_and_dois_are_not_pubmed_ids(self):
        find = build_hypotheses.PMID_RE.findall
        for text in ("RGT-0474060", "PF-06409577", "CHDI-00340246", "10.64898/2026.06.16.26354747"):
            self.assertEqual(find(text), [], text)
        self.assertEqual(find("PMID 42322611, 42950817; PMID-12881722-ZUCCATO"),
                         ["42322611", "42950817", "12881722"])

    def test_completed_rerun_clears_the_blocked_count(self):
        rows = [{"number": 1, "run_state": "blocked"}, {"number": 1, "run_state": "completed"},
                {"number": 2, "run_state": "blocked"}]
        original = build_site.published_experiments
        build_site.published_experiments = lambda: rows
        try:
            self.assertEqual(build_site.blocked_experiment_count(), 1)
        finally:
            build_site.published_experiments = original

    def test_pages_have_no_raw_code_fences_and_load_the_icon_font(self):
        for name in sorted(PUBLIC_HTML_FILES):
            page = (ROOT / name).read_text(encoding="utf-8")
            self.assertNotIn("```", page, name)
            if re.fullmatch(r"experiment-\d+\.html", name):
                self.assertIn("Material+Symbols+Outlined", page, name)

    def test_license_named_on_the_terms_page_exists(self):
        self.assertTrue((ROOT / "LICENSE").is_file())


if __name__ == "__main__":
    unittest.main()
