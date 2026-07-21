# Experiment #11: A Footwear Concept for Chorea-Related Instability (AI-Assisted Design Study)

**Date:** July 15, 2026
**Type:** Design-concept study (literature-grounded), NOT a device, NOT lab-tested
**Renders:** parametric, `src/design/chorea_shoe_render.py`

> **Read this first.** This is a *computational design hypothesis* — an
> evidence-grounded concept and set of parametric drawings for experts to
> critique. It is **not a medical device, not validated, and not to be worn.**
> Footwear for a fall-prone neurological population is genuinely safety-
> sensitive; a wrong sole or heel geometry can *increase* fall risk. Nothing
> here should change anyone's footwear. We are data scientists, not clinicians.

## The problem (grounded)

Falls dominate quality of life in Huntington's disease, and being fall-prone is
one of the strongest predictors of nursing-home placement [PMID 30482318].
Roughly 60% of people with HD are recurrent fallers [PMID 19091714; PMID 24677581].

The HD gait/balance signature is specific:
- **Chorea** — brief, unpredictable, non-stereotyped involuntary movements — plus
  increased **spatiotemporal gait variability** and excessive trunk sway [PMID 30482318].
- Impaired **reactive balance** (recovering from an unexpected perturbation), not
  just anticipatory balance [PMID 30482318].
- Notably, fall history did **not** track with disease severity [PMID 24677581],
  which means *modifiable* factors (including equipment) plausibly matter.
- Crucially, quantitative gait analysis shows people with HD **spontaneously
  increase their base of support** (wider stance), alongside shorter, more
  variable steps and slower velocity [PMID 28851209]. The body is *already*
  widening the base to compensate — so a shoe that safely extends the effective
  base works *with* that strategy rather than against it. But it also implies a
  ceiling: the wider the base, the more it can catch during a variable swing.

## Prior art — what already exists, and the gap

Established stability/fall-prevention footwear is real and evidence-backed, but
**general, not chorea-specific**:
- New Balance 928v3 (rear-foot motion control, wide base), Brooks Addiction
  Walker 2 (rollbar, slip-resistant), Orthofeet (neuropathic feet).
- Proven features: slip-resistant outsole, firm/reinforced heel counter, wide
  base, wide toe box, easy closures, structured orthoses (a 2023 RCT reduced
  lateral postural sway ~18% in over-65s).

**The gap:** footwear-intervention research exists for Parkinson's, not
Huntington's. No product targets the *chorea-specific* challenge — sudden,
unpredictable perturbations and a high reactive-balance demand. This concept
therefore **builds on the proven feature set** and only differentiates where
off-the-shelf shoes don't help.

## Design principles (each tied to evidence)

| # | Feature | Why (grounded) | Confidence |
|---|---------|----------------|-----------|
| 1 | Widened, beveled/flared outsole base | Larger support polygon → more room to recover from a sudden involuntary movement (reactive balance) [PMID 30482318] | Medium — real trade-off: too wide raises trip risk |
| 2 | Firm, thin, low midsole | Lower centre of mass + preserved plantar proprioception; thick soft soles blunt balance (footwear-balance evidence) [PMID 38838650] | Medium-high |
| 3 | High, semi-rigid heel collar | Resists involuntary ankle inversion during chorea; collar height aids ankle stability | Medium |
| 4 | Secure midfoot strap | Keeps the foot located in the shoe during involuntary movement | Medium |
| 5 | Rockered outsole + rear rollbar | Guides a variable/bradykinetic stride (extends proven stability-shoe tech) | Medium |
| 6 | Slip-resistant high-friction tread | Established fall-prevention feature [PMID 38838650] | High (already standard) |
| 7 | *Distal mass pocket (optional, removable)* | Limb loading *may* damp involuntary movement amplitude in some movement disorders | **Low — speculative, evidence mixed. Flagged as unproven.** |

## A quantitative, testable claim (the core result)

Rather than assert "a wider base helps," we compute the effect using the standard
biomechanical definition of dynamic stability — Hof's *extrapolated center of
mass* (XcoM) and margin of stability [PMID 15519333; PMID 38484652]:

> XcoM = x_CoM + v_CoM / ω0,  where ω0 = √(g / L)

A fall (in this first-order single-inverted-pendulum sense) begins when the XcoM
crosses the lateral edge of the base of support. We compute only the **marginal**
contribution of the outsole flare to that lateral edge (leg/CoM height L = 1.0 m,
ω0 ≈ 3.13 s⁻¹):

| Base | Lateral half-width | Max recoverable lateral CoM velocity |
|------|--------------------|--------------------------------------|
| Standard (95 mm) | 47.5 mm | **≈ 15 cm/s** |
| Flared (174 mm) | 87 mm | **≈ 27 cm/s** |

**Result: the flare raises the maximum recoverable lateral perturbation velocity
by ≈ 83% (≈ 12 cm/s), equivalent to tolerating ≈ 39 mm more CoM offset per side
before the fall threshold** (`fig4_margin_of_stability.png`). This is the design's
central quantitative bet.

Honesty about the model: it is a *first-order* estimate of the outsole flare's
contribution only. It ignores stepping responses, the ankle strategy, real foot
pressure distribution, and the fact that a chorea perturbation is impulsive and
multi-directional. So treat 83% as an **upper-bound illustrative figure**, not a
predicted clinical effect — its value is that it makes the claim *falsifiable*.

## Falsifiable prediction

On a lateral perturbation platform (or treadmill-belt lateral translation), a
within-subject comparison of this flared-base concept against a proven standard
stability shoe (e.g., New Balance 928v3) as control should show:

- a **higher maximum recoverable perturbation velocity** (model upper bound
  +83%; a real, meaningful effect would be far smaller), and/or
- a **lower fall/step-out rate at a fixed perturbation magnitude** in people with HD.

If it does **not** move these measures, the flare hypothesis is wrong and should be
dropped — which is exactly the point of stating it numerically. The trip-risk
trade-off (a wider base can catch during swing) must be measured in the *same*
protocol, because it could cancel any stability gain.

## Both sides: the flare has an optimum (the honest counter-force)

A stability gain is only half the story. A wider outsole encroaches on the
medio-lateral swing path and can **catch and cause a trip** — and HD gait has
*increased step-width variability* [PMID 28851209], so a catch happens at a
smaller flare than in steady gait. Modeling both effects (stability benefit
roughly linear in flare; trip cost super-linear) yields a net benefit with an
**interior optimum** (`fig5_flare_tradeoff.png`):

- With typical variability, net benefit peaks around a moderate flare.
- With high HD gait variability, the optimum **shifts smaller** — a steadier
  walker can tolerate a wider base than a very variable one.

**This is the study's most useful prediction: the optimal flare is
patient-specific and shrinks as gait variability rises.** It reframes the design
from "wider is better" (wrong) to "there is a personal sweet spot, tunable to a
patient's measured gait variability." The trade-off curve is conceptual
(normalized units, not fitted) — its role is to make the trade-off explicit and
testable, and to warn against over-widening.

## A grounded moonshot: who could actually build it

The ambition is a **patient-tunable stability shoe** — each person's measured gait
variability sets the outsole flare (the fig-5 optimum), realized as a 3D-printed
zoned midsole. That sounds like a moonshot, but it is *grounded*: every capability
already exists commercially or institutionally. Nobody has connected them for HD
(`fig6_collab_pipeline.png`).

| Stage | What it needs | Real organizations with the capability (examples) |
|-------|---------------|---------------------------------------------------|
| **Measure** | Quantify each patient's gait variability | **Enroll-HD** already runs wearable-sensor gait/postural studies in HD at scale (~25k participants), funded by the **CHDI Foundation**; **Huntington Study Group** provides clinical-CRO services |
| **Tune + print** | Flare set to the patient optimum; zoned parametric midsole | **Adidas 4D / Futurecraft** (Carbon Digital Light Synthesis prints zoned "stability/shock/propulsion" midsoles); **New Balance + 3D Systems** (TripleCell); **Materialise Phits** (custom orthotics from foot scans + dynamic gait data) |
| **Validate** | Perturbation-platform trial vs a control shoe; trip-risk + fall outcomes; IRB | A movement-disorder gait lab + the Enroll-HD HD cohort; a pre-registered, falsifiable protocol |

**Why it's a *grounded* moonshot, not sci-fi:** parametric 3D-printed midsoles with
regional stiffness zones are already in production footwear; scan-to-print custom
orthotics driven by gait data already ship; and the HD field already measures gait
variability with wearables at scale under CHDI/Enroll-HD. The bet is *assembling
existing pieces* around one falsifiable prediction — not inventing new technology.

This is an illustrative capability map, **not an endorsement or partnership**, and
none of it is licensed to make a claim until the step-3 validation runs.

## The concept

Six parametric renders (edit `PARAMS` and re-run):
- `fig1_side_profile.png` — feature callouts on a side profile.
- `fig2_recovery_base.png` — standard vs flared base and the larger recovery area
  (with the trip-risk trade-off called out).
- `fig3_sole_section.png` — firm/thin/low sole vs typical cushioned sole.
- `fig4_margin_of_stability.png` — the quantitative model: margin of stability
  vs perturbation velocity for both bases, with the fall threshold marked.
- `fig5_flare_tradeoff.png` — the benefit/trip-cost trade-off and the patient-
  specific optimal flare (which shrinks as gait variability rises).

The concept is deliberately *additive*: items 2–6 are refinements of features
that already work; only the flared recovery base (1) and the distal mass (7) are
chorea-specific bets, and (7) is explicitly unproven.

## Honest limitations — the ceiling

- **No validation.** No gait lab, force plates, human subjects, or IRB. This is a
  drawing with a rationale, not a tested shoe. A high LLM/authoring confidence
  here means *nothing* about real-world efficacy.
- **Trade-offs the drawings can't resolve.** A wider base improves recovery area
  but can catch and *cause* trips. A firmer sole aids proprioception but reduces
  shock comfort. These are empirical questions.
- **The distal-mass idea is speculative** and could backfire (added distal inertia
  can worsen, not damp, some involuntary movements). Included only to be tested,
  clearly flagged.
- **Chorea is heterogeneous** — one geometry will not fit all severities/stages.

## What real validation would require (the honest next step)

A biomechanics collaborator and: instrumented gait-lab trials (force plates,
motion capture), a perturbation/reactive-balance protocol, a within-subject
comparison against a proven stability shoe (e.g., NB 928v3) as control, fall-risk
and trip-risk outcome measures, and IRB approval with people with HD. Only then
could any claim be made. Until then this is a hypothesis for experts to shoot at.

---

*AI-assisted design study for education and expert critique. Not a medical
device, not validated, not for wear. Data: PubMed. Renders: matplotlib,
parametric. We are data scientists, not doctors.*
