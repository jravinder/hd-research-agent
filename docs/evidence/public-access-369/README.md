# Whole-inventory page access audit (#369)

## Reproduced baseline

The packaged pre-fix branch (source revision `013e6a1`) was audited in Chromium
on October 24, 2026. The inventory is discovered from every root HTML file in
the package, not a hand-picked route list: 43 pages.

`tests/test_public_page_access.cjs` failed 11 route/viewport combinations across
390 and 1440 pixels:

- Chat: skip link did not transfer focus to a main landmark (both widths).
- Dashboard and its Workspace redirect: missing document title (both widths).
- Guide: document-level horizontal overflow (390 pixels).
- Studio: no visible H1 (both widths); the initial inventory also found mobile overflow.
- Targets: five unhandled molecular-viewer parsing errors (both widths), tracked
  separately in #370.

The test retains all pages and checks rendered titles, visible primary headings,
keyboard activation of the skip link, document overflow, visible broken images
and uncaught JavaScript errors. The dedicated chat regression also reaches the
skip link using keyboard navigation from the composer.

This is packaged local verification. It does not establish production deployment,
screen-reader compatibility, scientific accuracy, or hosted-provider availability.

## Follow-up checks

- Final packaged inventory: all 43 pages passed at 390/1440, including redirect
  destinations, rendered structure, skip focus, overflow and visible images.
  Results are recorded in `public-page-access.json`.
- Python regression: 438 tests passed in 95.691 seconds.
- Chat keyboard skip-link and named composer: 390/1440 passed; existing 15
  rendering tests passed.
- Dashboard and Workspace redirect: rendered title/H1 and search navigation
  passed at 390/1440.
- Studio: 320/390/1440 passed with usable iframe dimensions, keyboard tab
  selection/closing and focus recovery. Static runtime/cost claims removed.
- Packaged internal link validation and `git diff --check` passed.
- Inventory test includes a blocked-Tailwind negative control and verifies
  computed utility styles before making layout assertions.
- Three source-copy guards prevent unsupported target validation, cancer-safety
  assurance and hallucination-free promises. This is not a comprehensive review
  of every quantitative or clinical claim remaining in the target profiles.
