"""A partial vector upload must not look like a completed index build."""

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
from src import vector_upstash


class VectorBuildTests(unittest.TestCase):
    def test_complete_build_succeeds(self):
        with tempfile.TemporaryDirectory() as directory:
            kb = Path(directory) / "knowledge_base.json"
            kb.write_text(json.dumps({"chunks": [
                {"pmid": "1", "title": "First", "text": "one"},
            ]}))
            index = Mock()
            with (patch.object(vector_upstash, "KB_FILE", kb),
                  patch.object(vector_upstash, "get_upstash_client", return_value=index),
                  patch.object(vector_upstash, "get_embedding", return_value=[0.1]),
                  patch.object(vector_upstash.time, "sleep")):
                vector_upstash.build()
            self.assertEqual(len(index.upsert.call_args.kwargs["vectors"]), 1)

    def test_embedding_failure_fails_build(self):
        with tempfile.TemporaryDirectory() as directory:
            kb = Path(directory) / "knowledge_base.json"
            kb.write_text(json.dumps({"chunks": [
                {"pmid": "1", "title": "First", "text": "one"},
                {"pmid": "2", "title": "Second", "text": "two"},
            ]}))
            index = Mock()
            with (patch.object(vector_upstash, "KB_FILE", kb),
                  patch.object(vector_upstash, "get_upstash_client", return_value=index),
                  patch.object(vector_upstash, "get_embedding", side_effect=[[0.1], None]),
                  patch.object(vector_upstash.time, "sleep")):
                with self.assertRaisesRegex(RuntimeError, "incomplete"):
                    vector_upstash.build()
            self.assertEqual(len(index.upsert.call_args.kwargs["vectors"]), 1)

    def test_upload_failure_fails_build(self):
        with tempfile.TemporaryDirectory() as directory:
            kb = Path(directory) / "knowledge_base.json"
            kb.write_text(json.dumps({"chunks": [
                {"pmid": "1", "title": "First", "text": "one"},
            ]}))
            index = Mock()
            index.upsert.side_effect = RuntimeError("service unavailable")
            with (patch.object(vector_upstash, "KB_FILE", kb),
                  patch.object(vector_upstash, "get_upstash_client", return_value=index),
                  patch.object(vector_upstash, "get_embedding", return_value=[0.1]),
                  patch.object(vector_upstash.time, "sleep")):
                with self.assertRaisesRegex(RuntimeError, "incomplete"):
                    vector_upstash.build()


if __name__ == "__main__":
    unittest.main()
