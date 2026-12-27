"""The labels that stop weak evidence reading as support.

Read by hand on 2026-12-27 across experiments 12 to 23: toxin-model studies were
being presented exactly like genetic-model studies, and the SIGNAL trial of
pepinemab, which missed both of its coprimary endpoints, is summarised in later
literature as showing treatment benefits.
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from evidence_quality import describe, endpoint_status, model_type, supports_a_rise


SIGNAL = ("SIGNAL is a multicenter, randomized, double-blind, placebo-controlled phase 2 "
          "study. The differences between pepinemab and placebo in mean change from "
          "baseline at month 17 for OTS were -1.98 (-4.00, 0.05) (one-sided P = 0.028). "
          "Similarly, because a significant treatment effect was not observed for CGIC, "
          "the coprimary endpoint, the study did not meet its prespecified coprimary "
          "endpoints.")
THREE_NP = ("Systemic 3-nitropropionic acid treatment for 14 days significantly reduced "
            "body weight and locomotor activity in rats; L-theanine was protective.")
GENETIC = ("TAK-063 at 0.5 or 5 mg/kg/day was orally administered to the R6/2 mouse model "
           "of Huntington's disease from 4.5 to 12 weeks of age.")
HUMAN_TISSUE = ("The brain levels of both 3-HK and QUIN are increased three to four-fold in "
                "low-grade post-mortem Huntington's disease brain.")
DEFERIPRONE_AD = ("Deferiprone decreased hippocampal QSM and accelerated cognitive decline in "
                  "patients with amyloid-confirmed early AD, suggesting that lowering iron "
                  "with deferiprone is detrimental to patients with AD.")
REVIEW = "In this review, we summarise the role of the kynurenine pathway in neurodegeneration."


class ModelTypeTests(unittest.TestCase):
    def test_a_toxin_model_is_not_a_genetic_model(self):
        self.assertEqual(model_type(THREE_NP), "toxin_model")

    def test_a_genetic_model_is_recognised(self):
        self.assertEqual(model_type(GENETIC), "genetic_model")

    def test_human_tissue_is_recognised(self):
        self.assertEqual(model_type(HUMAN_TISSUE), "human_tissue")

    def test_a_review_is_not_primary_data(self):
        self.assertEqual(model_type(REVIEW), "review")

    def test_an_empty_text_is_unknown_rather_than_an_error(self):
        self.assertEqual(model_type(""), "unknown")
        self.assertEqual(model_type(None), "unknown")


class EndpointTests(unittest.TestCase):
    def test_signal_reads_as_a_missed_endpoint(self):
        self.assertEqual(endpoint_status(SIGNAL), "missed")

    def test_signal_one_sided_p_is_flagged(self):
        self.assertTrue(describe(SIGNAL)["one_sided_p"])

    def test_a_trial_that_harmed_patients_is_marked_as_such(self):
        self.assertEqual(endpoint_status(DEFERIPRONE_AD), "worse_on_drug")

    def test_a_met_endpoint_is_recognised(self):
        self.assertEqual(
            endpoint_status("The trial met its primary endpoint, as enrichment of "
                            "transcripts associated with activated dendritic cells was observed."),
            "met")

    def test_a_mouse_study_is_not_a_trial(self):
        self.assertEqual(endpoint_status(GENETIC), "not_a_trial")


class RiseTests(unittest.TestCase):
    def test_a_missed_endpoint_may_not_raise_a_score(self):
        allowed, why = supports_a_rise(SIGNAL)
        self.assertFalse(allowed)
        self.assertIn("endpoint", why)

    def test_a_toxin_model_may_not_raise_a_score(self):
        allowed, why = supports_a_rise(THREE_NP)
        self.assertFalse(allowed)
        self.assertIn("toxin", why)

    def test_harm_may_not_raise_a_score(self):
        self.assertFalse(supports_a_rise(DEFERIPRONE_AD)[0])

    def test_a_review_may_not_raise_a_score(self):
        self.assertFalse(supports_a_rise(REVIEW)[0])

    def test_a_genetic_model_may(self):
        self.assertEqual(supports_a_rise(GENETIC), (True, ""))

    def test_human_tissue_may(self):
        self.assertEqual(supports_a_rise(HUMAN_TISSUE), (True, ""))


class RefinerCapTests(unittest.TestCase):
    """The refiner must not raise a score far on evidence of the weak kinds."""

    def setUp(self):
        from agents.hypothesis_refiner import capped_score
        self.capped_score = capped_score

        class Paper:
            def __init__(self, pmid, title, abstract):
                self.pmid, self.title, self.abstract = pmid, title, abstract
        self.Paper = Paper

    def test_a_toxin_paper_about_hd_still_cannot_drive_a_jump(self):
        paper = self.Paper("11111111", "Huntington's disease model",
                           "3-nitropropionic acid treated rats showed protection with curcumin.")
        score, reason = self.capped_score(70, 95, [paper])
        self.assertEqual(score, 75)
        self.assertIn("toxin", reason)

    def test_a_genetic_hd_paper_can(self):
        paper = self.Paper("22222222", "R6/2 mice",
                           "Treatment improved motor function in R6/2 transgenic mice.")
        score, reason = self.capped_score(70, 95, [paper])
        self.assertEqual(score, 95)
        self.assertEqual(reason, "")

    def test_a_fall_is_never_capped(self):
        paper = self.Paper("33333333", "Review", "In this review we summarise the field.")
        self.assertEqual(self.capped_score(70, 20, [paper]), (20, ""))


class PageTests(unittest.TestCase):
    """The page shows the labels, and does not guess at against-evidence."""

    def setUp(self):
        from build_hypotheses import evidence_marks
        self.marks = evidence_marks

    def test_a_recorded_label_is_shown(self):
        html = self.marks({"finding": "x", "model_type": "toxin_model"}, "for")
        self.assertIn("toxin model", html)
        self.assertIn("warn", html)

    def test_a_plain_sentence_about_a_toxin_model_is_labelled(self):
        self.assertIn("toxin model", self.marks(THREE_NP, "for"))

    def test_nothing_is_inferred_for_against_evidence(self):
        self.assertEqual(self.marks(THREE_NP, "against"), "")

    def test_an_unremarkable_sentence_gets_no_label(self):
        self.assertEqual(self.marks("Lipid composition drives mHTT dimerization.", "for"), "")


if __name__ == "__main__":
    unittest.main(verbosity=1)
