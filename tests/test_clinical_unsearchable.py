"""No search term must never become a negative clinical-trial finding."""

import json
from unittest.mock import patch

import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))
_sys.path.insert(1, str(_Path(__file__).resolve().parents[1] / 'src'))
_sys.path.insert(2, str(_Path(__file__).resolve().parents[1] / 'scripts'))
from src import clinical_validator


def test_unsearchable_hypothesis_is_not_reported_as_no_trials(tmp_path, monkeypatch):
    tracker = tmp_path / "hypotheses_tracker.json"
    output = tmp_path / "clinical_validation.json"
    tracker.write_text(json.dumps({"hypotheses": [
        {"id": "h011", "drug": "Lipid modulators / cholesterol regulators"},
        {"id": "h100", "drug": "Exampledrug"},
    ]}))
    monkeypatch.setattr(clinical_validator, "TRACKER", tracker)
    monkeypatch.setattr(clinical_validator, "OUT", output)

    with patch.object(clinical_validator, "query_ctgov", return_value=[]) as query, \
            patch.object(clinical_validator.time, "sleep"):
        clinical_validator.validate()

    results = json.loads(output.read_text())["results"]
    assert results["h011"]["search_terms"] == []
    assert results["h011"]["verdict"] == "not_checked"
    assert results["h100"]["verdict"] == "no_trials_found"
    assert query.call_count == 2  # Only the searchable hypothesis was queried.
