# Experiment #12: Kynurenine Pathway Dysregulation in HD

**Date:** September 09, 2026
**Model:** rule-based (no LLM / no live network — see Method)
**Hypothesis scored:** h038 — Kynurenine pathway modulators (KMO/IDO1 inhibitors, KYNA enhancers)

## Research Question

Does the QUIN/KYNA imbalance in HD striatum represent a druggable target upstream of medium spiny neuron (MSN/SPN) excitotoxic death? Can KMO inhibition or IDO1 inhibition provide neuroprotection that complements mHTT-lowering approaches?

## Kynurenine Pathway Biology in HD

Post-mortem HD striatum shows 5-10x elevation of quinolinic acid (QUIN), an endogenous NMDA receptor agonist, alongside depletion of neuroprotective kynurenic acid (KYNA). KMO (kynurenine monooxygenase) is the branch-point enzyme dividing kynurenine toward QUIN (neurotoxic) versus KYNA (neuroprotective). IDO1 controls total kynurenine flux upstream.

## Method: rule-based scoring (no PubMed / no Ollama)

This sandbox has no outbound route to PubMed's E-utilities and no reachable Ollama instance, so this run does not attempt a live literature search or LLM call — both would fail silently or hang. Instead it applies h038's existing evidence dossier in `data/hypotheses_tracker.json` to h038's own scoring weights (0.40 evidence / 0.35 feasibility / 0.25 novelty) transparently, so the composite below is reproducible by anyone re-running this script against the same tracker state — no hidden randomness, no unlogged model call.

## Composite Score

**71.0/100** (Evidence 80 x 0.4 + Feasibility 63 x 0.35 + Novelty 68 x 0.25)

This reproduces h038's existing tracker score of 71/100.

| Component | Score | Weight | Rationale |
|---|---|---|---|
| Evidence | 80/100 | 0.4 | Two independently validated KMO-inhibitor tool compounds (CHDI-00340246: >80% striatal QUIN reduction + improved rotarod in R6/2 mice; Ro61-8048: 90%+ QUIN suppression) plus a 30+ year post-mortem biomarker (QUIN elevated 5-10x in HD striatum, Beal 1986 / Schwarcz 1992) and a 2026 pharmacotherapy review (PMID 42162688) tying the pathway to HD's neuropsychiatric and cognitive burden. Capped below 90 because no HD clinical-trial data exists for any KMO or IDO1 inhibitor as of 2026. |
| Feasibility | 63/100 | 0.35 | IDO1 inhibitors (epacadostat, BMS-986205) already carry human PK/safety data from oncology Phase 2/3 trials, giving a real repurposing path. KMO inhibitors (CHDI-00340246, Ro61-8048) remain preclinical tool compounds not yet optimized for human dosing, and CNS/brain penetrance is unconfirmed clinically for either drug class. |
| Novelty | 68/100 | 0.25 | Mechanistically orthogonal to every mHTT-lowering hypothesis (h014/h022/h032) and to h020's SPN ion-channel strategy: h038 targets the excitotoxin *source* (kynurenine pathway flux) rather than the receptor or the aggregate. Not scored higher because the QUIN/KYNA imbalance itself is one of HD's longest-standing known neurochemical abnormalities, not a new discovery. |

## Drug Candidates Evaluated

- CHDI-00340246 (CHDI Foundation KMO inhibitor): >80% striatal QUIN reduction, improved rotarod in R6/2 mice — the field's most rigorous HD target validation tool compound
- Ro61-8048 (KMO inhibitor): 90%+ QUIN suppression in systemic kynurenine-loaded animals; HD-relevant as QUIN is the primary excitotoxin in HD striatum
- Post-mortem HD striatum: QUIN elevated 5-10× vs controls (Beal et al. 1986; Schwarcz et al. 1992) — one of the longest-validated neurochemical abnormalities in HD
- PMID 42162688 (2026 pharmacotherapy review): documents 'beyond motor' symptom burden including neuropsychiatric and cognitive decline driven by kynurenine-serotonin axis disruption
- IDO1 inhibitors (epacadostat, BMS-986205): already in oncology Phase 2/3 trials — human PK/safety data available for potential repurposing; IDO1 reduces tryptophan availability, relieving kynurenine pathway pressure
- KMO inhibition is mechanistically orthogonal to mHTT-lowering (h014/h022/h032) — could combine as disease-modifying + neuroprotective co-treatment strategy

## What Argues Against This

- No HD clinical trial for any KMO or IDO1 inhibitor as of 2026 — pathway validated in preclinical models only
- CHDI-00340246 is a tool compound not optimized for human PK/safety — clinical candidate development still required
- QUIN overproduction in HD may be secondary to microglial activation (neuroinflammation) — addressing KMO without controlling inflammation (h001) may be insufficient
- Kynurenic acid (KYNA) elevation by KMO inhibition also blocks alpha7 nicotinic acetylcholine receptors — potential cognitive side effects from excess KYNA
- IDO1 inhibitors in oncology failed to show synergy with PD-1 blockade in most trials — cross-indication repurposing requires HD-specific efficacy validation

## Top Findings

1. KMO inhibition is mechanistically orthogonal to h014/h022/h032's mHTT-lowering strategy: it addresses the downstream excitotoxic cascade rather than the aggregate itself, making it a plausible combination partner rather than a competitor.
2. IDO1 inhibitors (epacadostat, BMS-986205) are the pathway's most repurposing-ready candidates because they already carry human PK/safety data from oncology trials — the missing step is HD-specific efficacy validation, not first-in-human safety.
3. CHDI-00340246 remains the field's strongest KMO target-validation tool compound (>80% striatal QUIN reduction, improved rotarod in R6/2 mice), but it is a tool compound, not a clinical candidate — real KMO-inhibitor development in HD has not yet reached human trials.

## Limitations

- No live PubMed search was performed this run (sandbox has no outbound route to NCBI E-utilities); the source evidence is h038's existing dossier rather than newly-mined papers.
- No LLM scoring was performed (no reachable Ollama instance); the composite above is a fixed, hand-derived rubric applied to that dossier, not a model judgment.
- No HD clinical trial exists for any KMO or IDO1 inhibitor as of 2026 — every claim above is preclinical or cross-indication (oncology) evidence.
- Kynurenic acid (KYNA) elevation from KMO inhibition also blocks alpha7 nicotinic acetylcholine receptors, a plausible source of cognitive side effects not addressed by this analysis.

## Reproducibility

Run with: `python3 src/run_experiment_12_kynurenine_pathway.py`
Requires: nothing beyond the Python standard library and `data/hypotheses_tracker.json` — no network access, no Ollama, no API keys.
Raw results: `data/experiment_012_kynurenine_pathway_results.json`

*Educational, not clinical. AI-assisted hypothesis scoring only, not medical advice.*