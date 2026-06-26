#!/usr/bin/env python3
"""Validate HD Research Hub static pages and production routes.

The local mode catches links in generated HTML that point at files or API
routes that do not exist in the repo. The remote mode smoke-tests the deployed
site so stale Vercel deployments do not quietly keep serving 404s.
"""

from __future__ import annotations

import argparse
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

SKIP_SCHEMES = {"http", "https", "mailto", "tel", "sms", "javascript", "data", "blob"}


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
            if name in {"href", "src", "action"}:
                self.links.append((name, value))


def iter_html_links(path: Path) -> list[tuple[str, str]]:
    parser = LinkCollector()
    html = path.read_text(encoding="utf-8", errors="replace")
    parser.feed(html)
    return parser.links


def is_internal_url(raw_url: str) -> bool:
    raw_url = raw_url.strip()
    if not raw_url or raw_url.startswith("#") or raw_url.startswith("//"):
        return False
    parsed = urlsplit(raw_url)
    if parsed.scheme and parsed.scheme.lower() in SKIP_SCHEMES:
        return False
    return not parsed.netloc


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


def check_local(root: Path, *, skip_api: bool = False) -> list[str]:
    failures: list[str] = []

    for route in CRITICAL_PAGE_PATHS:
        target = route_to_repo_path(root, route)
        if not target.is_file():
            failures.append(f"critical page missing: {route} -> {target.relative_to(root)}")

    if not skip_api:
        for route in CRITICAL_API_PATHS:
            if not api_route_exists(root, route):
                failures.append(f"critical API route missing: {route}")

    for source in sorted(root.glob("*.html")):
        source_route = f"/{source.name}"
        for attr, raw_url in iter_html_links(source):
            if not is_internal_url(raw_url):
                continue
            route = urljoin(source_route, raw_url)
            if not skip_api and api_route_exists(root, route):
                continue
            target = route_to_repo_path(root, route)
            if not target.is_file():
                failures.append(
                    f"{source.name}: {attr}={raw_url!r} resolves to missing {urlsplit(route).path}"
                )

    return failures


def request_status(url: str, method: str, timeout: float) -> tuple[int | None, str]:
    request = Request(url, method=method, headers={"User-Agent": "hd-research-hub-smoke/1.0"})
    try:
        with urlopen(request, timeout=timeout) as response:
            return response.status, response.reason
    except HTTPError as exc:
        return exc.code, exc.reason
    except URLError as exc:
        return None, str(exc.reason)
    except TimeoutError:
        return None, "timed out"


def check_remote(
    base_url: str,
    page_paths: list[str],
    api_paths: list[str],
    retries: int,
    retry_delay: float,
    timeout: float,
) -> list[str]:
    failures: list[str] = []
    base_url = base_url.rstrip("/") + "/"

    checks: list[tuple[str, str, set[int]]] = []
    checks.extend(("GET", path, set(range(200, 400))) for path in page_paths)
    checks.extend(("OPTIONS", path, set(range(200, 400))) for path in api_paths)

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

    return failures


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path, help="repo root to validate locally")
    parser.add_argument("--base-url", help="production or preview URL to smoke-test")
    parser.add_argument("--path", action="append", dest="paths", help="page path to check remotely")
    parser.add_argument("--api-path", action="append", dest="api_paths", help="API path to check remotely")
    parser.add_argument("--retries", type=int, default=1)
    parser.add_argument("--retry-delay", type=float, default=10)
    parser.add_argument("--timeout", type=float, default=15)
    parser.add_argument("--skip-api", action="store_true", help="skip local API source checks")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    failures: list[str] = []

    if not args.local and not args.base_url:
        args.local = Path(".")

    if args.local:
        root = args.local.resolve()
        failures.extend(check_local(root, skip_api=args.skip_api))

    if args.base_url:
        failures.extend(
            check_remote(
                args.base_url,
                args.paths or CRITICAL_PAGE_PATHS,
                args.api_paths or CRITICAL_API_PATHS,
                max(args.retries, 1),
                args.retry_delay,
                args.timeout,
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
