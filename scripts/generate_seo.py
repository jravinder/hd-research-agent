"""Generate sitemap.xml and robots.txt for the HD Research Hub.

Discovers all *.html pages at the repo root and emits a sitemap plus a
robots.txt that points to it. Run before deploy (wired into
prepare_vercel_static.py). Keeps SEO metadata in sync with the real page set
instead of a hand-maintained list that silently rots.

Usage: python3 scripts/generate_seo.py
"""

from pathlib import Path

ROOT = Path(__file__).parent.parent
BASE_URL = "https://hdresearch.xyz"

# Pages that shouldn't be indexed (utility / legal-only shells).
from public_assets import PUBLIC_HTML_FILES  # noqa: E402

EXCLUDE = {"workspace.html", "studio.html", "dashboard.html", "404.html"}  # 404 is an error page, not content.

# Rough priority: homepage highest, experiments + hypotheses high (shareable
# content), legal/utility low.
def priority_for(name: str) -> str:
    if name == "index.html":
        return "1.0"
    if name.startswith("experiment-") or name in {"hypotheses.html", "chat.html", "research.html"}:
        return "0.8"
    if name in {"privacy.html", "terms.html"}:
        return "0.3"
    return "0.6"


def main():
    pages = sorted(p.name for p in ROOT.glob("*.html")
                   if p.name not in EXCLUDE and p.name in PUBLIC_HTML_FILES)

    # sitemap.xml
    urls = []
    for name in pages:
        loc = f"{BASE_URL}/" if name == "index.html" else f"{BASE_URL}/{name}"
        urls.append(
            "  <url>\n"
            f"    <loc>{loc}</loc>\n"
            f"    <priority>{priority_for(name)}</priority>\n"
            "  </url>"
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(sitemap)

    # robots.txt
    robots = (
        "User-agent: *\n"
        "Allow: /\n"
        + "".join(f"Disallow: /{n}\n" for n in sorted(EXCLUDE))
        + f"\nSitemap: {BASE_URL}/sitemap.xml\n"
    )
    (ROOT / "robots.txt").write_text(robots)

    print(f"Wrote sitemap.xml ({len(pages)} urls) and robots.txt")


if __name__ == "__main__":
    main()
