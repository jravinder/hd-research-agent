# Real-model execution acceptance

Verified 2026-10-24 for issue #360 / integration PR #363. This directory contains
unreviewed model output from a software execution test, not published research
findings, drug recommendations or evidence of clinical benefit.

The default `llama3.1:8b` preflight correctly failed because that model was not
installed. An explicit override to the existing `gemma4:latest` passed. A
one-paper run then completed with one parsed analysis, zero analysis failures
and five model-generated hypotheses. A second run from a clean archive of
revision `085d351c38940e560982dfd5984e3a5e68b73847`, with a fresh virtual
environment and the documented requirements, also exited zero. No weights were
downloaded and neither run modified published data.

`receipt.json` records environment versions, the installed model digest, input
hash, command and output hashes. `clean-run-results.json` and
`clean-run-report.md` preserve the second run's output. The JSON copy adds one
trailing newline; it is semantically equal to the original file. Model scores,
drug approval descriptions, mechanisms and proposed experiments in these files
are unverified model claims. The report's historical template says "recent"
abstracts, but the input was the saved snapshot, not a current literature search.

The runner sends only the first 800 characters of each abstract. The two runs
produced different hypothesis lists. Success here means the documented pipeline
executed with a real local model and isolated outputs, not deterministic output,
scientific accuracy, full-corpus completion, historical Llama parity, production
chat parity or fresh Kaggle GPU execution.
