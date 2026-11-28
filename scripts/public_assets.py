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

# Media is copied into deployment images, including untracked local files.
# Publish only assets deliberately registered here; a blanket media/ rule can
# expose private working notes or patient images added during research.
PUBLIC_MEDIA_FILES = frozenset({
    "media/demo_figure.png",
    "media/experiment-11/collaboration-brief-chorea-footwear.pdf",
    "media/experiment-11/fig1_side_profile.png",
    "media/experiment-11/fig2_recovery_base.png",
    "media/experiment-11/fig3_sole_section.png",
    "media/experiment-11/fig4_margin_of_stability.png",
    "media/experiment-11/fig5_flare_tradeoff.png",
    "media/experiment-11/fig6_collab_pipeline.png",
    "media/experiment-11/lab/concept-poster-v2.png",
    "media/experiment-11/lab/concept-poster-v3.png",
    "media/experiment-11/lab/concept-poster.png",
    "media/experiment-11/lab/lab.css",
    "media/experiment-11/lab/lab.mjs",
    "media/experiment-11/lab/model.mjs",
    "media/experiment-11/lab/scene.mjs",
    "media/experiment-11/lab/vendor/PROVENANCE.md",
    "media/experiment-11/lab/vendor/three/LICENSE",
    "media/experiment-11/lab/vendor/three/build/three.core.min.js",
    "media/experiment-11/lab/vendor/three/build/three.module.min.js",
    "media/experiment-11/lab/vendor/three/examples/jsm/controls/OrbitControls.js",
    "media/experiment-11/lab/vendor/three/package.json",
    "media/kaggle-thumbnail.png",
})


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
        return relative.as_posix() in PUBLIC_MEDIA_FILES
    return False
