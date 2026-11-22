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
