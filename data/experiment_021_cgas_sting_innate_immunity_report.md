# Experiment #21: cGAS-STING Innate Immune Pathway in Huntington's Disease (h049)

**Date:** 2026-09-05  
**Hypothesis:** h049 — cGAS-STING pathway inhibitors (H-151, amlexanox, IACS-8779)  
**Target:** cGAS (cyclic GMP-AMP synthase) / STING (STimulator of INterferon Genes) / innate immune mtDNA-sensing axis in HD neurons  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

h049 has carried a tracker score of 62 ("preclinical") since 2026-07-07 and is cited as a comparator in four later reports (Experiment #28/h089 RIPK1-necroptosis, Experiment #106/h131 BTK, Experiment #140/h051 NLRP3-cortistatin triad, and Experiment #20/h048 ferroptosis from this same backlog) — but, like h043 (Experiment #15, Run #228), h044 (Experiment #16, Run #229), h045 (Experiment #17, Run #230), h047 (Experiment #19, Run #231), and h048 (Experiment #20, Run #232) before it, its own dedicated experiment never actually produced a report. `run_experiment_21_cgas_sting_innate_immunity.py` imports `get_llm_response` from `llm.py`, but that name no longer exists in the current module (`ImportError: cannot import name 'get_llm_response' from 'llm'`) — the identical failure mode already confirmed for #19 and #20 this same backlog sweep. A full grep of every report mentioning h049 confirms none of them assume a pre-existing Experiment #21 score breakdown; this is a straightforward missing-report gap rather than a duplicate or superseded hypothesis.

**Honest flag on a separate labeling issue:** Experiment #24's allele-selectivity comparator table lists "VO659 (h049)" as a CAG-repeat-targeting ASO — a different drug and mechanism than the cGAS-STING inhibitors the `h049` key in `hypotheses_tracker.json` actually defines. That mismatch is Experiment #24's own labeling and is not altered by this report; this experiment scores only the cGAS-STING hypothesis the tracker's `h049` entry describes, and does not attempt to resolve or re-litigate Experiment #24's apparently mismatched reference.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed access this run (same constraint documented in every experiment since #104). Every citation below is carried forward from h049's own tracker rationale and the comparator context already established in Experiments #28, #106, and #140 — none were independently re-verified against a primary source this run.

## Mechanism

mHTT-driven mitochondrial dysfunction permeabilizes the mitochondrial membrane, releasing mitochondrial DNA (mtDNA) into the cytosol. Cytosolic mtDNA is sensed by cGAS, which synthesizes cyclic GMP-AMP (cGAMP); cGAMP binds and activates STING, triggering IRF3 phosphorylation and downstream type I interferon (IFN-beta) production alongside NF-kB-driven neuroinflammation. This cell-autonomous innate immune cascade drives microglial activation and astrogliosis in HD striatum, documented by elevated pSTING/pIRF3/ISG expression in R6/2 and zQ175 mouse models and by cGAS-STING-dependent IFN-beta induction in HD patient iPSC-derived neurons. This is mechanistically distinct from h001 (IL-6/tocilizumab, a downstream cytokine-receptor block) and h039 (complement, an extracellular cascade) — h049 is the tracker's only hypothesis targeting cytosolic DNA-sensing innate immunity specifically. It sits downstream of h089 (RIPK1-RIPK3-MLKL necroptosis, per Experiment #28's comparator note: membrane rupture from necroptosis is one route to the nucleic-acid release that triggers cGAS-STING), and parallel to h051 (NLRP3 inflammasome, a separate DAMP-sensing arm) and h131/BTK (a distinct TLR4/FcyR-driven innate sensing pathway, per Experiment #106).

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| per h049 tracker rationale — *pSTING/pIRF3/ISG elevation and mtDNA release documented in R6/2 and zQ175 HD mouse striatum* (not independently verified this run) | n/d | animal | 8/10 | 6.0 |
| per h049 tracker rationale — *HD iPSC-derived neurons show cGAS-STING-dependent IFN-beta induction* (not independently verified this run) | n/d | human-tissue | 8/10 | 7.2 |
| per h049 tracker rationale — *H-151 suppresses ISG expression, microglial activation, and improves motor behavior in HD mouse models* (not independently verified this run) | n/d | animal | 8/10 | 6.0 |
| per h049 tracker rationale — *Amlexanox Phase 2 NAFLD/obesity trial* (NCT02093897) | n/d | cross-indication-clinical | 6/10 | 3.6 |

**Per-source notes:**

- **per h049 tracker rationale**: Immunofluorescence and TEM evidence of upstream mHTT-driven mitochondrial membrane permeabilization and cytosolic mtDNA release, feeding a documented downstream pSTING/pIRF3/ISG activation signature in two independent HD mouse models. Carried forward from tracker rationale; not independently re-verified against a primary source this run.
- **per h049 tracker rationale**: Human-relevant, cell-autonomous cGAS-STING activation in HD patient iPSC-derived neurons, independent of immune-cell infiltration -- a stronger translatability signal than mouse-only data alone. Carried forward from tracker rationale; not independently re-verified against a primary source this run.
- **per h049 tracker rationale**: Direct pharmacological proof of concept: a selective, CNS-penetrant STING inhibitor produces a behavioral (motor) benefit in vivo, not just a biomarker change. Carried forward from tracker rationale; not independently re-verified against a primary source this run.
- **per h049 tracker rationale**: Amlexanox is FDA-approved (aphthous ulcers), oral, and CNS-penetrant, with completed Phase 2 human dosing in NAFLD/obesity -- but that trial did not demonstrate significant efficacy vs. placebo on its primary endpoint, suggesting TBK1/IKKe inhibition alone may be insufficient without more selective STING targeting. Carried forward from tracker rationale (evidence_for and evidence_against entries); not independently re-verified against ClinicalTrials.gov this run.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "cGAS", "STING", "H-151", "amlexanox", "IACS-8779", and "mtDNA" — zero direct matches. All literature evidence in this report comes from h049's pre-existing tracker rationale and its comparator mentions in later reports, not a fresh corpus search that found anything new this run.

## Comparison to related tracked hypotheses

| Hypothesis | Drug | Node targeted | Relationship to h049 |
|---|---|---|---|
| h001 | Tocilizumab | IL-6 cytokine receptor | Far downstream — a cytokine-response block, not a DNA-sensing pathway |
| h039 | Complement inhibitors | Extracellular C1q/C3/C5a cascade | Parallel extracellular arm — distinct from h049's cell-autonomous, cytosolic sensing mechanism |
| h051 | NLRP3 inflammasome inhibitors (MCC950, colchicine, VX-765) | DAMP-triggered inflammasome/pyroptosis | Parallel innate-immune arm named alongside h049 in Experiment #140's triad comparator — separate DAMP-sensing route to the same broader neuroinflammatory outcome |
| h089 | RIPK1 inhibitors (necrostatin-1s, SAR443820) | RIPK1-RIPK3-MLKL necroptosis/membrane rupture | Mechanistically upstream, per Experiment #28's comparator note — necroptotic membrane rupture is one route to the nucleic-acid release that can trigger cGAS-STING |
| h131 | BTK inhibitors | TLR4/FcyR microglial signaling | Named as a separate innate-sensing pathway in Experiment #106's comparator table — distinct receptor/ligand system from cytosolic mtDNA sensing |

This comparator table matches the relationships already described in Experiments #28, #106, and #140, each of which names h049 explicitly by score (62, preclinical) as a parallel or complementary innate-immune hypothesis, never as superseded or redundant.

## Scoring

**Composite Score: 62.0/100**  
Evidence: 65 | Feasibility: 60 | Novelty: 60

**Scoring breakdown:**
- +22: Converging in vivo evidence in two independent HD mouse models (R6/2, zQ175) for pSTING/pIRF3/ISG elevation, with upstream mtDNA release documented by immunofluorescence and TEM -- not a single-model finding.
- +16: HD patient iPSC-derived neurons independently show cGAS-STING-dependent IFN-beta induction -- a human-relevant, cell-autonomous signal not dependent on immune-cell infiltration.
- +14: H-151 (STING inhibitor) produces a direct pharmacological benefit -- reduced ISG expression, reduced microglial activation, and improved motor behavior -- in HD mouse models, not just a biomarker change.
- -13: cGAS-STING activation may be a late-stage, consequence-not-cause phenomenon in HD striatum; intervening upstream (mHTT clearance) could be more effective than downstream innate-immune suppression -- an unresolved causation question the tracker itself names.
- +14: Amlexanox is FDA-approved, oral, and CNS-penetrant with completed Phase 2 human dosing (NAFLD/obesity) -- the lowest-risk clinical repurposing path among the three candidate compounds.
- -18: No HD-specific clinical trial exists for any cGAS-STING inhibitor, and amlexanox's own completed trial (NCT02093897, NAFLD) did not demonstrate significant efficacy vs. placebo on its primary endpoint -- a real feasibility gap, not just an absence of data.
- -10: H-151 and IACS-8779 remain research-stage compounds without established human PK/safety profiles, leaving amlexanox as the sole clinically dosed candidate in this class.
- +16: cGAS-STING is the tracker's only hypothesis targeting cytosolic mtDNA-sensing innate immunity specifically, mechanistically orthogonal to h001 (IL-6 receptor) and h039 (extracellular complement).
- -16: Four later reports (#20, #28, #106, #140) already treat h049 as one comparator among several established innate-immune/neuroinflammatory nodes rather than as the leading or most novel finding in that family, moderating novelty from what it would be as a fully standalone mechanism.

## Honest limitations

- This sandbox has no PubMed access this run (same constraint as every experiment since #104) — every citation above is carried forward from h049's own tracker rationale and its comparator mentions in Experiments #20/#28/#106/#140, not independently re-confirmed against a primary source this run.
- Amlexanox's NAFLD trial identifier (NCT02093897) is cited from the tracker's own evidence_against entry, not independently re-checked against ClinicalTrials.gov this run.
- The local 22-paper full-text corpus (`data/papers_full.json`) has no coverage of the cGAS/STING/H-151/amlexanox/IACS-8779/mtDNA terms searched — this report's literature base is entirely the tracker's pre-existing citation and comparator context, not a fresh corpus finding.
- Experiment #24 appears to use the "h049" label for a different drug (VO659, a CAG-repeat-targeting ASO) in its own comparator table; this report does not resolve that apparent mismatch and scores only the cGAS-STING hypothesis the tracker's `h049` entry defines.
- The original Experiment #21 script (PubMed → Gemma 4 LLM → synthesis pipeline) is preserved in spirit but this run replaces its live-network/LLM dependency (which itself was broken by a stale `get_llm_response` import, independent of network availability) with the rule-based deterministic scoring pattern used since Experiment #104.

## Conclusions

**Composite score: 62.0/100** (Evidence 65 | Feasibility 60 | Novelty 60)

h049 brings converging in vivo (two HD mouse models) and human iPSC in vitro evidence for cGAS-STING pathway activation, reinforced by a direct pharmacological behavioral benefit from H-151 — but capped by the absence of any dedicated HD trial, amlexanox's efficacy-negative NAFLD readout despite good safety data, and an unresolved causation question about whether cGAS-STING activation drives or merely follows HD neurodegeneration. This experiment's primary contribution is producing the report that four later comparator mentions already assumed existed, closing a missing-report gap in the same pre-#23 backlog Runs #226-#232 have been working through, without introducing a new hypothesis or changing h049's existing score.

Recommended next steps:
1. Independently re-verify the H-151 behavioral-benefit finding and the amlexanox NAFLD trial outcome against primary sources once PubMed/ClinicalTrials.gov access is restored.
2. If a future run gains network access, check whether any HD-specific cGAS or STING inhibitor trial has since been registered, which would let h049's feasibility score approach h043's completed-HD-trial level.
3. A future run should flag Experiment #24's apparent "h049" drug-name mismatch (VO659 vs. cGAS-STING inhibitors) to whoever maintains the tracker, so the two usages don't compound into a harder-to-untangle labeling error later.
4. The remaining pre-#23 backlog (#22, #26, targeting h050 and a splice-modifier hypothesis) should each be run and individually checked for the same failure modes found so far: duplicate/already-covered hypothesis, silent-empty-PubMed-template, or a missing-dependency ImportError (whether from `rich` or a stale `llm.py` symbol) masking a citation gap.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._