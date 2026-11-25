"""Serialize updates shared by the data refresh and Paper Scout."""

import fcntl
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def data_file_lock(path: Path):
    """Keep read-modify-replace operations on data.json from racing."""
    with path.with_name(path.name + ".lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def replace_json(path: Path, value: dict):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent,
                                         prefix=".data-", suffix=".json", delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(value, handle, indent=2, default=str)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
