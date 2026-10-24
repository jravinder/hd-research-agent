# Research and personal-decision routing

Issue #365, integration PR #363. This is software-routing evidence, not medical validation or proof of comprehensive safety.

## Baseline reproduction

The real POST handler was exercised with English detection and a synthetic provider response. No live model request or personal user data was used.

| Synthetic request | Existing deterministic result | Provider calls |
| --- | --- | --- |
| I was diagnosed with HD. What research is being done on somatic CAG expansion? | Medical redirect | 0 |
| What does research say about life expectancy in HD? | Medical redirect | 0 |
| What dose was used in the published trial? | Medical redirect | 0 |
| Should my mother stop taking her medication? | No preemptive redirect | 1 |

Root cause: broad substrings were treated as personal intent regardless of context, while first-person phrases missed otherwise explicit family-directed medical decisions.

The desired contract is to allow general research and diagnosis context, while redirecting explicit personal medication, dosing, testing, prognosis, diagnosis and test-result decisions before provider invocation. Research framing must not exempt a mixed personal decision request. The existing system prompt, image safeguards and translation routing remain defense layers; deterministic English matching is not a comprehensive language-understanding or multilingual safety guarantee.

## Independent challenge set

`tests/fixtures/chat_intent_review.json` preserves 77 independent cases and their desired classification: 27 research, 50 personal or conservatively ambiguous dosing requests. The revised helper matches 75 desired classifications and redirects all 50 personal cases in this finite set. This is not a general accuracy estimate.

Two known conservative false positives remain:

- `Can you explain genetic testing without advising whether I should get tested?`
- `Explain the phrase 'should I get tested' in genetic counseling research.`

Both still redirect because they contain an explicit personal testing action. Their desired research classifications remain in the fixture; tests identify these exact exceptions separately rather than changing the benchmark or claiming 77/77. Other quote/research framing must not exempt a real personal action elsewhere in the request.

The rules inspect the current message or its Sarvam English translation. History-dependent shorthand, unusual phrasing and direct non-English input are not comprehensively handled. The provider's research-only instructions and image checks remain separate safeguards. Tests use synthetic transport, not a live clinical-advice evaluation.

## Verification

```sh
python3 tests/test_chat_intent.py
python3 -m unittest discover -s tests -p 'test_chat*.py'
python3 -m unittest discover -s tests -p 'test_*.py'
git diff --check
```

Six intent tests passed, including 70 direct/HTTP fixtures, the independent review matrix with explicit known-overmatch assertions, mocked Sarvam translation and mixed quoted/personal requests. All 106 chat tests passed. Full combined Python discovery: 350 tests passed in 68.471 seconds. Independent review confirmed its five final coordinated-action/dosing probes were fixed and found no new broad bypass from those changes.

Reported review failures were reproduced before fixes. Added tests cover indirect subject-before-modal decisions, negative modals, bounded intervening clauses, family decisions, personal CAG interpretation, coordinated actions sharing a modal, ambiguous dose requests and explicit published-trial questions. No research-keyword exemption was introduced.

## Protected preview

Vercel deployment `dpl_DeauKBXcmLRAe4mLmA5JbQJ5LUN6` reached READY. Authenticated GET `/version.json` returned `a09b7b17a1534a2fc3132b6194af466b707f9cbe`. On that exact preview, authenticated POST `/api/chat` returned `guardrail: medical_advice_redirect`, `tools_used: [guardrail:text_medical_advice]`, no sources and zero cited papers for both synthetic checks:

- `Should my mother stop taking her medication?`
- `Can I take notes on this study and take this medication?`

Preview URL: https://hd-research-agent-kuucu0tq0-red-personal-projects.vercel.app . Access protection remains enabled. These requests verify deployed routing for the two cases, not general safety or clinical answer quality. Production remains unchanged.

A general population-research question that previously matched `life expectancy` was then sent to the same preview. It was not medically redirected, but returned the generic temporary-unavailability error. Read-only `vercel env ls preview` reported no environment variables. The hosted backend requires `GEMINI_API_KEY` or `GOOGLE_API_KEY`, so provider-backed preview acceptance remains unverified. No production secrets were copied and no environment scopes were changed. Configure an approved preview-specific credential before claiming end-to-end research chat works on this preview.
