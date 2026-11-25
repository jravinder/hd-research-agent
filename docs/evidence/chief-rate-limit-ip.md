# Cloud Run chat rate-limit verification

Issue: [#447](https://github.com/jravinder/hd-research-agent/issues/447)  
PR: [#446](https://github.com/jravinder/hd-research-agent/pull/446)

The new unit test reproduced the bug before the fix: `spoofed-client` was passed to `_over_limit` instead of the load balancer-appended `203.0.113.7`. After the fix, two different supplied prefixes resolve to `203.0.113.7`; a missing proxy chain falls back to the socket peer.

Verification from the new worktree:

```text
python3 -m pytest -q tests/test_chat_rate_limit.py tests/test_chat_security.py tests/test_cloud_run_public_files.py -k 'not CloudRunPublicFilesTests'
31 passed, 2 deselected, 64 subtests passed

python3 -m pytest -q tests/ -k 'not CloudRunPublicFilesTests and not SiteChecksTest and not live_validation_smoke'
396 passed, 32 deselected, 281 subtests passed

git diff --check
passed
```

The excluded `CloudRunPublicFilesTests` and `SiteChecksTest` use local HTTP servers; this sandbox rejects socket binding with `PermissionError: [Errno 1] Operation not permitted`. The PubMed live smoke test requires outbound network. The commit hook's guardrail check fails on pre-existing HTML disclaimer and report limitations gaps outside this fix.
