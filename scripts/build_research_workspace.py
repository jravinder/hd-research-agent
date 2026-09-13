#!/usr/bin/env python3
"""Build the evidence dataset, or fail when its committed output is stale."""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from publications import ROOT, build_workspace, workspace_bytes, write_workspace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--check", action="store_true", help="Check without writing any files")
    args = parser.parse_args()
    try:
        if args.check:
            expected = workspace_bytes(build_workspace(args.root))
            output = args.root / "data/research_workspace.json"
            if not output.is_file() or output.read_bytes() != expected:
                print("Research workspace is missing or stale; run scripts/build_research_workspace.py", file=sys.stderr)
                return 1
            print("Research workspace is current.")
        else:
            print(write_workspace(args.root))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
