#!/usr/bin/env python3
"""Create the static directory Vercel should publish."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from check_site_links import LinkCollector, check_local
from public_assets import (PUBLIC_DATA_FILES, PUBLIC_MEDIA_FILES,
                           PUBLIC_ROOT_ASSETS, is_public_path)


ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
sys.path.insert(0, str(ROOT / "src"))
from publications import build_workspace, workspace_bytes
from build_site import build_experiments_html


def _validate_workspace() -> None:
    try:
        workspace = build_workspace(ROOT)
        expected = workspace_bytes(workspace)
        output = ROOT / "data/research_workspace.json"
        if not output.is_file() or output.read_bytes() != expected:
            raise ValueError("Research workspace is stale; run scripts/build_research_workspace.py")
        records = workspace["publications"]
        index = (ROOT / "index.html").read_text(encoding="utf-8")
        links = LinkCollector()
        links.feed(index)
        stale_empty = not records and any(
            urlsplit(value).path == "research.html" and "experiment" in parse_qs(urlsplit(value).query)
            for _, value in links.links
        )
        if stale_empty or (records and build_experiments_html(records) not in index):
            raise ValueError("The homepage experiment catalog is stale; run src/build_site.py --no-deploy")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"Publication validation failed: {exc}") from exc


def copy_file(path: Path, destination: Path) -> None:
    # copy2 follows symlinks. A repository symlink in media or data could
    # otherwise publish a file outside the reviewed static asset tree.
    if path.is_symlink():
        raise ValueError(f"Refusing symlinked public asset: {path}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, destination)


def copy_tree(source: Path, destination: Path, *, skip_names: set[str] | None = None) -> None:
    skip_names = skip_names or set()
    for path in source.rglob("*"):
        if not path.is_file() or path.name in skip_names:
            continue
        copy_file(path, destination / path.relative_to(source))


def copy_public_media(destination: Path) -> None:
    """Publish only the media files registered in PUBLIC_MEDIA_FILES."""
    for relative in sorted(PUBLIC_MEDIA_FILES):
        source = ROOT / relative
        if source.exists():
            copy_file(source, destination / relative)


def copy_public_data(destination: Path) -> None:
    """Publish runtime data and registered study artifacts only."""
    data = ROOT / "data"
    for name in PUBLIC_DATA_FILES:
        source = data / name
        if source.is_file():
            copy_file(source, destination / "data" / name)
    workspace = json.loads((data / "research_workspace.json").read_text())
    for record in workspace["publications"]:
        for field in ("report", "results"):
            value = record.get(field)
            if not value:
                continue
            path = Path(value)
            if path.parts[:1] != ("data",) or len(path.parts) != 2 or path.name in {".", ".."}:
                raise SystemExit(f"Invalid publication artifact: {value}")
            copy_file(ROOT / path, destination / path)


def _regenerate_seo() -> None:
    """Refresh sitemap.xml + robots.txt from the current page set."""
    try:
        import generate_seo  # same scripts/ dir
        generate_seo.main()
    except Exception as exc:  # never block the build on SEO
        print(f"SEO regen skipped: {exc}")


def main() -> None:
    _validate_workspace()
    _regenerate_seo()
    # Keep the last valid output intact until every copy and link check passes.
    with tempfile.TemporaryDirectory(prefix=".public-build-", dir=ROOT) as temporary:
        stage = Path(temporary) / "public"
        stage.mkdir()

        # Only registered pages publish: an unlisted file at the root stays off
        # the site even if someone leaves it in the working tree.
        for html in ROOT.glob("*.html"):
            if is_public_path(ROOT, Path(html.name)):
                copy_file(html, stage / html.name)

        for asset_name in PUBLIC_ROOT_ASSETS - {"version.json"}:
            src = ROOT / asset_name
            if src.exists():
                copy_file(src, stage / asset_name)

        copy_public_data(stage)
        copy_public_media(stage)

        revision = os.environ.get("VERCEL_GIT_COMMIT_SHA") or subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True,
        ).strip()
        if not re.fullmatch(r"[0-9a-fA-F]{40}", revision):
            raise SystemExit("Cannot publish without a valid Git revision")
        (stage / "version.json").write_text(json.dumps({"revision": revision}) + "\n")

        failures = check_local(stage, skip_api=True, source_root=ROOT)
        if failures:
            raise SystemExit("Static output validation failed:\n" + "\n".join(failures))

        previous = Path(temporary) / "previous"
        if PUBLIC.exists():
            os.replace(PUBLIC, previous)
        try:
            os.replace(stage, PUBLIC)
        except BaseException:
            if previous.exists():
                os.replace(previous, PUBLIC)
            raise


if __name__ == "__main__":
    main()
