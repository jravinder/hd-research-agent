"""The chatbot may translate internally, without exposing a paid public proxy."""

import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "api"))
import translate


class TranslationRouteTests(unittest.TestCase):
    def test_public_route_is_not_advertised(self):
        manifest = json.loads((ROOT / "vercel.json").read_text())
        self.assertNotIn("/api/translate", [row["source"] for row in manifest["rewrites"]])

    def test_direct_function_request_cannot_spend_provider_quota(self):
        handler = translate.handler.__new__(translate.handler)
        with patch.object(translate, "translate") as provider, \
             patch.object(handler, "_respond") as respond:
            handler.do_POST()
        provider.assert_not_called()
        respond.assert_called_once_with(404, {"error": "Not found"})


if __name__ == "__main__":
    unittest.main()
