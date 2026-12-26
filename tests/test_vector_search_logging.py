"""The local vector builder must not print credentials from its Redis URL."""

import contextlib
import io
import unittest
from pathlib import Path
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import vector_search


class VectorSearchLoggingTests(unittest.TestCase):
    def test_build_does_not_log_redis_credentials(self):
        output = io.StringIO()
        with (patch.object(vector_search, "REDIS_URL", "redis://user:secret-password@redis.example:6379/0"),
              patch.object(vector_search, "KB_FILE", Path("/nonexistent/knowledge_base.json")),
              contextlib.redirect_stdout(output)):
            # A missing knowledge base fails the build; the banner is printed first.
            with self.assertRaises(RuntimeError):
                vector_search.build()

        self.assertNotIn("secret-password", output.getvalue())
        self.assertNotIn("redis://", output.getvalue())


if __name__ == "__main__":
    unittest.main()
