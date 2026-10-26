"""Keep public entry-point claims within the documented verification scope."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PublicClaimDocsTests(unittest.TestCase):
    def test_readme_distinguishes_demonstration_from_reproduction(self):
        readme = (ROOT / "README.md").read_text()
        self.assertIn("fresh Kaggle GPU execution remain unverified", readme)
        self.assertIn("not production-chat parity", readme)
        self.assertNotIn("Anyone re-executes the full pipeline", readme)
        self.assertNotIn("The only HD entry", readme)
        self.assertNotIn("~28s", readme)

    def test_readme_does_not_equate_schedule_with_success(self):
        readme = (ROOT / "README.md").read_text()
        self.assertIn("a schedule is not proof of successful execution", readme)
        self.assertIn("Not scheduled by the repository's daily workflow", readme)
        self.assertNotIn('live "Autonomous research agents" strip', readme)

    def test_scores_and_registry_matches_are_not_validation(self):
        readme = (ROOT / "README.md").read_text()
        methodology = (ROOT / "docs/METHODOLOGY_LIMITATIONS.md").read_text()
        self.assertIn("uncalibrated judgments", readme)
        self.assertIn("A match is not clinical validation", readme)
        self.assertNotIn("100% on current data", methodology)
        self.assertIn("No match in a bounded search", methodology)
        self.assertIn("Source\nerrors must remain distinct", methodology)


if __name__ == "__main__":
    unittest.main()
