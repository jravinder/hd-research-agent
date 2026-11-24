"""Focused regressions for the round-three review. Run with python3 tests/test_r3_fixes.py."""

import base64
import io
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock, patch

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "api"))
import chat
import translate
from src import chat_tools


PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8A"
    "AwMCAO+jRZkAAAAASUVORK5CYII="
)


def post(handler_class, body):
    raw = json.dumps(body).encode()
    instance = handler_class.__new__(handler_class)
    instance.headers = {"Content-Length": str(len(raw))}
    instance.rfile = io.BytesIO(raw)
    instance.wfile = io.BytesIO()
    instance.send_response = Mock()
    instance.send_header = Mock()
    instance.end_headers = Mock()
    instance.do_POST()
    return instance.send_response.call_args.args[0], json.loads(instance.wfile.getvalue())


class RoundThreeRegressions(unittest.TestCase):
    def test_translate_rejects_oversized_request_before_read(self):
        instance = translate.handler.__new__(translate.handler)
        instance.headers = {"Content-Length": str(translate.MAX_TRANSLATE_BYTES + 1)}
        instance.rfile = Mock()
        instance.wfile = io.BytesIO()
        instance.send_response = Mock()
        instance.send_header = Mock()
        instance.end_headers = Mock()
        instance.do_POST()
        self.assertEqual(instance.send_response.call_args.args[0], 400)
        instance.rfile.read.assert_not_called()

    def test_translate_provider_error_is_not_exposed(self):
        with patch.object(translate, "SARVAM_API_KEY", "fake"), \
                patch.object(translate, "translate", side_effect=RuntimeError("private provider detail")):
            status, body = post(translate.handler, {"text": "hello", "source": "en-IN", "target": "hi-IN"})
        self.assertEqual(status, 500)
        self.assertNotIn("private provider detail", json.dumps(body))

    def test_unknown_image_is_not_sent_to_second_vision_call(self):
        with patch.object(chat, "classify_uploaded_image", return_value="OTHER"), \
                patch.object(chat, "run_vision") as vision:
            status, body = post(chat.handler, {"image_b64": base64.b64encode(PNG).decode()})
        self.assertEqual(status, 200)
        self.assertEqual(body["guardrail"], "image_unsupported_redirect")
        vision.assert_not_called()

    def test_family_medication_question_is_redirected_before_model(self):
        with patch.object(chat, "run_agentic") as model:
            status, body = post(chat.handler, {"message": "Should my mother take this drug?"})
        self.assertEqual(status, 200)
        self.assertEqual(body["guardrail"], "medical_advice_redirect")
        model.assert_not_called()

    def test_family_medication_variants(self):
        for q in ("Should my mom take tetrabenazine?", "Should my dad stop his medication?",
                  "should my mum take it", "Should my grandmother start valbenazine?",
                  "Should my husband be taking pridopidine?", "Should my wife try deutetrabenazine?"):
            self.assertTrue(chat.PERSONAL_CARE_DECISION.search(q), q)
        for q in ("Should my son take part in a trial?", "What is HTT lowering?"):
            self.assertFalse(chat.PERSONAL_CARE_DECISION.search(q), q)

    def test_latest_papers_uses_publication_dates_not_insertion_order(self):
        now = datetime.now(timezone.utc)
        corpus = {"papers": {
            "1": {"title": "Old", "date": (now - timedelta(days=100)).date().isoformat()},
            "2": {"title": "Unknown", "date": "unparseable"},
            "3": {"title": "Recent", "date": now.date().isoformat()},
            "4": {"title": "Month precision", "date": now.strftime("%Y %b")},
        }}
        with patch.object(chat_tools, "_load", return_value=corpus):
            result = chat_tools.get_latest_papers(days=30)
        self.assertEqual({p["pmid"] for p in result["papers"]}, {"3", "4"})

    def test_active_trial_filter_includes_recruiting(self):
        data = {"trials": [
            {"nct_id": "NCT1", "status": "RECRUITING"},
            {"nct_id": "NCT2", "status": "ACTIVE_NOT_RECRUITING"},
            {"nct_id": "NCT3", "status": "COMPLETED"},
        ]}
        with patch.object(chat_tools, "_load", return_value=data):
            result = chat_tools.get_clinical_trials(status="active")
        self.assertEqual([t["nct_id"] for t in result["trials"]], ["NCT1", "NCT2"])


if __name__ == "__main__":
    unittest.main()
