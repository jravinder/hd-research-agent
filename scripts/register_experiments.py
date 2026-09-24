"""Register unregistered experiment reports in data/experiments.json.

Reads title, date, question, method, summary and limitations from each
report so the registry never invents content. Run from the repo root:

    python3 scripts/register_experiments.py
"""

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from publications import _report_date, load_publications  # noqa: E402

REGISTRY = ROOT / "data" / "experiments.json"
STANDARD_LIMIT = (
    "Scoring is a deterministic rule-based rubric, not an LLM-assisted or "
    "literature-search analysis; no live PubMed or ClinicalTrials.gov query was run."
)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def section(text, heading):
    match = re.search(rf"^## {heading}\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return match.group(1).strip() if match else ""


def first_paragraph(block):
    for para in re.split(r"\n\s*\n", block):
        para = " ".join(para.split())
        if para and not para.startswith(("|", "#", "-", "*", "!")):
            return para
    return " ".join(block.split())


def limitations(text):
    found = []
    for line in text.splitlines():
        if re.match(r"\s*-\s*-\d+:", line):
            found.append(re.sub(r"^\s*-\s*-\d+:\s*", "", line).strip())
    for match in re.finditer(r"\*\*Honest limitation:\*\*\s*([^\n]+)", text):
        found.append(match.group(1).strip())
    found.append(STANDARD_LIMIT)
    return list(dict.fromkeys(item for item in found if item))[:6]


def build_record(report):
    text = report.read_text(encoding="utf-8")
    number = int(re.match(r"experiment_(\d+)", report.name).group(1))
    title = re.search(r"^#\s*(.+)$", text, re.M).group(1)
    title = re.sub(r"^Experiment #\d+\s*[—:-]+\s*", "", title).strip()
    hypothesis = re.search(r"\*\*Hypothesis:\*\*\s*([^\n]+)", text)
    status = re.search(r"\*\*Status:\*\*\s*([^\n]+)", text)
    date = _report_date(text)
    if not date:
        raise SystemExit(f"{report}: no parseable date")
    results = report.with_name(report.name.replace("_report.md", "_results.json"))
    background = first_paragraph(section(text, "Background"))
    conclusions = first_paragraph(section(text, "Conclusions"))
    strategies = re.findall(r"^### (.+)$", section(text, "Strategies Evaluated"), re.M)
    question = (
        f"Does {strategies[0].strip()} score better than the tracked comparators "
        f"({'; '.join(s.strip() for s in strategies[1:])})?"
        if len(strategies) > 1
        else f"How does {title} score on evidence, feasibility and novelty against the tracked comparators?"
    )
    method = (
        f"Scored {len(strategies)} strategies with a deterministic rule-based rubric "
        f"across evidence, feasibility and novelty. {background}"
    )
    record = {
        "id": f"EXP-{number:03d}",
        "number": number,
        "status": "published",
        "title": title,
        "question": question,
        "method": method[:1200],
        "summary": conclusions[:1200] or background[:1200],
        "limitations": limitations(text),
        "run_state": "completed",
        "published_date": date,
        "model": status.group(1).strip() if status else "rule-based scoring",
        "report": report.relative_to(ROOT).as_posix(),
        "results": results.relative_to(ROOT).as_posix() if results.is_file() else None,
        "page": None,
        "reviewed_sources": {report.relative_to(ROOT).as_posix(): sha256(report)},
    }
    if results.is_file():
        record["reviewed_sources"][record["results"]] = sha256(results)
    else:
        del record["results"]
    return record


def main():
    records = load_publications(ROOT)
    registered = {row["report"] for row in records if row.get("report")}
    added = []
    for report in sorted((ROOT / "data").glob("experiment_*_report.md")):
        if report.relative_to(ROOT).as_posix() in registered:
            continue
        records.append(build_record(report))
        added.append(report.name)
    records.sort(key=lambda row: row["number"])
    REGISTRY.write_text(json.dumps(records, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"registered {len(added)} reports")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
