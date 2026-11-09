# Notebook reproduction, issue #358

## Reproduced failures

The original parser used a regex that disallowed braces inside the outer JSON object, so the documented `{tool, args: {...}}` format returned no call. The initial 11-test run produced 7 failures and 2 errors, including invalid argument acceptance and absent allowlist support.

Independent review then reproduced two integration defects: a malformed outer object could expose a nested data object as a call, and the tool-turn limit could return raw call JSON instead of composing an answer. Both received failing tests before fixes.

## Changes

- Decode whole JSON objects using the standard JSON decoder, preserving nested arguments and quoted braces.
- Reject malformed envelopes, invalid names and non-object arguments; enforce the actual available-tool registry in the Kaggle adapter.
- Compose an answer when the three-turn tool budget is exhausted, rather than returning pending call JSON.
- Label the vision prompt as synthetic teaching data, not a real research-paper figure.
- Correct notebook and hackathon-guide claims about production parity, PMC ingestion, runtime and execution evidence. The Kaggle-specific adapter is distinct from the `src.llm` fallback.

## Verified commands

`python3 -m unittest discover -s tests`: `Ran 214 tests in 65.967s`, `OK`.

Independent read-only review found no further blockers after both integration fixes.

`python3 -m unittest discover -s tests -p test_notebook_tool_protocol.py`

Output: `Ran 14 tests`, `OK`.

`python3 -I tests/test_notebook_tool_protocol.py`

Output: `Ran 14 tests in 0.009s`, `OK`. This run uses isolated Python mode and the standard library only. Tests extract and execute the actual notebook functions, not a duplicated parser implementation. All code cells are syntax-checked. Model responses and dispatch are stubbed for adapter/loop checks.

`git diff --check`: passed.

## Not verified

No Kaggle GPU, model download, live inference, real-paper figure ingestion or full fresh-session notebook execution was performed. No runtime guarantee, production-chat parity, citation-entailment or clinical-safety claim follows from these tests. Notebook outputs were not fabricated. Repository licensing and the private-LAN experiment runner remain separate release gates in #333.

This is notebook/backend documentation work, not a rendered UI change; no new browser screenshots are required.
