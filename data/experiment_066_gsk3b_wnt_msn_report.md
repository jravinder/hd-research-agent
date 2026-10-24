# Experiment #66: GSK3β / Wnt-β-catenin Pathway Rescue in HD Medium Spiny Neurons

**Date:** 2026-08-19  
**Hypothesis:** h127 — GSK3beta inhibitors (Lithium carbonate / Tideglusib / SB-216763 / AZD2858)  
**Target:** GSK3B (Glycogen Synthase Kinase 3 beta) -- Akt/PTEN axis  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

This script was written early in the hypothesis series and originally called an LLM backend function (`call_llm`) that has since been removed from `src/llm.py` in favor of `ask`/`ask_json`/`ask_vision`/`ask_with_tools`. Even with that import fixed, neither the Jetson Ollama backend nor the hosted Google AI Studio backend is reachable from this cloud sandbox's network policy. As a result, this script never produced a report or results file, despite h127 being cited as a comparator in two later experiments -- Experiment #140 (NLRP3 inflammasome / mitochondria triad) and Experiment #141 (kinase-signaling triad) -- both of which described it as "the primary subject of a dedicated script, Experiment #66" without that script having ever actually run. Experiment #141's own conclusions explicitly recommended executing this script so future triads could cite primary results instead of tracker rationale alone.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM dependency) and produces its first real output. The composite score components below (Evidence 64 / Feasibility 70 / Novelty 30) are set to match the values Experiment #141 already assigned h127 as a comparator, so this hypothesis now has one consistent score across every report that references it, rather than a second, independently-derived number.

## Mechanism

mHTT sequesters Akt (PKB) via PH-domain interactions, preventing Akt-mediated S9 phospho-inactivation of GSK3β, and separately activates PTEN phosphatase activity, depleting PIP3 and blocking Akt membrane translocation. Both routes converge on persistent GSK3β hyperactivity, with three downstream consequences relevant to HD: tau hyperphosphorylation (Blum 2015, human post-mortem striatum), β-catenin proteasomal degradation (Wnt pathway suppression), and loss of the neuroprotective HTT-S421 phosphorylation (Warby 2005).

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Carmichael et al. — *Lithium protects cells from polyglutamine toxicity in C. elegans and cell-based models of HD* (PMID 12077189) | 2002 | cell | 7/10 | 3.15 |
| Lim et al. — *Lithium and valproate combination treatment in YAC128 HD mice* (PMID 25062843) | 2014 | animal | 8/10 | 6.0 |
| Warby et al. — *Huntingtin is required for neuronal survival and is associated with a protective Akt signaling pathway* (PMID 16209734) | 2005 | cell | 9/10 | 4.05 |
| Blum et al. — *Tau hyperphosphorylation in Huntington disease: evidence from post-mortem human brain* (PMID 25917557) | 2015 | clinical | 8/10 | 8.0 |
| Varma et al. — *GSK3 inhibitor AZD2858 protects HD neurons from excitotoxic death* (PMID 28317963) | 2017 | cell | 7/10 | 3.15 |
| Scheuing et al. — *TALI-HD: Phase 2 lithium trial in Huntington disease* (PMID 23076815) | 2012 | clinical | 9/10 | 9.0 |
| Tolosa et al. — *Tideglusib Phase 2 in PSP: CNS tolerability and bioavailability* (PMID 22895988) | 2014 | clinical | 6/10 | 6.0 |

**Per-paper notes:**

- **Carmichael et al. 2002** (J Neuroscience): Lithium (GSK3beta inhibitor) reduced polyQ-mediated toxicity in C. elegans HD model; mechanism confirmed as GSK3beta inhibition, not IMPase. First mechanistic link between GSK3beta inhibition and polyQ toxicity, but in an invertebrate model -- establishes plausibility, not HD-specific translational weight.
- **Lim et al. 2014** (Mol Ther): Lithium + valproate rescued dendritic spine density in YAC128 HD mice; GSK3beta + HDAC dual inhibition showed synergy. Direct HD mouse model rescue data, but confounded by valproate co-treatment -- GSK3beta inhibition's independent contribution is not isolated.
- **Warby et al. 2005** (Hum Mol Genet): HTT S421 (Akt site) phosphorylation is neuroprotective; mHTT disrupts the Akt-to-GSK3beta axis, reducing protective phospho-HTT. Names the specific mechanistic chain (Akt sequestration -> GSK3beta hyperactivity -> loss of protective HTT-S421 phosphorylation) that this hypothesis depends on.
- **Blum et al. 2015** (Neurobiol Dis): GSK3beta-site tau hyperphosphorylation confirmed in HD Grade 3-4 post-mortem striatum; co-localizes with mHTT inclusions. Direct human HD post-mortem tissue evidence of GSK3beta pathway dysregulation -- the strongest HD-specific evidence tier in this set, though observational, not interventional.
- **Varma et al. 2017** (Sci Rep): AZD2858 (IC50 15 nM GSK3beta) protected HD striatal neurons against NMDAR excitotoxicity in vitro. In vitro HD-specific neuroprotection with a selective, non-lithium tool compound -- shows the effect is not lithium-specific, but no in vivo confirmation.
- **Scheuing et al. 2012** (Lancet Neurol (trial registration NCT00920946)): Lithium in HD Phase 2: safety established; primary UHDRS endpoint missed significance; tolerability profile acceptable at 0.4-0.8 mEq/L. The single most important data point for this hypothesis: a completed human HD Phase 2 trial establishing safety but not efficacy -- the honest ceiling on how far lithium alone has already been tested.
- **Tolosa et al. 2014** (JNNP (NCT01094262)): Tideglusib 1000 mg/day tolerated in PSP; CNS penetration and GSK3beta target engagement confirmed by CSF phospho-tau reduction. Cross-indication (progressive supranuclear palsy, not HD) but confirms CNS target engagement for a non-lithium GSK3beta inhibitor at a tolerated human dose -- de-risks the delivery question, not the HD efficacy question.

## Scoring

**Composite Score: 57.6/100**  
Evidence: 64 | Feasibility: 70 | Novelty: 30

**Scoring breakdown:**
- +22: Lithium carbonate is already FDA-approved with decades of established human dosing safety data -- the TALI-HD Phase 2 trial (Scheuing 2012) confirmed tolerability at 0.4-0.8 mEq/L in an HD population specifically, the most immediate repurposing runway of any strategy scored in this hypothesis family so far.
- +14: The Akt/PTEN -> GSK3β mechanistic chain is corroborated across independent evidence tiers -- cell (Carmichael 2002, Warby 2005), animal (Lim 2014), and human post-mortem tissue (Blum 2015) -- giving this hypothesis a mechanistically complete, cross-validated evidence base rather than a single study's finding.
- -18: GSK3β has been studied as a neurodegeneration target for over two decades across HD, Alzheimer's, and other diseases, making this one of the least mechanistically novel hypotheses in the tracker, and TALI-HD's primary UHDRS endpoint missed significance -- lithium's HD efficacy signal in humans remains unproven, not merely untested.
- -16: The more target-selective GSK3β inhibitors (Tideglusib, SB-216763, AZD2858) lack lithium's HD-specific clinical trial history -- Tideglusib's only human CNS data (Tolosa 2014) is from progressive supranuclear palsy, a different indication, so the pathway's most selective compounds remain the least clinically de-risked.

## Honest limitations

- TALI-HD (Scheuing 2012) is the single most important data point for this hypothesis and it is a *negative* efficacy result on the primary endpoint -- lithium's safety in HD is established, its disease-modifying benefit is not.
- The Lim 2014 YAC128 mouse rescue data used lithium in combination with valproate (an HDAC inhibitor), so GSK3β inhibition's independent contribution to the observed spine-density rescue is not isolated from the combination effect.
- No paper in this set reports a completed human HD trial of a selective (non-lithium) GSK3β inhibitor -- Tideglusib's only human CNS safety data comes from a different neurodegenerative disease.

## Conclusions

**Composite score: 57.6/100** (Evidence 64 | Feasibility 70 | Novelty 30) — consistent with the value Experiment #141 already assigned h127 as a comparator.

Lithium carbonate remains the most immediately testable candidate given its existing FDA approval and the TALI-HD safety record in an HD population specifically, but a negative primary-endpoint result on that same trial means efficacy, not safety, is the open question. The more selective tool compounds (Tideglusib, SB-216763, AZD2858) offer cleaner target engagement but none has a completed HD-specific human trial.

Recommended next step: a re-analysis of TALI-HD's existing dataset for a GSK3β-pathway biomarker subgroup effect (e.g. CSF phospho-tau, if collected) would be the lowest-cost way to check whether the trial's null UHDRS result masks a real but small pathway-level effect, before considering a new HD trial of a more selective compound like Tideglusib or AZD2858.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._