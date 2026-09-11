# Experiment #13: Complement Cascade & Neuroinflammation in HD

**Date:** 2026-09-11
**Method:** rule-based rubric applied to the h039 evidence dossier (no LLM, no live network call)
**Hypothesis:** h039 — Complement cascade inhibitors (anti-C1q mAbs, C3 inhibitors, C5aR antagonists)

## Research Question

Is complement-mediated synaptic pruning a tractable drug target in HD — one that could preserve medium spiny neuron synapses in the pre-symptomatic window, before neurons die?

## Why This Needed a Rewrite

The original version of this script called a local Ollama/Gemma 4 instance and live PubMed E-utilities to triage papers and synthesize a score. Neither is reachable from this project's cloud automation runner (GitHub-only outbound access), so the script had never produced a report. This rewrite keeps the research question and h039's existing, previously-curated evidence dossier, and scores it against an explicit, itemized rubric instead — fully reproducible, no external dependency.

## Pathway Biology

C1q (the classical complement pathway's initiation protein) binds stressed synapses in HD striatum and tags them for microglial elimination via C3 opsonization and C5a-mediated chemotaxis. Post-mortem human HD tissue shows elevated C1q/C3 deposits at synapses, and C3 knockout in HD mouse models (zQ175) preserves synapse density and motor performance — evidence for a causal, not merely correlative, role.

## Rubric Scoring

### Evidence — 79/100 (weight 0.4)

- [x] +22: Human post-mortem HD striatum shows elevated C1q/C3 synaptic deposits (multiple cohorts)
- [x] +24: Causal (not correlative) rescue: C3 knockout in zQ175 HD mice preserves synapse density + motor performance
- [x] +16: Mechanism confirmed ex vivo: C1q inhibition blocks microglial engulfment of HD synapses in HD tissue
- [x] +10: Cross-validated by an independent 2026 multi-regional snRNA-seq HD brain atlas (PMID 42393093)
- [x] +15: Anti-C1q mAb (ANX005) has already completed a Phase 2 trial specifically in Huntington's disease
- [x] -8: HD-specific clinical efficacy readout from that Phase 2 is not yet publicly disclosed

### Feasibility — 15/100 (weight 0.35)

- [x] +22: Lead compound (ANX005) already dosed in HD patients — clinical delivery/safety precedent exists, not a de novo program
- [x] +12: Target class de-risked systemically: pegcetacoplan (C3 inhibitor) is FDA-approved for PNH
- [x] +10: Backup mechanism (C5aR antagonism, e.g. PMX53) is CNS-penetrant in preclinical models, giving a second chemical route
- [x] -12: Chronic complement suppression carries a real infection risk (encapsulated bacteria) requiring prophylactic vaccination
- [x] -8: Blood-brain barrier penetration at HD-relevant CNS concentrations is unconfirmed for systemically dosed mAbs
- [x] -9: C1q also has a homeostatic developmental role; ChANGE-HD (PMID 42348656) raises a juvenile-onset plasticity concern for chronic dosing

### Novelty — 45/100 (weight 0.25)

- [x] +30: Only tracked hypothesis (of 83 in the tracker) targeting the complement / innate-immune synaptic-pruning axis
- [x] +20: Mechanistically orthogonal to every mHTT-lowering entry (h014/h022/h032): acts on synapse survival, not HTT protein levels
- [x] +15: Distinct from h001 (tocilizumab/IL-6): complement is innate-immune protein cascade, not cytokine signaling — explicitly differentiated in the tracker rationale
- [x] -20: Complement inhibition as a drug class is not itself novel — already approved/marketed outside HD (pegcetacoplan, and ANX005-class mAbs in GBS/NMOSD)

### Composite: 48.1/100

The tracker's existing h039 score is 70/100 — this rubric, built independently from the same underlying evidence, scores it 21.9 points lower. That is a meaningful disagreement worth surfacing rather than smoothing over (see Key Finding).

## Key Finding

This rubric scores h039 well below the tracker's existing 70 — mainly because the feasibility pillar (15/100) is dragged down by three concrete negative items (chronic infection risk, unconfirmed CNS penetration, and a developmental-plasticity concern from ChANGE-HD) that outweigh its positive items. The tracker's original 70 appears to have been anchored mostly on evidence strength — which this rubric agrees is genuinely strong (79/100: human post-mortem data, a causal knockout rescue, and a completed HD Phase 2 trial) — without weighting those safety/delivery caveats as heavily. Complement inhibition is still mechanistically orthogonal to every other tracked HD hypothesis: it targets synapse survival directly, upstream of and independent from mHTT-lowering (h014/h022/h032) or general neuroprotection (h037/h038). But its lead compound (ANX005) already being dosed in HD patients cuts both ways — real clinical precedent, but also a trial whose HD efficacy data has still not been publicly disclosed, which this rubric treats as an open risk rather than a presumed positive.

## What Would Change This Score

- Public disclosure of ANX005's HD Phase 2 efficacy data (up if positive, down if it missed endpoints)
- Confirmed CNS complement suppression at HD-relevant concentrations (currently assumed, not measured)
- Any report of infection-related adverse events in the completed GBS/NMOSD Phase 3 programs, which would raise the safety concern that currently caps the feasibility score

## Note for the Tracker

This experiment does not overwrite h039's tracker score — `data/hypotheses_tracker.json` is append-only per its own `scores` history convention, and reconciling a rubric-vs-curator disagreement is a judgment call for a future run, not this one. It's recorded here so the 22-point gap is visible rather than quietly inconsistent between the tracker and this report.

## Limitations

- This is a rubric applied to a single hypothesis's existing evidence entries, not a fresh literature search — it cannot surface papers not already in the tracker.
- Point values in each rubric item are a documented judgment call, not derived by any statistical or learned process; a different reviewer could reasonably weight them differently.
- No live PubMed or Ollama access was available in this run's environment; this script does not attempt either.

## Reproducibility

Run with: `python3 src/run_experiment_13_complement_neuroinflammation.py`
No external dependencies beyond the Python standard library and `data/hypotheses_tracker.json`.
Raw results: `data/experiment_013_complement_neuroinflammation_results.json`

*Educational, not clinical or medical advice. AI-research-assisted hypothesis scoring only — we are data scientists, not doctors.*
