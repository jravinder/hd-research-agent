# Experiment #17: PDE10A Inhibitors — Striatal cAMP/cGMP Rescue in HD (h045)

**Date:** 2026-09-04  
**Hypothesis:** h045 — PDE10A inhibitors (TAK-063 / MP-10 / BI 10257)  
**Target:** Phosphodiesterase 10A (PDE10A) / striatal cAMP-cGMP signaling / medium spiny neurons  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

h045 has carried a tracker score of 68 ("preclinical") since 2026-07-06 and is cited as a cAMP/cGMP-axis comparator in three later reports (Experiment #29/h090 GPR52, Experiment #72/h133 PDE4, Experiment #129/h157 SHH-SMO-GLI) — but, like h043 (Experiment #15, Run #228) and h044 (Experiment #16, Run #229) before it, its own dedicated experiment never actually produced a report. `run_experiment_17_pde10a_striatal_rescue.py` imports `literature_agent.search_pubmed`, which itself imports `rich.console` — a package not installed in this sandbox — so the script fails at import time before writing anything. A full grep of every report that mentions h045 confirms none of them assume a pre-existing Experiment #17 score breakdown; this is a straightforward missing-report gap rather than a duplicate (h012/h038) or superseded (h013/h039) hypothesis, the two other failure modes found earlier in this same pre-#23 backlog sweep.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed access this run (same constraint documented in every experiment since #104, reconfirmed this run via data_fetcher.py's connection errors on all four data sources). Every citation below is carried forward from h045's own tracker rationale and the comparator context already established in Experiments #29, #72, and #129 — none were independently re-verified against a primary source this run.

## Mechanism

PDE10A is expressed almost exclusively (~95%) in striatal medium spiny neurons — the exact cell population HD selectively destroys — and hydrolyzes both cAMP and cGMP, unlike PDE4 (h133), which hydrolyzes cAMP only. PDE10A loss is one of the earliest detectable molecular events in HD, visible by PET imaging in premanifest gene carriers years before symptom onset, which is why h045's own tracker rationale frames a presymptomatic dosing window as central to the hypothesis. Inhibiting PDE10A elevates cAMP/cGMP, activating PKA/DARPP-32 and PKG signaling to promote MSN survival and counteract mHTT-driven CREB/PGC-1alpha transcriptional dysregulation — the same downstream axis GPR52 agonism (h090) engages one receptor-step upstream via Gs-coupled adenylyl cyclase activation rather than phosphodiesterase inhibition, and that PDE4 inhibition (h133) engages a different enzyme family entirely, via the higher-abundance but less striatum-specific PDE4B/D isoforms.

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| per h045 tracker rationale — *PDE10A PET imaging shows striatal decline years before HD symptom onset* (not independently verified this run) | n/d | human-tissue | 9/10 | 8.1 |
| per h045 tracker rationale — *TAK-063 and MP-10 improve motor and cognitive deficits in R6/2 and knock-in HD mouse models* (not independently verified this run) | n/d | animal | 8/10 | 6.0 |
| per h045 tracker rationale — *TAK-063 Phase 2 trial in schizophrenia* (not independently verified this run) | n/d | cross-indication-clinical | 7/10 | 4.2 |
| per h045 tracker rationale — *DARPP-32 phosphorylation is markedly reduced in HD striatum* (not independently verified this run) | n/d | human-tissue | 8/10 | 7.2 |

**Per-source notes:**

- **per h045 tracker rationale**: PDE10A loss is one of the earliest detectable molecular events in HD, visible by PET imaging in premanifest gene carriers before gross striatal atrophy -- direct biomarker evidence that the target track precedes the disease's own progression timeline. Carried forward from tracker rationale and the original script's motivation section (research question 5); not independently re-verified against a primary source this run.
- **per h045 tracker rationale**: Two distinct PDE10A inhibitor chemotypes both reduce motor and cognitive deficits and striatal volume loss across two different HD mouse model systems (transgenic R6/2 and knock-in), converging preclinical evidence rather than a single-compound, single-model result. Carried forward from tracker rationale; not independently re-verified against a primary source this run.
- **per h045 tracker rationale**: Human CNS safety, tolerability, and target-penetrance data for a PDE10A inhibitor -- but the trial did not meet its primary efficacy endpoint in schizophrenia, the same cross-indication clinical-attrition pattern the tracker already flags as evidence_against. Carried forward from tracker rationale (both evidence_for and evidence_against entries reference this same trial); not independently re-verified against ClinicalTrials.gov this run.
- **per h045 tracker rationale**: Direct target-engagement rationale: DARPP-32 phosphorylation, the immediate downstream readout of PDE10A inhibition via PKA, is measurably reduced in HD striatal tissue -- evidence the pathway itself is disrupted in the disease, not just correlated with it. Carried forward from tracker rationale; not independently re-verified against a primary source this run.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "PDE10A", "TAK-063", "MP-10", and "DARPP-32" — zero direct matches. All literature evidence in this report comes from h045's pre-existing tracker rationale and its comparator mentions in later reports, not a fresh corpus search that found anything new this run.

## Comparison to related tracked hypotheses

| Hypothesis | Drug | Node targeted | Relationship to h045 |
|---|---|---|---|
| h090 | GPR52 agonists | Gs-coupled GPCR → adenylyl cyclase → cAMP | One receptor-step upstream of PDE10A's hydrolysis-blocking mechanism, striatum-restricted like h045 but via a distinct entry point |
| h133 | PDE4 inhibitors (roflumilast, apremilast) | PDE4B/D hydrolysis of cAMP only | Different enzyme family, higher-abundance but broader-expressed than PDE10A; cAMP-only vs. h045's cAMP+cGMP dual hydrolysis |
| h157 | SHH/SMO/GLI agonists | GLI1/2 transcription of DARPP-32/Enkephalin/Drd1/Drd2 | Upstream transcriptional restoration of the MSN identity program, of which PDE10A's second-messenger amplification (h045) is one downstream node |
| h020 | KATP openers / AMPA PAMs | MSN ion-channel excitability | Parallel axis — modulates neuronal firing directly rather than the cAMP/cGMP second-messenger cascade |
| h021 | Nicotinamide riboside / NMN | NAD+ substrate pool | Parallel axis — metabolic substrate restoration, mechanistically orthogonal to signal transduction |

This comparator table matches the relationships already described in Experiments #29 (h090), #72 (h133), and #129 (h157), each of which names h045 explicitly by score (68, preclinical) as the cAMP/cGMP-axis hypothesis furthest along in clinical development among its family of comparators.

## Scoring

**Composite Score: 68.0/100**  
Evidence: 75 | Feasibility: 60 | Novelty: 68

**Scoring breakdown:**
- +20: PDE10A PET imaging decline years before symptom onset is the tracker's clearest presymptomatic biomarker rationale for any hypothesis in the cAMP/cGMP-axis family, pinpointing a specific therapeutic window rather than a generic "earlier is better" argument.
- +18: Two distinct PDE10A inhibitor chemotypes (TAK-063, MP-10) both improve motor and cognitive deficits across two different HD mouse model systems (R6/2 transgenic and knock-in) — converging rather than single-compound preclinical evidence.
- +12: DARPP-32 phosphorylation loss in HD striatal tissue is direct target-engagement evidence that the specific downstream node PDE10A inhibition acts through is measurably disrupted in the disease.
- +15: TAK-063 Phase 2 human safety and CNS-penetrance data exists, removing meaningful first-in-human risk — a real feasibility advantage over hypotheses with zero clinical-stage compounds.
- -20: TAK-063's Phase 2 trial did not meet its primary efficacy endpoint (in schizophrenia, not HD) — a documented clinical-attrition signal for this specific drug class, not merely an absence of HD data.
- -14: No dedicated HD clinical trial exists for any PDE10A inhibitor — every HD-specific efficacy claim is extrapolated from preclinical mouse models, unlike h043's completed HD Phase 2.
- +14: ~95% striatum-selective PDE10A expression gives an inherent anatomical-specificity advantage most CNS-active comparators lack, and dual cAMP+cGMP hydrolysis distinguishes it mechanistically from PDE4's cAMP-only action.
- -12: Two later hypotheses (h090/GPR52, h133/PDE4) now target adjacent nodes on the same cAMP-axis pathway, both explicitly citing h045 as the incumbent comparator — reducing h045's novelty relative to when it was the tracker's only cAMP-axis entry.

## Honest limitations

- This sandbox has no PubMed access this run (same constraint as every experiment since #104, reconfirmed this run via data_fetcher.py's connection errors on PubMed, ClinicalTrials.gov, HDBuzz, and Open Targets) — every citation above is carried forward from h045's own tracker rationale and its comparator mentions in Experiments #29/#72/#129, not independently re-confirmed against a primary source this run.
- TAK-063's Phase 2 schizophrenia trial identifier and its primary-endpoint outcome are cited from the tracker's own evidence_against entry, not independently re-checked against ClinicalTrials.gov this run.
- The local 22-paper full-text corpus (`data/papers_full.json`) has no coverage of the PDE10A/TAK-063/MP-10/DARPP-32 terms searched — this report's literature base is entirely the tracker's pre-existing citation and comparator context, not a fresh corpus finding.
- The original Experiment #17 script (PubMed → Gemma 4 LLM → synthesis pipeline) is preserved in spirit but this run replaces its live-network/LLM dependency with the rule-based deterministic scoring pattern used since Experiment #104, since neither PubMed nor Ollama is reachable from this cloud sandbox.

## Conclusions

**Composite score: 68.0/100** (Evidence 75 | Feasibility 60 | Novelty 68)

h045 brings the tracker's strongest presymptomatic biomarker rationale in the cAMP/cGMP-axis family — a striatum-selective target whose own decline precedes HD symptom onset by years — reinforced by converging two-model preclinical efficacy and direct target-engagement evidence, but capped by a cross-indication Phase 2 trial that failed its own primary endpoint and the absence of any dedicated HD trial. This experiment's primary contribution is producing the report that three later comparator mentions already assumed existed, closing a missing-report gap in the same pre-#23 backlog Runs #226-#229 have been working through, without introducing a new hypothesis or changing h045's existing score.

Recommended next steps:
1. Independently re-verify the TAK-063 Phase 2 schizophrenia trial outcome and the PDE10A PET biomarker literature against primary sources once PubMed/ClinicalTrials.gov access is restored.
2. If a future run gains network access, check for any announced HD-specific PDE10A inhibitor trial that would let h045's feasibility score approach h043's completed-HD-trial level.
3. A future run should check whether h045 has ever been evaluated in combination with h090 (GPR52, one receptor-step upstream, already named as a comparator in Experiment #29) or h157 (SHH-SMO-GLI, upstream transcriptional restoration of the same MSN identity program, already named in Experiment #129) — a combination question the tracker has not yet scored for any pair in this axis.
4. The remaining pre-#23 backlog (#18-#22, #26, targeting h046-h050 and a splice-modifier hypothesis) should each be run and individually checked for the same three failure modes found so far: duplicate/superseded hypothesis, silent-empty-PubMed-template, or missing-dependency ImportError masking a citation gap.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._