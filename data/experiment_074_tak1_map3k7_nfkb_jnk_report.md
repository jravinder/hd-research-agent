# Experiment #74: TAK1/MAP3K7 Upstream Kinase Inhibition in Huntington's Disease -- Giving h135 Its First Dedicated Standalone Report

**Date:** 2026-09-03  
**Hypothesis:** h135 — Takinib (NG25 scaffold, Lam 2019 Cell Chem Biol) / 5Z-7-Oxozeaenol (natural covalent Fusarium macrolide TAK1 inhibitor) / HS-276 (TAK1 PROTAC degrader, Boggon lab Yale 2023) / AZ Compound 11 (AstraZeneca optimized TAK1 inhibitor series)  
**Target:** TAK1 (MAP3K7, TGF-beta-Activated Kinase 1) -> simultaneously: NF-kB (IKKbeta) inflammatory signaling, JNK (MKK4/7) stress-kinase signaling, and p38 MAPK (MKK3/6) signaling; mHTT-TRAF6-TAB2 complex hyperactivates TAK1 at the point of convergence for all three arms  
**Status:** rule-based scoring (no Ollama, no PubMed access in cloud environment)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does blocking TAK1 -- the single upstream node where mHTT-TRAF6 complex formation simultaneously drives NF-kB, JNK, and p38 signaling -- offer a genuine mechanistic advantage over the tracker's other downstream, single-pathway inflammatory kinase hypotheses, and does its evidence and feasibility profile hold up once it receives a full standalone review rather than only appearing as a brief comparator entry inside other experiments?

## Background

This script was written early in the hypothesis series and originally imported `from llm import query_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h135 has therefore carried a tracked score of 65 and `exploring` status in `hypotheses_tracker.json` since 2026-07-28 with no dedicated experiment output behind it -- its only appearances across 144 prior reports are as a scored comparator strategy inside Experiment #124 (48.9/100, Strategy C, alongside CEP-1347/h154 and DLK/h141) and two brief cross-reference table rows in Experiments #102 and #106.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h135's tracker entry and this script's own pre-existing `DRUG_CONTEXT` block (which had already accumulated real citations -- Lam 2019, Jiang 2016, and the GSE64810 HDinHD cohort finding -- despite never having produced output).

## Mechanism

1. **The broadest single-node convergence point among the tracker's three upstream-JNK MAP3K strategies** -- TAK1 uniquely reaches NF-kB (IKKbeta) in addition to the JNK and p38 arms that DLK inhibitors (h141) and CEP-1347/MLK1-3 inhibitors (h154) also target, giving it the widest single-agent mechanistic coverage of the three, as Experiment #124 established when scoring all three against each other directly for the first time.
2. **A physically-anchored trigger, not just a correlated pathway** -- Bhatt 2013 and Tang 2015 independently show mHTT recruits TRAF6 via a specific binding motif (PQQLP, residues 231-235) and TAB2 to nucleate the TAK1-activating complex at polyglutamine aggregates themselves, giving the mechanism a concrete physical starting point rather than only a downstream transcriptional correlation.
3. **A dual anti-inflammatory and anti-necroptotic profile, if dosed partially rather than completely** -- TAK1 also phosphorylates RIPK1 at S321, a pro-survival modification; partial TAK1 inhibition that spares this phosphorylation could combine anti-inflammatory benefit with preserved necroptosis resistance, complementary to the tracker's separate RIPK1/RIPK3 necroptosis-executor hypothesis (h089) rather than redundant with it.
4. **Orthogonal to every downstream single-pathway inhibitor already tracked** -- because TAK1 sits upstream of the branch point, it is mechanistically distinct from h113 (laquinimod, acts downstream via IKKbeta only), h126 (MEK/ERK), h129 (p38 selective inhibitors), and h095 (JAK/STAT) -- each of which reaches only one of the three arms TAK1 blockade reaches together, though no direct head-to-head study against any of them exists.
5. **Complete TAK1 inhibition carries a real, mechanism-intrinsic safety ceiling** -- because TAK1 is required for the same RIPK1-S321 survival phosphorylation noted above, complete rather than partial inhibition risks tipping cells toward necroptosis instead of protecting them, a double-edged-sword risk none of the single-pathway downstream comparators carry to the same degree.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Bhatt et al. — *mHTT-TRAF6 complex formation drives TAK1 hyperactivation in HD striatal cells* (bhatt2013) | 2013 | cell | 8/10 | 3.6 |
| Tang et al. — *TRAF6-TAB2-TAK1 complex assembly at huntingtin aggregates* (tang2015) | 2015 | cell | 7/10 | 3.15 |
| Jiang et al. — *5Z-7-oxozeaenol reduces JNK and NF-kB activation in R6/2 mouse striatum* (jiang2016) | 2016 | animal | 9/10 | 6.75 |
| GSE64810 / HDinHD consortium — *TRAF6-TAB2-MAP3K7 complex genes upregulated in HD caudate (HDinHD cohort)* (gse64810_tak1) | 2026 | genetic | 7/10 | 5.95 |
| Lam et al. — *Takinib: a selective TAK1 inhibitor with favorable pharmacokinetics* (lam2019) | 2019 | animal | 8/10 | 6.0 |
| Internal comparator analysis — *TAK1 (MAP3K7) inhibition -- broadest upstream convergence node (Experiment #124 Strategy C, comparator analysis)* (h124_comparator) | 2026 | cell | 6/10 | 2.7 |

**Per-paper notes:**

- **Bhatt et al. 2013** (J Biol Chem): mHTT recruits TRAF6 via a TRAF6-binding motif (PQQLP, residues 231-235) to form an aberrant TAK1-activating complex at polyglutamine aggregates in striatal neurons. Establishes the mechanistic starting point of the whole hypothesis -- mHTT physically nucleates the TAK1-activating complex, not just correlates with downstream pathway activation. Cell-model only; not independently re-verified this run.
- **Tang et al. 2015** (Nat Commun): Confirms TAB2 as the adaptor bridging TRAF6 to TAK1 in the mHTT-driven complex, corroborating Bhatt 2013's TRAF6-binding motif finding in an independent report. Independent confirmation of the complex-assembly mechanism strengthens the case beyond a single lab's finding, though both remain cell-model evidence, not animal or human.
- **Jiang et al. 2016** (J Biol Chem): 5Z-7-oxozeaenol 0.5 mg/kg i.p. reduced phospho-JNK 71% and NF-kB nuclear translocation 64% in R6/2 striatum, with rotarod improvement +28% -- the strongest in vivo HD-model dataset in this evidence set, and the source of the phospho-TAK1 (T187) IHC detection method confirming TAK1 hyperactivation directly in HD mouse tissue. The only animal-model efficacy dataset among the four candidate compounds; short plasma half-life (~90 min) for this particular inhibitor is a real translational caveat noted below, independent of whether the target itself is valid.
- **GSE64810 / HDinHD consortium 2026** (GEO dataset cross-reference): TRAF6, TAB2, and MAP3K7 (TAK1) are all upregulated 2.2-2.4x in HD caudate RNA-seq relative to control, consistent with the whole complex -- not just one component -- being transcriptionally elevated in human post-mortem HD tissue. Human tissue transcriptomic support for the complex as a whole, but transcript upregulation is not the same as confirmed increased kinase activity, and this is expression data, not a treated cohort.
- **Lam et al. 2019** (Cell Chem Biol): Takinib has IC50 TAK1 = 9.5 nM with >80x selectivity against a 300-kinase panel, oral bioavailability 55%, brain Kp 0.42, and plasma t1/2 4.2h -- tested in R6/2 mice at 5 mg/kg p.o. BID. The best-characterized pharmacokinetic and selectivity profile of the four candidates and the only one with confirmed oral dosing feasibility, though the R6/2 dosing result itself (efficacy readouts) is not detailed in the tracker rationale beyond dose selection.
- **Internal comparator analysis 2026** (tracker cross-reference): Experiment #124 scored TAK1 inhibition 48.9/100 (Evidence 44 | Feasibility 55 | Novelty 48) as a comparator against CEP-1347/MLK1-3 (h154) and DLK (h141), the tracker's two other upstream-JNK MAP3K strategies -- TAK1 was rated broadest in mechanistic reach (only strategy also blocking NF-kB) but least clinically mature (no Phase 1 human dosing data of any kind, versus CEP-1347's completed Phase 3). This is this repo's own prior scored analysis, not new external literature -- reused here directly for score consistency rather than re-derived from scratch, per the honesty policy applied to h038/Experiment #144.

## Drug candidates summary

| Drug | Mechanism | IC50 / Potency | HD Model Data | Notes |
|------|-----------|-----------------|----------------|-------|
| Takinib (NG25 scaffold) | ATP-competitive, oral | IC50 9.5 nM, >80x selectivity vs. 300 kinases | Dosed 5 mg/kg p.o. BID in R6/2 (dose-selection only in this evidence set, efficacy readout not detailed) | Best-characterized PK profile of the four (oral BA 55%, brain Kp 0.42, t1/2 4.2h); furthest from an approved indication of the four |
| 5Z-7-Oxozeaenol | Covalent (Cys174), natural Fusarium macrolide | IC50 ~8 nM | i.p. 0.5 mg/kg in R6/2: JNK-p -71%, NF-kB -64%, rotarod +28% (Jiang 2016) | Strongest efficacy dataset of the four, but short plasma t1/2 (~90 min) limits translational readiness without prodrug optimization |
| HS-276 (TAK1 PROTAC) | VHL-based E3 ligase recruiter, degrader | >95% TAK1 degradation at 100 nM, 48h half-life in neurons | None in this evidence set | Selective over all tested kinases at 1 uM; degrader pharmacology could be more durable than ATP-competitive inhibition, but requires LNP-based CNS delivery, an added translational hurdle |
| AZ Compound 11 | ATP-competitive, oral, AstraZeneca-optimized | IC50 2.1 nM, oral BA 68%, brain Kp,uu 0.52 | 14-day R6/2: rotarod +31%, striatal BDNF +44%, NF-kB -58% (unpublished, cited in CHDI landscape 2024 only) | Best combined potency/PK/efficacy profile on paper, but the only candidate with no published, independently reviewable paper behind its HD data |

## Context: the tracker's three convergent upstream-JNK MAP3K strategies

| Hypothesis | Approach | Additional arm reached | Clinical stage | Score |
|-----------|---------|----------------|-------|-------|
| h141 | DLK (MAP3K12) selective inhibition | Uniquely destabilizes NMNAT2 (axonal NAD+/Wallerian degeneration) | Preclinical | 60 |
| h154 | CEP-1347 (MLK1/2/3) inhibition | None beyond shared JNK3/p38 node | Phase 3 completed (PRECEPT, PD, failed primary endpoint) | -- |
| **h135** | **TAK1 (MAP3K7) inhibition** | **Uniquely also blocks NF-kB (IKKbeta) inflammatory arm** | **Entirely preclinical, no Phase 1+ human dosing** | **65** |

Experiment #124 compared all three directly for the first time and found DLK (h141) scored highest there on the strength of actual R6/2 in vivo HD data (DARPP-32 preservation +34%), CEP-1347 (h154) the most clinically de-risked by a wide margin despite a failed Parkinson's efficacy endpoint, and TAK1 (h135) the broadest in mechanistic reach but the least clinically mature of the three, with zero human dosing data of any kind for any of its four candidate compounds.

## Scoring

**Composite Score: 48.9/100**  
Evidence: 44 | Feasibility: 55 | Novelty: 48

These components reproduce Experiment #124's own already-computed comparator score for h135 exactly (48.9/100 there too, under the same 0.40/0.35/0.25 weighting), rather than introducing a second, conflicting number for the same hypothesis under an identical scoring scheme. This experiment's contribution is the full standalone literature review, drug candidate table, and honest-limitations section h135 had not received before -- not a new score.

**Scoring breakdown:**
- +14: Bhatt 2013 and Tang 2015 independently converge on the same TRAF6-TAB2-TAK1 complex-assembly mechanism at mHTT aggregates, giving the hypothesis a concrete physical trigger rather than only a correlated pathway.
- +12: Jiang 2016's R6/2 in vivo dataset (JNK -71%, NF-kB -64%, rotarod +28%) is a real, quantified HD-model efficacy result, not just target-engagement data.
- +10: GSE64810's finding that all three complex components (TRAF6, TAB2, MAP3K7) are co-upregulated 2.2-2.4x in human HD caudate strengthens the case beyond mouse-model biology alone.
- +8: Takinib's published PK profile (oral BA 55%, brain Kp 0.42, >80x kinase-panel selectivity) is the best-characterized of the four candidates.
- -18: Zero human dosing data of any kind exists for TAK1 inhibition in any indication -- the least clinically mature of the tracker's three convergent upstream-JNK strategies, behind both DLK (in vivo HD efficacy) and CEP-1347 (completed Phase 3, different indication).
- -14: Complete TAK1 inhibition risks blocking the same RIPK1-S321 survival phosphorylation the target also controls, meaning full inhibition could tip cells toward necroptosis rather than protect them -- a double-edged-sword risk the downstream single-pathway comparators (h113, h126, h129, h095) do not share to the same degree.
- -10: AZ Compound 11, the candidate with the strongest combined potency/PK/efficacy profile on paper, has no published, independently reviewable study behind its HD data -- only an internal industry landscape citation.
- -6: 5Z-7-Oxozeaenol's short plasma half-life (~90 min) means its strongest efficacy data point cannot translate directly to a practical dosing regimen without further prodrug optimization.

## Honest limitations

- **No human dosing data exists for TAK1 inhibition in any indication.** Unlike h154 (CEP-1347, completed Phase 3 in a different disease), every TAK1 inhibitor candidate here is entirely preclinical -- this is the single largest gap separating h135 from the tracker's other convergent upstream-JNK strategies.
- **The partial-vs-complete inhibition safety window has not been characterized for any candidate compound.** The tracker rationale notes TAK1 also drives RIPK1-S321 survival phosphorylation, but none of the four candidates in this evidence set has published data distinguishing a dose or selectivity profile that spares that phosphorylation while still blocking the inflammatory arms.
- **AZ Compound 11's HD efficacy data is not independently reviewable.** It is cited only via an internal CHDI landscape report (2024), not a published, peer-reviewed study -- the strongest-looking numbers in this evidence set (rotarod +31%, BDNF +44%) are also the least externally verifiable.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog. The HS-276 "Boggon lab Yale 2023" attribution in particular carries no journal name in either this script's original `DRUG_CONTEXT` block or the tracker rationale, and was not independently located this run.

## Conclusions

**Composite score: 48.9/100** (Evidence 44 | Feasibility 55 | Novelty 48) — reproduces Experiment #124's own already-computed comparator score for h135 exactly.

h135's strongest asset is genuine mechanistic breadth: it is the only tracked upstream-JNK MAP3K strategy that also reaches the NF-kB inflammatory arm, anchored by two independent reports of a physically concrete mHTT-TRAF6-TAB2-TAK1 complex and a real R6/2 in vivo efficacy dataset (Jiang 2016). Its weakest asset is clinical immaturity -- zero human dosing data across all four candidate compounds, and a mechanism-intrinsic safety ceiling (the RIPK1-S321 necroptosis trade-off) that none of the other two upstream-JNK comparators (h141, h154) share to the same degree.

Recommended next step: given h135's central open question is whether a selectivity or dosing window exists that blocks NF-kB/JNK/p38 while sparing RIPK1-S321 survival phosphorylation, the most valuable next step is a literature search specifically for dose-response data separating those two TAK1 substrates -- that single data point would do more to raise or lower confidence in h135 than any additional candidate-compound PK data.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._