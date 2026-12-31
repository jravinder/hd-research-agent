"""Measure the citation support check against hand-graded real answers.

The question this answers is not "does the checker run". It is "does it strike
out the wrong citations without striking out the right ones", because a gate
that removes sound citations would empty the answers and look like a fix.

The frozen set in tests/fixtures/citation_eval_set.json is eight real questions
put to the live chat on 2026-12-28, with every answer, every retrieved source,
and a hand grade for each of the 22 (sentence, cited paper) pairs. Each grade
was decided by reading the section the chat itself retrieved. That matters: two
citations that look plainly wrong from the paper title are backed almost
verbatim by the section, so a title-level check would call them hallucinations.

Two numbers decide whether the gate is worth shipping:

  caught        unsupported citations it marks unsupported. Higher is better.
  false strikes supported citations it marks unsupported. Must be zero or near
                it; each one deletes a true citation from a real answer.

"unclear" is not a strike and is not counted as a miss. It means the excerpt we
retrieved does not show the claim, which is usually a limit of the 600
characters we fetched.

  python3 scripts/eval_citations.py                 # frozen set, needs a model
  python3 scripts/eval_citations.py --live          # ask hdresearch.xyz now
  python3 scripts/eval_citations.py --json out.json # save the full grid
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))

from claim_support import check, split_claims, summary_line  # type: ignore  # noqa: E402
import model_router  # type: ignore  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures" / "citation_eval_set.json"
LIVE_ENDPOINT = "https://hdresearch.xyz/api/chat"


def run_fixture(path: Path, tier: str) -> dict:
    data = json.loads(path.read_text())
    rows, per_case = [], []
    for case in data["cases"]:
        gold = {(p["pmid"], p["claim"]): p["gold"] for p in case["citation_pairs"]}
        result = check(case["response"], case["sources"], tier=tier)
        if not result.get("checked"):
            return {"checked": False, "reason": result.get("reason", "")}
        got = {(v["pmid"], v["claim"]): v["verdict"] for v in result["verdicts"]}
        for key, gold_verdict in gold.items():
            rows.append({
                "question": case["question"], "pmid": key[0], "claim": key[1],
                "gold": gold_verdict, "got": got.get(key, "(no verdict)"),
                "why": next((v.get("why", "") for v in result["verdicts"]
                             if (v["pmid"], v["claim"]) == key), ""),
            })
        per_case.append({"question": case["question"], "summary": summary_line(result)})

    unsupported_gold = [r for r in rows if r["gold"] == "unsupported"]
    caught = [r for r in unsupported_gold if r["got"] == "unsupported"]
    false_strikes = [r for r in rows if r["gold"] == "supported" and r["got"] == "unsupported"]
    agree = [r for r in rows if r["gold"] == r["got"]]

    return {
        "checked": True,
        "pairs": len(rows),
        "gold_unsupported": len(unsupported_gold),
        "caught": len(caught),
        "false_strikes": len(false_strikes),
        "exact_agreement": f"{len(agree)}/{len(rows)}",
        "false_strike_detail": [{"pmid": r["pmid"], "claim": r["claim"][:90],
                                 "why": r["why"]} for r in false_strikes],
        "missed_detail": [{"pmid": r["pmid"], "claim": r["claim"][:90], "got": r["got"]}
                          for r in unsupported_gold if r["got"] != "unsupported"],
        "rows": rows,
        "per_case": per_case,
    }


def run_live(path: Path, endpoint: str) -> dict:
    data = json.loads(path.read_text())
    out = []
    for case in data["cases"]:
        body = json.dumps({"message": case["question"]}).encode()
        request = urllib.request.Request(
            endpoint, data=body, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                payload = json.loads(response.read())
        except Exception as exc:
            out.append({"question": case["question"], "error": type(exc).__name__})
            continue
        text = payload.get("response", "")
        claims = split_claims(text)
        sourced = [s for s in payload.get("sources", []) if s.get("pmid")]
        out.append({
            "question": case["question"],
            "citations": sum(len(c["pmids"]) for c in claims),
            "cited_papers": len({p for c in claims for p in c["pmids"]}),
            "retrieved_papers": len({s["pmid"] for s in sourced}),
            "cites_nothing": not claims and bool(sourced),
            "citation_check": payload.get("citation_check", {}),
        })
    answered = [r for r in out if "error" not in r]
    return {
        "endpoint": endpoint,
        "questions": len(out),
        "answers_citing_nothing": sum(1 for r in answered if r["cites_nothing"]),
        "total_citations": sum(r.get("citations", 0) for r in answered),
        "cases": out,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true",
                        help="ask the deployed endpoint instead of using the frozen set")
    parser.add_argument("--endpoint", default=LIVE_ENDPOINT)
    parser.add_argument("--fixture", default=str(FIXTURE))
    parser.add_argument("--tier", default="judge")
    parser.add_argument("--json", dest="json_out", default="")
    args = parser.parse_args()

    fixture = Path(args.fixture)
    if not fixture.exists():
        print(f"no eval set at {fixture}", file=sys.stderr)
        return 2

    print(model_router.describe(args.tier))
    result = run_live(fixture, args.endpoint) if args.live else run_fixture(fixture, args.tier)

    if args.live:
        print(f"\nLive: {result['questions']} questions, "
              f"{result['total_citations']} citations, "
              f"{result['answers_citing_nothing']} answers cited nothing despite sources")
        for case in result["cases"]:
            if "error" in case:
                print(f"  ! {case['question'][:60]}: {case['error']}")
            else:
                print(f"  {case['cited_papers']}/{case['retrieved_papers']} papers cited "
                      f"| {case['question'][:60]}")
    elif not result.get("checked"):
        print(f"\nThe support check did not run: {result['reason']}")
        print("Set ANTHROPIC_API_KEY (or GEMINI_API_KEY), or start Ollama, and run again.")
        return 1
    else:
        print(f"\n{result['pairs']} graded citation pairs")
        print(f"  unsupported in the gold set : {result['gold_unsupported']}")
        print(f"  caught by the check         : {result['caught']}")
        print(f"  false strikes on sound cites: {result['false_strikes']}")
        print(f"  exact agreement with grades : {result['exact_agreement']}")
        for row in result["false_strike_detail"]:
            print(f"  ! wrongly struck [{row['pmid']}] {row['claim']} ({row['why']})")
        for row in result["missed_detail"]:
            print(f"  - missed [{row['pmid']}] {row['claim']} (called {row['got']})")

    spend = model_router.totals()
    if spend["calls"]:
        print(f"\nThis run: {spend['calls']} hosted calls, ${spend['cost_usd']:.4f}")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(
            {"result": result, "spend": spend}, indent=2) + "\n")
        print(f"wrote {args.json_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
