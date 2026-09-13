# EXP-011 Concept Lab: Ten Passes

Issue: [#281](https://github.com/jravinder/hd-research-agent/issues/281), including [#275](https://github.com/jravinder/hd-research-agent/issues/275).
Branch: `codex/shoe-concept-lab-20260913`. Base: `e2859c2`.
PR [#282](https://github.com/jravinder/hd-research-agent/pull/282) merged as
`e3bb9d1e199ab13a50d2eb317f365006f4b41843`.

These are ten engineering/review passes, not scientific experiments or human trials.
Original report, six figures and PDF remain archival artifacts, unchanged.

| Pass | Status | Finding / evidence |
| --- | --- | --- |
| 1. Source/model audit | Complete | Found retracted PMID 24677581, nonsignificant base-width variability, arbitrary optima and inconsistent widths. [Audit](source-audit.md). |
| 2. Layout/content hierarchy | Complete | Unframed shoe first, clear unbuilt status, components, model, evidence, open work and archive. |
| 3. Geometry/viewer | Complete | Local pinned Three.js, five selectable components, four views, reference/concept comparison, on-demand rendering. Visually checked in desktop/mobile browser. |
| 4. Model controls/parity | Complete | Missing-module RED reproduced, then 10 numeric tests GREEN. Exact units, domain corners, signed margins, width parity and arbitrary-penalty math. |
| 5. Evidence/validation narrative | Complete | Removed efficacy/optimum/partner claims. Adjacent archive corrections include retraction, geometry and model caveats. Original files preserved. |
| 6. Mobile/accessibility | Complete | Initial 21 checks passed including 320/390/1440px, pixels, controls, reduced motion and no overflow. Fixed inherited mobile padding; report filename wraps. |
| 7. Failure/performance states | Complete | Context-loss RED reproduced, restoration fixed and GREEN; reduced-motion changes, unavailable WebGL/module, no-JS, offscreen rendering and disposal checked. |
| 8. Visual/independent review | Complete | Replaced claim-bearing fallback; corrected report-link bypass; fixed post-spin camera alignment, added keyboard zoom and disposed instanced treads. Screenshots and targeted regressions cover findings. |
| 9. Regression/security/publication | Complete | 213 Python tests + 192 subtests, 28 packaged JS/browser checks, 3 resource-lifetime checks, existing browser suites and dependency audits pass. Final exact-head CI passed. Both vendor modules tracked; clean committed archive build/browser checks passed. |
| 10. PR/production verification | Complete | Normal PR merge; exact revision, 57 routes/assets, 28 live JS/browser checks, in-app 1440/390/320px and hosted correction answer passed. Post-merge Tests and Site Smoke Check both passed. |

## Guardrails

- Unbuilt concept, not validated, not for wear. No care or sizing advice.
- No new device efficacy, fitted risk model, clinical result or partner claim.
- Original report/figures and their bytes remain unchanged. The registry image is explicitly replaced with a visually reviewed, claim-neutral render of the new model, not automatically re-approved. No changes to credentials.
- All changes made in the isolated worktree. Primary checkout untouched.

## Reviewed Poster

The new 1200 x 860 poster was captured from the actual locally rendered scene at
600 CSS pixels, DPR 2. Visually inspected before explicitly registering its hash:
`9c857c0fd533e16e344712ced9f4c35b14d92f332c268e5e79ddd489972c0f9a`.
It replaces the annotated archival drawing only as the active fallback, social
preview and workspace illustration. The original six figures remain accessible.
The original report's reviewed hash is unchanged.

The publication metadata now carries the retraction/model corrections into the
workspace and chat tool context. A RED/GREEN regression confirms they survive
the production tool-result character budget. The source audit was saved to
gbrain as `pages/2026-09-13-exp11-evidence-corrections`.

## Independent Review Findings

- The archived fallback contained unsupported benefit labels. Replaced by the reviewed neutral poster in fallback, social metadata and publication registry.
- A direct report link bypassed corrections. It now leads to the archive's adjacent correction notice.
- Rotation persisted through camera presets and left comparisons misaligned. Presets now reset both object transforms and stop rotation; comparison copies the current orientation.
- Wheel/pinch zoom lacked a keyboard equivalent. Named zoom icon buttons now offer the same bounded zoom by keyboard.
- Replaced instanced treads disposed geometry but not instance buffers. Rebuild/reset/final-disposal paths now release both exactly once, with three offline lifecycle regressions.
- The broad `build/` Git ignore rule omitted vendor runtime files from staging. Narrow exceptions now track the two pinned Three.js modules. Fresh-checkout CI and modulepreload route inventory guard the deployable artifact.
- Final 320px inspection caught an orphaned reset button. A failing layout assertion reproduced it; compact spacing restored a single camera-control row and a visible next-section heading. [First viewport](package/shoe-320-first-viewport.png).

## Verification Commands

```sh
python3 -m pytest -q
node --experimental-vm-modules tests/test_shoe_scene_lifecycle.mjs
PLAYWRIGHT_MODULE=/path/to/playwright node tests/test_shoe_concept.mjs --browser
python3 scripts/build_research_workspace.py --check
python3 scripts/check_site_links.py --local .
python3 scripts/prepare_vercel_static.py
PLAYWRIGHT_MODULE=/path/to/playwright SHOE_STATIC_ROOT=public node tests/test_shoe_concept.mjs --browser
python3 -m pip_audit -r requirements.txt --progress-spinner off
```

Python dependency audit and isolated `three@0.180.0` npm audit: no known
vulnerabilities. Local Chromium checks are not a substitute for physical-device
or clinical testing. No device efficacy, clinical validation or physical prototype
is claimed.

## Production Verification

- Live: [EXP-011](https://hdresearch.xyz/experiment-11.html).
- `version.json` matched `e3bb9d1e199ab13a50d2eb317f365006f4b41843` before and after route checks.
- `check_site_links.py` passed all 57 discovered routes/assets, representing 28 unique HTML pages, plus API error contracts. Direct `curl -sI` for the originally reported Experiment 2 URL returned HTTP 200.
- All 28 JS/browser checks passed against production in 46.59 seconds, including pixel content, selected comparisons, mobile widths, keyboard zoom, graphics loss/restoration, dynamic reduced motion, no-JS/offline fallback and runtime MIME types.
- In-app production screenshots: [desktop](production/in-app-desktop.png), [390px](production/in-app-mobile-390.png), [320px](production/in-app-mobile-320.png). Viewer ready, no horizontal overflow or browser console errors.
- Hosted research check returned HTTP 200 in 38.83 seconds, `answer_status: complete`, an EXP-011 source and disclaimer. It correctly distinguished the 83% model ratio from measured benefit and identified PMID 24677581 as retracted with notice PMID 28078767. [Raw answer](production/hosted-answer.json).
- Exact-head [PR Tests](https://github.com/jravinder/hd-research-agent/actions/runs/34743689141) and Vercel checks passed. Post-merge [Site Smoke Check](https://github.com/jravinder/hd-research-agent/actions/runs/34743959547) passed.
- Post-merge [Tests](https://github.com/jravinder/hd-research-agent/actions/runs/34743959554) passed in 5m13s, including both source and packaged browser suites. The final production revision remained unchanged after verification.
- Issues #281 and #275 are closed with stale in-progress labels removed. This completion receipt is a documentation-only follow-up on the feature branch; deployed application code remains the verified merge above.
- Local preview server and all four workers are stopped. No Telegram ping during the configured 1am-7am silent window.

These are engineering and bounded model-output checks, not clinical validation,
physical-device testing, or a guarantee about every generated answer.

Nonblocking maintenance note: GitHub emitted its Node 20 action-runtime
deprecation warning for the existing checkout/setup action versions. The runner
used its supported fallback and all checks passed. Application Node tests ran
with the configured Node 22; no unrelated action upgrade was included.
