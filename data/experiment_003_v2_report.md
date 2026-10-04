# Experiment #3 version 2: What the Qwen run actually saved

**Date:** October 04, 2026
**Model:** qwen3.5:27b (the April 2 run; Ollama was not rerun)
**Artifact:** data/experiment_003_results.json
**Timestamp in the artifact:** 2026-04-02T00:14:33.803685

## Hypothesis

Qwen 3.5 27B, reading the same 16 open-access papers as Experiment 2, would return per-paper findings and a cross-paper synthesis that could be compared with Llama 3.1.

## Method

The April 2 job called Ollama at `localhost:11434` with model `qwen3.5:27b` and an 1800 second read timeout. This version does not call a model. It counts what that file contains: per-paper `analysis.error` values and the `synthesis` object.

## Result

- Papers listed: 16
- Successful analyses (an analysis object without `error`): 0
- Failed analyses: 16
- Failure mode, identical on every paper: `HTTPConnectionPool(host='localhost', port=11434)` read timeout
- Synthesis: `HTTPConnectionPool(host='localhost', port=11434): Read timed out. (read timeout=1800)`
- PMIDs attempted: 40522761, 40650880, 41295902, 41827217, 41783572, 41770933, 41639620, 41492395, 41828602, 41674784, 41708002, 41849610, 41618467, 41689141, 41699331, 41693955
- Titles were not saved (every `title` field is empty), so this report does not invent them.

The run did retrieve text before the model call. The artifact records `total_sections_read` 380 and `total_characters_read` 1,935,627. Those counts describe input size, not model comprehension. No finding, target, or hypothesis was produced.

The Gemma 4 run on the same corpus is a different lineage (`EXP-003-GEMMA`) and is unchanged by this version.

## What remains blocked

A Qwen comparison still needs a reachable Ollama server with `qwen3.5:27b`, or another configured backend. This environment did not rerun it, because a timeout is already the measured outcome and a second timeout would not add a result.

## Limitations

- This is a finished account of a failed inference, not a scientific comparison of Qwen and Llama.
- Version 1 (`data/experiment_003_report.md`) stays in the repo and is marked superseded. Its findings sections are empty.
- Not medical advice.

updated by closing the empty Qwen publication. The old run was not deleted.
