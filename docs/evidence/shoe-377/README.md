# Shoe Inspection Workspace

Issue #377; branch `codex/show-hn-integration-362`; draft PR #363.

The shoe occupies an unframed stage beside its component inspector on desktop.
On mobile, the stage precedes the component controls. Inspect detail focuses
the selected component; Whole shoe restores the overview. The visible base-width
slider updates the existing geometry and numeric model. Research stays collapsed.
Homepage, Papers and shared styles are unchanged. No production deployment.

## Context Follow-up

The page now opens with who the concept is for, its design question and a direct
link to Pyo et al. (PMID 28851209). The visible "Why these features?" section
explains the base, fastening, heel and sole intentions, then the next prototype
steps. Basic context is not hidden under Model and sources. No design history
or archived performance claims were restored.

- `intro-320.png`, `intro-390.png`, `intro-1440.png`: updated page screenshots.
- Network-enabled browser assertions pass at all three widths: intro and
  rationale visible, intro before the workspace, no horizontal overflow.
- Copy tests: 2 pass, including the new missing-context regression.
- Packaged acceptance after context changes: all 47 pass (93.2 seconds).

## Visual Evidence

- `studio-desktop.png`: 1440px, network-enabled local preview.
- `studio-mobile.png`: 390px, network-enabled local preview.
- `heel-detail-mobile.png`: component camera closeup.
- Generated offline-suite `shoe-*.png` files remain local and are ignored.

## Verification

- Scene lifecycle: 4 tests pass, including preserving the manual camera angle
  during focused width changes.
- Concept copy: 1 test passes.
- Network-enabled browser: Whole shoe clears the rotation checkbox.
- Final packaged acceptance suite: 47 tests pass, zero failures (110.7 seconds).
  Covers 320/390/1440px, geometry changes, framing, keyboard controls, reduced
  motion, WebGL recovery, offline and no-JavaScript fallback, and asset MIME types.
- Desktop restore captures initially differed by exactly one vertical raster
  pixel. Geometry checks now read the canvas buffer directly, with buffer
  preservation enabled only in the test browser. Layout screenshots remain
  unchanged; image-difference thresholds have not been loosened.
  Normal captures wait for rendering; the paused-clock test advances its own
  frames explicitly so capture cannot deadlock on that clock.

These checks establish UI behavior, not clinical or manufacturing validity.
