"""Re-pin reviewed source hashes after a reviewed edit to a published file.

Publication validation fails when a page, report or result changes without its
sha256 in data/experiments.json being updated. After reviewing the change, run:

    python3 scripts/pin_reviewed_sources.py experiment-12.html data/experiment_012_blocked_report.md

Only the listed paths are re-pinned, and only the hash strings change, so the
registry keeps its formatting.
"""

import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def pin(paths, root=ROOT):
    registry = root / "data" / "experiments.json"
    text = registry.read_text()
    records = json.loads(text)
    changed = []
    for path in paths:
        digest = hashlib.sha256((root / path).read_bytes()).hexdigest()
        for record in records:
            old = (record.get("reviewed_sources") or {}).get(path)
            if old and old != digest:
                before = f'{json.dumps(path)}: "{old}"'
                if text.count(before) != 1:
                    raise SystemExit(f"Cannot re-pin {path}: hash entry not found exactly once")
                text = text.replace(before, f'{json.dumps(path)}: "{digest}"')
                changed.append(path)
        if not any(path in (r.get("reviewed_sources") or {}) for r in records):
            raise SystemExit(f"{path} is not a reviewed source of any publication")
    if changed:
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=registry.parent,
                                             prefix=".experiments-", suffix=".json",
                                             delete=False) as handle:
                temporary = Path(handle.name)
                handle.write(text)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temporary, registry)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return changed


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    for path in pin(sys.argv[1:]):
        print(f"Re-pinned {path}")
