# Portable experiment runner, issue #360

## Changes

The runner defaults to localhost, honors `OLLAMA_BASE_URL` and `HD_AGENT_MODEL`, and retains the historical `llama3.1:8b` default. `--check` validates server/model availability without inference or output writes. `--limit`, `--input` and `--output-dir` support bounded reruns.

Outputs go to a new explicit directory or a timestamped directory under `data/runs/`. Existing directories are rejected, preserving published artifacts. Reports identify the configured model without inventing Jetson hardware. Invalid model output is recorded as failure and yields a nonzero run status. The saved empty abstract is retained as a failed analysis without inference, not silently dropped.

## Verification

- Initial runner tests: 2 failures and 4 errors reproduced private-address, configuration and output-isolation gaps.
- `python3 -m unittest discover -s tests -p test_experiment_runner.py`: final 12 tests passed in 2.089s. Includes actual subprocess CLI against a local HTTP stub, preflight without inference, model selection, default/explicit output isolation, failed analyses, malformed input/output and empty abstracts.
- `python3 -m unittest discover -s tests`: 211 tests passed in 68.257s before the final empty-abstract/default-output test adjustments. Final focused run above covers those changes.
- `python3 scripts/check_site_links.py --local . --skip-api`: passed.
- `git diff --exit-code -- data/experiment_001_report.md data/experiment_001_results.json data/experiments.json`: passed; archived artifacts and registry unchanged.
- `git diff --check`: passed.
- Reproduction block inspected at 390px and 1440px; neither viewport has horizontal page overflow. Screenshots: `reproduction-390.png`, `reproduction-1440.png`.
- Independent review findings received failing regressions before fixes, including the bundled empty abstract.

## Limits

The HTTP smoke test uses synthetic fixtures, not real model findings. No model weights were downloaded and no actual scientific rerun or live Ollama inference is claimed. Preflight confirms availability, not adequate memory or successful inference. The original 22-paper snapshot has one empty abstract, so a complete rerun reports partial failure even if all other model calls succeed.

No merge or deployment performed. Preview: http://127.0.0.1:8816/experiment-1.html. The broader experiment design and notebook fixes remain separate PRs.
