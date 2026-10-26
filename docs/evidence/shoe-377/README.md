# Shoe Inspection Workspace

Issue #377; branch `codex/show-hn-integration-362`; draft PR #363.

The shoe occupies an unframed stage beside its component inspector on desktop.
On mobile, the stage precedes the component controls. Inspect detail focuses
the selected component; Whole shoe restores the overview. The visible base-width
slider updates the existing geometry and numeric model. Research stays collapsed.
Homepage, Papers and shared styles are unchanged. No production deployment.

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
