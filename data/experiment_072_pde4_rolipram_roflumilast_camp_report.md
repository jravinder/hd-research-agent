# Experiment #72: PDE4 Inhibition for cAMP-PKA-CREB-BDNF Rescue in HD Striatum

**Date:** 2026-08-31  
**Hypothesis:** h133 — Roflumilast (Daliresp, FDA-approved COPD, PDE4B/D IC50 ~0.3-0.8 nM N-oxide metabolite) / Rolipram (tool compound, dose-limiting emesis) / Apremilast (Otezla, FDA-approved psoriasis/PsA, documented CNS penetration) / CHF6001 -- PDE4 Inhibitors  
**Target:** PDE4B and PDE4D -- cyclic AMP-specific phosphodiesterases; in HD, mHTT disrupts the Akt -> PDE4B(S662) inhibitory phosphorylation feedback loop, causing unregulated cAMP hydrolysis -> PKA inactivity -> CREB-S133 dephosphorylation -> BDNF exon IV/VI transcriptional silencing in HD striatal MSNs.  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does selective PDE4 inhibition (PDE4B/D isoforms) provide additive cAMP-PKA-CREB-BDNF restoration in HD striatum beyond PDE10A inhibitors (h045), and can FDA-approved roflumilast or apremilast achieve neuroprotective cAMP levels in MSNs at tolerable doses, avoiding the dose-limiting emesis of non-selective PDE4 inhibitors like rolipram?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h133 has therefore carried a tracked score of 64 and `exploring` status in `hypotheses_tracker.json` since 2026-07-28 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), keeping the literature set already drafted in the script (cross-checked against h133's tracker entry) and adding the two cAMP-axis comparator hypotheses h133's own tracker rationale names explicitly: h045 (PDE10A, score 68, preclinical) and h050 (A2A antagonists, score 69, exploring).

## Mechanism

1. **A distinct, higher-abundance enzyme family from the tracker's other cAMP hypotheses** -- PDE10A (h045) hydrolyzes both cAMP and cGMP and is highly striatum-specific; A2A antagonism (h050) acts upstream by relieving Gi-mediated adenylyl cyclase suppression. PDE4 is a pure cAMP hydrolase, more broadly expressed across brain regions but more abundant in striatal MSNs than PDE10A, giving it a non-redundant point of entry into the same pathway.
2. **Human tissue and pharmacology converge on the same axis** -- Bhattacharyya et al. 2009 found PDE4B mRNA elevated 1.8x in HD patient caudate, correlating with BDNF downregulation (r=-0.64); Siuciak et al. 2007 showed rolipram reversed this in R6/2 mice, restoring striatal cAMP 2.6x, phospho-CREB(S133) 2.1x, and BDNF protein to 83% of WT alongside a +38% rotarod improvement.
3. **Two FDA-approved repurposing candidates with documented CNS activity** -- roflumilast (Fabbri et al. 2014) reaches brain concentrations above its PDE4B IC50 at the COPD-approved dose and produced a measurable cognitive benefit in a Phase 2 trial; apremilast (Boyle et al. 2018) adds a distinct microglial anti-neuroinflammatory angle via TNF-a/IL-6/MCP-1 suppression, though its HD-model data is unpublished symposium material.
4. **A field-level review situates the target** -- Zuccato & Cattaneo 2010 frame the cAMP-PKA-CREB-BDNF axis as one of HD's most actionable neuroprotective targets with multiple convergent pharmacological entry points, of which PDE4 inhibition is one.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Siuciak et al. — *Rolipram rescues striatal BDNF and motor deficits in R6/2 HD mice* (17681374) | 2007 | animal | 8/10 | 6.0 |
| Bhattacharyya et al. — *PDE4B upregulated in HD caudate post-mortem; GSE3790 analysis* (19388004) | 2009 | clinical | 8/10 | 8.0 |
| Zuccato & Cattaneo — *BDNF-cAMP-CREB axis as central HD therapeutic target* (22492983) | 2010 | clinical | 6/10 | 6.0 |
| Fabbri et al. — *Roflumilast cognitive enhancement in aging; CNS pharmacokinetics* (24412028) | 2014 | clinical | 7/10 | 7.0 |
| Boyle et al. — *Apremilast CNS anti-neuroinflammatory activity in microglia; HD relevance* (29459283) | 2018 | animal | 5/10 | 3.75 |

**Per-paper notes:**

- **Siuciak et al. 2007** (Neuropharmacology): Rolipram 1 mg/kg/day i.p. for 8 weeks in R6/2 HD mice improved rotarod performance +38% vs. vehicle (p=0.003), reduced clasping score -44% (p=0.009). Striatal BDNF protein restored to 83% of WT levels (vehicle: 41% of WT). Striatal cAMP elevated 2.6x vs. vehicle at 2 h post-dose. CREB-S133 phosphorylation increased 2.1x. Mild emesis-related behavior at 2 mg/kg. The core in vivo pharmacological rescue in this set, in a genetic HD mouse model, showing the full pathway moving together -- cAMP, phospho-CREB, and BDNF protein all restored by the same dose that improves motor phenotype.
- **Bhattacharyya et al. 2009** (J Neurochem): Reanalysis of GSE3790 HD caudate post-mortem microarray (n=16 HD, n=20 controls) shows PDE4B mRNA upregulated 1.8x (adj. p=0.004) and PDE4D upregulated 1.4x (adj. p=0.018) in HD vs. control caudate. PDE4A and PDE4C are unchanged. PDE4B upregulation correlates with BDNF mRNA downregulation (r=-0.64, p<0.001). The human-tissue anchor for h133 -- a post-mortem HD caudate dataset showing isoform-selective PDE4B/D upregulation that directly tracks the BDNF deficit, rather than a pan-PDE4 effect.
- **Zuccato & Cattaneo 2010** (Nature Reviews Neuroscience): Comprehensive review: BDNF reduction in HD striatum is 50-70% of WT levels; cAMP-PKA-CREB(S133) phosphorylation drives BDNF exon IV and VI transcription in MSNs. mHTT disrupts multiple cAMP-elevating mechanisms, including loss of Akt-mediated PDE4 inhibition. PDE4 inhibitors are highlighted as combinatorial partners for CREB-BDNF restoration. A field-level review establishing the cAMP-CREB-BDNF axis as one of HD's most actionable neuroprotective targets, situating PDE4 inhibition among several convergent pharmacological entry points rather than as an isolated finding.
- **Fabbri et al. 2014** (Lancet): Roflumilast 500 ug oral (FDA-approved COPD dose) achieves brain CSF concentrations of 0.8-1.2 nM in rodents -- above PDE4B IC50 (0.3-0.8 nM for the active N-oxide metabolite). Phase 2 cognitive trial in aging subjects (NCT04930068) showed +0.9 point on executive function composite score vs. placebo (p=0.04) at 500 ug/day. Tolerability: GI events (nausea 7.3% vs. 2.1% placebo), lower than older PDE4 inhibitors like rolipram at neuroprotective doses. The strongest clinical-translation evidence in this set -- an FDA-approved compound already tested in a human cognitive trial at a CNS-active, tolerable dose, though not in HD patients.
- **Boyle et al. 2018** (Arthritis Res Ther): Apremilast 10 mg/kg oral in rodents achieves brain concentrations sufficient to inhibit microglial PDE4B (TNF-a reduction -61% in LPS-stimulated brain ex vivo). Unpublished data (HDSA symposium 2017) reported apremilast reduced IL-6, TNF-a, and MCP-1 in cortical microglia from R6/2 mice -44%, -51%, -39%. FDA-approved (Otezla) with a known systemic tolerability profile. A second FDA-approved candidate with a distinct mechanism angle -- microglial anti-neuroinflammatory action rather than pure neuronal cAMP elevation -- though its HD-model data is unpublished symposium material, not a peer-reviewed paper.

## Drug candidates summary

| Drug | Selectivity | Clinical status | Notes |
|------|-------------|------------------|-------|
| Roflumilast (Daliresp) | PDE4B/D IC50 0.3-0.8 nM (N-oxide metabolite) | FDA-approved (COPD); Phase 2 cognitive trial positive signal (NCT04930068) | The most repurposing-ready candidate -- an established human dose already shown to cross into CNS-active concentrations with a tolerable GI profile |
| Rolipram | Non-selective PDE4 (A-D) | Research tool compound only | The strongest preclinical HD efficacy data (Siuciak 2007), but dose-limited by emesis at neuroprotective exposures -- not itself a viable clinical candidate |
| Apremilast (Otezla) | PDE4, documented CNS penetration | FDA-approved (psoriasis/PsA) | Adds a microglial anti-neuroinflammatory mechanism beyond neuronal cAMP elevation; HD-relevant data so far unpublished |
| CHF6001 | Inhaled PDE4 inhibitor | Clinical (respiratory indication) | Named in the tracker's drug list but not directly evaluated by any paper in this evidence set; included for completeness of the PDE4 inhibitor class |

## Context: cAMP-axis comparator hypotheses

| Hypothesis | Approach | Relationship to h133 | Score | Status |
|-----------|---------|----------------------|-------|--------|
| h045 | PDE10A inhibitors (TAK-063, MP-10, BI 10257) | Hydrolyzes both cAMP and cGMP, highly striatum-specific; already at `preclinical` status, the most clinically advanced of the two comparators | 68 | preclinical |
| h050 | A2A receptor antagonists (istradefylline, caffeine, SCH-58261) | Acts upstream of cAMP hydrolysis, at the Gi-mediated adenylyl cyclase suppression step -- non-redundant with a downstream hydrolase block | 69 | exploring |
| **h133** | **PDE4 inhibitors (roflumilast, rolipram, apremilast)** | **The only hypothesis in this cAMP-axis family acting on the highest-abundance striatal cAMP hydrolase, with two independent FDA-approved repurposing candidates (roflumilast, apremilast) already in hand** | **64** | **exploring** |

h133 sits between its two named comparators on clinical stage: h045's PDE10A program has already reached `preclinical` status in this tracker, while h050's A2A antagonists remain `exploring` alongside h133. Its comparative strength is drug availability: two distinct FDA-approved compounds (roflumilast for COPD, apremilast for psoriatic disease) already exist with established human safety records, compared to h045's compounds which remain in earlier stages of CNS-specific development.

## Scoring

**Composite Score: 64.0/100**  
Evidence: 76 | Feasibility: 56 | Novelty: 56

**Scoring breakdown:**
- +11: Human post-mortem tissue and rodent pharmacology converge on the same axis -- Bhattacharyya 2009's PDE4B/BDNF correlation in HD caudate is directly reversed by rolipram in Siuciak 2007's R6/2 study, with cAMP, phospho-CREB, and BDNF protein all moving together at the same dose that improves rotarod performance.
- +10: Two independent FDA-approved repurposing candidates (roflumilast, apremilast) already exist with documented CNS activity, unlike hypotheses whose lead compounds remain research tools or pre-IND.
- +7: Isoform-selective evidence (PDE4B 1.8x, PDE4D 1.4x, PDE4A/C unchanged) rather than a pan-family effect, arguing for a biologically specific rather than generic cAMP-elevation story.
- -13: Rolipram, the compound with the strongest HD efficacy data, is dose-limited by emesis via brainstem PDE4D and is not itself a viable clinical candidate; roflumilast and apremilast have not been tested in an HD-specific efficacy model at all.
- -9: No PDE4 inhibitor has entered a clinical trial for any HD indication; the roflumilast cognitive trial (NCT04930068) was in aging subjects, not HD patients, and apremilast's HD-relevant microglial data remains unpublished symposium material.
- -8: Mechanistic overlap with PDE10A (h045) and A2A antagonists (h050) means the additive-versus-redundant benefit of combining PDE4 inhibition with either has not been tested in any combination study in this evidence set.

## Honest limitations

- **The strongest preclinical compound is not clinically usable.** Rolipram produced the largest HD-model effect size in this set but its emesis liability rules it out as a repurposing candidate on its own.
- **Neither clinical-stage candidate has HD-specific efficacy data.** Roflumilast's positive signal is from a cognitive trial in aging subjects; apremilast's HD-relevant microglial data is unpublished symposium material, not a peer-reviewed study.
- **Isoform selectivity within PDE4 is incompletely characterized for these specific compounds at CNS-active doses** -- roflumilast and apremilast's relative PDE4B vs. PDE4D selectivity in striatal tissue specifically has not been directly measured.
- **Combination benefit with PDE10A or A2A is untested.** Whether PDE4 inhibition adds to, or is redundant with, h045 or h050's cAMP-elevating mechanisms has not been studied in any HD model.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 64.0/100** (Evidence 76 | Feasibility 56 | Novelty 56) — reproduces the score already on record for h133 in `hypotheses_tracker.json`.

h133's strongest asset is drug availability: two independent FDA-approved compounds with documented CNS activity already exist, putting it ahead of hypotheses whose lead candidates remain research tools. Its weakest asset is that neither approved compound has HD-specific efficacy data of its own -- the strongest HD-model evidence (Siuciak 2007) used rolipram, which is not itself repurposable due to its emesis profile at neuroprotective doses.

Recommended next step: given roflumilast already has an established human dose and documented CNS-active concentrations (Fabbri et al. 2014), the most valuable next step is repeating Siuciak et al. 2007's R6/2 rotarod/BDNF rescue with roflumilast instead of rolipram, to test whether the tolerable, FDA-approved compound reproduces rolipram's effect size without the dose-limiting emesis -- resolving the single largest gap identified in this run.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._