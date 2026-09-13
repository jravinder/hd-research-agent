# Local Three.js Dependency

- Package: official `three@0.180.0` (revision 180), MIT license.
- Upstream: https://github.com/mrdoob/three.js/tree/r180
- Registry archive: https://registry.npmjs.org/three/-/three-0.180.0.tgz
- Retrieved 2026-09-13 using `npm pack three@0.180.0 --ignore-scripts`.
- Archive SHA-1: `b930cabfb524f6d36bf63e874b4d866888b50487`.
- npm SHA-512 integrity:
  `sha512-o+qycAMZrh+TsE01GqWUxUIKR1AL0S8pq7zDkYOQw8GqfX8b8VoCKYUoHbhiX5j+7hr8XsuHDVU6+gkQJQKg9w==`

Included from the archive, retaining upstream paths:

- `three/build/three.module.min.js`
- `three/build/three.core.min.js`
- `three/examples/jsm/controls/OrbitControls.js`
- `three/LICENSE`
- `three/package.json` (upstream package metadata, not an installation manifest).

The two build files, license and package metadata are unmodified. The only
OrbitControls modification replaces the bare `three` import with
`../../../build/three.module.min.js`. No import map, CDN, runtime fetch, extra
package, font, texture download, or build step is required.

## Scene Scope

`../scene.mjs` creates the shoe surfaces and fabric bump texture procedurally.
It does not contain or derive a scanned shoe, a manufacturer design, a clinical
model, a foot fit, a validated last, or manufacturing-ready CAD. No third-party
model or image assets are included. Gold base geometry is exactly 270 mm long at
its longest axis and `95 + 2 * flarePerSide` mm wide at its widest axis. The default
39.5 mm per side therefore illustrates 174 mm total width. Changing flare only
rebuilds the concept base and outsole; the upper, straps, heel and separate
95 mm comparison remain unchanged. This geometric relationship is not a
stability, efficacy, load, traction or comfort prediction.

The host must supply a nonzero width and height. The parent owns UI, status,
accessible part selection and view controls. `reset()` resets all scene options;
programmatic selection does not echo `onSelect`. Invalid views/parts and
non-finite flare values are ignored; finite flare is bounded to 0..60 mm per side.
Transparent inspection is confined to the exploded view. Reduced motion
disables spin; explicit view changes and direct manipulation remain available.
