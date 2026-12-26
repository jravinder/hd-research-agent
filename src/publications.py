"""Canonical publication records and reproducible, artifact-backed workspace data.

Publication status is independent of run state: a partial run or an unbuilt
design can have a published report. Review hashes are manually approved inputs,
never regenerated here. Callers must escape prose when rendering HTML.
"""

from datetime import date, datetime
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_FIELDS = (
    "id", "number", "status", "title", "question", "method", "summary",
    "limitations", "run_state", "published_date", "model", "report", "results", "page",

)

# History links are optional so older records and tests still load.
# When present they are validated and copied into the public workspace.
OPTIONAL_FIELDS = ("version", "supersedes", "superseded_by")


def _unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result



def canonical_publications(records):
    """Latest complete head of each lineage.

    A record with superseded_by is history. A partial run is never featured,
    even if nothing points at it yet. Design studies can be canonical when
    the write-up itself is the finished result.
    """
    heads = []
    for row in records:
        if not isinstance(row, dict):
            continue
        if row.get("status") == "draft":
            continue
        if row.get("superseded_by"):
            continue
        if row.get("run_state") == "partial":
            continue
        heads.append(row)
    return heads


def superseded_publications(records):
    """Published history, oldest experiment number first."""
    rows = [
        row for row in records
        if isinstance(row, dict) and row.get("status") != "draft" and row.get("superseded_by")
    ]
    return sorted(rows, key=lambda row: (row.get("number") or 0, row.get("version") or 1, row.get("id") or ""))


def load_publications(root=ROOT) -> list[dict]:
    """Load all records, including drafts; consumers explicitly filter status."""
    records = json.loads((Path(root) / "data/experiments.json").read_text(encoding="utf-8"),
                         object_pairs_hook=_unique_keys)
    if not isinstance(records, list) or any(not isinstance(row, dict) for row in records):
        raise ValueError("experiments.json must contain a list of publication objects")
    return records


def _safe_path(root, value, pattern):
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        return False
    if any(part in ("", ".", "..") for part in value.split("/")):
        return False
    return (root / value).resolve().is_relative_to(root.resolve())


def _report_date(text):
    match = re.search(r"\*\*Date:\*\*\s*([^\n]+)", text)
    if match:
        recorded = match.group(1).strip()
    else:
        match = re.search(r"Experiment #\d+\s*\|\s*([^\n*]+)", text)
        recorded = match.group(1).strip() if match else ""
    for fmt in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(recorded, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def validate_publications(root=ROOT) -> list[str]:
    """Return actionable failures without fetching data or changing review hashes."""
    root = Path(root)
    try:
        records = load_publications(root)
    except (OSError, ValueError) as exc:
        return [f"registry: {exc}"]
    errors = []
    seen = {key: set() for key in ("id", "report", "page")}
    registered = set()
    patterns = {
        "report": r"data/experiment_[A-Za-z0-9_-]+_report\.md",
        "results": r"data/[A-Za-z0-9_-]+\.json",
        "page": r"experiment-[1-9][0-9]*\.html",
        "image": r"[A-Za-z0-9_-]+(?:/[A-Za-z0-9_.-]+)*\.(?:png|jpg|jpeg|webp)",
    }
    for index, record in enumerate(records):
        label = f"publication[{index}] {record.get('id', '?')}"

        def fail(message):
            errors.append(f"{label}: {message}")

        for field in PUBLIC_FIELDS:
            if field not in record:
                fail(f"missing field {field}")
        for field in ("title", "question", "method", "summary", "model"):
            if not isinstance(record.get(field), str) or not record[field].strip():
                fail(f"{field} must be nonempty text")
        limits = record.get("limitations")
        if not isinstance(limits, list) or not limits or any(
            not isinstance(item, str) or not item.strip() for item in limits
        ):
            fail("limitations must be a nonempty list of text")
        identifier = record.get("id")
        id_match = re.fullmatch(r"EXP-([0-9]{3,})(?:-[A-Z0-9]+)*", identifier) if isinstance(identifier, str) else None
        number = record.get("number")
        if type(number) is not int or number < 1:
            fail("number must be a positive integer")
        if not id_match or int(id_match.group(1)) != number:
            fail("id must be an EXP identifier matching number")
        status = record.get("status")
        if status not in ("published", "draft"):
            fail("status must be published or draft")
        if record.get("run_state") not in ("completed", "partial", "design", "blocked"):
            fail("run_state must be completed, partial, design or blocked")
        version = record.get("version", 1)
        if type(version) is not int or version < 1:
            fail("version must be a positive integer")
        for link_field in ("supersedes", "superseded_by"):
            link = record.get(link_field)
            if link is None:
                continue
            if not isinstance(link, str) or not link.strip():
                fail(f"{link_field} must be an experiment id or null")
        if status == "published" and record.get("run_state") == "partial" and not record.get("superseded_by"):
            fail("a published partial run must be superseded by a complete version")
        recorded = record.get("published_date")
        try:
            if not isinstance(recorded, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", recorded):
                raise ValueError()
            date.fromisoformat(recorded)
        except ValueError:
            fail("published_date must be a valid YYYY-MM-DD date")

        for field in seen:
            value = record.get(field)
            if isinstance(value, str):
                if value in seen[field]:
                    fail(f"duplicate {field}: {value}")
                seen[field].add(value)
        valid_paths = {}
        for field, pattern in patterns.items():
            value = record.get(field)
            if value is None and (field != "report" or status == "draft"):
                continue
            if not _safe_path(root, value, pattern):
                fail(f"invalid {field} path: {value!r}")
                continue
            valid_paths[field] = value
            if field == "report":
                registered.add(value)
                report_number = re.match(r"data/experiment_([0-9]+)(?:_|$)", value)
                if not report_number or int(report_number.group(1)) != number:
                    fail("report must match experiment number")
            if field == "page" and value != f"experiment-{number}.html":
                fail("page must match experiment number")
            if status == "published" and not (root / value).is_file():
                fail(f"missing published {field}: {value}")
        if "image" in record or "image_alt" in record:
            if number != 11 or "image" not in valid_paths:
                fail("image is only supported for Experiment 11's local figure")
            if not isinstance(record.get("image_alt"), str) or not record["image_alt"].strip():
                fail("image_alt must describe the figure")

        reviewed = record.get("reviewed_sources")
        if not isinstance(reviewed, dict):
            fail("reviewed_sources must be a path-to-sha256 mapping")
            reviewed = {}
        expected = set(valid_paths.values())
        for path, digest in reviewed.items():
            if path not in expected:
                fail(f"unexpected reviewed source path: {path!r}")
                continue
            if not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest):
                fail(f"invalid sha256 for {path}")
                continue
            artifact = root / path
            if artifact.is_file():
                try:
                    actual = hashlib.sha256(artifact.read_bytes()).hexdigest()
                    if actual != digest:
                        fail(f"stale reviewed source: {path}; review copy and explicitly update sha256")
                except OSError as exc:
                    fail(f"cannot read reviewed source {path}: {exc}")
        if status == "published":
            for path in sorted(expected - reviewed.keys()):
                fail(f"missing reviewed sha256: {path}")
            report = valid_paths.get("report")
            if report and (root / report).is_file():
                try:
                    if _report_date((root / report).read_text(encoding="utf-8")) != recorded:
                        fail("published_date does not match report-recorded date")
                except (OSError, UnicodeError) as exc:
                    fail(f"cannot read report: {exc}")
    by_id = {}
    for record in records:
        ident = record.get("id")
        if isinstance(ident, str):
            by_id.setdefault(ident, record)
    for record in records:
        label = f"publication {record.get('id', '?')}"
        for field, back in (("supersedes", "superseded_by"), ("superseded_by", "supersedes")):
            link = record.get(field)
            if not isinstance(link, str):
                continue
            other = by_id.get(link)
            if other is None:
                errors.append(f"{label}: {field} points at missing id {link}")
                continue
            if other.get("number") != record.get("number"):
                errors.append(f"{label}: {field} must stay on the same experiment number")
            if other.get(back) != record.get("id"):
                errors.append(f"{label}: {field} is not reciprocated by {link}")
            if (field == "superseded_by" and type(record.get("version", 1)) is int
                    and type(other.get("version", 1)) is int
                    and other.get("version", 1) <= record.get("version", 1)):
                errors.append(f"{label}: successor {link} must have a higher version")
    for report in sorted((root / "data").glob("experiment_*_report.md")):
        relative = report.relative_to(root).as_posix()
        if relative not in registered:
            errors.append(f"unregistered experiment report: {relative}")
    return errors


def _pmid(value):
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        return None
    value = str(value).strip()
    if not re.fullmatch(r"[0-9]+", value) or int(value) <= 0:
        return None
    return str(int(value))


def build_workspace(root=ROOT) -> dict:
    """Build published evidence and count only distinct, usable source passages.

    A full-text paper has at least one non-Abstract, nonempty section chunk.
    Metadata-only papers do not count as readable evidence. Passage identity is
    (normalized PMID, exact text), independent of section labels.
    """
    root = Path(root)
    failures = validate_publications(root)
    if failures:
        raise ValueError("Publication validation failed:\n" + "\n".join(failures))
    records = [row for row in load_publications(root) if row["status"] == "published"]
    kb = json.loads((root / "data/knowledge_base.json").read_text(encoding="utf-8"))
    corpus = json.loads((root / "data/corpus.json").read_text(encoding="utf-8"))
    papers, full_text, passages = set(), set(), set()
    for chunk in kb["chunks"]:
        pmid = _pmid(chunk.get("pmid"))
        text = chunk.get("text")
        if pmid is None or not isinstance(text, str) or not text.strip():
            continue
        papers.add(pmid)
        passages.add((pmid, text))
        section = chunk.get("section")
        if isinstance(section, str) and section.strip() and section.strip().casefold() != "abstract":
            full_text.add(pmid)
    corpus_rows = corpus["papers"]
    items = corpus_rows.items() if isinstance(corpus_rows, dict) else ((None, row) for row in corpus_rows)
    corpus_ids = {_pmid(row.get("pmid")) or _pmid(key) for key, row in items}
    corpus_ids.discard(None)
    return {
        "schema_version": 1,
        "stats": {
            "experiments": len({row["number"] for row in records}),
            "publications": len(records), "papers": len(papers),
            "full_text_papers": len(full_text), "abstract_only_papers": len(papers - full_text),
            "passages": len(passages), "corpus_papers": len(corpus_ids),
        },
        "publications": [
            {field: row[field] for field in (*PUBLIC_FIELDS, *OPTIONAL_FIELDS, "image", "image_alt") if field in row}
            for row in records
        ],
    }


def workspace_bytes(workspace):
    """Stable UTF-8 serialization shared by writing and the freshness check."""
    return (json.dumps(workspace, ensure_ascii=True, indent=2) + "\n").encode("utf-8")


def write_workspace(root=ROOT):
    """Validate and write data/research_workspace.json; return its path."""
    root = Path(root)
    output = root / "data/research_workspace.json"
    payload = workspace_bytes(build_workspace(root))
    fd, name = tempfile.mkstemp(prefix=f".{output.name}.", dir=output.parent)
    temporary = Path(name)
    try:
        os.close(fd)
        temporary.write_bytes(payload)
        os.replace(temporary, output)
    finally:
        temporary.unlink(missing_ok=True)
    return output
