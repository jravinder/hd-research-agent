"""The routing rules and the cost arithmetic, with no network and no key.

What these protect:
  - a machine with no key behaves exactly as the hub did before, and a
    scheduled job can never quietly start spending one;
  - a price change in the table is a deliberate edit, not a drift;
  - the support gate strips a wrong citation from the sentence it was wrong on
    and leaves the same paper alone everywhere else.

Run: python3 tests/test_model_router.py
"""

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

import claim_support  # type: ignore  # noqa: E402
import model_router as mr  # type: ignore  # noqa: E402

FAILURES: list[str] = []


def check(name, condition, detail=""):
    if condition:
        print(f"  ok   {name}")
    else:
        print(f"  FAIL {name} {detail}")
        FAILURES.append(name)


def with_env(**values):
    """Set env for one block, restoring whatever was there."""
    class _Ctx:
        def __enter__(self):
            self.old = {k: os.environ.get(k) for k in values}
            for k, v in values.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v

        def __exit__(self, *_):
            for k, v in self.old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
    return _Ctx()


def test_no_key_means_no_hosted_model():
    print("\nWith no API key at all")
    with with_env(ANTHROPIC_API_KEY=None, GEMINI_API_KEY=None, GOOGLE_API_KEY=None,
                  HD_LLM_BACKEND=None, HD_MODEL_TIERS=None):
        check("frontier tier is off", mr.frontier_enabled() is False)
        for tier in ("triage", "synthesis", "judge"):
            backends = [c.backend for c in mr.chain(tier)]
            check(f"{tier} never reaches a hosted backend",
                  backends == ["ollama"], backends)


def test_key_turns_the_frontier_tier_on():
    print("\nWith an Anthropic key")
    with with_env(ANTHROPIC_API_KEY="sk-ant-test", GEMINI_API_KEY=None,
                  GOOGLE_API_KEY=None, HD_LLM_BACKEND=None, HD_MODEL_TIERS=None):
        check("frontier tier is on", mr.frontier_enabled() is True)
        triage = mr.chain("triage")
        check("triage leads with Haiku", triage[0].model == "claude-haiku-5-5", triage[0])
        synthesis = mr.chain("synthesis")
        check("synthesis leads with Opus", synthesis[0].model == "claude-opus-5-6", synthesis[0])
        check("every chain still ends on the local model",
              all(mr.chain(t)[-1].backend == "ollama" for t in ("triage", "synthesis", "judge")))
        with with_env(HD_MODEL_TIERS="off"):
            check("HD_MODEL_TIERS=off overrides the key",
                  [c.backend for c in mr.chain("synthesis")] == ["ollama"])


def test_scheduled_run_pins_the_local_fallback():
    print("\nWith HD_LLM_BACKEND=ollama, as the scheduled refresh sets it")
    with with_env(HD_LLM_BACKEND="ollama", GEMINI_API_KEY="g", ANTHROPIC_API_KEY=None,
                  GOOGLE_API_KEY=None, HD_MODEL_TIERS=None):
        backends = [c.backend for c in mr.chain("synthesis")]
        check("a pinned local backend keeps AI Studio out",
              "aistudio" not in backends, backends)
        check("and with no Anthropic key nothing hosted is reached",
              backends == ["ollama"], backends)
    with with_env(HD_LLM_BACKEND="ollama", ANTHROPIC_API_KEY="sk-ant-test",
                  GEMINI_API_KEY=None, GOOGLE_API_KEY=None, HD_MODEL_TIERS=None):
        backends = [c.backend for c in mr.chain("synthesis")]
        check("a deliberate key still reaches Claude, with the local model behind it",
              backends == ["anthropic", "ollama"], backends)


def test_vercel_pins_aistudio():
    print("\nWith HD_LLM_BACKEND=aistudio, as the chat function sets it")
    with with_env(HD_LLM_BACKEND="aistudio", GEMINI_API_KEY="g",
                  ANTHROPIC_API_KEY=None, GOOGLE_API_KEY=None, HD_MODEL_TIERS=None):
        backends = [c.backend for c in mr.chain("judge")]
        check("the judge runs on AI Studio with no local model behind it",
              backends == ["aistudio"], backends)


def test_prices():
    print("\nPrices and cost arithmetic")
    # One million plain input tokens on Opus 5.6 is $4.00 at the published rate.
    check("Opus input price", abs(mr.price_of(
        "claude-opus-5-6", {"input_tokens": 1_000_000}) - 4.00) < 1e-9)
    check("Haiku output price", abs(mr.price_of(
        "claude-haiku-5-5", {"output_tokens": 1_000_000}) - 0.50) < 1e-9)
    check("a cache read is a twentieth of Opus input", abs(mr.price_of(
        "claude-opus-5-6", {"cache_read_input_tokens": 1_000_000}) - 0.20) < 1e-9)
    check("batch halves the bill", abs(mr.price_of(
        "claude-opus-5-6", {"input_tokens": 1_000_000}, batch=True) - 2.00) < 1e-9)
    check("a local model costs nothing",
          mr.price_of("gemma4:latest", {"input_tokens": 9_999_999}) == 0.0)
    # Haiku's long-prompt band is five times the headline rate.
    long_prompt = mr.price_of("claude-haiku-5-5", {"input_tokens": 200_000})
    check("Haiku past 100K input tokens is priced in the higher band",
          abs(long_prompt - (200_000 * 0.10 / 1_000_000) * 5) < 1e-9, long_prompt)


def test_ledger_round_trip():
    print("\nThe spend ledger")
    mr.reset_ledger()
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / "usage.jsonl"
        with with_env(HD_MODEL_USAGE_LOG=str(log)):
            mr.record("triage", "anthropic", "claude-haiku-5-5",
                      {"input_tokens": 1000, "output_tokens": 200}, label="a")
            mr.record("synthesis", "anthropic", "claude-opus-5-6",
                      {"input_tokens": 2000, "output_tokens": 500}, label="b")
        check("both calls were appended", len(mr.load_log(log)) == 2)
        out = Path(tmp) / "model_usage.json"
        summary = mr.report_run(log, label="test", out=out)
        check("the rollup counts both calls", summary["calls"] == 2, summary["calls"])
        expected = (1000 * 0.10 + 200 * 0.50 + 2000 * 4.00 + 500 * 20.00) / 1_000_000
        check("the rollup totals the real prices",
              abs(summary["cost_usd"] - expected) < 1e-6,
              f"{summary['cost_usd']} vs {expected}")
        written = json.loads(out.read_text())
        check("the saved file names where the prices came from",
              "platform.claude.com" in written["prices_source"])
    mr.reset_ledger()


def test_claim_splitting():
    print("\nReading claims out of an answer")
    text = ("**Summary**\n"
            "- AMT-130 is delivered by stereotactic surgery into the striatum [41295902].\n"
            "- Tominersen was halted for no benefit [PMID: 41622913, 42833925].\n"
            "- A line with no citation at all.\n"
            "- Short [12345678]\n")
    claims = claim_support.split_claims(text)
    check("one claim per cited bullet", len(claims) == 2, [c["text"][:40] for c in claims])
    check("a grouped citation yields both PMIDs",
          claims[1]["pmids"] == ["41622913", "42833925"], claims[1]["pmids"])
    check("a fragment too short to judge is skipped",
          all("Short" not in c["text"] for c in claims))
    check("the citation marker is stripped from the claim text",
          "[41295902]" not in claims[0]["text"])


def test_apply_verdicts_is_surgical():
    print("\nStripping a wrong citation")
    text = ("- ASOs are small synthetic strands that lower huntingtin [41849610, 43036698].\n"
            "- A self-inactivating AAV-CRISPR approach was tested in BAC226Q mice [41849610].\n")
    claims = claim_support.split_claims(text)
    result = {"verdicts": [
        {"pmid": "41849610", "claim": claims[0]["text"], "verdict": "unsupported"},
        {"pmid": "43036698", "claim": claims[0]["text"], "verdict": "unclear"},
        {"pmid": "41849610", "claim": claims[1]["text"], "verdict": "supported"},
    ]}
    cleaned, removed = claim_support.apply_verdicts(text, result)
    check("exactly one citation was removed", removed == 1, removed)
    check("the wrong citation is gone from its own sentence",
          "41849610" not in cleaned.splitlines()[0], cleaned.splitlines()[0])
    check("the unclear citation is kept", "43036698" in cleaned)
    check("the same paper is untouched where it is sound",
          "41849610" in cleaned.splitlines()[1], cleaned.splitlines()[1])


def test_gate_never_guesses():
    print("\nThe gate with no model available")
    with with_env(ANTHROPIC_API_KEY=None, GEMINI_API_KEY=None, GOOGLE_API_KEY=None,
                  OLLAMA_BASE_URL="http://127.0.0.1:9", HD_LLM_BACKEND=None,
                  HD_MODEL_TIERS=None):
        result = claim_support.check(
            "- A claim that is long enough to be judged properly [41295902].\n",
            [{"pmid": "41295902", "title": "Trials update", "section": "News",
              "excerpt": "AMT-130 is administered intracranially."}])
        check("it reports that it did not run", result["checked"] is False, result)
        check("and it invents no verdicts", result["counts"]["unsupported"] == 0)
        cleaned, removed = claim_support.apply_verdicts("x [41295902]", result)
        check("so nothing is stripped", removed == 0 and "41295902" in cleaned)


def test_cited_but_never_retrieved_needs_no_model():
    print("\nA citation that was never retrieved")
    result = claim_support.check(
        "- A claim long enough to be judged, citing a paper never fetched [99999991].\n", [])
    check("it is marked unsupported without a model call",
          result["counts"]["unsupported"] == 1, result["counts"])
    check("and the gate reports it checked something", result["checked"] is True)


def test_gate_ships_in_report_mode():
    print("\nThe gate's default mode in the chat function")
    sys.path.insert(0, str(ROOT))
    import api.chat as chat  # type: ignore
    check("it reports rather than strips until it has been measured",
          chat.SUPPORT_CHECK_MODE == "report", chat.SUPPORT_CHECK_MODE)
    check("but it does run", chat.SUPPORT_CHECK is True)

    sources = [{"pmid": "41849610", "title": "Self-inactivating AAV-CRISPR in BAC226Q mice",
                "section": "INTRODUCTION", "excerpt": "HD is monogenic with near full penetrance."}]
    text = "- ASOs are small synthetic strands that lower huntingtin [41849610].\n"
    original = chat._support_gate.__globals__["SUPPORT_CHECK_MODE"]
    try:
        # Force a verdict without a model by stubbing the checker.
        import claim_support as cs  # type: ignore
        real_check = cs.check
        claims = cs.split_claims(text)
        cs.check = lambda t, s, **kw: {
            "checked": True, "pairs": 1, "counts": {"supported": 0, "unclear": 0, "unsupported": 1},
            "unsupported": {"41849610": [claims[0]["text"]]},
            "verdicts": [{"pmid": "41849610", "claim": claims[0]["text"],
                          "verdict": "unsupported", "why": "different modality"}]}
        import sys as _s
        _s.modules["src.claim_support"] = cs

        out, info = chat._support_gate(text, sources, 30.0)
        check("report mode leaves the answer exactly as written", out == text, out)
        check("report mode removes nothing", info["citations_removed"] == 0)
        check("but it still records the verdict",
              info["counts"]["unsupported"] == 1, info["counts"])

        chat.SUPPORT_CHECK_MODE = "strip"
        out, info = chat._support_gate(text, sources, 30.0)
        check("strip mode removes the citation", info["citations_removed"] == 1, info)
        check("and the answer no longer carries it", "41849610" not in out, out)
    finally:
        chat.SUPPORT_CHECK_MODE = original
        cs.check = real_check


if __name__ == "__main__":
    print("Model routing, pricing and the citation support gate")
    for test in (test_no_key_means_no_hosted_model, test_key_turns_the_frontier_tier_on,
                 test_scheduled_run_pins_the_local_fallback, test_vercel_pins_aistudio,
                 test_prices, test_ledger_round_trip, test_claim_splitting,
                 test_apply_verdicts_is_surgical, test_gate_never_guesses,
                 test_cited_but_never_retrieved_needs_no_model,
                 test_gate_ships_in_report_mode):
        test()
    print()
    if FAILURES:
        print(f"{len(FAILURES)} failed: {', '.join(FAILURES)}")
        raise SystemExit(1)
    print("All checks passed.")
