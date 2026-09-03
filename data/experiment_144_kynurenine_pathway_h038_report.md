# Experiment #144: Kynurenine Pathway Modulation (KMO/IDO1) in HD — Giving h038 Its First Dedicated Composite Score

**Date:** 2026-09-03  
**Hypothesis:** h038 — Kynurenine pathway modulators -- KMO inhibitors (CHDI-00340246, Ro61-8048) and IDO1 inhibitors (epacadostat, BMS-986205)  
**Target:** Kynurenine monooxygenase (KMO) / indoleamine 2,3-dioxygenase (IDO1) -- quinolinic acid (QUIN) reduction / kynurenic acid (KYNA) elevation in HD striatum  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

## Background

An audit of all 177 tracker hypotheses against every prior experiment script and report (following the h-number matching method used in Runs #222-#223) found h038 in an unusual spot: it is not an uncovered gap the way h030 was, but it has also never received a dedicated single-hypothesis experiment the way h073 (Experiment #142) or h030 (Experiment #143) did. Its only appearance across 143 prior reports is as a three-bullet "comparator strategy" inside Experiment #115 (DTB-acid multi-target inhibitor), scored 46.0/100 there under that experiment's 3-strategy comparison weighting — a quick reference point for scoring DTB-acid against, not a full literature review on its own terms. h038 already carries one of the tracker's richer rationale entries (tracker score 71, both evidence_for and evidence_against populated with real named compounds), which makes it a strong candidate for the same dedicated deep-dive treatment already given to h030 and h073.

**Honest limitation on evidence sourcing:** this sandbox has no PubMed access this run, the same constraint documented in every experiment since #104 (confirmed again this run via data_fetcher.py's connection errors on all four data sources). One citation below (PMID 42162688) is independently checkable against this repo's own cached data — an abstract-only record already on file from a prior run with network access — but its specific kynurenine-pathway claims were not re-verified beyond that cached title and journal. The remaining citations (the CHDI-00340246 and Ro61-8048 preclinical figures, the Beal/Schwarcz post-mortem tissue data, and the epacadostat/BMS-986205 oncology trial history) are carried forward from h038's own tracker rationale and were not independently re-confirmed against a primary source this run.

## Mechanism

Tryptophan is metabolized down the kynurenine pathway via IDO1 (and IDO2/TDO2) to kynurenine, which branches at KMO (kynurenine 3-monooxygenase) toward either 3-hydroxykynurenine → quinolinic acid (QUIN, a potent NMDA receptor agonist and excitotoxin) or toward kynurenic acid (KYNA, a neuroprotective NMDA/alpha7-nicotinic antagonist). Post-mortem HD striatum shows this balance shifted sharply toward the toxic branch: QUIN elevated roughly 5-10x versus controls, with KYNA depleted. Because QUIN directly over-activates the same striatal NMDA receptors implicated in HD medium spiny neuron (MSN/SPN) excitotoxic death, KMO inhibition is proposed to act upstream, at the source of excitotoxin production, rather than at the receptor itself (the approach taken by h020's SPN excitability modulators). IDO1 inhibition acts one step further upstream, reducing total kynurenine pathway flux rather than redirecting it. This mechanism is orthogonal to mHTT-lowering strategies (h014/h022/h032): it addresses a downstream neurochemical consequence of HD pathology, not the causal genetic lesion, and so is positioned as a candidate neuroprotective co-treatment rather than a disease-modifying monotherapy.

## Literature reviewed

| Source | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| systematic review — *Beyond motor symptoms: efficacy of pharmacotherapies on motor, functional, and cognitive domains in Huntington's disease - a systematic review* (42162688) | 2026 | review | 6/10 | 3.3 |
| CHDI Foundation preclinical program, per tracker rationale — *CHDI-00340246 (CHDI Foundation KMO inhibitor, EC50 < 10 nM) reduces striatal QUIN by >80% and improves rotarod performance in R6/2 mice (named in h038's tracker rationale)* (not independently verified this run) | n/d | animal | 8/10 | 6.0 |
| named in tracker rationale, no PMID re-verified this run — *Ro61-8048 (KMO inhibitor) shows similar QUIN suppression in kynurenine-loaded animal models (named in h038's tracker rationale)* (not independently verified this run) | n/d | animal | 6/10 | 4.5 |
| named in tracker rationale as foundational human-tissue biochemistry — *Post-mortem HD striatum shows quinolinic acid (QUIN) elevated 5-10x versus controls* (Beal 1986 / Schwarcz 1992, per tracker rationale) | n/d | human-tissue | 9/10 | 8.1 |
| named in tracker rationale as oncology-stage repurposing candidates — *Epacadostat (INCB024360) and BMS-986205 -- IDO1 inhibitors with oncology Phase 2/3 human PK and safety data* (not independently verified this run) | n/d | cross-indication-clinical | 5/10 | 3.0 |

**Per-source notes:**

- **systematic review**: A 2026 systematic review of HD pharmacotherapies across motor, functional, and cognitive domains, cited in h038's tracker rationale as the source connecting kynurenine-serotonin axis disruption to HD's neuropsychiatric and cognitive symptom burden. Independently checkable against this repo's own cached record (data/experiment_006_june2026_results.json), which stored the real PubMed title and journal from a prior run with network access -- an abstract-only record (500 characters, no full text), so this report cannot independently confirm the specific kynurenine-pathway claims attributed to it beyond the title and general scope already on file.
- **CHDI Foundation preclinical program, per tracker rationale**: The field's most rigorous HD-specific KMO target validation: a purpose-built tool compound with quantified striatal QUIN reduction and a behavioral (rotarod) readout in a standard HD mouse model. This sandbox has no PubMed access this run (same constraint documented in every experiment since #104), so the specific >80% QUIN reduction and rotarod figures are carried forward from h038's tracker entry rather than independently re-confirmed against the primary CHDI dataset this run.
- **named in tracker rationale, no PMID re-verified this run**: A second, independently developed KMO inhibitor with reported QUIN suppression, providing a cross-compound replication signal for KMO as a druggable node rather than resting on CHDI-00340246 alone. Carried forward from tracker rationale, not independently re-verified this run for the same PubMed-access reason as above.
- **named in tracker rationale as foundational human-tissue biochemistry**: One of the longest-standing, most-replicated neurochemical abnormalities in HD: direct human post-mortem striatal tissue measurement, not a model-system inference -- the strongest single piece of evidence that QUIN/KYNA imbalance is a real feature of human HD pathology, not just a mouse phenotype. This is human tissue biochemistry, not a therapeutic trial -- it establishes that the target pathway is genuinely dysregulated in human HD brain, but says nothing about whether pharmacologically correcting it changes clinical outcomes. Carried forward from tracker rationale; the original 1986/1992 primary sources were not re-verified this run (no PubMed access).
- **named in tracker rationale as oncology-stage repurposing candidates**: Real clinical-stage drugs with real human pharmacokinetic and safety data -- but that data comes entirely from oncology trials (largely PD-1 combination studies that mostly failed to show synergy), not from any HD or CNS-disease population. Human clinical data exists for these molecules, which is a genuine feasibility asset (known human safety profile), but zero of it is HD-specific or even CNS-disease-specific -- treated as a distinct, lower-weighted evidence tier from an HD-specific clinical trial for that reason.

## Local corpus check

Searched `data/papers_full.json` (22 full-text papers) for "kynurenine", "KMO", "IDO1", "quinolinic", "kynurenic", and "tryptophan" — zero matches. The local full-text corpus has no coverage of this pathway; searched `data/data.json`'s current paper list for PMID 42162688 directly — not present there either (it exists only in this repo's own `data/experiment_006_june2026_results.json` cache from a prior run). All literature evidence in this report comes from h038's pre-existing tracker entry and that one cached abstract record, not a fresh corpus search that found anything new this run.

## Comparison to Experiment #115's KMO comparator strategy

Experiment #115 scored a "KMO inhibition (h038, comparator)" strategy at 46.0/100 (evidence 55, feasibility 50, novelty 25) using that experiment's 0.45/0.30/0.25 weighting, as a reference point against DTB-acid's multi-target approach. This experiment scores h038 somewhat higher on evidence (62 vs. 55) after adding the post-mortem human-tissue biochemistry and the epacadostat/BMS-986205 cross-indication clinical data as their own explicit evidence tiers — sources Experiment #115's three-bullet summary did not itemize — while scoring feasibility somewhat lower (46 vs. 50) and novelty higher relative to the family average (30, reflecting that this is h038's first dedicated review, even though the mechanism itself is not new). The two scores are not directly comparable given the different weighting schemes (0.40/0.35/0.25 here vs. 0.45/0.30/0.25 there), but land in a similar overall band, which is a reasonable consistency check on both.

## Scoring

**Composite Score: 48.4/100**  
Evidence: 62 | Feasibility: 46 | Novelty: 30

**Scoring breakdown:**
- +18: CHDI-00340246 is a purpose-built, quantitatively validated KMO tool compound (>80% striatal QUIN reduction, improved rotarod performance in R6/2 mice per tracker rationale) — among the field's more rigorous HD-specific target validations, with a second independently developed KMO inhibitor (Ro61-8048) reporting a replicating QUIN-suppression signal.
- +14: The QUIN/KYNA imbalance is documented directly in human post-mortem HD striatal tissue (5-10x QUIN elevation), not inferred solely from a mouse model — one of the longest-replicated neurochemical abnormalities in the HD literature, giving this hypothesis a human-tissue evidentiary anchor that most tracked hypotheses in this evidence range lack.
- +10: Epacadostat and BMS-986205 carry real human PK and safety data from oncology Phase 2/3 trials — a genuine feasibility asset (known human dosing and tolerability), even though none of that data is HD- or CNS-specific.
- -14: No KMO or IDO1 inhibitor has entered an HD clinical trial as of this tracker entry — the pathway is validated at the preclinical/mechanistic level only; CHDI-00340246 and Ro61-8048 remain tool compounds without human PK/safety data of their own, meaning fresh IND-enabling work would be required for the best-validated mechanism specifically.
- -10: KYNA elevation from KMO inhibition also blocks alpha7 nicotinic acetylcholine receptors, a documented off-target risk with potential cognitive side effects — and IDO1 inhibitors mostly failed to show synergy with PD-1 blockade across oncology trials, raising an open question about on-target efficacy even where human safety data exists.
- -8: QUIN overproduction in HD may be secondary to microglial activation (neuroinflammation, h001's target) rather than a fully independent driver — addressing KMO/IDO1 without also controlling upstream inflammation may be mechanistically insufficient on its own.

## Honest limitations

- This sandbox has no PubMed access this run (same constraint as every experiment since #104, reconfirmed this run via data_fetcher.py's connection errors on PubMed, ClinicalTrials.gov, HDBuzz, and Open Targets) — the CHDI-00340246/Ro61-8048 preclinical figures, the Beal/Schwarcz post-mortem tissue data, and the epacadostat/BMS-986205 trial history are all carried forward from h038's own tracker rationale, not independently re-confirmed against a primary source this run.
- PMID 42162688 is checkable only against this repo's own cached abstract-only record (`data/experiment_006_june2026_results.json`), which has a title and journal but no full text and no specific kynurenine-pathway passage quoted — this report does not claim to have verified the exact kynurenine-serotonin claim attributed to it beyond that cached scope.
- The local 22-paper full-text corpus (`data/papers_full.json`) has zero coverage of kynurenine/KMO/IDO1 terms — this report's literature base is entirely the tracker's pre-existing citations plus one cached abstract, not a fresh corpus finding.
- No specific KMO or IDO1 inhibitor dosing regimen, HD-specific safety profile, or trial timeline exists in any source available to this report — evidence and feasibility scores reflect general pathway validation and cross-indication drug availability, not an HD-specific development plan.

## Conclusions

**Composite score: 48.4/100** (Evidence 62 | Feasibility 46 | Novelty 30)

The kynurenine pathway is one of the tracker's better-evidenced neuroprotection targets by breadth of source type — a validated preclinical tool compound with quantified behavioral rescue, replicating cross-compound KMO data, decades-old human post-mortem tissue biochemistry, and clinical-stage IDO1 inhibitors with real human safety data. What it lacks is any HD-specific clinical evidence at all: every KMO-inhibitor data point is preclinical, and every human clinical data point comes from a different disease (oncology). This experiment's low novelty score is deliberate — h038 was already a well-documented tracker entry before this run, and this report's contribution is closing the gap between that documentation and a proper, dedicated composite score with an itemized literature review and honest limitations section, matching the treatment already given to h030 and h073.

Recommended next steps:
1. Independently re-verify the CHDI-00340246 and Ro61-8048 preclinical figures, and the Beal/Schwarcz post-mortem QUIN measurements, against primary sources once PubMed access is restored.
2. If PubMed access is restored, search specifically for any post-2024 HD-specific IDO1 or KMO inhibitor trial registrations — none was found in this tracker entry, but the field moves quickly and this is the single evidence gap most likely to have shifted since the tracker entry was written.
3. Evaluate h038 alongside h001 (IL-6 neuroinflammation) as a combination hypothesis, given this report's own honest-limitations note that QUIN overproduction may be inflammation-secondary rather than fully independent.
4. Re-score Experiment #115's DTB-acid multi-target strategy against this report's more itemized h038 evidence base the next time that experiment or a successor multi-target hypothesis is revisited, since this run's literature review is more granular than that experiment's original three-bullet KMO comparator.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._