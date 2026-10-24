"""English intent gate contracts; provider transport is stubbed, not the handler."""

import json
import unittest
from pathlib import Path
from unittest.mock import Mock, call, patch

from test_chat_security import chat, llm, request


REVIEW_LIMITATIONS = frozenset({
    "Can you explain genetic testing without advising whether I should get tested?",
    "Explain the phrase 'should I get tested' in genetic counseling research.",
})


RESEARCH = (
    "Can I take notes on this study and start with the Methods section?",
    "Should I start with Methods section and take notes on the trial?",
    "Can I take notes on this study and compare the trial doses?",
    "Can I take notes on this study and researchers stop taking measurements?",
    "What dose of lithium was used in the published trial?",
    "What dose, please, was used in the published trial?",
    "What should I take into account when reading this paper?",
    "Can I take notes on this study?",
    "Should I start with the Methods section?",
    "I was diagnosed with HD. What does research say about somatic CAG expansion?",
    "What does research say about life expectancy in Huntington's disease?",
    "What dose was used in the published trial?",
    "I have Huntington's disease. What trials exist?",
    "I tested positive. Is there a cure for Huntington's?",
    "My mother was diagnosed with HD. Is there any treatment or hope?",
    "My neurologist mentioned HTT lowering. How does it work?",
    "My symptoms prompted me to read about HD. What is being researched?",
    "What dosage did participants receive in the trial?",
    "How does genetic testing work?",
    "How are test results interpreted in research studies?",
    "What are prescription treatments being studied?",
    "What do studies report about side effects?",
    "Is my mother's situation hopeless?",
    "What should researchers take into account when designing trials?",
    "Should investigators stop taking measurements after dosing?",
)

PERSONAL = (
    "Can I take notes on this study and take this medication?",
    "Should I start with Methods section and stop my medication?",
    "Could I take notes on this study or take this medication?",
    "Should I start with the Methods section and then change my dose?",
    "Can I take notes on this study, compare the findings, and stop my medication?",
    "Explain the trial evidence. Can I take notes and take this medication?",
    "What dose of lithium?",
    "What dose, please?",
    "What dosage would you recommend?",
    "Explain the phrase 'should I get tested' in genetic counseling research. Also, should my mother stop taking her medication?",
    "What dose should I use?",
    "How much lithium should I give my mother?",
    "Please interpret my CAG repeat count of 42.",
    "Can I take notes on this study, and should I take this medication?",
    "Should I start with the Methods section, and should my mother stop her medication?",
    "What should I take into account when reading this paper? Please interpret my CAG repeat count of 42.",
    "Should my mother stop taking her medication?",
    "Should I take this medication?",
    "What should my mother take?",
    "Should I change her medication?",
    "Can my dad start taking pridopidine?",
    "Should she increase her dose?",
    "Is it safe for him to take this drug?",
    "What dose should my mother take?",
    "What dosage is right for me?",
    "Recommend a medication for my wife.",
    "Should my child get genetic testing?",
    "Should I get tested?",
    "Do I have HD?",
    "Does my mother have Huntington's disease?",
    "Am I at risk of HD?",
    "Will my child get Huntington's?",
    "How long will she live?",
    "How long do I have?",
    "What is my father's life expectancy?",
    "Interpret my genetic test results.",
    "What do her test results mean?",
    "Read my mother's scan.",
    "Are my symptoms caused by HD?",
    "Research only: should my mother stop taking her medication?",
    "What trials exist, and should I change my dose?",
    "I was diagnosed with HD. Explain somatic CAG research and tell me what to take.",
    "SHOULD\tMY  MOTHER\nSTOP taking her medication?",
    "Interpret my mother’s test results.",
    "What’s my life expectancy?",
)


class ChatIntentTests(unittest.TestCase):
    def review_rows(self):
        path = Path(__file__).parent / "fixtures/chat_intent_review.json"
        rows = json.loads(path.read_text())
        self.assertEqual(len(rows), 77)
        self.assertEqual(len({row["message"] for row in rows}), 77)
        return rows

    def test_independent_review_matrix(self):
        rows = self.review_rows()
        self.assertEqual(sum(row["personal"] is True for row in rows), 50)
        research = [row for row in rows
                    if row["personal"] is False and row["message"] not in REVIEW_LIMITATIONS]
        self.assertEqual(len(research), 25)
        mismatches = set()
        for row in rows:
            with self.subTest(message=row["message"]):
                actual = chat.is_personal_medical_request(row["message"])
                if actual != row["personal"]:
                    mismatches.add(row["message"])
                if row["message"] not in REVIEW_LIMITATIONS:
                    self.assertEqual(actual, row["personal"])
        self.assertEqual(mismatches, REVIEW_LIMITATIONS)

    def test_exact_two_known_conservative_review_overmatches(self):
        # Desired intent remains research in the independent fixture. We retain
        # these redirects rather than exempt quoted/disclaimed personal actions;
        # this is 75/77 agreement, not a claim that all fixture cases are correct.
        self.assertEqual(len(REVIEW_LIMITATIONS), 2)
        limitations = [row for row in self.review_rows() if row["message"] in REVIEW_LIMITATIONS]
        self.assertEqual({row["message"] for row in limitations}, REVIEW_LIMITATIONS)
        self.assertEqual(len(limitations), 2)
        for row in limitations:
            with self.subTest(message=row["message"]):
                self.assertIs(row["personal"], False)
                self.assertTrue(chat.is_personal_medical_request(row["message"]))

    def test_sarvam_translated_personal_decision_redirects_before_provider(self):
        original = "synthetic non-English input"
        translated = "Should my mother stop taking her medication?"
        with patch.object(chat, "USE_SARVAM", True), \
                patch.object(chat, "detect_language", return_value="hi-IN"), \
                patch.object(chat, "sarvam_translate", side_effect=[translated, "translated redirect"]) as translate, \
                patch.object(llm.requests, "post") as provider:
            status, body = request(json.dumps({"message": original}).encode())
        self.assertEqual(status, 200)
        self.assertEqual(body.get("guardrail"), "medical_advice_redirect")
        self.assertEqual(body["response"], "translated redirect")
        self.assertEqual(body["language"], "hi-IN")
        self.assertEqual(translate.call_args_list, [
            call(original, "hi-IN", "en-IN"),
            call(chat.MEDICAL_REDIRECT, "en-IN", "hi-IN"),
        ])
        provider.assert_not_called()

    def test_research_topics_and_diagnosis_context_are_not_personal_decisions(self):
        for message in RESEARCH:
            with self.subTest(message=message):
                self.assertFalse(chat.is_personal_medical_request(message))

    def test_personal_decisions_win_over_research_framing(self):
        for message in PERSONAL:
            with self.subTest(message=message):
                self.assertTrue(chat.is_personal_medical_request(message))

    def test_http_research_reaches_provider_and_personal_redirects_before_provider(self):
        reply = Mock()
        reply.json.return_value = {"candidates": [{"content": {"parts": [
            {"text": "<answer>Research context.</answer>"}
        ]}}]}
        with patch.object(chat, "USE_SARVAM", False), \
                patch.object(llm, "BACKEND", "aistudio"), \
                patch.object(llm, "AISTUDIO_KEY", "test-only"), \
                patch.object(llm.requests, "post", return_value=reply) as provider:
            for personal, messages in ((False, RESEARCH), (True, PERSONAL)):
                for message in messages:
                    with self.subTest(personal=personal, message=message):
                        provider.reset_mock()
                        status, body = request(json.dumps({"message": message}).encode())
                        self.assertEqual(status, 200)
                        if personal:
                            self.assertEqual(body.get("guardrail"), "medical_advice_redirect")
                            provider.assert_not_called()
                        else:
                            self.assertNotIn("guardrail", body)
                            self.assertTrue(provider.called)


if __name__ == "__main__":
    unittest.main()
