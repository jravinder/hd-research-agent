# Experiment #8: Epigenetic Dysregulation in HD, TET1, DNA Methylation, and PTM Targets

**Date:** June 29, 2026
**Model:** gemma4:latest
**Papers analyzed:** 34 (18 full text, 16 abstract)
**Research question:** Is TET1/DNA methylation dysregulation a pre-symptomatic HD driver, and can epigenetic and PTM-kinase interventions complement the lipid-first cascade?

## Recorded Outcome

**Model's proposal: TET1 suppression as an early contributing factor** (the model's own stated confidence: 85/100, not a measured probability)

This run is a language model's reading of a paper corpus, not an experimental result. It cannot establish that TET1 suppression comes before symptoms, or that it contributes to them.

The model placed TET1 suppression in parallel with the lipid raft disruption that Experiment 7 proposed as the first event. That Exp 7 ordering was never demonstrated, so this run inherits it as an assumption rather than a result. On the model's reading, loss of TET1-mediated DNA demethylation could impair expression of metabolic or chaperone genes needed for membrane integrity and protein folding, and so amplify the effects of lipid dysregulation. Every link in that chain is proposed, not observed.

**Pre-symptomatic window:** The model argued for a pre-symptomatic window, resting on one seed paper (PMID 42322611) that it read as showing TET1 decreasing before clinical signs. That paper is worth reading; this synthesis does not confirm the timing or that a usable window exists.

## What the Model Said

1. The model read epigenetic dysregulation (TET1 suppression) as an early molecular event preceding clinical HD symptoms, and treated that as opening a pre-symptomatic intervention window. The timing is its reading of one seed paper, not a result of this run.
2. It proposed that the lipid-proteostasis cascade and epigenetic failure are interconnected, sketching lipid stress to proteotoxic burden to impaired TET/DNA methylation to transcriptional dysregulation. The arrows are the model's suggestion; no step in them was measured, and the Exp 7 ordering they start from was itself only proposed.
3. It picked ascorbate as the most mechanistically plausible, low-risk candidate for restoring TET activity alongside the proposed lipid-first strategy. The reasoning is clean and it is still only reasoning: nothing here says that taking vitamin C changes anything in HD.

## Top Drug Candidates

| Drug | Target | Rationale | Confidence | Repurposing Path |
|------|--------|-----------|------------|------------------|
| Ascorbate | TET cofactor (Vitamin C) | Ascorbate is an essential co-factor for TET enzymes, promoti | 90/100 | Oral supplement (widely available) |
| Decitabine | DNA Methylation Machinery (DNMT inhibition) | As a DNA methyltransferase inhibitor (DNMTi), it can globall | 75/100 | Approved for myelodysplastic syndromes (MDS) |
| Lipid-modulating agents (e.g., specific cholesterol uptake inhibitors) | Membrane fluidity/Raft integrity | Addressing the trigger Exp 7's model proposed, which was never shown to be the trigger, is paramo | 95/100 | Varies (requires specific HD-relevant targeting) |

## Ascorbate Assessment

Highly promising. Given its role as a direct cofactor for TET enzymes and the strong pre-symptomatic evidence of TET1 decline, ascorbate represents a mechanistically sound, low-risk candidate to restore epigenetic homeostasis in HD.

## Decitabine Assessment

Cautionary. While effective at reducing methylation (as seen in AML studies [40361510]), its global nature and potential for off-target effects on the complex CNS epigenome make it a high-risk, high-reward candidate requiring highly localized delivery or combination therapy.

## PTM Integration

The phosphoproteomic findings (MXRA8) suggest that post-translational modifications are not merely consequences of proteostasis failure but may directly regulate chromatin accessibility. For example, phosphorylation events could modify the activity or localization of histone acetyltransferases/deacetylases, thereby linking metabolic stress (lipid dysregulation) to epigenetic silencing.

## Novel Hypotheses

The scores below are the model's self-reported confidence on its own scale. They are not calibrated probabilities and were not checked against any outside standard.

- **[90/100]** Lipid-induced membrane stress impairs mitochondrial function, leading to NAD+ depletion. This deficit compromises sirtuin activity (SIRT3), which in turn destabilizes TET1/DNA demethylation pathways. *(Test: Measure NAD+/NADH ratios and SIRT3 activity in HD patient-derived neurons following acute lipid raft disruption.)*
- **[85/100]** The accumulation of polyQ aggregates (HTT) directly sequesters or modifies key epigenetic enzymes (e.g., DNMTs, HDACs), leading to a secondary failure in DNA repair and chromatin remodeling. *(Test: Perform co-immunoprecipitation/mass spectrometry using HTT aggregates from HD patient tissue to identify sequestered epigenetic modifiers.)*

## What Was Planned Next, on June 29, 2026

The plan recorded on the day of this run was: investigate the synergistic effect of restoring lipid raft integrity (Exp 7) and providing TET1 cofactor support (Ascorbate). Specifically, treat HD models with a combination therapy targeting both membrane stability and DNA demethylation to assess rescue of proteostasis markers (e.g., reduced ubiquitinated aggregates, improved mitochondrial respiration).

**What actually ran next:** Experiment #9, also dated June 29, 2026 (data/experiment_009_gut_brain_axis_report.md), took up the gut-brain axis and striatal neuron excitability instead. The combination plan was not run, and it would need wet-lab work this project does not have.

## Limitations

- The synthesis does not establish pre-symptomatic causality or an effective intervention window.
- Model-generated candidate scores do not demonstrate clinical safety or efficacy.
- Cross-pathway connections require source review and experimental validation; not medical advice.

---

*Disclaimer: AI-generated educational content. Not clinical advice.*
*Model: Gemma 4 local inference. Data: PubMed (last 24 months).*

## Limitations

- AI-assisted literature triage; hypotheses and scores are computational and unvalidated.
- Findings rely on available PubMed abstracts/papers at run time and have not been reviewed by HD clinicians or tested in wet-lab or clinical studies.
- Educational research record only, not medical advice.
