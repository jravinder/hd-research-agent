"""Critique #2: off-topic papers must not be counted or shown as HD research."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "agents"))
from hd_relevance import is_hd_paper
import preprint_scout


class HDRelevanceTests(unittest.TestCase):
    def test_known_false_positives_are_rejected(self):
        cases = [
            ("Hierarchical Temporal Transformer for Cancer Grade Prediction and Cross-Cancer "
             "Transfer Learning from Pathology Reports",
             "We call the model HTT. Language models for cancer reports usually read one document at a time."),
            ("CPIExtract: A software package to collect and harmonize small molecule and protein interactions.",
             "The binding interactions between small molecules and proteins are the basis of cellular functions."),
            ("Assessment of ATXN2 Repeat Expansion Length and Risk of ALS: A Meta-Analysis",
             "CAG repeat length in ATXN2 and ALS risk."),
        ]
        for title, abstract in cases:
            with self.subTest(title=title[:40]):
                self.assertFalse(is_hd_paper(title, abstract))
                self.assertFalse(preprint_scout.is_hd_relevant(title, abstract))

    def test_hd_papers_are_kept(self):
        self.assertTrue(is_hd_paper("Somatic CAG expansion in Huntington's disease", ""))
        self.assertTrue(is_hd_paper("FAN1 and repeat instability", "Lowering mutant huntingtin in striatum."))
        self.assertTrue(is_hd_paper("HUNTINGTON DISEASE cohort", None))


if __name__ == "__main__":
    unittest.main()
