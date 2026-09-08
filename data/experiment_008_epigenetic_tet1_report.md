# Experiment #8: Epigenetic Dysregulation in HD — TET1, DNA Methylation, and PTM Targets

**Date:** June 29, 2026
**Model:** gemma4:latest
**Papers analyzed:** 34 (18 full text, 16 abstract)
**Research question:** Is TET1/DNA methylation dysregulation a pre-symptomatic HD driver, and can epigenetic and PTM-kinase interventions complement the lipid-first cascade?

## Epigenetic Verdict

**Contributing Factor** (confidence: 85/100)

TET1 suppression appears to run in parallel with the initial lipid raft disruption (Exp 7), suggesting it represents an early molecular vulnerability that exacerbates proteostasis failure. The loss of TET1-mediated DNA demethylation may impair the expression of key metabolic or chaperone genes necessary for maintaining membrane integrity and protein folding capacity, thereby accelerating the downstream effects of lipid dysregulation.

**Pre-symptomatic window:** The intervention window is strongly suggested to be pre-symptomatic. The seed paper (PMID 42322611) provides critical evidence that TET1 decreases before clinical signs manifest, establishing a clear molecular target for early intervention.

## Top Findings

1. Epigenetic dysregulation (TET1 suppression) is an early molecular event preceding clinical HD symptoms, establishing a viable pre-symptomatic intervention window.
2. The lipid-proteostasis cascade and epigenetic failure are likely interconnected: Lipid stress $ightarrow$ Proteotoxic burden $ightarrow$ Impaired TET/DNA methylation $ightarrow$ Transcriptional dysregulation.
3. Ascorbate represents the most mechanistically sound, low-risk candidate to restore TET activity and complement the lipid-first therapeutic strategy.

## Top Drug Candidates

| Drug | Target | Rationale | Confidence | Repurposing Path |
|------|--------|-----------|------------|------------------|
| Ascorbate | TET cofactor (Vitamin C) | Ascorbate is an essential co-factor for TET enzymes, promoti | 90/100 | Oral supplement (widely available) |
| Decitabine | DNA Methylation Machinery (DNMT inhibition) | As a DNA methyltransferase inhibitor (DNMTi), it can globall | 75/100 | Approved for myelodysplastic syndromes (MDS) |
| Lipid-modulating agents (e.g., specific cholesterol uptake inhibitors) | Membrane fluidity/Raft integrity | Addressing the primary trigger identified in Exp 7 is paramo | 95/100 | Varies (requires specific HD-relevant targeting) |

## Ascorbate Assessment

Highly promising. Given its role as a direct cofactor for TET enzymes and the strong pre-symptomatic evidence of TET1 decline, ascorbate represents a mechanistically sound, low-risk candidate to restore epigenetic homeostasis in HD.

## Decitabine Assessment

Cautionary. While effective at reducing methylation (as seen in AML studies [40361510]), its global nature and potential for off-target effects on the complex CNS epigenome make it a high-risk, high-reward candidate requiring highly localized delivery or combination therapy.

## PTM Integration

The phosphoproteomic findings (MXRA8) suggest that post-translational modifications are not merely consequences of proteostasis failure but may directly regulate chromatin accessibility. For example, phosphorylation events could modify the activity or localization of histone acetyltransferases/deacetylases, thereby linking metabolic stress (lipid dysregulation) to epigenetic silencing.

## Novel Hypotheses

- **[90/100]** Lipid-induced membrane stress impairs mitochondrial function, leading to NAD+ depletion. This deficit compromises sirtuin activity (SIRT3), which in turn destabilizes TET1/DNA demethylation pathways. *(Test: Measure NAD+/NADH ratios and SIRT3 activity in HD patient-derived neurons following acute lipid raft disruption.)*
- **[85/100]** The accumulation of polyQ aggregates (HTT) directly sequesters or modifies key epigenetic enzymes (e.g., DNMTs, HDACs), leading to a secondary failure in DNA repair and chromatin remodeling. *(Test: Perform co-immunoprecipitation/mass spectrometry using HTT aggregates from HD patient tissue to identify sequestered epigenetic modifiers.)*

## Recommended: Experiment #9

Investigate the synergistic effect of restoring lipid raft integrity (Exp 7) and providing TET1 cofactor support (Ascorbate). Specifically, treat HD models with a combination therapy targeting both membrane stability and DNA demethylation to assess rescue of proteostasis markers (e.g., reduced ubiquitinated aggregates, improved mitochondrial respiration).

## Limitations

- The Ascorbate and Decitabine assessments are the model's reasoning from published mechanism and off-target-safety data, not results from testing either compound in an HD-specific epigenetic model.
- The PTM Integration and Novel Hypotheses sections link phosphoproteomic, lipid, and metabolic findings from separate papers into one narrative; this integration has not itself been tested and may not hold up once examined directly.
- Ascorbate's "highly promising" framing reflects mechanistic plausibility (it is a known TET cofactor), not clinical efficacy data in HD — no trial evidence is cited here.

---

*Disclaimer: AI-generated educational content. Not medical or clinical advice.*
*Model: Gemma 4 local inference. Data: PubMed (last 24 months).*