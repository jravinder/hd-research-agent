"""Explicit public files shared by Vercel packaging and Cloud Run serving."""

import json
from functools import lru_cache
from pathlib import Path

PUBLIC_DATA_FILES = {
    "data.json", "knowledge_base.json", "hypotheses_tracker.json",
    "clinical_validation.json", "research_workspace.json", "experiments.json",
    "corpus.json", "papers_full.json", "preprints.json",
    "target_rankings.json", "funding.json", "convergence.json",
    "evidence_brief.json", "evidence_brief.md", "falsification_report.json",
    "falsification_report.md", "citation_validation.json",
    "pipeline_component_status.json",
}
PUBLIC_ROOT_ASSETS = {
    "shared.css", "shared.js", "analytics.js", "research-workspace.css",
    "research-workspace.js", "favicon.svg", "og-image.svg",
    "sitemap.xml", "robots.txt", "version.json",
}


@lru_cache(maxsize=4)
def published_artifacts(root: Path) -> frozenset[Path]:
    workspace = json.loads((root / "data/research_workspace.json").read_text())
    paths = set()
    for record in workspace["publications"]:
        for field in ("report", "results"):
            value = record.get(field)
            if not value:
                continue
            path = Path(value)
            if len(path.parts) != 2 or path.parts[0] != "data":
                raise ValueError(f"Invalid publication artifact: {value}")
            paths.add(path)
    return frozenset(paths)


def is_public_path(root: Path, relative: Path) -> bool:
    """Match the site's named public data and registered publication artifacts."""
    parts = relative.parts
    if not parts or any(part.startswith(".") for part in parts):
        return False
    if len(parts) == 1:
        return relative.suffix == ".html" or relative.name in PUBLIC_ROOT_ASSETS
    if len(parts) == 2 and parts[0] == "data":
        return parts[1] in PUBLIC_DATA_FILES or relative in published_artifacts(root)
    if parts[0] == "media":
        return relative.name != "VIDEO_SCRIPT.md"
    return False
