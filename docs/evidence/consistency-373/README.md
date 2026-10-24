# Homepage and Papers Consistency

Issue #373, 2026-10-24. User requested a consistent experience between the
main page and papers. Integration branch and draft PR #363; not production.

## Changes

- One runtime header for homepage and subpages, retaining static no-JS fallback.
- Explicit Papers destination instead of Start Here, plus Browse papers from the catalog.
- Shared research colors, responsive gutters, content width and heading sizing.
- Homepage and catalog: 1120px desktop frame, 28px desktop gutters, 16px mobile
  gutters; 30px desktop and 26px mobile titles. Reports retain a narrower measure.
- Chat paper citations include View in Papers, returning to the library filtered
  by normalized PMID. External PubMed and PMC links remain available.

## Evidence

`test_research_consistency.cjs` compares rendered header links, frame geometry,
title sizing and link color at 320/390/1440. It also exercises the real chat
source renderer with a labeled fixture, follows its internal link, and opens
the actual saved passages for PMID 41770933. This is navigation verification,
not a live model answer. Screenshots show the real homepage and catalog.

The regression first failed on the old Start Here destination. A new chat
source-link assertion also failed before implementation. Existing navigation,
homepage/no-JS, catalog, reading-level and Studio tests cover shared behaviors.
The catalog test now waits for the expected history URL before inspecting it;
it retains the original empty-result/deep-link assertions.

The initial broad Python run caught an obsolete Start Here assertion, which
was updated to the intended Papers contract. The final Python run passed all
446 tests. Packaged consistency, homepage/no-JS, catalog, Studio, reading-level,
mobile navigation, chat rendering, 25 experiment pages and internal links passed.

The broad public-page audit timed out twice on Targets with its 8-second load
limit. A separate diagnostic completed that page's load in 9.291 seconds, with
viewer blob requests completing near 9.1 seconds. The audit timeout was not
relaxed; a full 43-page audit pass is not claimed for this revision.

No archived research data was changed. No PubMed/PMC page is restyled or hosted
by this change. Production deployment and hosted-provider acceptance remain
separate release gates.
