"""Guard against unsupported assurance in the target and introductory pages."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TargetGuideClaimsTests(unittest.TestCase):
    def test_targets_are_not_presented_as_validated_treatments(self):
        source = (ROOT / 'targets.html').read_text()
        self.assertNotIn('The 5 validated', source)
        self.assertIn('Research hypotheses, not validated treatments', source)
        self.assertNotIn('90/100 confidence', source)
        self.assertIn('saved model score: 90/100, uncalibrated', source)

    def test_pms1_does_not_guarantee_cancer_safety(self):
        source = (ROOT / 'targets.html').read_text()
        self.assertNotIn('to avoid cancer risk', source)
        self.assertIn('long-term safety require evaluation', source)
        self.assertIn('does not establish cancer safety', source)

    def test_guide_does_not_guarantee_hallucination_free_answers(self):
        source = (ROOT / 'guide.html').read_text()
        self.assertNotIn('real sources, not hallucinations', source)
        self.assertIn('can still make unsupported statements', source)
        self.assertIn('Check the cited passages', source)


if __name__ == '__main__':
    unittest.main()
