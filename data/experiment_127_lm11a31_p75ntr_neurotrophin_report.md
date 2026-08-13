# Experiment #127 — LM11A-31 (p75NTR Modulation): A Dual-Mechanism Neurotrophin Strategy With Human Safety Data From the Wrong Disease

**Date:** 2026-08-13  
**Hypothesis:** h151  
**Target:** BDNF/neurotrophin signaling axis — p75NTR pro-death receptor blockade, sigma-1-receptor-driven BDNF secretion, and direct TrkB receptor activation as three nodes of depleted trophic support in HD striatal MSNs  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

LM11A-31 is the tracked hypothesis with no dedicated experiment that carries the most direct published mHTT-aggregate-clearance mechanism of any uncovered candidate: in two independent HD mouse models (R6/2, zQ175dn; PMID 39592326, Nov 2024), it reduced mHTT aggregate burden via AMPK-driven autophagy flux, alongside shifting p75NTR signaling from pro-apoptotic toward pro-survival. Its human data, however, comes from a completed Phase 2a trial in Alzheimer's disease — real oral CNS dosing and safety experience, but not from an HD population.

**Why this differs from mechanisms already tracked:** h035 (pridopidine, sigma-1 receptor agonism, completed HD Phase 3 trial PRIDE-HD) and h037 (direct TrkB agonists / BDNF transcription restoration via Smarca4-BAF) both act on the same depleted BDNF trophic-support axis LM11A-31 engages from the p75NTR side, but at different nodes. This is the first experiment to compare all three neurotrophin-pathway strategies directly against each other on evidence, feasibility, and novelty grounds.

**Honest limitation:** LM11A-31 has the most direct disease-modifying mechanism of the three (autophagy-mediated aggregate clearance, not just symptomatic trophic support), but it is also the only strategy here whose human safety data comes entirely from the wrong indication. Its ranking below pridopidine reflects that a completed HD-specific trial — even one with a failed primary endpoint — still outweighs stronger preclinical mechanism plus off-target human data in this scoring model.

## Strategies Evaluated

### Strategy A: Pridopidine -- sigma-1 receptor agonism, completed HD Phase 3 trial (h035, comparator)
**Composite Score: 51.6/100**  
Evidence: 48 | Feasibility: 74 | Novelty: 26

**Rationale:** The already-tracked comparator with the deepest HD-specific human trial record of the three: PRIDE-HD (NCT02006472, n=~437, 52-week randomized placebo-controlled Phase 3). The primary endpoint (UHDRS Total Motor Score) was not met, but a pre-planned 45 mg-dose analysis showed a sustained TFC improvement -- a real, if secondary, functional signal at trial scale in actual HD patients.

**Mechanism:** Sigma-1 receptor (S1R) agonism promotes BDNF secretion from neurons and restores ER-mitochondria calcium exchange dysregulated by mHTT -- raising trophic support upstream, at the ligand-secretion step, rather than at the receptor level engaged by LM11A-31 (p75NTR) or h037 (TrkB)

**Scoring breakdown:**
- +22: Only strategy of the three with a completed, adequately powered HD-specific randomized trial (PRIDE-HD, n=437, 52 weeks) rather than trial data borrowed from a different disease or no human trial data at all
- +12: Oral, once-daily, decades of combined HART (Phase 2) and PRIDE-HD (Phase 3) tolerability data specifically in HD patients
- +8: An active clinical development program (Prilenia Therapeutics) continuing to pursue dose refinement, unlike h037's tool compounds
- -16: Primary motor endpoint was not met -- the TFC signal is secondary and hypothesis-generating, not confirmatory
- -10: Lowest novelty of the three -- pridopidine's HD trial history is well known and has already shaped how the S1R/BDNF-secretion axis is understood in HD

### Strategy B: LM11A-31 -- p75NTR pro-death-to-pro-survival shift + AMPK-driven mHTT autophagy clearance (h151)
**Composite Score: 50.2/100**  
Evidence: 40 | Feasibility: 62 | Novelty: 50

**Rationale:** The uncovered hypothesis with no dedicated experiment: two independent HD mouse models (R6/2, zQ175dn; PMID 39592326) show reduced mHTT aggregate burden via AMPK activation, normalized p62/SQSTM1 and LC3II, and enhanced LAMP1/cathepsin D -- a direct aggregate-clearance mechanism neither pridopidine nor h037 engages. Human CNS dosing and safety data exist, but from a completed Alzheimer's Phase 2a trial, not an HD one.

**Mechanism:** LM11A-31 shifts p75NTR signaling away from its pro-apoptotic arm (JNK, ceramide, RhoA) toward pro-survival PI3K/Akt signaling while independently activating AMPK, driving autophagy-lysosomal flux that clears existing mHTT aggregates -- distinct from h037 (direct TrkB agonism / BDNF transcription, the pro-survival receptor rather than the pro-death one) and from pridopidine (upstream BDNF secretion via S1R, no direct autophagy or aggregate-clearance evidence)

**Scoring breakdown:**
- +18: Only strategy of the three with a direct, published mHTT-aggregate-clearance mechanism (autophagy flux) demonstrated in two independent HD mouse models
- +10: Completed Phase 2a trial in Alzheimer's disease establishes real oral CNS dosing feasibility and human safety data, even though it is the wrong indication
- +8: Dual mechanism (receptor-signaling shift plus autophagy activation) gives it two independent lines of action the other two strategies each lack
- -14: Zero HD-specific human trial data of any kind -- every human data point comes from an Alzheimer's population
- -10: The mouse-model efficacy data, while mechanistically direct, has not yet been replicated or extended toward a human HD dosing study

### Strategy C: BDNF-TrkB direct activators -- 7,8-DHF / LM22A-4, chromatin-to-receptor pathway (h037, comparator)
**Composite Score: 38.9/100**  
Evidence: 26 | Feasibility: 40 | Novelty: 58

**Rationale:** The already-tracked comparator engaging the pro-survival receptor directly: a June 2026 whole-brain topological transcriptome study identifies Smarca4/BAF chromatin remodeling as the upstream gatekeeper of BDNF transcription in HD striatal neurons, motivating either restoring BAF activity or bypassing the deficit entirely with direct TrkB agonists.

**Mechanism:** Direct TrkB receptor agonism (or Smarca4/BAF-mediated restoration of endogenous BDNF transcription) activates the same pro-survival PI3K/Akt and CREB signaling LM11A-31 reaches indirectly via p75NTR blockade, but without engaging the pro-death receptor arm at all and without pridopidine's dependence on intact secretory machinery

**Scoring breakdown:**
- +20: Most mechanistically direct target identification of the three -- June 2026 paper names the specific upstream chromatin gatekeeper (Smarca4/BAF) rather than inferring the pathway from a different disease's trial
- +8: Bypasses the pro-death p75NTR receptor arm entirely rather than needing to shift its signaling balance, a structurally simpler intervention logic
- -22: No human trial data of any kind for either 7,8-DHF or LM22A-4 -- both remain tool compounds, unlike pridopidine (HD Phase 3) or LM11A-31 (AD Phase 2a)
- -14: 7,8-DHF's oral bioavailability is limited by rapid glucuronidation in vivo, an unresolved pharmacokinetic liability neither comparator shares
- -8: Smarca4/BAF-targeting approach is earlier-stage still -- the June 2026 paper identifies the mechanism but does not yet propose or test a chromatin-directed compound

## Conclusions

**Best strategy: Pridopidine -- sigma-1 receptor agonism, completed HD Phase 3 trial (h035, comparator) (Score: 51.6/100)**

Pridopidine (h035) scores highest here on the strength of being the only strategy of the three with a completed, adequately powered HD-specific randomized trial (PRIDE-HD, n=437) — the deepest disease-specific human evidence in this comparison, even though its primary motor endpoint was not met. LM11A-31 (h151) scores a close second: it has the most direct disease-modifying mechanism of the three, published mHTT-aggregate clearance in two HD mouse models, but pays for having zero HD-specific human data — its Phase 2a trial ran in Alzheimer's disease. The BDNF-TrkB direct activators (h037) rank lowest, held back by having no human trial data at all and an unresolved oral bioavailability liability for 7,8-DHF, despite the most mechanistically direct target identification (Smarca4/BAF chromatin gatekeeper) of the three.

Recommended next steps:
1. Prioritize a small HD-specific Phase 1/2a safety and target-engagement study of LM11A-31, given its Alzheimer's Phase 2a already de-risked oral CNS dosing and its HD mouse data is the most mechanistically direct of the three
2. Re-examine PRIDE-HD's TFC secondary-endpoint subgroup data for dose- or stage-specific responders, since the mechanism (BDNF secretion via S1R) is compatible with, not competing against, LM11A-31's p75NTR-side approach
3. Test LM11A-31 in combination with pridopidine in HD mouse models, since the two engage complementary nodes (secretion vs. receptor-signaling shift) of the same depleted trophic pathway and neither alone has shown confirmatory human efficacy
4. Treat 7,8-DHF/LM22A-4 as tool compounds for validating the Smarca4/BAF-BDNF mechanism preclinically rather than as near-term clinical candidates, given the unresolved bioavailability issue

**Honest assessment:** the ranking here reflects trial-scale human evidence more than mechanistic directness — LM11A-31 has the most compelling disease-modifying biology of the three but the least relevant human safety data, while pridopidine has the opposite trade-off. Neither has demonstrated confirmed efficacy in HD; PRIDE-HD's primary endpoint failed and LM11A-31 has not yet been tested in HD patients at all.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._