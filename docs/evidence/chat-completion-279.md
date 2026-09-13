# Hosted Chat Completion

Issue: [#279](https://github.com/jravinder/hd-research-agent/issues/279).
Branch: `codex/chat-completion-20260913`, based on workspace release `28487c4`.

## Why This Was Needed
The production smoke asked what EXP-011 investigated, then "Was it tested in
people?" Both HTTP 200 responses retained the correct study and artifact links,
but ended mid-sentence. The first also exposed drafting instructions. Neither
response qualified as a successful model-quality check.

## Fix
- Hosted output budget defaults to 2,048 tokens instead of 768; an explicit
  `HD_MAX_OUTPUT_TOKENS` override remains honored. Answers are prompted to stay
  under 250 words. No provider/model/secret changes or retries were introduced.
- Non-STOP candidate completion reasons are rejected and thought-marked parts
  are excluded, following the [provider contract](https://ai.google.dev/api/generate-content).
- Literal tag mentions cannot create answer boundaries. Explicit thought blocks
  are removed, ambiguous tag output is rejected, and drafting instructions cannot
  bypass the leak check merely by mentioning answer headings.
- Incomplete composition returns a clearly labeled fallback with the reviewed
  study summary, all its limitations and existing source links when available.
  The API exposes `answer_status` as `complete` or `source_fallback`.
- Failed image classification propagates to a generic HTTP error before any
  interpretation. The existing medical-image redirect is retained.
- Workspace browser assertions now await URL state after input/click changes;
  the post-merge CI race is fixed without sleeps or changing application behavior.

## Verification
12 new offline completion regressions include two HTTP-level safety findings
from independent review, demonstrated failing before their fixes. Focused suite:
55 tests + 94 subtests passed. Five consecutive workspace Chromium runs passed.
Final full suite: **212 tests + 192 subtests passed** in 67.24 seconds.
Exact-head CI and production results are recorded on #279 after deployment.

No API keys, provider exception details, personal images or model drafting text
were stored in this receipt. Gemini credential rotation from #273 remains pending.
