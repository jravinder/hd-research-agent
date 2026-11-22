import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from clinical_validator import match_cached_trials


TRIALS = [
    {"nct_id": "NCT07537075", "title": "Open-label extension", "intervention": "SKY-0515", "status": "RECRUITING", "phase": "PHASE2"},
    {"nct_id": "NCT00000001", "title": "Natural history of NRF2 signalling", "intervention": "", "status": "RECRUITING"},
    {"nct_id": "NCT00000002", "title": "SKY-05150 unrelated", "intervention": "", "status": "RECRUITING"},
]


def test_matches_named_agent_in_intervention():
    hyps = [{"id": "h023", "drug": "SKY-0515 (oral RNA splicing modifier)"}]
    out = match_cached_trials(hyps, TRIALS)
    assert [t["nct_id"] for t in out["h023"][1]] == ["NCT07537075"]


def test_short_terms_and_partial_words_do_not_match():
    hyps = [{"id": "h021", "drug": "NR / NMN"}]
    assert match_cached_trials(hyps, TRIALS) == {}


def test_validate_from_cache_reads_alternate_snapshot(tmp_path, monkeypatch):
    import json
    import clinical_validator as cv

    tracker = tmp_path / "tracker.json"
    tracker.write_text(json.dumps({"hypotheses": [{"id": "h029", "drug": "Valbenazine (INGREZZA)"}]}))
    snap = tmp_path / "snapshot.json"
    snap.write_text(json.dumps({"last_updated": "2026-11-21T16:16:00", "trials": [
        {"nct_id": "NCT06312189", "title": "Valbenazine for chorea", "intervention": "Valbenazine", "status": "COMPLETED"}]}))
    out = tmp_path / "out.json"
    monkeypatch.setattr(cv, "TRACKER", tracker)
    monkeypatch.setattr(cv, "OUT", out)

    cv.validate_from_cache(snap)
    res = json.loads(out.read_text())["results"]["h029"]
    assert res["trials"][0]["nct_id"] == "NCT06312189"
    assert res["cache_snapshot"] == "2026-11-21T16:16:00"


def test_merge_snapshots_unions_trials_and_newest_wins():
    from clinical_validator import merge_snapshots

    old = {"last_updated": "2026-11-10T10:00:00", "trials": [
        {"nct_id": "NCT1", "title": "A", "status": "RECRUITING"},
        {"nct_id": "NCT2", "title": "B", "status": "RECRUITING"}]}
    new = {"last_updated": "2026-11-21T10:00:00", "trials": [
        {"nct_id": "NCT2", "title": "B", "status": "COMPLETED"},
        {"nct_id": "NCT3", "title": "C", "status": "RECRUITING"}]}
    trials, newest = merge_snapshots([new, old])  # input order must not matter
    by_id = {t["nct_id"]: t for t in trials}
    assert sorted(by_id) == ["NCT1", "NCT2", "NCT3"]
    assert by_id["NCT2"]["status"] == "COMPLETED"
    assert newest == "2026-11-21T10:00:00"
