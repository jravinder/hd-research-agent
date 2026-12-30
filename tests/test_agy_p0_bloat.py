"""Regression tests for P0 reliability fixes and repository bloat cleanup."""

import json
import sys
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import clinical_validator  # noqa: E402


def test_clinical_validator_non_hd_fallback_stops_after_first_page():
    """Common drugs (e.g. Tocilizumab) have >400 non-HD trials; hd_only=False only
    needs up to 3 samples and must not paginate into MAX_CTGOV_PAGES failure."""
    calls = []

    def fake_get(url, params=None, timeout=20):
        calls.append(dict(params or {}))
        resp = Mock(ok=True)
        resp.json.return_value = {
            "studies": [
                {
                    "protocolSection": {
                        "identificationModule": {"nctId": "NCT00000001", "briefTitle": "Non-HD trial"},
                        "statusModule": {"overallStatus": "COMPLETED"},
                        "designModule": {"phases": ["PHASE3"]},
                        "armsInterventionsModule": {"interventions": [{"name": "Tocilizumab"}]},
                    }
                }
            ],
            "nextPageToken": "page-2-token",
        }
        return resp

    with patch.object(clinical_validator.requests, "get", side_effect=fake_get):
        rows = clinical_validator.query_ctgov("Tocilizumab", hd_only=False)
    assert len(calls) == 1, f"Expected 1 page for hd_only=False, got {len(calls)}"
    assert len(rows) == 1 and rows[0]["nct_id"] == "NCT00000001"


def test_daily_update_runs_knowledge_base_before_build_site():
    wf = (ROOT / ".github/workflows/daily-update.yml").read_text()
    kb_idx = wf.index("python src/knowledge_base.py --max-new 10")
    build_idx = wf.index("python src/build_site.py --no-deploy --refresh-data")
    assert kb_idx < build_idx, "knowledge_base.py must run before build_site.py so research_workspace.json stays fresh"
    assert "data/pipeline_log.json" in wf, "daily-update.yml must stage data/pipeline_log.json"
    assert "pytest" in wf, "daily-update.yml must install pytest"


def test_experiment_12_through_26_load_tailwind():
    for n in range(12, 27):
        page = (ROOT / f"experiment-{n}.html").read_text()
        assert "cdn.tailwindcss.com" in page, f"experiment-{n}.html missing Tailwind CSS"


def test_target_rankings_has_only_curated_targets():
    data = json.loads((ROOT / "data/target_rankings.json").read_text())
    symbols = {row["symbol"] for row in data.get("targets", [])}
    assert symbols, "target_rankings.json should not be empty"
    assert "IGLON5 AUTOANTIGEN" not in symbols
    for row in data["targets"]:
        assert row["full_name"], f"Missing full_name for {row['symbol']}"
        assert len(row["symbol"]) <= 12, f"Non-symbol target leaked: {row['symbol']}"


def test_public_repo_has_no_private_credit_plans_and_trimmed_vercel_bundle():
    assert not (ROOT / "docs/credits").exists(), "Private credit plans with GCP IDs/contacts must not be in public repo"
    vercel = json.loads((ROOT / "vercel.json").read_text())
    inc = vercel["functions"]["api/chat.py"]["includeFiles"]
    assert "src/**" not in inc, "vercel.json should not bundle all unused src/ experiment runners into api/chat.py"


def test_dashboard_avoids_full_kb_fetch_and_hardcoded_active_status():
    # The dashboard was retired on 2026-12-28 and now only redirects, so it
    # fetches nothing, which covers the original concern outright.
    html = (ROOT / "dashboard.html").read_text()
    assert "<title>" in html
    assert 'href="shared.css"' in html
    assert "fetch(" not in html
    assert "url=index.html" in html


if __name__ == "__main__":
    test_clinical_validator_non_hd_fallback_stops_after_first_page()
    test_daily_update_runs_knowledge_base_before_build_site()
    test_experiment_12_through_26_load_tailwind()
    test_target_rankings_has_only_curated_targets()
    test_public_repo_has_no_private_credit_plans_and_trimmed_vercel_bundle()
    test_dashboard_avoids_full_kb_fetch_and_hardcoded_active_status()
    print("All agy p0/bloat tests passed.")
