# Experiment #20: Ferroptosis & Iron Chelation in Huntington's Disease (h048)

**Date:** 2026-09-05  
**Hypothesis:** h048 — Ferroptosis inhibitors / iron chelators (Ferrostatin-1, Liproxstatin-1, Deferiprone, GPX4 activators)  
**Target:** GPX4 (glutathione peroxidase 4) / iron-driven lipid peroxidation / ferroptosis cell death pathway in HD striatal neurons  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

h048 has carried a tracker score of 65 ("preclinical") since 2026-07-06 and is cited as a comparator in two later reports (Experiment #45/h106 parthanatos-PARP1, Experiment #105/h-NOX NADPH oxidase) — but, like h043 (Experiment #15, Run #228), h044 (Experiment #16, Run #229), h045 (Experiment #17, Run #230), and h047 (Experiment #19, Run #231) before it, its own dedicated experiment never actually produced a report. `run_experiment_20_ferroptosis_iron_chelation.py` imports `get_llm_response` from `llm.py`, but that name no longer exists in the current module (`ImportError: cannot import name 'get_llm_response' from 'llm'`) — the identical failure mode already confirmed for #19 this same run cycle. This run first checked #18 (h046, GLP-1R agonists) per the backlog order, but h046 already has a full dedicated report (Experiment #49, which also reconciled the near-duplicate h110) — so #18 was skipped as an already-covered hypothesis rather than a genuine gap, and #20 was checked next. A full grep of every report mentioning h048 confirms none of them assume a pre-existing Experiment #20 score breakdown; this is a straightforward missing-report gap rather than a duplicate or superseded hypothesis.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed access this run (same constraint documented in every experiment since #104). Every citation below is carried forward from h048's own tracker rationale and the comparator context already established in Experiments #45 and #105 — none were independently re-verified against a primary source this run.

## Mechanism

mHTT disrupts iron homeostasis at two levels: it reduces FTH1 (ferritin heavy chain) expression, impairing iron sequestration and expanding the labile iron pool in striatal neurons, while mHTT-driven mitochondrial dysfunction generates reactive oxygen species that oxidize polyunsaturated fatty acids in cellular membranes. GPX4, the key ferroptosis gatekeeper, normally uses glutathione (GSH) to reduce these lipid peroxides before they accumulate to lethal levels; in HD neurons GSH is depleted by cystine/cysteine import failure — the same axis h027 (NAC) addresses broadly, whereas h048 targets the specific GPX4-lipid peroxidation endpoint of that depletion. Ferrostatin-1 and Liproxstatin-1 are radical-trapping antioxidants that selectively suppress ferroptotic lipid peroxidation downstream of GSH/GPX4 status; Deferiprone instead reduces the labile iron pool upstream, starving the Fenton-reaction chemistry that drives peroxidation in the first place. This is mechanistically distinct from h044 (cardiolipin/inner-mitochondrial-membrane structure) and h046 (GLP-1R-driven mitophagy/anti-inflammation), and only partially overlapping with h027 (general GSH/cysteine repletion) — h048 is the tracker's sole entry targeting the iron-lipid-peroxidation axis specifically rather than antioxidant capacity broadly.

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| per h048 tracker rationale — *Ferrostatin-1 protects HD patient-derived and R6/2 mouse striatal neurons from mHTT-induced death* (not independently verified this run) | n/d | animal | 8/10 | 6.0 |
| per h048 tracker rationale — *R2* MRI and post-mortem analysis document labile iron pool expansion and reduced FTH1 in HD striatum* (not independently verified this run) | n/d | human-tissue | 7/10 | 6.3 |
| per h048 tracker rationale — *FAIR-PARK-II: Deferiprone Phase 2 trial in Parkinson's disease* (NCT02728843) | n/d | cross-indication-clinical | 6/10 | 3.6 |
| per h048 tracker rationale — *Ferroptosis-GSH axis overlap with NAC/h027* (not independently verified this run) | n/d | cellular | 5/10 | 3.25 |

**Per-source notes:**

- **per h048 tracker rationale**: Direct in vitro (patient-derived neurons) and in vivo (R6/2 mice) evidence that pharmacological ferroptosis inhibition reduces mHTT-induced neurodegeneration, the tracker's strongest primary-evidence source for h048. Carried forward from tracker rationale; not independently re-verified against a primary source this run.
- **per h048 tracker rationale**: Independent human-tissue and imaging validation that iron dysregulation -- the upstream driver h048 targets -- is a genuine, well-documented feature of HD striatum, not just a mechanism proposed from cell culture. Carried forward from tracker rationale; not independently re-verified against a primary source this run.
- **per h048 tracker rationale**: Deferiprone is a CNS-penetrant, thalassemia-approved oral iron chelator with completed Phase 2 human dosing and safety data -- but the PD efficacy trial was negative for slowing motor progression, meaning cross-disease translation to HD is unproven despite the safety/PK data being real. Carried forward from tracker rationale (evidence_for and evidence_against entries); not independently re-verified against ClinicalTrials.gov this run.
- **per h048 tracker rationale**: GPX4 inactivation in HD neurons may be secondary to the same GSH/cysteine depletion h027 (NAC) already addresses broadly, rather than requiring a ferroptosis-specific intervention -- the tracker's own limitation on how mechanistically independent h048 truly is from an existing, earlier-scored hypothesis. Carried forward from tracker rationale (evidence_against entry); not independently re-verified against a primary source this run.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "ferroptosis", "GPX4", "deferiprone", "ferrostatin", "liproxstatin", and "iron chelat" — zero direct matches. All literature evidence in this report comes from h048's pre-existing tracker rationale and its comparator mentions in later reports, not a fresh corpus search that found anything new this run.

## Comparison to related tracked hypotheses

| Hypothesis | Drug | Node targeted | Relationship to h048 |
|---|---|---|---|
| h027 | NAC (N-acetylcysteine) | Cysteine/GSH antioxidant repletion, broad | Upstream/overlapping — h027 restores the GSH pool GPX4 depends on generally, while h048 targets the specific lipid-peroxidation endpoint when that pool is already depleted; the tracker itself flags this overlap as unresolved |
| h044 | Elamipretide | Mitochondrial membrane/cardiolipin structure | Parallel mitochondrial-oxidative-stress node — structural membrane stabilization rather than iron/lipid-peroxidation chemistry |
| h046 | GLP-1R agonists | Mitophagy/anti-neuroinflammation (AMPK, NF-kB, CREB) | Parallel oxidative-stress-adjacent node — clears damaged mitochondria and suppresses inflammation rather than acting on the iron/GPX4 axis directly |
| h106 | PARP1/parthanatos inhibitors | DNA-damage -> PARP1 -> AIF -> NAD+ depletion | Distinct ROS-driven cell death pathway named alongside h048 and h051 in Experiment #45's comparator table (scores 66 vs. 65) — parallel, not competing, cell-death modality |
| h051 | NLRP3 inflammasome inhibitors | mHTT DAMP -> NLRP3 -> caspase-1/gasdermin D pyroptosis | Distinct cell-death/inflammation axis named alongside h048 in Experiment #45's comparator table |
| h069 / h096 (NOX comparator table) | Methylene Blue / NRF2-DMF | Complex I bypass / downstream antioxidant gene induction | Experiment #105 names h048 explicitly as "a different ROS species (lipid)" compared to the NOX-generated superoxide/H2O2 its own hypothesis targets |

This comparator table matches the relationships already described in Experiments #45 and #105, each of which names h048 explicitly by score (65, preclinical) as a parallel or complementary oxidative-stress/cell-death hypothesis, never as superseded or redundant.

## Scoring

**Composite Score: 65.0/100**  
Evidence: 70 | Feasibility: 60 | Novelty: 64

**Scoring breakdown:**
- +24: Ferrostatin-1 protects both HD patient-derived striatal neurons in culture and R6/2 mouse striatal cells in vivo -- direct, converging in vitro and in vivo evidence for ferroptosis as a genuine HD cell-death mechanism, not just a theoretical pathway.
- +14: R2* MRI and post-mortem analyses independently document labile iron pool expansion and reduced FTH1 in HD striatum, validating that the upstream driver h048 targets is a real, well-characterized feature of the disease.
- +12: Deferiprone provides real completed human dosing and CNS-penetrant safety/PK data (FAIR-PARK-II, Parkinson's) for a clinically available iron chelator, a meaningfully faster repurposing starting point than a research-tool-only compound.
- -20: No dedicated HD clinical trial exists for any ferroptosis inhibitor or iron chelator, and Deferiprone's only human efficacy readout (FAIR-PARK-II, Parkinson's) was negative for slowing motor progression -- a real feasibility gap, not just an absence of data.
- -12: Ferrostatin-1 and Liproxstatin-1 are research-tool compounds with no clinical development path of their own, leaving Deferiprone as the sole clinically available candidate in this class.
- -8: GPX4 inactivation may be secondary to the same GSH/cysteine depletion h027 (NAC) already addresses broadly, an unresolved mechanistic-overlap limitation the tracker itself names rather than smooths over.
- +15: The iron/GPX4/lipid-peroxidation axis is mechanistically distinct from every other tracked oxidative-stress or cell-death hypothesis (h027 broad GSH repletion, h044 membrane structure, h046 mitophagy, h106 PARP1/AIF, h051 NLRP3/pyroptosis) -- two later reports cite it as a parallel, non-redundant axis.
- -11: Two later reports (#45, #105) already treat h048 as one comparator among several established oxidative-stress/cell-death nodes rather than as the leading or most novel finding in that family, and the tracker's own rationale flags meaningful overlap with the earlier-scored h027, moderating novelty from what it would be as a fully standalone mechanism.

## Honest limitations

- This sandbox has no PubMed access this run (same constraint as every experiment since #104) — every citation above is carried forward from h048's own tracker rationale and its comparator mentions in Experiments #45/#105, not independently re-confirmed against a primary source this run.
- FAIR-PARK-II's trial identifier (NCT02728843) is cited from the tracker's own evidence_against entry, not independently re-checked against ClinicalTrials.gov this run.
- The local 22-paper full-text corpus (`data/papers_full.json`) has no coverage of the ferroptosis/GPX4/deferiprone/ferrostatin/liproxstatin terms searched — this report's literature base is entirely the tracker's pre-existing citation and comparator context, not a fresh corpus finding.
- The original Experiment #20 script (PubMed → Gemma 4 LLM → synthesis pipeline) is preserved in spirit but this run replaces its live-network/LLM dependency (which itself was broken by a stale `get_llm_response` import, independent of network availability) with the rule-based deterministic scoring pattern used since Experiment #104.

## Conclusions

**Composite score: 65.0/100** (Evidence 70 | Feasibility 60 | Novelty 64)

h048 brings converging in vitro and in vivo proof-of-concept for ferroptosis as a genuine HD cell-death mechanism, reinforced by independent imaging/human-tissue validation of the upstream iron dysregulation and a clinically available iron chelator with real (if disease-negative, cross-indication) human safety data — but capped by the absence of any dedicated HD trial, Deferiprone's negative Parkinson's efficacy readout, and an unresolved mechanistic overlap with the earlier h027 (NAC) hypothesis. This experiment's primary contribution is producing the report that two later comparator mentions already assumed existed, closing a missing-report gap in the same pre-#23 backlog Runs #226-#231 have been working through, without introducing a new hypothesis or changing h048's existing score.

Recommended next steps:
1. Independently re-verify the Ferrostatin-1/R6/2 in vivo finding and the FAIR-PARK-II outcome against primary sources once PubMed/ClinicalTrials.gov access is restored.
2. If a future run gains network access, check whether any HD-specific ferroptosis-inhibitor or iron-chelator trial has since been registered, which would let h048's feasibility score approach h043's completed-HD-trial level.
3. A future run should formally resolve the h048/h027 mechanistic-overlap question the tracker itself flags (is GPX4 inactivation in HD neurons fully explained by h027's GSH-depletion mechanism, or does it warrant independent ferroptosis-specific intervention) rather than leaving it as an unscored caveat in both entries.
4. The remaining pre-#23 backlog (#21, #22, #26, targeting h049-h050 and a splice-modifier hypothesis) should each be run and individually checked for the same failure modes found so far: duplicate/already-covered hypothesis, silent-empty-PubMed-template, or a missing-dependency ImportError (whether from `rich` or a stale `llm.py` symbol) masking a citation gap.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._