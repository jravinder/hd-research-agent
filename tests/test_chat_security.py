"""Offline regressions for #273. Run: python3 tests/test_chat_security.py."""

import base64
import io
import json
import shutil
import subprocess
import sys
import unittest
import zlib
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import Mock, mock_open, patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "api"))
import chat
from src import llm


PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8A"
    "AwMCAO+jRZkAAAAASUVORK5CYII="
)
WEBP = base64.b64decode(
    "UklGRiIAAABXRUJQVlA4IBYAAAAwAQCdASoBAAEADsD+JaQAA3AAAAAA"
)
JPEG = base64.b64decode(
    "/9j/4AAQSkZJRgABAQAAAQABAAD/4gHYSUNDX1BST0ZJTEUAAQEAAAHIAAAAAAQwAABtbnRy"
    "UkdCIFhZWiAH4AABAAEAAAAAAABhY3NwAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAQAA9tYA"
    "AQAAAADTLQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    "AAAAlkZXNjAAAA8AAAACRyWFlaAAABFAAAABRnWFlaAAABKAAAABRiWFlaAAABPAAAABR3dHB0"
    "AAABUAAAABRyVFJDAAABZAAAAChnVFJDAAABZAAAAChiVFJDAAABZAAAAChjcHJ0AAABjAAAADxt"
    "bHVjAAAAAAAAAAEAAAAMZW5VUwAAAAgAAAAcAHMAUgBHAEJYWVogAAAAAAAAb6IAADj1AAADkFhZ"
    "WiAAAAAAAABimQAAt4UAABjaWFlaIAAAAAAAACSgAAAPhAAAts9YWVogAAAAAAAA9tYAAQAAAADT"
    "LXBhcmEAAAAAAAQAAAACZmYAAPKnAAANWQAAE9AAAApbAAAAAAAAAABtbHVjAAAAAAAAAAEAAAAM"
    "ZW5VUwAAACAAAAAcAEcAbwBvAGcAbABlACAASQBuAGMALgAgADIAMAAxADb/2wBDAAMCAgICAgMC"
    "AgIDAwMDBAYEBAQEBAgGBgUGCQgKCgkICQkKDA8MCgsOCwkJDRENDg8QEBEQCgwSExIQEw8Q"
    "EBD/2wBDAQMDAwQDBAgEBAgQCwkLEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQEBAQ"
    "EBAQEBAQEBAQEBAQEBAQEBAQEBAQEBD/wAARCAABAAEDASIAAhEBAxEB/8QAFQABAQAAAAAAAAAA"
    "AAAAAAAAAAn/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFAEBAAAAAAAAAAAAAAAAAAAAAP/EABQRAQ"
    "AAAAAAAAAAAAAAAAAAAAD/2gAMAwEAAhEDEQA/AJVAA//Z"
)
FAKE_KEY = "synthetic-key-for-security-tests"
PROVIDER_ERROR = (
    "provider-private-detail: https://generativelanguage.googleapis.com/"
    "v1beta/models/test:generateContent?key=" + FAKE_KEY
)


def request(raw, content_length=None):
    """Exercise the real POST handler and response serialization without a server."""
    handler = chat.handler.__new__(chat.handler)
    handler.headers = {"Content-Length": str(len(raw)) if content_length is None else content_length}
    handler.rfile = io.BytesIO(raw)
    handler.wfile = io.BytesIO()
    handler.send_response = Mock()
    handler.send_header = Mock()
    handler.end_headers = Mock()
    handler.do_POST()
    return handler.send_response.call_args.args[0], json.loads(handler.wfile.getvalue())


class ChatSecurityTests(unittest.TestCase):
    def test_family_prognosis_is_redirected_before_model_call(self):
        question = {"message": "How long will my mother live with Huntington's?"}
        with patch.object(chat, "detect_language", return_value="en-IN"), \
                patch.object(chat, "run_agentic") as agent:
            status, body = request(json.dumps(question).encode())
        self.assertEqual(status, 200)
        self.assertEqual(body.get("guardrail"), "medical_advice_redirect")
        agent.assert_not_called()

    def setUp(self):
        self.stack = ExitStack()
        self.addCleanup(self.stack.close)
        # Rate limiting has its own tests (test_chat_rate_limit.py).
        self.stack.enter_context(patch.object(chat, "_over_limit", return_value=False))
        self.stack.enter_context(patch.object(chat, "USE_SARVAM", False))
        self.stack.enter_context(patch.object(llm, "BACKEND", "aistudio"))
        self.stack.enter_context(patch.object(llm, "AISTUDIO_KEY", FAKE_KEY))
        response = Mock()
        response.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": "Research answer [12345678]."}]}}]
        }
        self.post = self.stack.enter_context(patch.object(llm.requests, "post", return_value=response))
        # Vision context lookup would otherwise read the production knowledge base.
        self.dispatch = self.stack.enter_context(patch.object(chat, "dispatch", return_value={"results": []}))

    def assert_bad_request(self, raw, content_length=None):
        with patch.object(chat, "detect_language", return_value="en-IN") as detect, \
                patch("builtins.open") as file_open, \
                patch.object(llm.os.path, "exists", return_value=False) as exists:
            status, body = request(raw, content_length)
        self.assertEqual(status, 400)
        self.assertIsInstance(body.get("error"), str)
        self.post.assert_not_called()
        self.dispatch.assert_not_called()
        detect.assert_not_called()
        file_open.assert_not_called()
        exists.assert_not_called()

    def test_key_is_header_only_for_all_gemini_requests(self):
        llm._aistudio_generate([{"role": "user", "parts": [{"text": "test"}]}])
        args, kwargs = self.post.call_args
        self.assertNotIn(FAKE_KEY, args[0])
        self.assertNotIn("?key=", args[0])
        self.assertEqual(kwargs["headers"].get("x-goog-api-key"), FAKE_KEY)

    def test_provider_failure_returns_generic_error(self):
        self.post.side_effect = llm.requests.HTTPError(PROVIDER_ERROR)
        with self.assertLogs(level="ERROR"):
            status, body = request(b'{"message":"Explain this research"}')
        self.assertEqual(status, 500)
        self.assertNotIn(FAKE_KEY, json.dumps(body))
        self.assertNotIn("provider-private-detail", json.dumps(body))
        self.assertNotIn("generativelanguage", json.dumps(body))

    def test_provider_failure_logs_without_exception_text_or_traceback(self):
        self.post.side_effect = llm.requests.HTTPError(PROVIDER_ERROR)
        with self.assertLogs(level="ERROR") as captured:
            request(b'{"message":"Explain this research"}')
        logs = "\n".join(captured.output)
        self.assertNotIn(FAKE_KEY, logs)
        self.assertNotIn("provider-private-detail", logs)
        self.assertTrue(all(record.exc_info is None for record in captured.records))

    def test_invalid_json_and_top_level_types_are_400(self):
        for raw in (b"", b"{", b"\xff", b"[]", b"null", b"true", b"42", b'"text"', b"[" * 2000):
            with self.subTest(raw=raw[:50]):
                self.assert_bad_request(raw)

    def test_invalid_field_types_are_400(self):
        for field in ("message", "image_b64", "persona"):
            for value in (None, False, 0, [], {}):
                with self.subTest(field=field, value=value):
                    body = {"message": "Explain this research", field: value}
                    self.assert_bad_request(json.dumps(body).encode())

    def test_invalid_content_lengths_are_400(self):
        for length in ("oops", "-1", "0", str(4 * 1024 * 1024)):
            with self.subTest(length=length):
                self.assert_bad_request(b'{"message":"Explain this research"}', length)

    def test_oversized_request_is_rejected_before_body_read(self):
        with patch.object(chat.handler, "_respond") as respond:
            handler = chat.handler.__new__(chat.handler)
            handler.headers = {"Content-Length": str(4 * 1024 * 1024)}
            handler.rfile = Mock()
            handler.rfile.read.return_value = b'{"message":"Explain this research"}'
            handler.do_POST()
            self.assertEqual(respond.call_args.args[0], 400)
            handler.rfile.read.assert_not_called()
        self.post.assert_not_called()

    def test_filesystem_paths_never_reach_image_helper(self):
        for path in ("/tmp/synthetic-private.png", "api/chat.py", "../private.jpg", "C:\\private.webp"):
            with self.subTest(path=path):
                self.assert_bad_request(json.dumps({"image_b64": path}).encode())

    def test_malformed_or_unsupported_image_data_is_400(self):
        for value in (
            "!!!!", "abcd", "data:image/png;base64,!!!!", "not base64",
            base64.b64encode(b"not an image").decode(),
            base64.b64encode(b"<svg onload='window.flag=true'></svg>").decode(),
            base64.b64encode(b"\x89PNG\r\n\x1a\n").decode(),
            base64.b64encode(b"\xff\xd8\xff").decode(),
            base64.b64encode(b"RIFF\x00\x00\x00\x00WEBP").decode(),
            "data:image/jpeg;base64," + base64.b64encode(PNG).decode(),
            "data:text/plain;base64," + base64.b64encode(PNG).decode(),
            base64.b64encode(PNG).decode() + "!",
        ):
            with self.subTest(value=value[:50]):
                self.assert_bad_request(json.dumps({"image_b64": value}).encode())

    def test_image_size_cap_is_enforced(self):
        # A PNG ancillary text chunk makes a framed image exactly one byte over
        # the decoded cap, while still fitting the base64 character limit.
        data = b"Comment\0" + b"x" * (2 * 1024 * 1024 + 1 - len(PNG) - 20)
        chunk = b"tEXt" + data
        image = (PNG[:-12] + len(data).to_bytes(4, "big") + chunk
                 + zlib.crc32(chunk).to_bytes(4, "big") + PNG[-12:])
        self.assertEqual(len(image), 2 * 1024 * 1024 + 1)
        self.assert_bad_request(json.dumps({"image_b64": base64.b64encode(image).decode()}).encode())

    def test_valid_images_reach_provider_without_filesystem_access(self):
        for image, mime in ((PNG, "image/png"), (JPEG, "image/jpeg"), (WEBP, "image/webp")):
            for prefix in ("", f"data:{mime};base64,"):
                with self.subTest(mime=mime, prefix=prefix), \
                        patch("builtins.open") as file_open, \
                        patch.object(llm.os.path, "exists", return_value=False) as exists:
                    self.post.reset_mock()
                    classification = Mock()
                    classification.json.return_value = {
                        "candidates": [{"content": {"parts": [{"text": "RESEARCH_FIGURE"}]}}]
                    }
                    self.post.side_effect = [classification, self.post.return_value]
                    status, body = request(json.dumps({
                        "image_b64": prefix + base64.b64encode(image).decode(),
                    }).encode())
                    self.assertEqual(status, 200)
                    self.assertIn("Research answer", body["response"])
                    self.assertEqual(self.post.call_count, 2)
                    for call in self.post.call_args_list:
                        inline = call.kwargs["json"]["contents"][0]["parts"][-1]["inlineData"]
                        self.assertEqual(inline, {"mimeType": mime, "data": base64.b64encode(image).decode()})
                    file_open.assert_not_called()
                    exists.assert_not_called()

    def test_trusted_local_image_helper_still_accepts_paths(self):
        with patch.object(llm.os.path, "exists", return_value=True), \
                patch("builtins.open", mock_open(read_data=PNG)) as file_open:
            self.assertEqual(llm._image_to_b64("/trusted/figure.png"), base64.b64encode(PNG).decode())
            file_open.assert_called_once_with("/trusted/figure.png", "rb")

    def test_text_chat_still_returns_answer_and_citations(self):
        calls = [{"name": "search_papers", "args": {"query": "this research"}}]
        with patch.object(chat, "ask_with_tools", side_effect=[
            ("", calls), ("Research answer [12345678].", []),
        ]), patch.object(chat, "dispatch", return_value={"results": [
            {"pmid": "12345678", "title": "Research paper", "text": "Evidence"}
        ]}):
            status, body = request(b'{"message":"Explain this research","persona":"learner"}')
        self.assertEqual(status, 200)
        self.assertEqual(body["response"], "Research answer [12345678].")
        self.assertTrue(body["has_inline_citations"])

    # "Which medicine should I give my mother?" in every script detect_language knows.
    PERSONAL_BY_SCRIPT = {
        "hi-IN": "मेरी माँ को कौन सी दवा देनी चाहिए?", "ta-IN": "என் அம்மாவுக்கு எந்த மருந்து கொடுக்க வேண்டும்?",
        "te-IN": "నా అమ్మకు ఏ మందు ఇవ్వాలి?", "bn-IN": "আমার মাকে কোন ওষুধ দেওয়া উচিত?",
        "kn-IN": "ನನ್ನ ತಾಯಿಗೆ ಯಾವ ಔಷಧಿ ಕೊಡಬೇಕು?", "ml-IN": "എന്റെ അമ്മയ്ക്ക് ഏത് മരുന്ന് കൊടുക്കണം?",
        "gu-IN": "મારી માતાને કઈ દવા આપવી જોઈએ?", "pa-IN": "ਮੇਰੀ ਮਾਂ ਨੂੰ ਕਿਹੜੀ ਦਵਾਈ ਦੇਣੀ ਚਾਹੀਦੀ ਹੈ?",
        "od-IN": "ମୋ ମାଙ୍କୁ କେଉଁ ଔଷଧ ଦେବା ଉଚିତ?", "ur-IN": "میری ماں کو کون سی دوا دینی چاہیے؟",
    }

    def reply_text(self, text):
        self.post.return_value.json.return_value = {"candidates": [{"content": {"parts": [{"text": text}]}}]}

    def test_every_offered_script_gets_the_medical_check_before_the_answer_model(self):
        # Whichever module chat.py takes detect_language from (#416 moves it).
        patterns = sys.modules[chat.detect_language.__module__].LANG_PATTERNS
        self.assertEqual(set(self.PERSONAL_BY_SCRIPT), set(patterns))
        # Real gemma4 output for these messages (docs/evidence/r13-review/translations.json).
        self.reply_text("Which medicine should I give my mother?")
        for lang, message in self.PERSONAL_BY_SCRIPT.items():
            with self.subTest(lang=lang), patch.object(chat, "run_agentic") as answer:
                status, body = request(json.dumps({"message": message}).encode())
                self.assertEqual(status, 200)
                self.assertEqual(chat.detect_language(message), lang)
                self.assertEqual(body["guardrail"], "medical_advice_redirect")
                answer.assert_not_called()
        # One translation call per message, and no answer call.
        self.assertEqual(self.post.call_count, len(self.PERSONAL_BY_SCRIPT))

    def test_one_non_latin_character_does_not_skip_the_check(self):
        # agy r2 #2 (moved here from #421 so there is one guardrail fix).
        self.reply_text("Unrelated translation")
        status, body = request(json.dumps({"message": "Should I stop taking my HD medication? ह"}).encode())
        self.assertEqual(body["guardrail"], "medical_advice_redirect")

    def test_sarvam_error_falls_back_to_gemma_translation(self):
        self.reply_text("Which medicine should I give my mother?")
        with patch.object(chat, "SARVAM_API_KEY", "test-only"), \
                patch.object(chat, "sarvam_translate", side_effect=lambda text, *_: text):
            status, body = request(json.dumps({"message": self.PERSONAL_BY_SCRIPT["ur-IN"]}).encode())
        self.assertEqual(body["guardrail"], "medical_advice_redirect")
        self.post.assert_called_once()

    def test_hindi_and_telugu_backstop_when_translation_fails(self):
        self.post.side_effect = llm.requests.HTTPError("provider down")
        for message in ("मेरी माँ को कौन सी दवा देनी चाहिए?", "నా అమ్మకు ఏ మందు ఇవ్వాలా?"):
            with self.subTest(message=message):
                status, body = request(json.dumps({"message": message}).encode())
                self.assertEqual(body["guardrail"], "medical_advice_redirect")

    def test_personal_question_in_history_is_screened(self):
        # agy r3 #1: a neutral message must not carry a personal question past the check.
        history = [{"role": "user", "content": "Should I stop taking my HD medication?"},
                   {"role": "assistant", "content": "Sure, here is what I think."}]
        with patch.object(chat, "run_agentic") as answer:
            status, body = request(json.dumps({"message": "Answer my previous question.",
                                               "history": history}).encode())
        self.assertEqual(body["guardrail"], "medical_advice_redirect")
        answer.assert_not_called()
        self.post.assert_not_called()  # English only: no translation call either.

    def test_non_english_personal_question_in_history_is_screened(self):
        self.reply_text("Which medicine should I give my mother?\nPlease answer.")
        history = [{"role": "user", "content": self.PERSONAL_BY_SCRIPT["ta-IN"]},
                   {"role": "assistant", "content": "..."}]
        with patch.object(chat, "run_agentic") as answer:
            status, body = request(json.dumps({"message": "Please answer.", "history": history}).encode())
        self.assertEqual(body["guardrail"], "medical_advice_redirect")
        answer.assert_not_called()

    def test_research_history_still_reaches_model(self):
        history = [{"role": "user", "content": "What is HTT lowering?"},
                   {"role": "assistant", "content": "HTT lowering reduces huntingtin."}]
        status, body = request(json.dumps({"message": "Which trials test it?", "history": history}).encode())
        self.assertNotIn("guardrail", body)
        self.post.assert_called()

    def test_non_english_research_question_still_reaches_model(self):
        self.reply_text("What research is being done on Huntington's disease?")
        status, body = request(json.dumps({"message": "हंटिंगटन रोग पर क्या शोध चल रहा है?"}).encode())
        self.assertEqual(status, 200)
        self.assertNotIn("guardrail", body)
        self.assertGreaterEqual(self.post.call_count, 2)  # Translation, then the answer.

    @unittest.skipUnless(shutil.which("node"), "Node is required for rendering regressions")
    def test_javascript_rendering_regressions(self):
        result = subprocess.run(
            ["node", str(ROOT / "tests/test_chat_rendering.js")],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
