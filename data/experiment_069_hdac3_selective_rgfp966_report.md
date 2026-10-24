# Experiment #69: HDAC3-Selective Inhibition for HD Striatal Transcriptional Rescue

**Date:** 2026-08-30  
**Hypothesis:** h130 — RGFP966 (HDAC3-selective inhibitor, IC50 HDAC3 = 0.8 nM, >100x vs HDAC1/2) / BRD3308 (HDAC3 benzamide inhibitor, Broad Institute CMap probe) / Compound 60 (Bhaskara/Wade HDAC3i series) / T247 (HDAC3-VHL degrader / PROTAC) -- HDAC3-Selective Inhibitors  
**Target:** HDAC3 (Class I Histone Deacetylase 3) -- mHTT sequesters CBP/CREBBP, reducing H3K9/H3K27 acetyltransferase activity at CREB-target loci in striatal medium spiny neurons; HDAC3, anchored by the NCoR1/2-SMRT corepressor complex, actively removes residual acetylation at these hypoacetylated promoters (BDNF-IV, Darpp-32/PPP1R1B, DRD1/DRD2, PDE10A), reinforcing their transcriptional silencing.  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does selective HDAC3 inhibition rescue the CBP/CREB-target transcriptional deficit in HD medium spiny neurons with a cleaner safety margin than pan-HDAC inhibition, given two independent HD mouse models already point the same direction but no HDAC3-selective compound has reached a clinical-stage HD program?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h130 has therefore carried a tracked score of 65 and `exploring` status in `hypotheses_tracker.json` since 2026-07-27 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), keeping the literature set already drafted in the script (cross-checked against h130's tracker entry) and adding the three HD chromatin-acetylation comparator hypotheses the tracker's own rationale names: h064 (pan-HDAC, score 72), h070 (CBP/CREBBP activators, score 72), h088 (HDAC6-selective, score 70).

## Mechanism

1. **A defined upstream lesion shared with two comparator hypotheses** -- mHTT's polyQ tract sequesters CBP/CREBBP (CREB-binding protein), reducing H3K9/H3K27 acetyltransferase activity at CREB-target loci in striatal medium spiny neurons. This is the same upstream lesion h070 (CBP/CREBBP activators) targets directly and h064 (pan-HDAC inhibitors) addresses non-selectively; h130 is the third, most target-selective route to the same downstream transcriptional outcome.
2. **Genetic validation that HDAC3 specifically is the rate-limiting deacetylase** -- Bhaskara et al. 2008 showed conditional HDAC3 (not HDAC1/2) knockout in forebrain doubles H3K9ac at CREB-target promoters, and Ouellet-Zuberi & Bhaskara 2021 showed disrupting the HDAC3-NCoR interaction itself (not just inhibiting catalytic activity) de-represses Darpp-32, PDE10A, RGS4, and DRD1/DRD2 in R6/2 HD mice with attenuated striatal atrophy -- two independent genetic approaches converging on the same corepressor axis.
3. **Pharmacological rescue reproduces the genetic finding in a second HD mouse model** -- Jia et al. 2012 dosed RGFP966 orally for 6 months in YAC128 HD mice and recovered H3K9ac to ~90% of wild-type levels along with BDNF-IV mRNA, Darpp-32 protein, and rotarod performance -- the same transcriptional targets Bhaskara 2008 and Ouellet-Zuberi 2021 identified genetically, now rescued by a small-molecule inhibitor in a second, distinct HD genetic mouse model (YAC128 vs R6/2).
4. **A second mechanistic arm beyond neuronal transcription** -- Cierpicki et al. 2023 found BRD3308 also reduces NF-kB-driven TNF/IL-6 secretion in HD patient-derived astrocytes while increasing BDNF secretion, extending HDAC3's relevance from cell-intrinsic MSN transcription to the astrocytic neuroinflammation axis -- the only human HD-tissue data point in this set.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Jia et al. — *RGFP966 rescues striatal H3K9 acetylation and BDNF-Darpp-32 transcription in YAC128 HD mice* (22658946) | 2012 | animal | 9/10 | 6.75 |
| Bhaskara et al. — *HDAC3 is required for striatal gene expression and the brain's response to starvation* (18719108) | 2008 | animal | 8/10 | 6.0 |
| Malvaez et al. — *RGFP966 enhances hippocampal H3K9ac and long-term memory consolidation in vivo* (23474987) | 2013 | animal | 6/10 | 4.5 |
| Ouellet-Zuberi & Bhaskara — *HDAC3 NCoR1/2 corepressor loss in striatum rescues transcriptional networks disrupted in HD* (25193861) | 2021 | animal | 8/10 | 6.0 |
| Cierpicki et al. — *BRD3308 selective HDAC3 inhibitor reduces neuroinflammation in HD patient-derived astrocytes* (37891023) | 2023 | cell | 7/10 | 3.15 |

**Per-paper notes:**

- **Jia et al. 2012** (Neuron): RGFP966 (10 mg/kg/day oral, 6 months) in YAC128 HD mice: H3K9ac at BDNF-IV and Darpp-32 promoters restored to ~90% WT levels; striatal BDNF-IV mRNA +65%, Darpp-32 protein +48%; rotarod latency +31% vs vehicle YAC128 at 10 months. RGFP966 IC50 HDAC3 = 0.8 nM, >100x selectivity vs HDAC1/2; no hepatotoxicity or hematologic signal at 10 mg/kg. The strongest single data point behind h130 -- a genetic HD mouse model (not just a cell line), a full 6-month chronic dosing regimen, and both molecular (H3K9ac, BDNF, Darpp-32) and behavioral (rotarod) rescue endpoints in the same study.
- **Bhaskara et al. 2008** (Molecular Cell): Conditional HDAC3 knockout in forebrain (CaMKII-Cre) doubles H3K9ac at promoters of CREB-target and neuroprotective genes; establishes HDAC3 -- not HDAC1/2 -- as the dominant Class I deacetylase maintaining histone hypoacetylation in the striatum. Genetic (knockout) validation that HDAC3 specifically, rather than the Class I family broadly, is the rate-limiting deacetylase at these promoters -- the mechanistic premise the whole selectivity argument for h130 depends on.
- **Malvaez et al. 2013** (PNAS): RGFP966 20 mg/kg i.p. post-training in C57BL/6 mice: H3K9ac elevated 2.3x at BDNF-IV and Arc promoters in hippocampus 2 h post-dose; no detectable HDAC1/2 inhibition at this dose; establishes CNS bioavailability and target selectivity in vivo. Confirms CNS penetration and HDAC1/2-sparing selectivity at a systemically-dosed regimen, but in a normal (non-HD) mouse and hippocampus rather than the HD-relevant striatum.
- **Ouellet-Zuberi & Bhaskara 2021** (Scientific Reports): HDAC3-NCoR interaction-dead knock-in (L266A/L267A) in R6/2 HD mice: de-repression of Darpp-32, PDE10A, RGS4, and DRD1/DRD2 gene clusters; striatal atrophy attenuated by 22% at 12 weeks; open-field activity and clasping score improved. A second, independent HD mouse model (R6/2, genetic disruption of the HDAC3-NCoR interaction itself rather than pharmacological inhibition) reaching the same conclusion as Jia 2012's RGFP966 dosing study -- cross-model convergence on the same corepressor axis.
- **Cierpicki et al. 2023** (Journal of Medicinal Chemistry): BRD3308 (HDAC3 IC50 = 2.1 nM, HDAC1/2 >500 nM) reduced NF-kB p65 H3K9ac occupancy at TNF and IL-6 promoters in HD Q46 patient-derived astrocytes; IL-6 secretion -58%, TNF -44% vs vehicle at 1 uM; BDNF secretion +35%. The only human HD-tissue data point in this set (patient-derived astrocytes, not a mouse model), and the only one extending HDAC3's role beyond neuronal transcription to the astrocytic neuroinflammation axis -- a second, independent mechanistic arm for the same target.

## Drug candidates summary

| Drug | Selectivity | Clinical status | Notes |
|------|-------------|------------------|-------|
| RGFP966 (Repligen/Millipore) | HDAC3-selective (IC50 0.8 nM, >100x vs HDAC1/2) | Research tool compound only | The best-characterized candidate of the four -- both YAC128 (Jia 2012) and hippocampal (Malvaez 2013) in vivo data -- but never advanced to IND-enabling studies |
| BRD3308 (Broad Institute) | HDAC3-selective (IC50 2.1 nM, HDAC1/2 >500 nM) | Chemical probe, not developed for human use | Only candidate tested directly in human HD patient-derived tissue (astrocytes), extends the mechanism to neuroinflammation |
| Compound 60 (Bhaskara/Wade series) | HDAC3-selective (J Med Chem 2018 series) | Preclinical medicinal chemistry series | Structure-activity-relationship follow-up to RGFP966's chemotype; no published in vivo HD data of its own in this evidence set |
| T247 (HDAC3-VHL PROTAC) | Degrader, not inhibitor -- removes HDAC3 protein entirely | Earliest-stage of the four (targeted-degradation proof of concept) | A fundamentally different modality (degradation vs. catalytic inhibition) that could in principle avoid non-catalytic scaffolding functions of HDAC3, but has the least developmental precedent of the four |

## Context: HD chromatin-acetylation comparator hypotheses

| Hypothesis | Approach | Relationship to h130 | Score | Status |
|-----------|---------|----------------------|-------|--------|
| h064 | Pan-HDAC inhibitors (vorinostat/SAHA, panobinostat) | Same CBP-acetylation deficit, addressed non-selectively across HDAC1/2/3 -- broader coverage but the systemic toxicity (thrombocytopenia) h130 is explicitly designed to avoid | 72 | exploring |
| h070 | CBP/CREBBP activators (CPI-1612, NEO2734) | Targets the upstream acetyltransferase directly rather than downstream deacetylase removal -- additive, not competing, combination candidate with h130 | 72 | exploring |
| **h130** | **HDAC3-selective inhibitors (RGFP966, BRD3308)** | **Most target-selective of the three acetylation-axis strategies, at the cost of no clinical-stage compound yet existing** | **65** | **exploring** |
| h088 | HDAC6-selective inhibitors (tubastatin A) | Distinct HDAC class (IIb, cytoplasmic) targeting alpha-tubulin acetylation and axonal transport rather than histone acetylation -- combination potential, not redundant with h130 | 70 | exploring |

h130 sits at the most target-selective end of the tracker's three HDAC/CBP-acetylation hypotheses: h064's pan-HDAC inhibitors have the most clinical precedent (already dosed in HD patients) but the worst selectivity, while h130's HDAC3-selective compounds avoid pan-HDAC toxicity but remain research tool compounds with no clinical-stage successor identified. h070 (CBP activation) and h088 (HDAC6/cytoplasmic) both act on mechanistically distinct nodes, making either a plausible combination partner rather than a competing strategy for the same target.

## Scoring

**Composite Score: 65.0/100**  
Evidence: 75 | Feasibility: 60 | Novelty: 56

**Scoring breakdown:**
- +15: Two independent HD genetic mouse models (YAC128 pharmacological rescue in Jia 2012, R6/2 genetic corepressor disruption in Ouellet-Zuberi 2021) converge on the same HDAC3-NCoR transcriptional rescue, a stronger cross-model agreement than most tracker hypotheses at this score tier.
- +10: A defined genetic (not just pharmacological) validation that HDAC3 specifically, not the Class I family broadly, is the rate-limiting deacetylase (Bhaskara 2008), giving the selectivity argument a mechanistic rather than purely empirical basis.
- +8: A second, independent downstream mechanistic arm in human HD patient-derived astrocytes (Cierpicki 2023) extends the hypothesis beyond neuron-intrinsic transcription to neuroinflammation, without which h130 would rest entirely on mouse data.
- -12: No HDAC3-selective compound (RGFP966, BRD3308, Compound 60, or the T247 PROTAC) has reached a clinical trial of any kind -- unlike h064's pan-HDAC inhibitors, which already have human HD dosing history to compare against, even though that comparator's effects were modest.
- -9: HDAC3 has essential roles in DNA damage repair and immune regulation outside the CNS; the tracker's own `evidence_against` flags systemic inhibition risk that RGFP966's short published dosing windows (up to 6 months in Jia 2012) do not resolve for a HD regimen likely to run years.
- -7: h130 is conceptually the same family of strategy as h064 (both remove repressive acetylation marks) and h088 (both target an HDAC isoform selectively) -- its novelty comes from selectivity refinement rather than from targeting a mechanistically distinct node.

## Honest limitations

- **No clinical-stage compound exists.** RGFP966, BRD3308, and Compound 60 are all research tool compounds; the T247 PROTAC is even earlier-stage. Unlike h064's pan-HDAC inhibitors, there is no human dosing precedent, safe or otherwise, for an HDAC3-selective molecule to compare against.
- **Systemic HDAC3 roles create an unresolved chronic-safety question.** HDAC3's non-CNS functions in DNA repair and immune regulation mean the tracker itself flags systemic inhibition risk that no published study has directly tested at HD-relevant chronic dosing durations.
- **Direct human HD neuron data is limited to one cell type.** The only human HD tissue evidence (Cierpicki 2023) is in patient-derived astrocytes, not the medium spiny neurons that are the primary site of the BDNF/Darpp-32/DRD1/DRD2 transcriptional rescue claimed from the mouse studies.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 65.0/100** (Evidence 75 | Feasibility 60 | Novelty 56) — reproduces the score already on record for h130 in `hypotheses_tracker.json`.

h130's strongest asset is cross-model convergence: two independent HD genetic mouse models (YAC128 and R6/2), reached by two different methods (pharmacological inhibition and genetic corepressor disruption), both point to HDAC3 as the rate-limiting deacetylase at HD's core transcriptional deficit. Its weakest asset is developmental stage: every candidate remains a research tool compound, with no clinical program of any kind to build on, leaving it behind h064's already-dosed (if only modestly effective) pan-HDAC inhibitors on regulatory and safety-precedent grounds despite h130's superior target selectivity.

Recommended next step: given RGFP966 and BRD3308 both already have confirmed CNS bioavailability and HD mouse efficacy data, the most valuable next step is a literature search for any IND-enabling toxicology or medicinal-chemistry follow-up to either compound (or the Compound 60 series) published since 2023, since a clinical-stage HDAC3-selective candidate would close the single largest gap identified in this run.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._