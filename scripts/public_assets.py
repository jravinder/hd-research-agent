"""Explicit public files shared by Vercel packaging and Cloud Run serving."""

import json
from functools import lru_cache
from pathlib import Path

# Every file under the repository root that the live site is allowed to serve.
# A page or media file has to be registered here before it can publish, so an
# unlisted file (private notes, a scan, a draft page) cannot reach the site by
# accident. Add a new page here in the same change that creates it.
PUBLIC_HTML_FILES = frozenset({
    "404.html", "about.html", "accuracy.html", "alphagenome.html", "chat.html", "claims.html",
    "collaborate.html", "dashboard.html", "experiment-1.html", "experiment-10.html",
    "experiment-11.html", "experiment-12.html", "experiment-13.html", "experiment-14.html",
    "experiment-15.html", "experiment-16.html", "experiment-17.html", "experiment-18.html",
    "experiment-19.html", "experiment-2.html", "experiment-20.html", "experiment-21.html",
    "experiment-22.html", "experiment-23.html", "experiment-24.html", "experiment-25.html",
    "experiment-26.html", "experiment-3.html", "experiment-4.html", "experiment-7.html",
    "experiment-8.html", "experiment-9.html", "guide.html", "how-it-works.html",
    "hypotheses.html", "index.html", "journey.html", "landscape.html", "learn.html", "map.html",
    "microbot-delivery.html", "outlook.html", "privacy.html", "programmes.html",
    "research.html", "start.html", "studio.html", "targets.html", "terms.html", "workspace.html"
})

PUBLIC_MEDIA_FILES = frozenset({
    "media/demo_figure.png", "media/experiment-11/collaboration-brief-chorea-footwear.pdf",
    "media/experiment-11/fig1_side_profile.png", "media/experiment-11/fig2_recovery_base.png",
    "media/experiment-11/fig3_sole_section.png",
    "media/experiment-11/fig4_margin_of_stability.png",
    "media/experiment-11/fig5_flare_tradeoff.png",
    "media/experiment-11/fig6_collab_pipeline.png",
    "media/experiment-11/lab/concept-poster-v2.png",
    "media/experiment-11/lab/concept-poster-v3.png",
    "media/experiment-11/lab/concept-poster.png", "media/experiment-11/lab/lab.css",
    "media/experiment-11/lab/lab.mjs", "media/experiment-11/lab/model.mjs",
    "media/experiment-11/lab/scene.mjs", "media/experiment-11/lab/vendor/PROVENANCE.md",
    "media/experiment-11/lab/vendor/three/LICENSE",
    "media/experiment-11/lab/vendor/three/build/three.core.min.js",
    "media/experiment-11/lab/vendor/three/build/three.module.min.js",
    "media/experiment-11/lab/vendor/three/examples/jsm/controls/OrbitControls.js",
    "media/experiment-11/lab/vendor/three/package.json", "media/kaggle-thumbnail.png",
    "media/microbot-delivery/concept.css", "media/microbot-delivery/delivery-path-mobile.svg",
    "media/microbot-delivery/delivery-path.svg", "media/microbot-delivery/share.png",
    "media/microbot-delivery/walkthrough.js"
})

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
        return relative.name in PUBLIC_HTML_FILES or relative.name in PUBLIC_ROOT_ASSETS
    if len(parts) == 2 and parts[0] == "data":
        return parts[1] in PUBLIC_DATA_FILES or relative in published_artifacts(root)
    if parts[0] == "media":
        return relative.as_posix() in PUBLIC_MEDIA_FILES
    return False
