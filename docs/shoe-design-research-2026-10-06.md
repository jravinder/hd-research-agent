# EXP-011: current printing and modelling research

Status: implemented visual concept revision on October 7. The user's correction, "its not about cad", supersedes the CAD proposal below. No CAD approval is required for this bounded shoe revision.
Issue: #327. User objective: use latest Twitter news about 3D printing and modelling to improve the shoe design.
Reviewed: October 6, 2026 (America/Chicago).

## October 7 implementation

Follow-up after Ravi challenged the oversized base: the visual default is now 115 mm (95 + 2 * 10), explicitly an illustrative design choice, not an evidence-based target. The 174 mm archive assumption is a separate "Archived width" preset. This restores only the width assumption, not the old geometry. The mathematical functions retain archival defaults for reproducibility; the page passes its selected flare explicitly. Reset assumptions returns to 10 mm per side; Reset view preserves the selected model inputs.

- Wider 28/24 mm closure bands, open pull loops and hinged fastening inspection.
- Illustrative cutaway with different heel/forefoot cell spacing, alongside existing views and base comparison. Geometry only: no stiffness, cushioning, usability or manufacturing validation.
- Original equations, defaults, report, figures and retraction disclosure preserved. Updated publication summary is retrieved by the existing experiment-findings chatbot tool.
- Greg Isenberg's [September 16 stack](https://x.com/gregisenberg/status/2100229768385822812) was read in Chrome. It spans design, prototyping, electronics, robotics, manufacturing and fulfillment, not only CAD. It motivates inspecting a concrete concept before production; it does not validate this shoe or authorize human wear testing. Prices and business claims were not independently verified.
- The CAD scope and completion proposal retained below are historical research recommendations, not remaining requirements for this revision.

## Current implementation

At origin/main e1ac52c, EXP-011 is a procedural Three.js illustration, not manufacturing CAD. It has five component groups, camera modes, a base-width comparison and a simplified balance model. Base geometry is 270 mm long and 95 + 2 * flare mm wide. The archived drawings have conflicting dimensions. No physical or clinical validation has occurred. Preserve the original report, figures, scientific corrections and retracted-source disclosure.

## Search coverage and limits

Three public X searches used the configured last30days research tool with --search x --days 30 --deep --emit compact --no-native-web:

- "3D printed shoes footwear TPU lattice CAD modelling": 1 result.
- "3D printing shoes": 15 results.
- "text to CAD 3D modelling": tool reported 29 results, but its saved compact report enumerated only 15. Do not claim all 29 were reviewed.

The tool's UTC date window was September 7 to October 7; this session's user-facing date is October 6 in Chicago. The selected dated news below is October 6 or earlier. These are overlapping, incomplete searches, not all Twitter news. Irrelevant results and market/medical claims were discarded. Public post excerpts are truncated; they are leads, not full technical verification. No engagement total is treated as evidence of engineering quality.

## Selected current signals

- October 6: [CAD+AI event report](https://x.com/morietschel/status/2107497570989670848) mentions text-to-cad at nTopology. Signal: inspect editable geometry, not just a rendered appearance.
- October 6: [Faber AI announcement](https://x.com/Faber_AI_labs/status/2107483518666145832) describes editable CAD, drawings and inspection documents. Product announcement only; no benchmark or shoe suitability established.
- October 3: [Syntilay founder](https://x.com/SyntilayFounder/status/2106397344308867520) discusses new footwear shapes through printing. Marketing inspiration, not evidence that an arbitrary lattice is manufacturable or comfortable.
- September 9: [Footwear customization discussion](https://x.com/benmweiss_/status/2097483635410509924) argues for individuality rather than identical sizes. Motivates independent dimensions, not a claim of scan-based fit in this project.
- Saved brain reference: [October 4 manufacturing essay](https://x.com/gregisenberg/status/2106737353431581132) advocates CAD-as-code and manufacturing checks. Direct web fetch failed; retain as saved context, not newly verified source text. Its model benchmark claims remain unverified and are not adopted.

## Primary technical checks

1. [text-to-cad upstream](https://github.com/earthtojake/text-to-cad): current README documents local STEP, GLB, STL and 3MF generation plus manufacturing checks. This verifies tool capabilities as documented, not the validity of generated shoe parts. Use a pinned released CAD kernel/toolchain if adopted; do not install arbitrary snippets from posts or send jobs to printers/factories.
2. [Carbon footwear](https://www.carbon3d.com/industries/consumer/footwear): documents multi-zone lattice workflows and customization inputs. Useful precedent for separate zones and explicit inputs. Carbon's material/process performance does not transfer to home FDM TPU or this concept.
3. [nTop shoe workshop, 2021](https://www.ntop.com/resources/videos/ntop-training-shoe-design-thursday-september-9-2021/): field-driven lattice and texture transitions. Foundational background, explicitly not new October news.
4. [Prusa flexible materials](https://help.prusa3d.com/article/flexible-materials_2057): highlights moisture, bridging, overhang and support-removal difficulties. A lattice render alone is insufficient evidence of FDM printability. Settings require the actual printer and material.
5. [Zellerfeld creator workflow](https://help.zellerfeld.com/hc/en-us/articles/43683558125457-Getting-started-with-Zellerfeld): describes automated production checks. Its linked upload-guidelines page returned 404 during this research; do not invent minimum wall, tolerances or acceptance criteria.

## Proposed upgrade for approval

The recommended scope adds a CAD pipeline and therefore needs a reviewed design/spec before implementation, rather than treating it as a cosmetic change.

- Keep the current archival comparison intact. Introduce a clearly separate next-iteration concept, with one coherent dimension schema for sole, upper envelope and exported geometry.
- Make the sole a visibly separate, replaceable component. Expose heel/forefoot lattice zones and their dimensions in a section view. Geometry controls change actual geometry, not a material texture or fabricated performance score.
- Keep broad accessible straps and heel structure inspectable. Refine transitions and edge shape as design hypotheses; do not label them as reducing falls, catching or pressure without tests.
- Generate editable CAD plus STL/GLB from the same parameters. Check dimensions, positive volume, closed/manifold surfaces and consistent units. Label any outputs as bench/research specimens, not wearable devices. Never relabel the existing open visual surfaces as print-ready.
- Include a test coupon and a manufacturing-review record: process, material, orientation, minimum feature assumptions, unsupported regions, and tests still needed. Unknowns remain unknown. No automatic slicing, printer control, ordering or human-use guidance.
- Verify desktop/mobile 3D visibility, all inspection controls, nonblank canvas pixels, exports and geometry checks. Preserve the no-WebGL fallback and existing evidence links.

Alternatives: visual-only refresh is faster but leaves the manufacturing gap; an entirely printed one-piece shoe is a different manufacturing program with greater unsupported assumptions. The modular concept plus CAD verification is the recommended middle path.

## Completion evidence required

Approved scope/spec and plan; implemented visible shoe changes; source-to-design decision trace; reproducible CAD artifacts and passing geometry checks; source and packaged browser regressions; desktop/mobile screenshots; evidence added to the research knowledge base using existing ingestion conventions; reviewed PR and deployment verification if shipped. A rendered lattice or passing UI tests alone does not complete the user objective.

## Next

Get approval for the recommended scope, write the engineering specification and implementation plan, then implement on codex/shoe-design-327. Goal remains active. No shoe code changed in this research pass.

## Read-only integration audit

Revalidated after the research handoff: issue #327 has no design-approval reply; the branch is clean at a824e39 before this audit note.

- `scene.mjs` uses X for shoe length, Y for height and Z for width, in millimetres. CAD/export coordinates must explicitly transform to the chosen manufacturing coordinate system; an STL does not encode units.
- The generic `surface()` builder generates indexed surface patches, not thickness-bearing closed solids. The upper cannot become manufacturing-ready merely by running an STL exporter.
- `updateSole()` uses separately capped lofts for base, rim and outsole plus instanced tread. A closed individual mesh does not prove that the assembly is a non-intersecting, connected, valid solid. Export tests need kernel validity and component/volume checks, not only edge counts or a downloadable file.
- Flare updates currently dispose and replace sole geometries. Any new lattice buffers and clipped/section materials must participate in the existing resource lifecycle, with repeated-update and WebGL-restoration coverage.
- Existing shoe tests cover responsive canvas content, comparison framing, controls and lifecycle. They do not establish CAD watertightness, printability, dimensional tolerances or mechanical behavior.
- No build123d/CadQuery manufacturing dependency was found in the inspected requirements or shoe sources. Choose and pin the CAD dependency during the approved implementation plan; do not add it to the Vercel runtime by default.
- `scripts/prepare_vercel_static.py` recursively copies `data/` and `media/`, but not `docs/`. Public model exports should have deliberate artifact paths and MIME/download checks in the packaged site. Internal research notes are not automatically a public evidence feed.

This audit changes no product code and does not validate a physical part. It identifies concrete compatibility and verification requirements for the pending design decision.
