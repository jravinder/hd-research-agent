"""Scheduled entry for experiment runs.

The daily job dry-runs unless HD_RUN_EXPERIMENTS=1 and an LLM is available.
It never writes a fabricated result.
"""

import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent))
from data_store import data_file_lock, replace_json
from llm_gate import llm_blocker

ROOT = Path(__file__).resolve().parents[2]
STATUS_FILE = ROOT / "data" / "pipeline_component_status.json"


def _load_status():
    if not STATUS_FILE.exists():
        return {}
    payload = json.loads(STATUS_FILE.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Component status must be a JSON object")
    return payload


def record(component, state, detail):
    STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
    with data_file_lock(STATUS_FILE):
        status = _load_status()
        status[component] = {
            "state": state,
            "detail": detail,
            "checked_at": datetime.now().isoformat(timespec="seconds"),
        }
        replace_json(STATUS_FILE, status)


def main(argv=None):
    import os
    argv = list(sys.argv[1:] if argv is None else argv)
    dry_run = "--run" not in argv and os.environ.get("HD_RUN_EXPERIMENTS") != "1"
    blocker = llm_blocker()
    if blocker:
        record("experiment_runner", "blocked", blocker)
        print(blocker)
        return 0
    if dry_run:
        detail = (
            "LLM backend is reachable. Dry run only. "
            "Set HD_RUN_EXPERIMENTS=1 to execute a real experiment script. "
            "No new results were written."
        )
        record("experiment_runner", "dry_run", detail)
        print(detail)
        return 0
    detail = (
        "HD_RUN_EXPERIMENTS=1 but this scheduler does not pick a science script automatically. "
        "Run the specific src/run_experiment_*.py that matches the hypothesis. "
        "No new results were written."
    )
    record("experiment_runner", "ready", detail)
    print(detail)
    return 0


if __name__ == "__main__":
    sys.exit(main())
