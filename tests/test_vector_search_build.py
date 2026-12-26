"""A local vector build must report incomplete indexing as failure."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import vector_search


class VectorSearchBuildTests(unittest.TestCase):
    def test_partial_index_is_a_failed_build(self):
        with tempfile.TemporaryDirectory() as directory:
            kb = Path(directory) / "knowledge_base.json"
            kb.write_text(json.dumps({"chunks": [{"text": "first"}, {"text": "second"}]}))
            with patch.object(vector_search, "KB_FILE", kb), \
                 patch.object(vector_search, "connect_redis", return_value=Mock()), \
                 patch.object(vector_search, "create_index"), \
                 patch.object(vector_search, "index_chunks", return_value=(1, 1)):
                with self.assertRaisesRegex(RuntimeError, "1 of 2"):
                    vector_search.build()

    def test_missing_knowledge_base_is_a_failed_build(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(vector_search, "KB_FILE", Path(directory) / "missing.json"), \
                 patch.object(vector_search, "connect_redis") as connect:
                with self.assertRaisesRegex(RuntimeError, "knowledge_base.json"):
                    vector_search.build()
                connect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
