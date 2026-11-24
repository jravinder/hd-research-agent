"""Search every concrete drug in slash-separated hypothesis labels."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from clinical_validator import search_terms_for


class ClinicalSearchTermsTests(unittest.TestCase):
    def test_parenthetical_drug_lists(self):
        self.assertEqual(search_terms_for(
            "Cholinergic modulators (Donepezil / Galantamine / Rivastigmine)"),
            ["Donepezil", "Galantamine", "Rivastigmine"])
        self.assertEqual(search_terms_for(
            "GLP-1R agonists (semaglutide / liraglutide / lixisenatide)"),
            ["semaglutide", "liraglutide", "lixisenatide"])

    def test_top_level_drug_list_and_unspaced_target_symbol(self):
        self.assertEqual(search_terms_for(
            "Memantine / amantadine (NMDA receptor antagonists)"),
            ["Memantine", "amantadine"])
        self.assertEqual(search_terms_for("CDK4/6 inhibitors (palbociclib / abemaciclib)"),
                         ["palbociclib", "abemaciclib"])


    def test_comma_inside_a_drug_name_is_not_a_separator(self):
        # r22 review: "7,8-DHF" was searched as "7" and "8-DHF".
        self.assertEqual(search_terms_for("BDNF-TrkB pathway activators (7,8-DHF, LM22A-4)"),
                         ["7,8-DHF", "LM22A-4"])

if __name__ == "__main__":
    unittest.main()
