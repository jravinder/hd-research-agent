#!/usr/bin/env python3
"""Create the static directory Vercel should publish."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

from check_site_links import check_local


ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"


def copy_file(path: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)


def copy_tree(source: Path, destination: Path, *, skip_names: set[str] | None = None) -> None:
    skip_names = skip_names or set()
    for path in source.rglob("*"):
        if not path.is_file() or path.name in skip_names:
            continue
        copy_file(path, destination / path.relative_to(source))


def _regenerate_seo() -> None:
    """Refresh sitemap.xml + robots.txt from the current page set."""
    try:
        import generate_seo  # same scripts/ dir
        generate_seo.main()
    except Exception as exc:  # never block the build on SEO
        print(f"SEO regen skipped: {exc}")


def main() -> None:
    _regenerate_seo()
    if PUBLIC.exists():
        shutil.rmtree(PUBLIC)
    PUBLIC.mkdir()

    for html in ROOT.glob("*.html"):
        copy_file(html, PUBLIC / html.name)

    for asset_name in ("shared.css", "shared.js", "favicon.svg", "og-image.svg",
                       "sitemap.xml", "robots.txt"):
        src = ROOT / asset_name
        if src.exists():
            copy_file(src, PUBLIC / asset_name)

    copy_tree(ROOT / "data", PUBLIC / "data")
    copy_tree(ROOT / "media", PUBLIC / "media", skip_names={"VIDEO_SCRIPT.md"})

    revision = os.environ.get("VERCEL_GIT_COMMIT_SHA") or subprocess.check_output(
        ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
    ).strip()
    if not re.fullmatch(r"[0-9a-fA-F]{40}", revision):
        raise SystemExit("Cannot publish without a valid Git revision")
    (PUBLIC / "version.json").write_text(json.dumps({"revision": revision}) + "\n")

    failures = check_local(PUBLIC, skip_api=True, source_root=ROOT)
    if failures:
        raise SystemExit("Static output validation failed:\n" + "\n".join(failures))


if __name__ == "__main__":
    main()
