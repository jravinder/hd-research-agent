"""HDinHD access client.

HDinHD (https://www.hdinhd.org/, described at
https://enroll-hd.org/for-researchers/hdinhd/) curates perturbation studies,
omics, gene sets (HDSigDB), animal models, and GeM-HD genetics. The data
portal at https://explorer.hdinhd.org/ requires an approved account and OAuth.
This module probes that gate, refuses to invent rows when the gate is closed,
and can still normalize a caller-supplied catalog (tests use a synthetic fixture).
"""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import tempfile
from urllib.parse import urlsplit, urlunsplit

import requests

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "hdinhd_catalog.json"
ACCESS_LOG = ROOT / "data" / "hdinhd_access.json"

PORTAL = "https://explorer.hdinhd.org/"
ACCOUNT = "https://www.hdinhd.org/account-application/"
DESCRIBED_AT = "https://enroll-hd.org/for-researchers/hdinhd/"

KINDS = ("perturbation", "omics", "gene_set", "animal_model", "gem_hd")


def _stamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _public_url(url):
    """Keep only the public origin and path of an OAuth redirect."""
    if not url:
        return url
    parts = urlsplit(str(url))
    host = parts.hostname or ""
    if ":" in host and not host.startswith("["):
        host = f"[{host}]"
    if parts.port:
        host = f"{host}:{parts.port}"
    return urlunsplit((parts.scheme, host, parts.path, "", ""))


def probe_access(session=None, timeout=20):
    """Record what a logged-out client can actually reach. Does not log in."""
    client = session or requests
    checks = []
    for name, url in (
        ("description", DESCRIBED_AT),
        ("account_application", ACCOUNT),
        ("explorer", PORTAL),
    ):
        try:
            response = client.get(url, timeout=timeout, allow_redirects=True)
            final_url = _public_url(response.url)
            checks.append({
                "name": name,
                "url": url,
                "status": response.status_code,
                "final_url": final_url,
                "blocked": response.status_code in {401, 403} or "wp-login.php" in final_url,
            })
        except Exception as exc:
            checks.append({
                "name": name,
                "url": url,
                "status": None,
                "final_url": None,
                "blocked": True,
                "error": type(exc).__name__,
            })
    explorer = next(row for row in checks if row["name"] == "explorer")
    return {
        "probed_at": _stamp(),
        "checks": checks,
        "authenticated_api": False,
        "blocker": (
            "HDinHD Explorer requires an approved account and OAuth "
            f"(logged-out request ended at {explorer.get('final_url') or 'an error'}). "
            "Apply at the account form and accept the data-use agreement. "
            "No HDINHD_TOKEN or equivalent secret is configured, so no catalog rows were fetched."
        ),
        "degrees_of_possibility": [
            {
                "degree": "public description only",
                "available_now": True,
                "what": "The Enroll-HD page names perturbation studies, omics, gene sets, animal models, and GeM-HD GWAS summaries. Counts on that page are marketing copy and are not ingested as data.",
            },
            {
                "degree": "approved researcher account",
                "available_now": False,
                "what": "After account approval, Explorer can be used by a person. There is no documented anonymous bulk API for perturbation, omics, gene-set, animal-model, or GeM-HD tables.",
            },
            {
                "degree": "future tokenized ingest",
                "available_now": False,
                "what": "If CHDI exposes an export or a session cookie via HDINHD_TOKEN, ingest_catalog() already accepts that shape. Nothing is downloaded until that credential exists.",
            },
        ],
    }


def load_fixture(path=None):
    """Load the synthetic fixture. These rows are not HDinHD data."""
    fixture = Path(path) if path else FIXTURE
    payload = json.loads(fixture.read_text(encoding="utf-8"))
    if not payload.get("synthetic"):
        raise ValueError("Refusing a fixture that is not marked synthetic")
    return payload


def ingest_catalog(payload):
    """Normalize a catalog into the five HDinHD record kinds.

    A live probe result (with a blocker and no records) yields zero rows.
    """
    if not isinstance(payload, dict):
        raise ValueError("catalog must be an object")
    if payload.get("blocker") and "records" not in payload:
        return {"rows": [], "blocker": payload["blocker"], "source": payload.get("source", "live-probe")}
    rows = []
    for raw in payload.get("records") or []:
        if not isinstance(raw, dict):
            raise ValueError("catalog record must be an object")
        kind = raw.get("kind")
        if kind not in KINDS:
            raise ValueError(f"unsupported kind: {kind}")
        identifier = str(raw.get("id") or "").strip()
        label = str(raw.get("label") or "").strip()
        if not identifier or not label:
            raise ValueError("catalog record needs id and label")
        rows.append({
            "kind": kind,
            "id": identifier,
            "label": label,
            "organism": raw.get("organism") or None,
            "source": payload.get("source") or "unspecified",
            "synthetic": bool(payload.get("synthetic")),
        })
    return {"rows": rows, "blocker": payload.get("blocker"), "source": payload.get("source")}


def write_access_log(result, path=None):
    destination = Path(path) if path else ACCESS_LOG
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=destination.parent,
            prefix=f".{destination.name}.", delete=False,
        ) as handle:
            temporary = Path(handle.name)
            json.dump(result, handle, indent=2)
            handle.write("\n")
        os.replace(temporary, destination)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return destination
