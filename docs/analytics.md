# Aggregate workflow analytics

Issue #284 provides fixed workflow events for the existing GA4 property
`G-N8BMJ7ZG5V`. Collection is disabled by default, including on production,
pending dashboard verification and a future reviewed enablement change.
No analytics dashboard access or live usage measurements have been verified.
If enabled, these are interaction counts, not evidence of research quality,
clinical outcomes, or unique people.

## Payload contract

| Event | Trigger | Additional fields |
| --- | --- | --- |
| `page_view` | Once per document/module initialization | None |
| `research_item_select` | Explicit experiment-row click, including modified clicks | None |
| `contextual_chat` | Marked contextual-chat link click | None |
| `chat_request` | Nonempty text or image request submitted | None |
| `chat_complete` | Request finishes | `outcome`: `complete`, `source_fallback`, `unknown`, `http_error`, `error`, `empty_response` |
| `source_click` | Marked citation or source-artifact link click | None |

Every event has fixed `page_title: 'HD Research Hub'`, sanitized `page_location`
and sanitized `page_referrer`. Only the two known production origins and a
small fixed pathname allowlist survive; query strings and fragments never do.
Unknown paths (including numbered experiment pages) collapse to `/`. Unknown
referrer origins are omitted as an empty string. Page metadata is captured
once, so workspace history changes cannot introduce experiment IDs later.
Without the literal boolean `window.HD_ANALYTICS_ENABLED === true`, all origins
install only a no-op helper: no GA library, queue, page view or event delivery.
Even with that flag, localhost, local IPs, preview deployments and unknown
origins remain disabled. Only `https://hdresearch.xyz` and
`https://hd-research-agent.vercel.app` are approved origins.

Only the five predefined workflow event names are accepted by `HDAnalytics.track`.
Completion outcomes must match their enum. Extra fields are discarded, not
spread into event payloads. No question, answer, search term, citation URL/title,
experiment ID, persona/health category, image name/bytes, error text, user ID,
or custom identifier is sent. This module adds no browser storage. If enabled,
Google Analytics may still use its own cookies and device/network metadata;
these counts must not be described as anonymous or consent-free.

`complete` and `source_fallback` come only from the API's allowlisted
`answer_status` on a nonempty response. Other or missing statuses map to
`unknown`. None establishes answer correctness. HTTP failures (`http_error`),
network/parsing/UI exceptions (`error`) and empty responses (`empty_response`)
are counted separately. A navigation that abandons a request may
produce no completion. Source clicks count intent, not confirmed downloads.
Filtering/default selections and browser history restoration do not count as
explicit item selections. Navigation and API behavior are unchanged.

## Implementation overview

`analytics.js` owns initialization and the `HDAnalytics.track` helper. Pages
load the module; `shared.js` supplies a guarded fallback loader. Repeated loads
do not initialize again. The default no-op helper preserves workflow behavior
while deployed collection remains disabled.

Chat requests/completions and explicit workspace selections call the helper.
Chat citations, workspace source/write-up and collection links, and study-to-chat
links use authored `data-hd-event` markers. The delegated click handler reads
only the marker, never href/text. Ordinary navigation is not instrumented.

Future enablement requires a reviewed change setting
`window.HD_ANALYTICS_ENABLED = true` before the first `analytics.js` load, only
after the dashboard and network checks below. No deployed enablement flag is
added here. Setting the flag after a no-op helper has initialized does not
activate collection in that document; a fresh load is required.

## Required GA dashboard check

Before enabling collection, disable Enhanced Measurement for this web stream in GA Admin
(including history-based page views, site search, outbound clicks, downloads,
form interactions and video interactions). Also disable any separately
configured automatic/user-provided-data collection or custom tags that read
forms, URLs, titles or personas. Verify the property's Google Signals and
advertising settings remain off.

When enabled, code sets `send_page_view: false`, `allow_google_signals: false`,
`allow_ad_personalization_signals: false` and `ignore_referrer: true`, then sends
one sanitized explicit page view. **These settings do not disable all GA
Enhanced Measurement collectors or override every server-side property rule.**
Dashboard settings cannot be confirmed by the offline suite. Do not claim
that all network analytics traffic is privacy-safe until those settings and
real requests are inspected. Collection must remain disabled until verification
is complete; explicit event guards alone are not sufficient.

## Verification

```sh
node tests/test_workflow_analytics.js
node tests/test_chat_rendering.js
node tests/test_research_workspace.js
```

No browser flag or network is required. VM tests execute the real module,
chat submission and workspace handlers, intercepting the GA queue at the
transport boundary. They check one config/page view on repeat load, allowlisted
events/outcomes, excluded sensitive data, unchanged API questions and links,
and nonblocking analytics transport errors. Approved-origin fixtures explicitly
enable collection. Separate regressions prove missing/non-boolean flags and
unapproved origins deliver nothing. These are not live GA receipt tests.
