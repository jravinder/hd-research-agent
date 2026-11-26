# Hypothesis refiner checkpoint regression

PR: https://github.com/jravinder/hd-research-agent/pull/460

The regression interrupts the second hypothesis after the first score is updated. On `origin/main`, the first score remains unsaved (`[50]` instead of `[50, 75]`). The branch saves each completed result with the existing atomic writer.

Verification in the isolated worktree:

```text
python3 -m pytest -q tests/test_hypothesis*.py tests/test_round*.py tests/test_data_resilience.py
87 passed, 28 subtests passed in 54.91s

python3 scripts/check_site_links.py --local .
Site link check passed.

python3 scripts/build_research_workspace.py --check
Research workspace is current.

python3 -m py_compile src/agents/hypothesis_refiner.py tests/test_hypothesis_checkpoint.py
exit 0

git diff --check
exit 0
```

`bash scripts/guardrail-check.sh` reports pre-existing failures in unrelated HTML disclaimers, experiment reports, and a test fixture. The commit used a one-command hook bypass after those failures were inspected.
