# EXP-011 Evidence and Model Audit

Audited 2026-09-13. Scope: original report, renderer, and cited literature. This is an evidence/copy handoff, not medical advice, a sizing guide, a manufacturing specification, or a human-study recommendation. The 3D object is illustrative, unbuilt, unvalidated, and not for wear.

## Corrections That Must Reach the New Page

1. **Retracted citation:** PMID 24677581 is retracted. Remove it from current supporting evidence and withdraw the claim that fall history did not track disease severity. Its further inference that equipment therefore matters was not demonstrated even by the reported association. [Retracted record](https://pubmed.ncbi.nlm.nih.gov/24677581/), [2017 retraction notice, PMID 28078767](https://pubmed.ncbi.nlm.nih.gov/28078767/).
2. **83% is arithmetic, not demonstrated benefit or a validated upper bound.** It is the change in a simplified model's zero-crossing when an assumed width changes from 95 to 174 mm. No uncertainty analysis, real effective-support measurement, or bound on human performance establishes the archive's "upper bound" label.
3. **No personal optimum was discovered.** The 31/17 mm peaks are imposed by arbitrary linear-benefit/quadratic-cost functions. The multiplier labeled "high HD gait variability" is not measured gait variability. Do not expose it as a patient severity or sizing input.
4. **Wider steps are not wider shoes.** PMID 28851209 is a seven-person HD observational comparison, not a footwear intervention. Its Table 2 and Results report that base-of-support variability was not significantly different (`p = 0.064`), although its Discussion inconsistently describes it as significant. Do not repeat the Discussion's overstatement or infer a flare-dependent trip threshold.
5. **Archived captions need explicit correction, not just a general disclaimer.** Figures label model zero as a fall threshold, arbitrary peaks as patient-specific optima, and capability examples as "Real partners." Preserve originals, but place corrective captions immediately beside them and a notice before the original report link.

## Source Ledger

Sources below are the cited papers' own PubMed records, publisher material, or full-text paper, not third-party medical summaries. Reviews are marked as reviews, not primary intervention experiments.

| Source | What is supported | What is not supported |
| --- | --- | --- |
| [Hof et al., 2005, PMID 15519333](https://pubmed.ncbi.nlm.nih.gov/15519333/) | Original inverted-pendulum/XcoM formulation combining CoM position and velocity, with a margin to the support boundary. Abstract checked. | Does not test EXP-011, HD footwear, 95/174 mm dimensions, or an 83% clinical effect. |
| [Pyo et al., 2017, PMID 28851209](https://pubmed.ncbi.nlm.nih.gov/28851209/) / [publisher full text](https://www.e-jmd.org/journal/view.php?doi=10.14802/jmd.17041) | Seven people with HD versus seven matched controls; wider base, shorter steps/strides, greater step/stride-length variability and slower walking. Abstract, methods, results, discussion and relevant Table 2 rows checked. | Does not demonstrate intentional compensation, footwear benefit, earlier shoe catches, or optimal dimensions. Base-width variability was numerically higher but nonsignificant; this is neither an established increase nor proof of equality. Small sample; participants could walk unassisted without falling during the study. |
| [Vuong et al., 2018, PMID 30482318](https://pubmed.ncbi.nlm.nih.gov/30482318/) | Review chapter describing HD gait variability and both anticipatory and reactive balance impairments. Supports background motivation. Its abstract also states an association with nursing-home placement. | Not a flare, collar, rocker, or tread intervention. Its statement about absent fall-targeted interventions is historical to 2018, not proof that no such research/product exists in 2026. Avoid the archive's intensified "dominate quality of life" framing. |
| [Curtze et al., 2024, PMID 38484652](https://pubmed.ncbi.nlm.nih.gov/38484652/) / [publisher full text](https://www.sciencedirect.com/science/article/am/pii/S0021929024001222) | Methodological paper: distinguishes physical from effective support and cautions against interpreting instantaneous MoS as global gait stability. Discusses finite CoP response, reference frames, effective pendulum length, and gait phase. | Does not turn a shoe outline into a measured usable support boundary or make MoS = 0 a universal real-world fall threshold. Does not establish the archive's 83% upper-bound interpretation. |
| [Busse et al., 2009, PMID 19091714](https://pubmed.ncbi.nlm.nih.gov/19091714/) | Observational clinic sample: 14 of 24 participants reported at least two falls in the preceding year (58.3%). Abstract checked. | Not a population-wide prevalence estimate and not evidence for footwear efficacy. Prefer omitting the statistic from the new page; if retained, include sample, retrospective interval, and definition. |
| [Williams et al., PMID 24677581](https://pubmed.ncbi.nlm.nih.gov/24677581/) | PubMed identifies this as a retracted publication and links the [retraction notice](https://pubmed.ncbi.nlm.nih.gov/28078767/). | Do not use its results to support current claims. Retraction reason was not established in this audit; do not invent one. |
| [Nor Azhar et al., 2024, PMID 38838650](https://pubmed.ncbi.nlm.nih.gov/38838650/) | Scoping review of 56 footwear/orthosis/insole studies in adults aged at least 60. Eligibility excluded neurological, musculoskeletal, and cardiovascular disease. Some features influenced measured balance; considerable uncertainty remained. Abstract checked. | Not HD evidence, not proof that a particular combination prevents falls, and not support for invented confidence grades. Does not validate the concept's dimensions, material stiffness, or slip resistance. |
| [Robbins et al., 1992, PMID 1401691](https://pubmed.ncbi.nlm.nih.gov/1401691/) | Additional primary study: randomized-order crossover in 25 healthy men aged at least 60, using balance-beam performance. Sole thickness/hardness influenced the measured task. Abstract checked. | Indirect design context only. Not HD, not a trial of EXP-011, not a real-world fall-reduction result, and not evidence that an 18 mm sole is appropriate. |

Pyo Table 2 check: mean base of support was 12.83 versus 7.05 cm (`p = 0.025`); its coefficient of variation was 34.80% versus 21.33% (`p = 0.064`). These are gait measurements, not outsole dimensions. The Results and table take precedence over the Discussion's inconsistent significance claim. [Publisher paper, Table 2 and Results](https://www.e-jmd.org/journal/view.php?doi=10.14802/jmd.17041).

Access limits: PubMed intermittently returned browser checks; indexed PubMed abstracts/metadata supplied the core records. Pyo's publisher full text was subsequently checked through a read-only HTTPS fetch after browser retrieval failed. This is a bounded citation audit, not a systematic review or a claim that no relevant footwear study exists anywhere.

## Exact Model and Units

Renderer references: `src/design/chorea_shoe_render.py:168`, `:175`, `:188`.

```text
g = 9.81 m/s^2                         assumed gravitational acceleration
L = 1.00 m                            assumed effective pendulum length
omega0 = sqrt(g/L) = 3.13209 s^-1
x                                     lateral CoM position, m
v                                     lateral CoM velocity, m/s
XcoM = x + v/omega0                    m
b = W/2                               assumed lateral boundary, m
MoS_right = b - XcoM                   m, for the positive/right boundary
MoS_symmetric = b - abs(XcoM)           m, nearest edge of a symmetric 1D interval
v_zero = omega0 * (b - x)              m/s, positive-boundary zero-crossing
```

The archived calculation sets `x = 0`, assumes a stationary symmetric base, and uses `v_zero = omega0 * b`. It does not simulate a perturbation's force, duration, impulse, or resulting movement. CoM velocity is not interchangeable with platform/belt velocity. `L` is an illustrative effective pendulum length, not a visitor's body height or a measured subject parameter.

| Assumed total width | Half-width | Positive-direction model zero-crossing, x = 0 |
| --- | --- | --- |
| 95 mm | 47.5 mm | 14.8774 cm/s |
| 174 mm | 87.0 mm | 27.2492 cm/s |

Derived locally: difference = 12.3718 cm/s; difference in boundary position = 39.5 mm per side; ratio change = `(174 / 95 - 1) * 100 = 83.1579%`. The report's approximately 39 mm is an imprecise presentation of 39.5 mm. These are deterministic outputs of assumptions, not observed effects, probabilities, confidence scores, or safety limits. At the same `x`, `v`, and `L`, the model's margin change is simply the boundary shift of 39.5 mm. Percentage zero-crossing changes are not generally width ratios if `x` changes or is nonzero.

Unit check: the figure's `half * 100 - v / OMEGA0` is dimensionally correct because that local `v` is already in cm/s. A new implementation using m/s must convert the whole resulting margin to cm. Do not subtract metres from centimetres.

Assumptions omitted from the plotted calculation: actual contact and pressure distribution; whether a flare carries load; deformation and material behavior; friction/sliding; reaction time and available ankle torque; stepping and angular-momentum strategies; gait phase and double support; multi-directional motion; obstacle clearance. A drawn outsole is not the effective base of support. A larger model margin neither guarantees recovery nor predicts fewer falls. No demonstrated upper bound on human benefit follows from this simplified model.

## Width and Geometry Inconsistencies

| Location in renderer | Actual definition | Consequence |
| --- | --- | --- |
| `PARAMS`, lines 35-38 | `std_base_w=95`, `wide_base_w=138`, `base_flare=22` mm | These are independent illustrative settings, not a single linked width specification. |
| `fig_side_profile`, lines 54-58 | `base_flare=22` extends the heel in the side-view length direction; toe extension is `0.7 * 22` | This parameter is not the 18 mm lateral add-on used in the top view. |
| `fig_recovery_base`, lines 117-127 | Concept maximum width is `138 + 2 * 18 = 174` mm; standard maximum is 95 mm | The comparison includes both a wider core and a further flare. The 18 mm add-on alone does not produce the entire 79 mm width difference. `area` is a width proxy, not an area. |
| `fig_recovery_base`, line 114 | The displayed foot ellipse also widens from `0.72 * 95 = 68.4` to `0.72 * 138 = 99.36` mm | Not a controlled same-foot comparison. The polygon tapers, so maximum width is not a constant support width along its length. |
| `fig_sole_section`, lines 140-147 | Standard base spans 120 mm; concept spans 160 mm (`120 + 2 * 20`) | Neither matches the model's 95/174 mm pair. Heights 42/18 mm are separate drawing choices; no calibrated materials or product measurements. |
| Model constants, lines 168-172 | Hard-coded 47.5/87 mm half-widths | Editing `PARAMS` does not update the model. Do not describe all archived diagrams and equations as one synchronized parametric model. |

For a new hypothetical width control, choose and disclose one convention: `total width = reference width + 2 * extension per side`. With reference width 95 mm, the archived 174 mm case requires 39.5 mm per side. A 22 mm extension would instead give 139 mm and a 21.7680 cm/s zero-crossing, not 27.2492. These are model examples, not proposed wearable dimensions. Keep the foot outline fixed in a same-foot geometry comparison and label any 3D proportions as illustrative. Neither screenshots nor exported geometry establish manufacturing readiness.

## Trade-Off Curve: An Assumed Scenario

Renderer references: `src/design/chorea_shoe_render.py:217` and `:229`.

```text
f = extension per side in mm, plotted from 0 to 60
B(f) = 0.10 * f
C(f) = 0.0016 * k * f^2
N(f) = B(f) - C(f)
f_peak = 0.10 / (2 * 0.0016 * k)
```

`B`, `C`, and `N` use arbitrary dimensionless scores: 0.10 must carry mm^-1 and 0.0016 must carry mm^-2 for dimensional consistency. Their relative weighting, quadratic shape, and `k=1.0`/`1.9` are author-selected, not fitted to gait observations or trip probabilities. For this assumed function, the analytic peaks are 31.25 and 16.4474 mm. Sampling 200 points gives 31.3568 and 16.5829 mm, displayed as 31 and 17 mm. The inward shift is a mathematical consequence of increasing the penalty coefficient, not a discovered patient relationship. The existence and location of a real optimum remain unknown.

New labels: "Assumed geometry score", "Assumed clearance penalty", "Scenario A/B", "Illustrative score (arbitrary units)". Do not use "your optimum", "HD severity", "fall risk", "safe width", "recommended flare", or numeric risk/confidence badges. There is no source-backed numerical clearance model in the renderer.

## Evidence Versus Design Bets

| Feature | Evidence status and safe language |
| --- | --- |
| Flared base | Geometry hypothesis: "A wider outline moves the assumed support boundary in this model. Its usable support and clearance effects are unknown." |
| Low/firm sole and textured insole | Indirect non-HD footwear context: "Sole structure and surface texture are design variables; this concept has no measured stiffness or sensory outcome." Avoid promising preserved proprioception or claiming all thick soles blunt balance. |
| Collar and strap | Proposed construction features: "Illustrative collar and midfoot closure." No evidence here that this collar resists choreic inversion or the strap retains the foot during involuntary motion. |
| Rocker/rear element | Design bet: "Illustrative sole profile." No measured stride guidance or HD benefit. A silhouette is not a validated rocker mechanism. |
| Tread | Appearance/design intent only: "Concept tread pattern; traction unmeasured." Do not assert slip resistance or treat higher friction as universally safer. |
| Distal mass pocket | Unsupported in the supplied citations: "Speculative archival feature; no chorea-damping result established." Prefer omit from the active concept; no weight dose, tuning control, or inferred benefit. |

Replace the archive's Low/Medium/High confidence column with source categories such as "Observed HD gait", "Biomechanical model", "Indirect footwear study", and "Unvalidated design choice". None is a device-efficacy rating. The uncited "2023 RCT / 18% sway reduction" cannot be traced from the report and should not appear as established evidence. Claims that no HD-specific product/research exists, all listed features are proven, or current shoes do not help are not established by this audit.

## Organizations and Archive Corrections

- Figure 6's "Real partners" wording conflicts with its own no-partnership disclaimer. No supplied evidence establishes collaboration, endorsement, access, funding, or interest in EXP-011. Do not display organization names as partners or validators.
- The report specifically misattributes TripleCell to New Balance + 3D Systems. TripleCell was developed with Formlabs, as documented by the [manufacturer](https://formlabs.com/blog/new-balance-formlabs-drive-footwear-performance-customization/). This historical manufacturing example provides no evidence for EXP-011 performance or a relationship with this project.
- The Enroll-HD approximately 25k claim is not a sourced wearable-study sample in the report; do not equate general cohort enrollment with participants in a particular wearable study. Other capability examples were not independently verified here and are unnecessary for the safe new presentation.
- Do not carry forward the human perturbation protocol, patient-tuning pipeline, or claim that one validation step would automatically authorize benefits. Current status is simply unbuilt and unvalidated.

Suggested adjacent archive captions:

| Artifact | Correction |
| --- | --- |
| Original report | "Original July 2026 report, preserved unchanged. Current corrections: one cited study was retracted; model percentages are not clinical effects or validated upper bounds; patient-specific optima and partnerships were not established." |
| Figures 1-3 | "Archived concept drawing. Feature benefits and material properties were not demonstrated; dimensions differ between views." |
| Figure 4 | "Archived model plot. The zero line is a mathematical boundary under assumed geometry, not a real-world fall threshold. The 83% figure is a width-based model ratio, not measured benefit or a validated upper bound." |
| Figure 5 | "Archived hypothetical curve. Peaks follow chosen coefficients, not patient data; this is not a sizing or risk tool." |
| Figure 6 | "Archived capability map. Despite the figure's 'Real partners' label, no partnerships are established here. The report's TripleCell attribution should read New Balance and Formlabs." |

## Ready-to-Use Positive Copy

**Title:** "EXP-011: Footwear Concept"

**Status:** "Illustrative 3D concept. Unbuilt, unvalidated, not for wear."

**Question:** "How does an assumed outsole width change a simple lateral support model?"

**Evidence:** "A small observational study compared gait in seven people with HD and seven controls. It found a wider base of support and greater variability in step and stride length. It did not test this shoe." [Primary study](https://pubmed.ncbi.nlm.nih.gov/28851209/).

**Model:** "With a centered CoM and an assumed 1.0 m pendulum length, changing the model width from 95 to 174 mm shifts its zero-crossing from 14.88 to 27.25 cm/s. These are illustrative calculations, not measured recovery speeds or predicted benefits." [Model source](https://pubmed.ncbi.nlm.nih.gov/15519333/).

**Boundary:** "Published gait evidence motivates the question. The geometry, materials, and clearance trade-offs remain design hypotheses. No clinical benefit or suitable personal dimensions have been established."

**Outlook:** "This study makes the geometry and assumptions available for scrutiny. It provides no wearable product, manufacturing specification, or personal recommendation."

## Verification and Provenance

- Ran `gbrain ask "EXP-011 chorea shoe footwear concept evidence design width support"` before browsing, then `gbrain get exp11-chorea-footwear`. The brain note repeats the original 83%/optimum claims; it is project history, not independent evidence. No brain files were edited because this handoff owns only this audit.
- Read the report and renderer; independently recomputed the width ratios, zero-crossings, and analytic/sampled trade-off peaks with Node. Did not execute/import the renderer, regenerate figures, or change source data. All eight original hashes below were rechecked and matched; audit ASCII/whitespace checks passed.
- Initial worktree status was clean. Only this audit file was authored; no commits.
- Original SHA-256 values for preservation checks:

```text
268165816f44a7ba051c801fedd28f628e30c7ea923065e68d1b8ddfee8431b2  data/experiment_011_chorea_footwear_report.md
f18ec30408e8c733132c5e582fbd99d65b0940b838beedb920d4555ba8d10c08  src/design/chorea_shoe_render.py
b1801598621cfd416d3ce7922c38577108c797722a26bf4df4b42cc108d6a553  media/experiment-11/fig1_side_profile.png
c82402e1b504195f45bfe346fff18bb70318f96a98b5aebc41761ec1c4f0d6c2  media/experiment-11/fig2_recovery_base.png
92cc809aae86684a450532858eac2dd0af85ef1686dd84012e2e8ec1e8ed1c7d  media/experiment-11/fig3_sole_section.png
4ff518e9561afba22c4b587091d5ceef5ce8251153847f011c661f6b6870e654  media/experiment-11/fig4_margin_of_stability.png
755b15c56a3841e7ca7afda08da7bfc9b1897590c02664d0bf663288b0a172b2  media/experiment-11/fig5_flare_tradeoff.png
50ccdd397e77660d9f8a96e691a9ccca0615276cf7b4939cb87f5b7d1791ff6d  media/experiment-11/fig6_collab_pipeline.png
```

## Second Pass: Current HTML and Controller

Read-only review on 2026-09-13 of `experiment-11.html`, `lab.mjs`, `model.mjs`, and relevant scene geometry. Only this note was appended. Default outputs and slider-extreme arithmetic were independently checked; no new clinical inference is warranted.

- **P2: Uncorrected claims return through the fallback/share image.** HTML `og:image` and `#shoe-fallback` use archived figure 1, whose visible annotations assert inversion resistance, stride guidance and proprioceptive benefits and include the speculative mass pocket. `lab.mjs:109` labels it only as an original drawing. This bypasses the corrected archive captions and contradicts the unqualified statement that the pocket is absent from this concept view. Use a claim-neutral fallback/share image, or a visible explicit correction beside the fallback; scope the absence statement to the interactive 3D model. The original figure itself must stay unchanged.
- **P2: The evidence-row report link bypasses the retraction notice.** The "Five components, no device-level evidence" row links directly to the unchanged markdown as "Original rationale" before the warning in `#artifacts`. A visitor can enter the retracted disease-severity argument and the withdrawn 83%/optimum claims without seeing the correction. Route that link through `#artifacts`, where the report download already follows the specific retraction and archive notices, or put an equivalent correction beside this earlier link.

## Final Verification: Both Findings Resolved

Verified 2026-09-13: fallback, OG image and registry image now use the visually reviewed, claim-neutral `media/experiment-11/lab/concept-poster.png`; its SHA-256 matches the registry (`9c857c0fd533e16e344712ced9f4c35b14d92f332c268e5e79ddd489972c0f9a`). Fallback alt text, caption and controller error status identify an unbuilt, unvalidated concept not for wear. The mass-pocket absence statement is limited to the interactive 3D model.

The evidence-row rationale link now routes to `#artifacts`, with the explicit retraction warning before the original report link. Registry metadata also retains the retracted citation, nonclinical meaning of 83%, and small-sample/nonsignificant base-width-variability caveats. All eight original report/renderer/figure hashes still match. No remaining findings in this bounded two-issue verification; no broader suite was rerun, no parent files edited, and no commits made.
