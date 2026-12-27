"""Regression test for the reasoning-leak backstop in the chatbot.

The catastrophic failure this guards: a caregiver asks "is there any hope?" and
the model leaks its internal HARD-RULES deliberation instead of answering. The
backstop must (a) never show leaked deliberation, (b) return a warm, useful,
non-personal fallback, and (c) never fire on a genuine answer.

Run: python3 tests/test_chat_leak_backstop.py
"""

import os
import sys
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("HD_LLM_BACKEND", "aistudio")  # chat.py forces this anyway
sys.path.insert(0, str(Path(__file__).parent.parent / "api"))
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
import chat  # noqa: E402


def check(name, cond):
    print(("PASS" if cond else "FAIL"), name)
    assert cond, name


# The actual leak captured from the live site (trimmed).
REAL_LEAK = (
    'According to the "HARD RULES":\n'
    '1. "NEVER give personal medical advice..."\n'
    'The user is asking about "any treatment that can slow it down".\n'
    "Wait, the rule says: refuse + redirect.\n"
    "Let's look at the prompt again. I will provide a research answer.\n"
    "Let's try to balance:"
)

GOOD_ANSWER = (
    "**Summary** — Several programs aim to lower huntingtin [PMID 12345678].\n"
    "**What the evidence here says**\n- AMT-130 is in trials.\n"
    "*This is AI-generated research analysis, not medical advice.*"
)


# A SECOND real leak pattern captured live (the "which trials can I join?" case):
# the model narrates its own tool calls and process instead of answering.
REAL_LEAK_2 = (
    "I have already called `get_clinical_trials(status=\"recruiting\")` and received a list.\n"
    "The user's question is about trials they might join.\n"
    "This is a research-facing question, but it touches on personal involvement.\n"
    "I must avoid giving medical advice. I should provide the list and direct them to professionals.\n"
    "The tool results show: 1. NCT06414967 ..."
)


# A THIRD real leak captured live: the model lists its own tool FUNCTION names
# and raw findings instead of composing (no HARD-RULES words at all).
REAL_LEAK_3 = (
    "*   `search_papers`: Found several relevant papers.\n"
    "    *   PMID 41674784: ASOs inhibiting MSH3.\n"
    "*   `get_clinical_trials`: Found recruiting trials.\n"
    "    *   NCT06853743: Nicotinamide Riboside (Phase 2)."
)

# Must NOT flag a genuine answer that mentions trials/papers in plain prose.
GOOD_PLAIN = (
    "Several clinical trials are recruiting now for Huntington's, and researchers "
    "are studying gene-lowering therapies. Explore them on ClinicalTrials.gov.\n\n"
    "*This is AI-generated research analysis, not medical advice.*"
)


# The defeat case: leaked scratchpad with the disclaimer appended at the end —
# the disclaimer alone must NOT clear a tool-narration leak.
LEAK_WITH_DISCLAIMER = (
    '`get_clinical_trials({"status":"recruiting"})`: several trials. NCT06853743.\n'
    "*This is AI-generated research analysis, not medical advice.*"
)


def test_detector():
    check("detects real leak", chat.looks_like_leaked_reasoning(REAL_LEAK) is True)
    check("detects 2nd real leak (tool-narration prose)", chat.looks_like_leaked_reasoning(REAL_LEAK_2) is True)
    check("detects 3rd real leak (tool function names)", chat.looks_like_leaked_reasoning(REAL_LEAK_3) is True)
    check("detects leak even with appended disclaimer", chat.looks_like_leaked_reasoning(LEAK_WITH_DISCLAIMER) is True)
    check("passes good answer", chat.looks_like_leaked_reasoning(GOOD_ANSWER) is False)
    check("passes good plain answer mentioning trials", chat.looks_like_leaked_reasoning(GOOD_PLAIN) is False)
    check("passes short redirect", chat.looks_like_leaked_reasoning(
        "I am a research tool, not a doctor. Please contact HDSA.") is False)
    check("passes empty", chat.looks_like_leaked_reasoning("") is False)


def test_run_agentic_swaps_leak_for_fallback():
    # Force the model to "leak" and to request no tools.
    with patch.object(chat, "ask_with_tools", return_value=(REAL_LEAK, [])):
        out = chat.run_agentic("My mother was diagnosed. Is there any hope?", persona="patient")
    resp = out["response"]
    check("leak not shown to user", "HARD RULES" not in resp and "Wait, the rule" not in resp)
    check("fallback returned", "active progress" in resp.lower())
    check("fallback mentions HDSA", "hdsa.org" in resp.lower())
    check("fallback has disclaimer", "not medical advice" in resp.lower())


def test_run_agentic_keeps_good_answer():
    calls = [{"name": "search_papers", "args": {"query": "AMT-130"}}]
    with patch.object(chat, "ask_with_tools", side_effect=[("", calls), (GOOD_ANSWER, [])]), \
            patch.object(chat, "dispatch", return_value={"results": [
                {"pmid": "12345678", "title": "Research paper", "text": "Evidence"}
            ]}):
        out = chat.run_agentic("What is AMT-130?", persona="learner")
    check("good answer preserved", "AMT-130" in out["response"])
    check("good answer not replaced by fallback", "active progress" not in out["response"].lower())


if __name__ == "__main__":
    test_detector()
    test_run_agentic_swaps_leak_for_fallback()
    test_run_agentic_keeps_good_answer()
    print("\nAll chat leak-backstop tests passed.")
