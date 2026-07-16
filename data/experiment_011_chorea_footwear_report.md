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

## The concept

Three parametric concept renders (edit `PARAMS` and re-run):
- `fig1_side_profile.png` — feature callouts on a side profile.
- `fig2_recovery_base.png` — standard vs flared base and the larger recovery area
  (with the trip-risk trade-off called out).
- `fig3_sole_section.png` — firm/thin/low sole vs typical cushioned sole.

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
