"""The local vector builder must not print credentials from its Redis URL."""

import contextlib
import io
import unittest
from pathlib import Path
from unittest.mock import patch

from src import vector_search


class VectorSearchLoggingTests(unittest.TestCase):
    def test_build_does_not_log_redis_credentials(self):
        output = io.StringIO()
        with (patch.object(vector_search, "REDIS_URL", "redis://user:secret-password@redis.example:6379/0"),
              patch.object(vector_search, "KB_FILE", Path("/nonexistent/knowledge_base.json")),
              contextlib.redirect_stdout(output)):
            vector_search.build()

        self.assertNotIn("secret-password", output.getvalue())
        self.assertNotIn("redis://", output.getvalue())


if __name__ == "__main__":
    unittest.main()
