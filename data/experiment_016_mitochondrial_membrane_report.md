# Experiment #16: Mitochondrial Membrane Stabilization in HD — Elamipretide and Cardiolipin (h044)

**Date:** 2026-09-04  
**Hypothesis:** h044 — Elamipretide (SS-31 / MTP-131) -- synthetic tetrapeptide, inner mitochondrial membrane cardiolipin stabilizer  
**Target:** Cardiolipin / inner mitochondrial membrane structure / electron transport chain Complex II and III  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

h044 has carried a tracker score of 64 ("exploring") since 2026-07-05 and is cited as a mitochondrial-axis comparator in six later reports (Experiments #23, #39, #47, #63, #105, #136) — but, like h043 before it (Experiment #15, Run #228), its own dedicated experiment never actually produced a report. `run_experiment_16_mitochondrial_membrane.py` imports `literature_agent.search_pubmed`, which itself imports `rich.console` — a package not installed in this sandbox — so the script fails at import time before writing anything. A full grep of every report that mentions h044 confirms none of them assume a pre-existing Experiment #16 score breakdown; this is a straightforward missing-report gap rather than a duplicate (h012/h038) or superseded (h013/h039) hypothesis, the two other failure modes found earlier in this same pre-#23 backlog sweep.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed access this run (same constraint documented in every experiment since #104, reconfirmed this run via data_fetcher.py's connection errors on all four data sources). Every citation below is carried forward from h044's own tracker rationale and the comparator context already established in Experiments #47, #63, #105, and #136 — none were independently re-verified against a primary source this run.

## Mechanism

HD striatum shows a hallmark, selective reduction in Complex II (succinate dehydrogenase) activity — the basis for the 3-nitropropionic acid (3-NP) chemical model of HD. Complex II and III are physically anchored to the inner mitochondrial membrane (IMM) via cardiolipin. Elamipretide (SS-31/MTP-131) is a synthetic tetrapeptide that concentrates roughly 5000-fold in the IMM, binds and stabilizes cardiolipin, preserves cristae structure, and improves electron transport efficiency across the chain — a structural fix distinct from every other tracked mitochondrial hypothesis: h021 (NR/NMN) restores the NAD+ substrate pool rather than membrane architecture, h053 (Urolithin A) clears already-damaged mitochondria via mitophagy downstream of any structural defect, h108 (DRP1 inhibitors) targets outer-membrane fission machinery, and h124 (SARM1 inhibitors) blocks axonal NAD+ destruction rather than membrane lipid integrity. h044 is the tracker's only hypothesis targeting IMM lipid architecture directly.

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| per h044 tracker rationale — *Mitochondrial dysfunction as a driver of neurodegeneration: a 2026 review (HD/PD)* (42268521) | 2026 | review | 8/10 | 4.4 |
| per h044 tracker rationale — *TAZPOWER: Phase 3 trial of elamipretide in Barth syndrome* (NCT03098797) | 2026 | cross-indication-clinical | 8/10 | 4.8 |
| per h044 tracker rationale — *Phase 2 trial of elamipretide in primary mitochondrial myopathy* (NCT02805790) | 2026 | cross-indication-clinical | 6/10 | 3.6 |
| established HD model literature, per tracker rationale — *3-nitropropionic acid (3-NP) Complex II inhibition faithfully reproduces HD striatal pathology* (not independently verified this run) | n/d | animal | 7/10 | 5.25 |

**Per-source notes:**

- **per h044 tracker rationale**: Confirms Complex II (succinate dehydrogenase) loss is a hallmark and driver of HD striatal neurodegeneration, and HD-specific in comparison to Parkinson's disease's characteristic Complex I deficit -- the mechanistic basis for the 3-nitropropionic acid (3-NP) HD model. Carried forward from tracker rationale; not independently re-verified against a primary source this run.
- **per h044 tracker rationale**: Phase 3 safety and tolerability data for elamipretide in a primary cardiolipin disease (Barth syndrome) -- direct mechanistic validation that the drug engages cardiolipin in vivo in humans, though not in an HD population. Carried forward from tracker rationale and the original script's motivation section; not independently re-verified against ClinicalTrials.gov this run due to the sandbox's outbound network block.
- **per h044 tracker rationale**: Additional human clinical safety/PK data for elamipretide outside Barth syndrome, in a second primary mitochondrial disease population -- broadening the drug's cross-indication clinical safety base ahead of any HD-specific trial. Carried forward from tracker rationale; not independently re-verified against ClinicalTrials.gov this run.
- **established HD model literature, per tracker rationale**: 3-NP, a direct Complex II inhibitor, is a long-established chemical model for HD striatal degeneration -- indirect but mechanistically load-bearing evidence that Complex II loss alone is sufficient to reproduce core HD striatal pathology, supporting Complex II as a driver rather than a bystander. Carried forward from tracker rationale and the original script's motivation section; not independently re-confirmed against a primary source this run.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "elamipretide", "cardiolipin", "SS-31", and "MTP-131" — zero direct matches. Searched `data/data.json`'s current paper list for PMID 42268521 directly — not present there either. All literature evidence in this report comes from h044's pre-existing tracker rationale and its comparator mentions in later reports, not a fresh corpus search that found anything new this run.

## Comparison to related tracked hypotheses

| Hypothesis | Drug | Node targeted | Relationship to h044 |
|---|---|---|---|
| h021 | Nicotinamide riboside / NMN | NAD+ substrate pool | Complementary — substrate vs. structure, both feed ETC function |
| h053 | Urolithin A (mitophagy) | PINK1-Parkin clearance | Downstream — clears already-damaged mitochondria, does not prevent the damage h044 targets |
| h108 | DRP1 inhibitors | Outer-membrane fission | Parallel — different membrane, different machinery (GTPase vs. lipid) |
| h124 | SARM1 TIR-domain inhibitors | Axonal NAD+ destruction | Parallel — separate organelle/pathway, orthogonal execution-step target |
| h047 | Mitochondrial pyruvate carrier inhibitors | Substrate transport | Parallel — distinct metabolic axis |
| h076 | CP2 (mild Complex I inhibition) | Hormetic bioenergetic signaling | Parallel — distinct bioenergetic axis, Complex I not II/III |

This comparator table matches the relationships already described in Experiments #47 (h108), #63 (h124), #105 (h105/NOX), and #136 (h076/CP2), each of which names h044 explicitly as a structurally distinct, non-overlapping mitochondrial-quality-control hypothesis rather than a competitor for the same lesion.

## Scoring

**Composite Score: 64.0/100**  
Evidence: 65 | Feasibility: 60 | Novelty: 68

**Scoring breakdown:**
- +18: A 2026 review (PMID 42268521) confirms Complex II loss as an HD-specific driver of striatal neurodegeneration, distinct from Parkinson's Complex I deficit — mechanistic grounding, not extrapolation from an unrelated disease.
- +14: The 3-NP chemical model (direct Complex II inhibition faithfully reproducing HD striatal pathology) is decades-established, load-bearing indirect evidence that Complex II loss alone is sufficient to cause core HD pathology.
- +16: Phase 3 human safety and target-engagement data exist (TAZPOWER, Barth syndrome) confirming elamipretide stabilizes cardiolipin in vivo in humans — but in a primary cardiolipin disease, not HD.
- +8: A second cross-indication Phase 2 trial (mitochondrial myopathy) broadens the human safety/PK base further, still without an HD-specific readout.
- -14: No direct HD clinical trial exists for elamipretide — every efficacy claim for HD specifically is extrapolated from Barth syndrome and preclinical striatal-injury models, unlike h043's completed HD Phase 2.
- +19: Real Phase 3 human safety/PK data removes most first-in-human risk, a meaningful feasibility advantage over hypotheses with zero clinical-stage data.
- -13: IV/subcutaneous peptide delivery limits CNS bioavailability and long-term outpatient practicality relative to an oral small molecule, and no HD trial means no HD-specific dosing/PK established yet.
- +20: IMM cardiolipin stabilization is the tracker's only direct membrane-structural mitochondrial mechanism — mechanistically orthogonal to substrate (h021), clearance (h053), fission (h108), and axonal NAD+ (h124) approaches, reducing duplicate-target risk.
- -12: Complex II dysfunction may itself be secondary to mHTT proteostasis failure rather than a primary, independently druggable lesion, and cardiolipin stabilization affects all ETC complexes non-selectively, so the mechanism's HD-specificity beyond Complex II is unclear.

## Honest limitations

- This sandbox has no PubMed access this run (same constraint as every experiment since #104, reconfirmed this run via data_fetcher.py's connection errors on PubMed, ClinicalTrials.gov, HDBuzz, and Open Targets) — every citation above is carried forward from h044's own tracker rationale and its comparator mentions in Experiments #47/#63/#105/#136, not independently re-confirmed against a primary source this run.
- NCT03098797 (TAZPOWER) and NCT02805790 are cited from the tracker rationale and the original script's motivation text, not independently re-checked against ClinicalTrials.gov this run.
- The local 22-paper full-text corpus (`data/papers_full.json`) has no coverage of the elamipretide/cardiolipin/SS-31 terms searched — this report's literature base is entirely the tracker's pre-existing citation and comparator context, not a fresh corpus finding.
- The original Experiment #16 script (PubMed → Gemma 4 LLM → synthesis pipeline) is preserved in spirit but this run replaces its live-network/LLM dependency with the rule-based deterministic scoring pattern used since Experiment #104, since neither PubMed nor Ollama is reachable from this cloud sandbox.

## Conclusions

**Composite score: 64.0/100** (Evidence 65 | Feasibility 60 | Novelty 68)

h044 brings the tracker's clearest membrane-structural rationale for HD mitochondrial rescue — a mechanistic story reinforced by real human Phase 3 safety data — but that clinical data comes from a different primary cardiolipin disease, not an HD trial, which is what separates its score from h043's (Phase 2 completed directly in HD). This experiment's primary contribution is producing the report that six later comparator mentions already assumed existed, closing a missing-report gap in the same pre-#23 backlog Runs #226-#228 have been working through, without introducing a new hypothesis or changing h044's existing score.

Recommended next steps:
1. Independently re-verify PMID 42268521 and NCT03098797/NCT02805790 against primary sources once PubMed/ClinicalTrials.gov access is restored.
2. If a future run gains network access, check for any announced HD-specific elamipretide trial that would let h044's evidence score approach h043's completed-HD-trial level.
3. A future run should check whether h044 has ever been evaluated in combination with h021 (substrate + structure, both explicitly named as complementary in the tracker rationale) or h108 (inner- vs. outer-membrane, both already named as parallel in Experiment #47), the way #12-#26 backlog picks are also being cross-checked for citation gaps.
4. The remaining pre-#23 backlog (#17-#22, #26, targeting h045-h050 and a splice-modifier hypothesis) should each be run and individually checked for the same three failure modes found so far: duplicate/superseded hypothesis, silent-empty-PubMed-template, or missing-dependency ImportError masking a citation gap.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._