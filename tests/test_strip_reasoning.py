"""Regression tests for chatbot answer cleanup (api/chat.py strip_reasoning).

Guards the fix for the live bug where Gemma's trailing self-audit block
("Check against HARD RULES: No medical advice? Yes.") leaked into user-facing
answers. Run: python3 tests/test_strip_reasoning.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "api"))
from chat import strip_reasoning, _truncate_self_audit  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


def test_answer_tag_with_trailing_audit():
    t = (
        "<answer>\n**Summary**: Energy metabolism is linked to HD [PMID 41693955].\n"
        "Check clinical trial registries like ClinicalTrials.gov.\n</answer>\n\n"
        'Check against "HARD RULES":\n- No medical advice? Yes.'
    )
    out = strip_reasoning(t)
    check("audit removed (tag)", "HARD RULES" not in out)
    check("content kept (tag)", "energy metabolism" in out.lower())
    check("legit 'check' kept (tag)", "ClinicalTrials.gov" in out)


def test_no_tag_with_trailing_audit():
    t = (
        "Metformin is being studied in HD. A Phase 3 trial completed [PMID 99].\n\n"
        "*This is AI-generated research analysis, not medical advice.*\n\n"
        "Check against HARD RULES:\n- No recommending medication? Yes."
    )
    out = strip_reasoning(t)
    check("audit removed (no tag)", "HARD RULES" not in out)
    check("disclaimer kept", "not medical advice" in out.lower())
    check("content kept (no tag)", "Phase 3 trial" in out)


def test_rule_recitation_removed():
    t = "Lipid rafts are discussed in [PMID 41238102].\n\n* Rule 8: If a tool returned no relevant results, say so."
    out = strip_reasoning(t)
    check("rule recitation removed", "Rule 8" not in out)
    check("content kept (rule)", "Lipid rafts" in out)


def test_clean_answer_untouched():
    t = "HD involves CAG repeats [PMID 123].\n\n*This is AI-generated research analysis, not medical advice.*"
    out = strip_reasoning(t)
    check("clean answer preserved", out.strip() == t.strip())


def test_truncate_helper_noop_when_clean():
    t = "A perfectly clean answer with no audit block."
    check("noop on clean", _truncate_self_audit(t) == t)


if __name__ == "__main__":
    test_answer_tag_with_trailing_audit()
    test_no_tag_with_trailing_audit()
    test_rule_recitation_removed()
    test_clean_answer_untouched()
    test_truncate_helper_noop_when_clean()
    print("\nAll strip_reasoning regression tests passed.")
