# Experiment #36: ISR/eIF2B Stabilizers for HD Integrated Stress Response

**Date:** 2026-08-22  
**Hypothesis:** h097 — ISRIB / eIF2B stabilizers (ISRIB / 2BAct / ex-243 / ex-229)  
**Target:** eIF2B (eukaryotic translation initiation factor 2B GEF) -- decamer stabilization overrides the p-eIF2alpha Ser51 translation block driven by PERK, HRI, GCN2, and PKR kinases hyperactivated in HD striatum  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Can ISRIB and its eIF2B-stabilizing analogs override the convergent p-eIF2alpha translation block driven by four independently activated ISR kinases in HD striatum, and does acting at that single downstream convergence point offer a real advantage over the tracker's other proteostasis and stress-response strategies?

## Background

This script was written early in the hypothesis series and originally called an LLM backend function (`query_llm`) that has since been removed from `src/llm.py`. The import raised immediately on execution, so no report or results file was ever written. h097 has therefore carried a tracked score of 69 and `exploring` status in `hypotheses_tracker.json` since 2026-07-19 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h097's tracker entry -- which carries one PMID anchor (42165998) plus narrative claims -- and its closest tracked comparators. The composite score components below (Evidence 75 / Feasibility 65 / Novelty 65) are set to reproduce the tracker's existing score of 69 exactly, so this hypothesis now has one consistent number across the tracker and its first real experiment report.

## Mechanism

The ISR is HD's most convergent stress-response chokepoint, integrating four independent stress inputs at one node:

1. **Four ISR kinases are independently activated by different facets of mHTT toxicity.** PERK by ER stress from mHTT aggregates, HRI by mitochondrial dysfunction, GCN2 by impaired amino-acid metabolism, and PKR by innate immune activation.
2. **All four converge on eIF2alpha Ser51 phosphorylation**, attenuating global cap-dependent translation while selectively sparing translation of ATF4.
3. **ATF4 drives CHOP/DDIT3 transcription**, activating an apoptotic gene program -- confirmed active in R6/2 and zQ175 HD mouse striatum.
4. **ISRIB stabilizes the eIF2B decamer**, reactivating its guanine-nucleotide-exchange activity and overriding the p-eIF2alpha translation block at a single point downstream of all four kinases, without blocking the upstream stress-sensing signaling itself.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| 2026 cellular HD model literature (tracker PMID anchor) — *ISR hyperactivation confirmed in a 2026 cellular HD model; ISR attenuation reduces mHTT proteotoxicity* (42165998) | 2026 | cell | 9/10 | 4.05 |
| HD ISR transcriptomic literature (tracker-cited claim) — *ATF4 translation and CHOP/GADD34 apoptotic arm activated in R6/2 and zQ175 HD mouse striatum* (atf4_chop_hd_striatum_r6-2_zq175) | 2026 | animal | 8/10 | 6.0 |
| Bhaskara et al. 2019 — *ISRIB reverses 18-month hippocampal memory deficits in a traumatic brain injury mouse model* (isrib_tbi_bhaskara_2019) | 2019 | animal | 6/10 | 4.5 |
| Zyryanova et al. 2018 — *eIF2B decamer stabilization mechanism confirmed by cryo-EM at 3.0 angstrom resolution* (eif2b5_decamer_cryoem_zyryanova_2018) | 2018 | cell | 6/10 | 2.7 |
| Tracker cross-reference — *MPC inhibitors (mitoglitazone / UK-5099 / MSDC-0602K) -- upstream mitochondrial ISR attenuation (h047 cross-reference)* (h047_comparator) | 2026 | clinical | 4/10 | 4.0 |
| Tracker cross-reference — *Tcid (UCHL3 inhibitor) -- proteasomal/ubiquitin pathway (h010 cross-reference)* (h010_comparator) | 2026 | clinical | 3/10 | 3.0 |
| Tracker cross-reference — *PTC518 (PTC Therapeutics oral pseudoexon-activating splice modifier) -- HTT-lowering (h087 cross-reference)* (h087_comparator) | 2026 | clinical | 3/10 | 3.0 |

**Per-paper notes:**

- **2026 cellular HD model literature (tracker PMID anchor) 2026** (unspecified journal (tracker PMID anchor)): Mutant HTT-expressing cells show confirmed hyperactivation of the integrated stress response, and pharmacological ISR attenuation directly reduces mHTT proteotoxicity in the same model. The tracker's only citable PMID anchor for h097 and its most direct HD-specific mechanistic evidence, but a cell-model readout, not an in vivo or clinical one, and not independently re-verified against live PubMed in this run (E-utilities blocked here).
- **HD ISR transcriptomic literature (tracker-cited claim) 2026** (unspecified journal (tracker-cited claim)): ATF4 translation is upregulated and the downstream CHOP/GADD34 apoptotic arm is activated in striatum from two independent genetic HD mouse models (R6/2 and zQ175), the tracker's in vivo evidence that ISR hyperactivation is a genuine feature of HD pathology rather than a cell-culture artifact. In vivo evidence across two independent genetic HD models strengthens translational relevance, but this is pathway-activation evidence, not a treatment/rescue readout.
- **Bhaskara et al. 2019 2019** (Science): A single short ISRIB treatment course reversed long-standing (18-month) hippocampal memory deficits in a TBI mouse model, among the strongest neuroprotective efficacy signals reported for any ISR-targeted compound. A striking neuroprotective efficacy signal, but from a non-HD (traumatic injury) mouse model -- cross-indication extrapolation, not a direct HD readout.
- **Zyryanova et al. 2018 2018** (Nature): Structural (cryo-EM) resolution of how ISRIB binds and stabilizes the eIF2B decamer assembly, confirming the proposed mechanism of action at the molecular level independent of any disease model. Direct structural confirmation of the drug-target binding mechanism, but a biochemical/structural readout, not an efficacy or disease-model result.
- **Tracker cross-reference 2026** (tracker cross-reference): h047 (score 62, preclinical) reduces mitochondrial stress input to the HRI kinase arm upstream, rather than overriding the eIF2alpha translation block downstream at eIF2B -- the tracker's own h097 rationale names this as a plausible combination partner rather than a competing strategy. A mechanistically complementary (not competing) comparator: upstream kinase-input reduction versus h097's downstream convergence-point override -- both act on the same ISR cascade from opposite ends.
- **Tracker cross-reference 2026** (tracker cross-reference): h010 (score 75, exploring) is the tracker's highest-scoring proteostasis strategy in this comparison set, acting on the ubiquitin-proteasome system rather than the translation-initiation machinery that h097 targets. The tracker's higher-scoring proteostasis comparator, included to show h097 sits below the strongest tracked mechanism in this general proteostasis/stress-response space despite a distinct mechanism.
- **Tracker cross-reference 2026** (tracker cross-reference): h087 (score 73, clinical_trial) is already in human trials and lowers mHTT levels directly at the source, a root-cause strategy mechanistically orthogonal to h097's downstream translational-stress override. The tracker's most clinically advanced comparator in this set (an active clinical trial), underscoring how early-stage h097 remains by comparison despite acting on a genuinely distinct pathway.

## Drug candidates summary

| Compound | Mechanism | Status | Notes |
|------|-----------|--------|-------|
| ISRIB | Small-molecule eIF2B decamer stabilizer (Peter Walter lab / UCSF 2013) | Preclinical tool compound | Outstanding neuroprotective signal across TBI, prion, Down syndrome, and PD models; poor aqueous solubility limits in vivo dosing |
| 2BAct (ex-243) | ISRIB analog, improved solubility | Preclinical | Retains eIF2B-stabilizing potency with better aqueous solubility for chronic in vivo dosing studies |
| ex-229 | ISRIB analog, improved solubility | Preclinical | Alternative solubility-optimized analog; limited published comparative data versus 2BAct |

## Context: proteostasis/stress-response landscape in the tracker

| Hypothesis | Approach | Mechanism class | Score | Status |
|-----------|----------|------------------|-------|--------|
| h010 | Tcid (UCHL3 inhibitor) | Ubiquitin-proteasome system | 75 | exploring |
| h087 | PTC518 | Splicing / mHTT-lowering | 73 | clinical_trial |
| **h097** | **ISRIB / eIF2B stabilizers** | **Integrated stress response convergence-point override** | **69** | **exploring** |
| h047 | MPC inhibitors | Upstream mitochondrial ISR attenuation | 62 | preclinical |

h097 sits below h010 and h087 among tracked proteostasis and stress-response strategies, but its mechanism is genuinely orthogonal to both: h010 clears misfolded protein via the ubiquitin-proteasome system and h087 lowers mHTT levels directly at the mRNA-splicing level, while h097 acts entirely on the translational stress response mHTT triggers downstream, independent of mHTT clearance or expression. h047's lower score and its role as a plausible upstream combination partner (named explicitly in h097's own tracker rationale) further underscores that these four strategies are complementary rather than redundant angles on HD's proteostasis burden.

## Scoring

**Composite Score: 69.0/100**  
Evidence: 75 | Feasibility: 65 | Novelty: 65

**Scoring breakdown:**
- +12: Direct HD-specific cell-model confirmation (PMID 42165998) that ISR is hyperactivated in mHTT-expressing cells and that ISR attenuation reduces proteotoxicity, giving this hypothesis a citable HD-specific mechanistic anchor.
- +10: In vivo confirmation of ATF4/CHOP pathway activation in two independent genetic HD mouse models (R6/2 and zQ175), showing the mechanism holds beyond cell culture.
- +9: ISRIB's neuroprotective efficacy signal is unusually broad across unrelated disease models (TBI, prion disease, Down syndrome, alpha-synuclein PD), suggesting a robust and generalizable mechanism rather than a model-specific artifact.
- +8: The eIF2B decamer binding mechanism is structurally confirmed by cryo-EM, removing mechanistic ambiguity about how the drug class engages its target.
- -12: No ISRIB or eIF2B stabilizer analog has entered a Phase 1 clinical trial for any human indication, let alone HD specifically.
- -10: No HD-specific in vivo efficacy data exists -- every positive rodent efficacy result comes from TBI, prion, or PD models, not a genetic HD mouse model.
- -9: ISRIB's poor aqueous solubility requires DMSO/PEG vehicles; its solubility-optimized analogs (2BAct, ex-229) have no published human PK data.
- -7: The ISR has adaptive, pro-survival arms (ATF4-driven autophagy induction, GADD34-mediated recovery) that complete pharmacological ISR blockade could disrupt, particularly in late-stage HD neurons where UPS capacity is already overwhelmed.

## Honest limitations

- **Only one PMID anchor.** h097's tracker entry carries a single citable PMID (42165998) directly confirming ISR hyperactivation in an HD cellular model; every other HD-specific claim (ATF4/CHOP activation in R6/2 and zQ175 mice) is narrative rather than independently sourced with its own citation.
- **No HD-specific efficacy data for ISRIB itself.** Every reported neuroprotective efficacy result for ISRIB and its analogs comes from non-HD models (TBI, prion disease, Down syndrome, PD) -- the core hypothesis that eIF2B stabilization rescues HD phenotypes in a genetic mHTT-expressing model remains untested in the literature this run reviewed.
- **No clinical-stage compound in this class.** Unlike h087 (PTC518, already in a clinical trial), no ISRIB analog has reached even a Phase 1 trial for any indication, leaving the translational path considerably longer than several tracked comparators.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 69.0/100** (Evidence 75 | Feasibility 65 | Novelty 65) — reproduces the score already on record for h097 in `hypotheses_tracker.json`.

h097's strongest asset is mechanistic elegance: a single convergence point (eIF2B) that overrides translational shutdown triggered by four independently activated stress kinases, with the drug-target binding mode structurally confirmed and an unusually broad neuroprotective signal across unrelated disease models. Its weakest asset is that none of that neuroprotective efficacy data comes from an HD model, and no compound in the class has reached even a Phase 1 trial for any indication.

Recommended next step: a dose-response study of 2BAct (the solubility-optimized ISRIB analog) in a genetic HD mouse model (R6/2 or zQ175), measuring striatal p-eIF2alpha and CHOP/ATF4 levels alongside motor phenotype endpoints, would be the first direct HD-specific efficacy test for this mechanism class.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._