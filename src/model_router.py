"""Which model answers which question, and what that costs.

The hub used to run one small local model for everything. A paper triage pass
and a drug hypothesis synthesis are not the same job and do not deserve the
same model, so this routes by tier:

  triage     — high volume, low judgement. Read a paper, pull out fields,
               decide whether it is even about HD. Cheap and fast.
  synthesis  — the hypothesis writing and scoring that the site publishes
               under its own name. This is where model quality shows.
  judge      — does this cited paper actually support this sentence. High
               volume, needs care but not creativity.

Each tier resolves to an ordered chain of candidates. The first one whose
credentials are present is used; if a call fails, the next one is tried. With
no API key set at all the chain collapses to the local model, which is exactly
how the hub ran before, at no cost. Nothing here reaches for a hosted model
unless a key was deliberately provided.

Every hosted call is recorded with its token counts so a nightly run can
report what it actually spent instead of an estimate. See `ledger()` and
`write_ledger()`.

Prices verified against https://platform.claude.com/docs/en/about-claude/pricing
on 2026-12-28. They are USD per million tokens. Re-check them before quoting
a cost to anyone; they move.
"""

from __future__ import annotations

import json
import os
import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"

# -------- Prices ---------------------------------------------------------- #

# input, output, cache write (5 minute), cache read — USD per million tokens.
CLAUDE_PRICES: dict[str, dict[str, float]] = {
    "claude-opus-5-6":   {"input": 4.00, "output": 20.00, "cache_write": 5.00,  "cache_read": 0.20},
    "claude-sonnet-5-6": {"input": 2.00, "output": 10.00, "cache_write": 2.50,  "cache_read": 0.10},
    "claude-haiku-5-5":  {"input": 0.10, "output": 0.50,  "cache_write": 0.125, "cache_read": 0.01},
}

# Haiku 5.5 is priced in two bands. Past this many input tokens in one request
# every rate is five times the headline number.
HAIKU_LONG_PROMPT_THRESHOLD = 100_000
HAIKU_LONG_PROMPT_MULTIPLIER = 5.0

# The Batch API halves both input and output on every model.
BATCH_DISCOUNT = 0.5


def price_of(model: str, usage: dict[str, int], *, batch: bool = False) -> float:
    """USD for one call, from its own token counts. 0.0 for a local model."""
    rates = CLAUDE_PRICES.get(model)
    if not rates:
        return 0.0
    plain_in = int(usage.get("input_tokens") or 0)
    cache_write = int(usage.get("cache_creation_input_tokens") or 0)
    cache_read = int(usage.get("cache_read_input_tokens") or 0)
    out = int(usage.get("output_tokens") or 0)

    multiplier = 1.0
    if model == "claude-haiku-5-5" and (plain_in + cache_write + cache_read) > HAIKU_LONG_PROMPT_THRESHOLD:
        multiplier = HAIKU_LONG_PROMPT_MULTIPLIER

    cost = (
        plain_in * rates["input"]
        + cache_write * rates["cache_write"]
        + cache_read * rates["cache_read"]
        + out * rates["output"]
    ) / 1_000_000 * multiplier
    if batch:
        cost *= BATCH_DISCOUNT
    return cost


# -------- Tiers ----------------------------------------------------------- #

@dataclass(frozen=True)
class Candidate:
    """One backend and model that could serve a tier."""

    backend: str                 # "anthropic" | "aistudio" | "ollama"
    model: str
    effort: str | None = None    # Claude only: low | medium | high | xhigh | max


@dataclass
class CallRecord:
    at: str
    tier: str
    backend: str
    model: str
    usage: dict[str, int]
    cost_usd: float
    batch: bool = False
    label: str = ""


# A tier's default chain. Environment overrides below let a run pin any of it
# without touching code.
_DEFAULT_TIERS: dict[str, list[Candidate]] = {
    # Volume work. Haiku is a twentieth of Opus on input and still far beyond
    # an 8B local model at pulling fields out of a paper.
    "triage": [
        Candidate("anthropic", "claude-haiku-5-5", effort="low"),
        Candidate("aistudio", ""),
        Candidate("ollama", ""),
    ],
    # The published reasoning. Opus at medium effort, which is its own default.
    "synthesis": [
        Candidate("anthropic", "claude-opus-5-6", effort="medium"),
        Candidate("aistudio", ""),
        Candidate("ollama", ""),
    ],
    # Checking a citation against a paragraph. Careful but mechanical.
    "judge": [
        Candidate("anthropic", "claude-haiku-5-5", effort="low"),
        Candidate("aistudio", ""),
        Candidate("ollama", ""),
    ],
    # Anything that has not been assigned a tier keeps the old behaviour.
    "default": [
        Candidate("aistudio", ""),
        Candidate("ollama", ""),
    ],
}

TIERS = tuple(_DEFAULT_TIERS)

_ENV_MODEL = {"triage": "HD_TRIAGE_MODEL", "synthesis": "HD_SYNTHESIS_MODEL", "judge": "HD_JUDGE_MODEL"}
_ENV_EFFORT = {"triage": "HD_TRIAGE_EFFORT", "synthesis": "HD_SYNTHESIS_EFFORT", "judge": "HD_JUDGE_EFFORT"}


def have_anthropic_key() -> bool:
    return bool(os.environ.get("ANTHROPIC_API_KEY", "").strip())


def have_aistudio_key() -> bool:
    return bool(os.environ.get("GEMINI_API_KEY", "").strip()
                or os.environ.get("GOOGLE_API_KEY", "").strip())


def _credentialed(candidate: Candidate) -> bool:
    if candidate.backend == "anthropic":
        return have_anthropic_key()
    if candidate.backend == "aistudio":
        return have_aistudio_key()
    return True  # ollama needs no secret; reachability is the caller's problem


def frontier_enabled() -> bool:
    """Whether the Claude tier may be used at all.

    Off unless a key is present, so nothing changes on a machine that has not
    been given one. `HD_MODEL_TIERS=off` turns it off even with a key, which is
    how a run is kept free on purpose.
    """
    setting = os.environ.get("HD_MODEL_TIERS", "").strip().lower()
    if setting in ("0", "off", "false", "no"):
        return False
    if setting in ("1", "on", "true", "yes"):
        return have_anthropic_key()
    return have_anthropic_key()


def chain(tier: str) -> list[Candidate]:
    """Ordered candidates for a tier, with unusable backends dropped.

    A hosted backend with no key is not a fallback, it is a guaranteed failure,
    so it never enters the chain. The local model is always last and always
    present, which is what keeps a keyless machine working.

    HD_LLM_BACKEND pins which of the *older* backends is used, because that is
    what it has always meant in this repository: the scheduled refresh sets it
    to ollama so the local model serves the pipeline. It no longer hides the
    Claude tier, which has its own switch above; otherwise adding a key would
    change nothing anywhere it matters.
    """
    candidates = list(_DEFAULT_TIERS.get(tier) or _DEFAULT_TIERS["default"])

    override = os.environ.get(_ENV_MODEL.get(tier, ""), "").strip()
    if override:
        effort = os.environ.get(_ENV_EFFORT.get(tier, ""), "").strip() or None
        backend = "anthropic" if override.startswith("claude-") else "aistudio"
        candidates.insert(0, Candidate(backend, override, effort=effort))

    pinned = os.environ.get("HD_LLM_BACKEND", "").strip().lower()
    if pinned in ("ollama", "aistudio"):
        candidates = [c for c in candidates
                      if c.backend == "anthropic" or c.backend == pinned]
        if not any(c.backend == pinned for c in candidates):
            candidates.append(Candidate(pinned, ""))

    if not frontier_enabled():
        candidates = [c for c in candidates if c.backend != "anthropic"]

    usable = [c for c in candidates if _credentialed(c)]
    if not usable or usable[-1].backend != "ollama":
        if pinned != "aistudio":
            usable.append(Candidate("ollama", ""))
    return usable or [Candidate("ollama", "")]


def describe(tier: str) -> str:
    """One line naming what will actually answer this tier. For logs."""
    picks = chain(tier)
    if not picks:
        return f"{tier}: nothing available"
    head = picks[0]
    name = head.model or f"{head.backend} default"
    rest = " -> ".join(c.model or c.backend for c in picks[1:])
    return f"{tier}: {name}" + (f" (falling back to {rest})" if rest else "")


# -------- Ledger ---------------------------------------------------------- #

_lock = threading.Lock()
_records: list[CallRecord] = []


def record(tier: str, backend: str, model: str, usage: dict[str, int],
           *, batch: bool = False, label: str = "") -> CallRecord:
    entry = CallRecord(
        at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
        tier=tier, backend=backend, model=model,
        usage={k: int(v) for k, v in (usage or {}).items() if isinstance(v, int)},
        cost_usd=price_of(model, usage or {}, batch=batch),
        batch=batch, label=label,
    )
    with _lock:
        _records.append(entry)
    _append_to_log(entry)
    return entry


def _append_to_log(entry: CallRecord) -> None:
    """Append one call to the shared log named by HD_MODEL_USAGE_LOG.

    A nightly run is a dozen separate Python processes, so an in-process ledger
    only ever sees its own step. One append-only file per run is what makes
    "what did last night cost" a measured number rather than a guess.
    """
    path = os.environ.get("HD_MODEL_USAGE_LOG", "").strip()
    if not path:
        return
    line = json.dumps({"at": entry.at, "tier": entry.tier, "model": entry.model or entry.backend,
                       "label": entry.label, "usage": entry.usage,
                       "cost_usd": round(entry.cost_usd, 6), "batch": entry.batch})
    try:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError:
        pass  # a missing cost line must never stop a research step


def load_log(path: Path | str) -> list[CallRecord]:
    """Read a shared log back into records, skipping any damaged line."""
    entries: list[CallRecord] = []
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError:
        return entries
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        entries.append(CallRecord(
            at=str(row.get("at") or ""), tier=str(row.get("tier") or ""),
            backend="", model=str(row.get("model") or ""),
            usage={k: int(v) for k, v in (row.get("usage") or {}).items()
                   if isinstance(v, int)},
            cost_usd=float(row.get("cost_usd") or 0.0),
            batch=bool(row.get("batch")), label=str(row.get("label") or ""),
        ))
    return entries


def adopt(entries: list[CallRecord]) -> None:
    """Load records from elsewhere into this process's ledger."""
    with _lock:
        _records.extend(entries)


def ledger() -> list[CallRecord]:
    with _lock:
        return list(_records)


def reset_ledger() -> None:
    with _lock:
        _records.clear()


def totals() -> dict[str, Any]:
    """What this process has spent, broken down by tier and by model."""
    entries = ledger()
    by_tier: dict[str, dict[str, Any]] = {}
    by_model: dict[str, dict[str, Any]] = {}
    for e in entries:
        for bucket, key in ((by_tier, e.tier), (by_model, e.model or e.backend)):
            row = bucket.setdefault(key, {"calls": 0, "input_tokens": 0,
                                          "output_tokens": 0, "cost_usd": 0.0})
            row["calls"] += 1
            row["input_tokens"] += (e.usage.get("input_tokens", 0)
                                    + e.usage.get("cache_creation_input_tokens", 0)
                                    + e.usage.get("cache_read_input_tokens", 0))
            row["output_tokens"] += e.usage.get("output_tokens", 0)
            row["cost_usd"] = round(row["cost_usd"] + e.cost_usd, 6)
    return {
        "calls": len(entries),
        "cost_usd": round(sum(e.cost_usd for e in entries), 6),
        "by_tier": by_tier,
        "by_model": by_model,
    }


def write_ledger(path: Path | str | None = None, *, label: str = "") -> Path:
    """Save the run's spend. Measured from returned token counts, not guessed."""
    target = Path(path) if path else DATA / "model_usage.json"
    payload = {
        "run_label": label,
        "finished_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "prices_verified": "2026-12-28",
        "prices_source": "https://platform.claude.com/docs/en/about-claude/pricing",
        "routing": {tier: describe(tier) for tier in TIERS if tier != "default"},
        **totals(),
        "calls_detail": [
            {"at": e.at, "tier": e.tier, "model": e.model or e.backend,
             "label": e.label, "usage": e.usage, "cost_usd": round(e.cost_usd, 6),
             "batch": e.batch}
            for e in ledger()
        ],
        "note": ("Costs come from the token counts each call returned, priced at "
                 "the rates above. Local model calls cost nothing and are not "
                 "listed. A run with no ANTHROPIC_API_KEY spends nothing."),
    }
    target.parent.mkdir(parents=True, exist_ok=True)
    try:
        from data_store import replace_json  # type: ignore
        replace_json(target, payload)
    except Exception:
        target.write_text(json.dumps(payload, indent=2) + "\n")
    return target


def report_run(log_path: Path | str, *, label: str = "",
               out: Path | str | None = None) -> dict[str, Any]:
    """Roll a run's shared log up into data/model_usage.json and return totals."""
    reset_ledger()
    adopt(load_log(log_path))
    summary = totals()
    write_ledger(out, label=label)
    return summary


if __name__ == "__main__":  # pragma: no cover - operator convenience
    import sys as _sys
    if len(_sys.argv) > 2 and _sys.argv[1] == "--report":
        result = report_run(_sys.argv[2], label=" ".join(_sys.argv[3:]))
        print(f"{result['calls']} hosted model calls, ${result['cost_usd']:.4f}")
        for model, row in sorted(result["by_model"].items()):
            print(f"  {model}: {row['calls']} calls, "
                  f"{row['input_tokens']} in, {row['output_tokens']} out, "
                  f"${row['cost_usd']:.4f}")
        raise SystemExit(0)
    for name in TIERS:
        if name != "default":
            print(describe(name))
    print(f"anthropic key: {'yes' if have_anthropic_key() else 'no'}")
    print(f"ai studio key: {'yes' if have_aistudio_key() else 'no'}")
    print(f"frontier tier: {'on' if frontier_enabled() else 'off'}")
