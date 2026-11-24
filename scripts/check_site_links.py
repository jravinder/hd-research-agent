#!/usr/bin/env python3
"""Validate HD Research Hub static pages and production routes.

The local mode catches links in generated HTML that point at files or API
routes that do not exist in the repo. The remote mode smoke-tests the deployed
site so stale Vercel deployments do not quietly keep serving 404s.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import unquote, urljoin, urlsplit
from urllib.request import Request, urlopen


CRITICAL_PAGE_PATHS = [
    "/",
    "/index.html",
    "/about.html",
    "/chat.html",
    "/research.html",
    "/guide.html",
    "/experiment-1.html",
    "/experiment-2.html",
    "/experiment-3.html",
    "/experiment-4.html",
]

CRITICAL_API_PATHS = [
    "/api/chat",
    "/api/translate",
]

# Runtime fetches in dashboard.html and hypotheses.html are not HTML links.
RUNTIME_JSON_PATHS = [
    "/data/data.json",
    "/data/knowledge_base.json",
    "/data/hypotheses_tracker.json",
    "/data/clinical_validation.json",
    "/data/research_workspace.json",
]

SITE_ORIGINS = {"https://hdresearch.xyz", "https://hd-research-agent.vercel.app"}
DEFAULT_BASE_URL = "https://hdresearch.xyz"
CSS_URL = re.compile(r"url\(\s*['\"]?([^)'\"]+)['\"]?\s*\)", re.IGNORECASE)


class LinkCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._collect(tag, attrs)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._collect(tag, attrs)

    def _collect(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if not value:
                continue
            if name in {"href", "src", "action", "poster"}:
                self.links.append((name, value))
            elif name == "style":
                self.links.extend(("style", url.strip()) for url in CSS_URL.findall(value))


def iter_html_links(path: Path) -> list[tuple[str, str]]:
    parser = LinkCollector()
    html = path.read_text(encoding="utf-8", errors="replace")
    parser.feed(html)
    return parser.links


def is_internal_url(raw_url: str, base_url: str = DEFAULT_BASE_URL) -> bool:
    raw_url = raw_url.strip()
    if not raw_url or raw_url.startswith("#"):
        return False
    parsed = urlsplit(raw_url)
    if parsed.scheme and parsed.scheme.lower() not in {"http", "https"}:
        return False
    if not parsed.netloc:
        return True
    absolute = urlsplit(urljoin(base_url, raw_url))
    origin = f"{absolute.scheme}://{absolute.netloc}".lower()
    base = urlsplit(base_url)
    return origin in SITE_ORIGINS | {f"{base.scheme}://{base.netloc}".lower()}


def published_routes(root: Path, base_url: str = DEFAULT_BASE_URL) -> list[str]:
    """Discover pages, linked resources, and explicitly required runtime JSON."""
    routes = set(CRITICAL_PAGE_PATHS)
    routes.update(RUNTIME_JSON_PATHS)
    routes.update(f"/{path.name}" for path in root.glob("*.html"))
    pending = list(routes)
    visited = set()
    while pending:
        route = pending.pop()
        if route in visited:
            continue
        visited.add(route)
        source = route_to_repo_path(root, route)
        if not source.is_file():
            continue
        if source.suffix == ".html":
            links = iter_html_links(source)
        elif source.suffix == ".css":
            links = [("url", url.strip()) for url in CSS_URL.findall(source.read_text())]
        else:
            continue
        for _, raw_url in links:
            if not is_internal_url(raw_url, base_url):
                continue
            path = urlsplit(urljoin(route, raw_url.strip())).path or "/"
            if path.startswith("/api/"):
                continue
            if path not in routes:
                routes.add(path)
                pending.append(path)
    return sorted(routes)


def route_to_repo_path(root: Path, route: str) -> Path:
    parsed = urlsplit(route)
    path = unquote(parsed.path)
    if path in {"", "/"}:
        return root / "index.html"
    if path.endswith("/"):
        return root / path.lstrip("/") / "index.html"
    return root / path.lstrip("/")


def api_route_exists(root: Path, route: str) -> bool:
    path = unquote(urlsplit(route).path)
    if not path.startswith("/api/"):
        return False
    name = path.removeprefix("/api/").removesuffix(".py")
    return bool(name) and (root / "api" / f"{name}.py").is_file()


def check_local(
    root: Path, *, skip_api: bool = False, source_root: Path | None = None,
    base_url: str = DEFAULT_BASE_URL,
) -> list[str]:
    failures: list[str] = []

    # Compare the output against the source manifest, including unlinked pages.
    for route in published_routes(source_root or root, base_url):
        target = route_to_repo_path(root, route)
        if not target.is_file():
            failures.append(f"published file missing: {route} -> {target.relative_to(root)}")

    if not skip_api:
        for route in CRITICAL_API_PATHS:
            if not api_route_exists(root, route):
                failures.append(f"critical API route missing: {route}")

    for source in sorted(root.glob("*.html")):
        source_route = f"/{source.name}"
        for attr, raw_url in iter_html_links(source):
            if not is_internal_url(raw_url, base_url):
                continue
            route = urljoin(source_route, raw_url)
            if skip_api and urlsplit(route).path.startswith("/api/"):
                continue
            if not skip_api and api_route_exists(root, route):
                continue
            target = route_to_repo_path(root, route)
            if not target.is_file():
                failures.append(
                    f"{source.name}: {attr}={raw_url!r} resolves to missing {urlsplit(route).path}"
                )

    return failures


def request_status(url: str, method: str, timeout: float) -> tuple[int | None, str]:
    headers = {"User-Agent": "hd-research-hub-smoke/1.0", "Cache-Control": "no-cache"}
    # Empty JSON exercises handler imports and validation without calling inference.
    data = b"{}" if method == "POST" else None
    if data is not None:
        headers["Content-Type"] = "application/json"
    request = Request(url, data=data, method=method, headers=headers)
    try:
        with urlopen(request, timeout=timeout) as response:
            if method == "GET" and response.geturl() != url:
                return None, f"redirected to {response.geturl()}"
            return response.status, response.reason
    except HTTPError as exc:
        with exc:
            if method == "POST" and exc.code == 400:
                if exc.headers.get_content_type().lower() != "application/json":
                    return None, "400 response was not application/json"
                try:
                    body = json.loads(exc.read(4096))
                except ValueError:
                    return None, "400 response was not valid JSON"
                error = body.get("error") if isinstance(body, dict) else None
                if not isinstance(error, str) or not error.strip():
                    return None, "400 response lacked a nonempty JSON error string"
            return exc.code, exc.reason
    except URLError as exc:
        return None, str(exc.reason)
    except TimeoutError:
        return None, "timed out"


def check_revision(
    base_url: str, expected: str, retries: int, retry_delay: float, timeout: float,
) -> list[str]:
    reason = "not checked"
    for attempt in range(retries):
        url = urljoin(base_url.rstrip("/") + "/", "version.json")
        request = Request(
            f"{url}?expected={expected}&attempt={attempt}&probe={time.time_ns()}",
            headers={"Cache-Control": "no-cache", "User-Agent": "hd-research-hub-smoke/1.0"},
        )
        try:
            with urlopen(request, timeout=timeout) as response:
                artifact = json.loads(response.read(4096))
            actual = artifact.get("revision") if isinstance(artifact, dict) else None
            if actual == expected:
                return []
            reason = f"expected revision {expected}, got {actual!r}"
        except HTTPError as exc:
            with exc:
                reason = str(exc)
        except (URLError, TimeoutError, ValueError) as exc:
            reason = str(exc)
        if attempt + 1 < retries:
            time.sleep(retry_delay)
    return [f"{base_url.rstrip('/')}/version.json: revision check failed: {reason}"]


def check_remote(
    base_url: str,
    page_paths: list[str],
    api_paths: list[str],
    retries: int,
    retry_delay: float,
    timeout: float,
    expected_revision: str | None = None,
) -> list[str]:
    failures: list[str] = []
    base_url = base_url.rstrip("/") + "/"
    if expected_revision:
        failures = check_revision(base_url, expected_revision, retries, retry_delay, timeout)
        if failures:
            return failures

    checks: list[tuple[str, str, set[int]]] = []
    checks.extend(("GET", path, set(range(200, 400))) for path in page_paths)
    checks.extend(("OPTIONS", path, set(range(200, 400))) for path in api_paths)
    checks.extend(("POST", path, {400}) for path in api_paths)

    for method, path, ok_statuses in checks:
        url = urljoin(base_url, path.lstrip("/"))
        last_status: int | None = None
        last_reason = ""
        for attempt in range(1, retries + 1):
            last_status, last_reason = request_status(url, method, timeout)
            if last_status in ok_statuses:
                break
            if attempt < retries:
                time.sleep(retry_delay)
        else:
            rendered_status = str(last_status) if last_status is not None else "network-error"
            failures.append(f"{method} {url} returned {rendered_status} {last_reason}".strip())

    if expected_revision:
        failures.extend(check_revision(base_url, expected_revision, 1, 0, timeout))
    return failures


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path, help="repo root to validate locally")
    parser.add_argument("--base-url", help="production or preview URL to smoke-test")
    parser.add_argument("--source-root", type=Path, help="source repo used to discover expected published files")
    parser.add_argument("--expected-revision", help="require this exact deployed Git SHA before and after probing")
    parser.add_argument("--path", action="append", dest="paths", help="page path to check remotely")
    parser.add_argument("--api-path", action="append", dest="api_paths", help="API path to check remotely")
    parser.add_argument("--retries", type=int, default=1)
    parser.add_argument("--retry-delay", type=float, default=10)
    parser.add_argument("--timeout", type=float, default=15)
    parser.add_argument("--skip-api", action="store_true", help="skip API source checks and remote API probes")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    failures: list[str] = []

    if not args.local and not args.base_url:
        args.local = Path(".")

    if args.local:
        root = args.local.resolve()
        failures.extend(check_local(root, skip_api=args.skip_api, source_root=args.source_root,
                                    base_url=args.base_url or DEFAULT_BASE_URL))

    if args.base_url:
        failures.extend(
            check_remote(
                args.base_url,
                args.paths or published_routes(args.source_root or args.local or Path("."), args.base_url),
                [] if args.skip_api else (args.api_paths or CRITICAL_API_PATHS),
                max(args.retries, 1),
                args.retry_delay,
                args.timeout,
                expected_revision=args.expected_revision,
            )
        )

    if failures:
        print("Site link check failed:")
        for failure in failures:
            print(f"  - {failure}")
        return 1

    print("Site link check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
