"""Target lookup should not turn short substrings into unrelated evidence."""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import chat_tools


class TargetLookupTests(unittest.TestCase):
    def test_exact_symbol_and_curated_alias_only(self):
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory)
            (data / "target_rankings.json").write_text(json.dumps({"targets": [
                {"symbol": "HTT", "full_name": "Huntingtin"},
                {"symbol": "CNS", "full_name": "Central nervous system"},
                {"symbol": "HUNTINGTIN PROTEIN (HTT)", "full_name": ""},
            ]}))
            with patch.object(chat_tools, "DATA_DIR", data), patch.object(chat_tools, "_CACHE", {}):
                self.assertEqual(chat_tools.get_target_info("H")["matches"], [])
                self.assertEqual([t["symbol"] for t in chat_tools.get_target_info("HTT")["matches"]],
                                 ["HTT", "HUNTINGTIN PROTEIN (HTT)"])
                self.assertEqual(chat_tools.get_target_info("nervous")["matches"], [])


if __name__ == "__main__":
    unittest.main()
