# Experiment #6: June 2026 Fresh Papers Analysis

**Date:** June 27, 2026
**Model:** gemma4:latest (local Ollama)
**Papers analyzed:** 28 (8 full text, 20 abstract)
**Total characters read:** 713,607

## Overview

Analyzed 28 HD papers published in the last 30 days (as of June 27, 2026), 
building on Experiment #5 findings (copper homeostasis, RNA splicing modulators, gut-brain axis, two-track pathology).

## Field Momentum (Mid-2026)

HD research momentum has shifted from purely focusing on the polyQ expansion itself to understanding the *consequences* of the misfolded protein. The field is rapidly maturing into mechanistic biology, with strong emphasis placed on quantitative biophysics (membrane binding), specific molecular failure points (DUBs, DNA repair machinery), and multi-system interactions (gut-brain axis). By mid-2026, the focus is moving away from general 'clearing' strategies toward highly targeted interventions that restore cellular homeostasis—specifically lipid balance, proteostasis, and genomic stability. The combination of advanced iPSC/minipig models with high-resolution biophysical assays suggests a move towards precision medicine approaches.

## Top Findings

1. The role of lipid composition in regulating mutant huntingtin (mHTT) dimerization and its association with neuronal membranes is a highly quantitative and validated mechanism, suggesting membrane integrity/lipid metabolism as a primary therapeutic axis.
2. Proteostasis failure involving specific deubiquitinating enzymes (DUBs), notably UCHL3, has been identified as a novel negative regulator of neuronal health, providing a clear molecular target for intervention.
3. The involvement of DNA repair pathways and epigenetic dysregulation is expanding beyond simple transcriptional changes; specific targets like Msh3 (mismatch repair) and TET1 are implicated in mHTT-driven pathology, suggesting chromatin remodeling agents may be effective.

## Validated from Experiment #5

- ✓ Extracellular HTT / matrix biology: Strongly validated by multiple papers (e.g., [42361862]), confirming mHTT pathology extends beyond the nucleus/cytoplasm.
- ✓ Gut-brain axis: Confirmed with studies investigating gut-injected AAV and protein propagation ([42031349]).
- ✓ Membrane biology: The importance of membrane association is highly validated, moving from general observation to quantitative biophysical characterization (lipid dependence, N-terminal domains).

## New Signals (First Seen in Experiment #6)

- Specific DUB regulation of proteostasis (UCHL3): Identifying specific enzymes whose failure contributes to toxicity.
- Mitochondrial/Energy Failure: While cuproptosis was a prior signal, the focus is now broadening to include general metabolic and energy pathway failures linked to protein aggregation.
- Chromatin Remodeling & DNA Repair Specificity: Moving beyond global transcriptional changes to pinpoint specific repair proteins (Msh3) and epigenetic enzymes (TET1) disrupted by mHTT.

## Updated Target Rankings

| Target | Mentions | Trend | Why |
|--------|----------|-------|-----|
| Mutant Huntingtin (mhtt) | 10 | stable | Remains the central focus; research is refining *how* it cau |
| Cell Membranes / Lipids | 3 | up | Multiple papers provide quantitative biophysical evidence li |
| Proteostasis Machinery / DUBs | 2 | up | The identification of UCHL3 as a specific negative regulator |
| DNA Repair / Chromatin Remodelers (Msh3, TET1) | 2 | up | Specific molecular pathways are being implicated in the path |
| Striatal Neurons (SPNs) | 3 | stable | Remains the primary affected cell type, but research is now  |

## Top Drug Candidates

| Drug | Target | Stage | Confidence | Rationale |
|------|--------|-------|------------|-----------|
| anle138b | Oligomer/Pathology | preclinical | 90/100 | Demonstrated ability to ameliorate multiple pathological phe |
| Tcid (UCHL3 inhibitor) | UCHL3 | concept | 75/100 | Repurposing a known enzyme modulator to target the specific  |
| Small molecules stabilizing chromatin/Baf activators | Chromatin Remodeling Complex Function | concept | 70/100 | Addresses the core mechanism of mHTT disrupting epigenetic m |

## Repurposing Opportunities

**Small molecules stabilizing NS structure/Baf activators** (General Chromatin Biology): Restoring the function of chromatin remodeling complexes disrupted by mHTT, thereby mitigating transcriptional dysregulation (e.g., TET1 disruption). — *Evidence: Directly addresses the observed failure in epigenetic maintenance pathways.*

**Lipid Modulators / Cholesterol Regulators** (Metabolic Disorders): Counteracting mHTT's pathological membrane association by stabilizing or altering neuronal plasma lipid composition (POPC, POPE). — *Evidence: Quantitative biophysical studies show that lipid composition dictates the early steps of Httex1(23Q) membrane binding.*

**Msh3/Mismatch Repair Enhancers** (Genetic Syndromes (e.g., Lynch Syndrome)): Somatic CRISPR editing of Msh3 successfully mitigates HD pathology, suggesting that enhancing the function of mismatch repair proteins is protective. — *Evidence: Direct evidence from mouse models showing rescue upon Msh3 restoration.*

## Novel Hypotheses

- **[95/100]** mHTT toxicity is primarily mediated by its ability to hijack and disrupt the lipid rafts of neuronal membranes, leading to localized failure in synaptic function. *(Basis: Multiple quantitative studies linking mHTT binding affinity directly to specific membrane lipids (POPC/POPE) and demonstrating that this interaction is critical for pathology.)*
- **[90/100]** The loss of proteostasis control via DUBs like UCHL3 precedes the major neuronal decline, making DUB inhibition a superior early intervention target. *(Basis: UCHL3 is identified as a novel negative regulator; targeting this specific failure point offers a more precise therapeutic window than general proteasome inhibition.)*
- **[85/100]** The gut-brain axis pathology involves mHTT acting as an epigenetic disruptor in peripheral immune cells, which then propagates systemic inflammation (NLRP3) that exacerbates central nervous system damage. *(Basis: Combines the established Gut-Brain Axis signal with the emerging understanding of inflammatory pathways and protein propagation.)*

## Research Gaps

- Translational link between *in vitro* biophysical membrane data (lipids) and *in vivo* therapeutic intervention efficacy.
- The precise mechanism by which mHTT disrupts DNA repair machinery—is it direct binding, or is it secondary to metabolic stress?
- Longitudinal assessment of the effectiveness of gut-derived therapies in preventing systemic inflammation before CNS symptoms manifest.

## Recommended: Experiment #7

Perform a combined lipidomics and proteomic analysis on iPSC-derived neurons (minipig/human) under conditions of induced mHTT aggregation. Specifically, map which membrane lipids are depleted or altered *before* the accumulation of aggregated proteins, and correlate these changes with the activity levels of key DUBs (e.g., UCHL3) to establish a definitive lipid-proteostasis failure cascade.

## Limitations

- This is an AI-driven synthesis across three prior experiments, not new experimental data — it identifies patterns an LLM found across published abstracts/full text, not findings independently verified by domain experts.
- The novel hypotheses above (lipid rafts, DUB timing, gut-immune epigenetics) are speculative connections drawn by the model between separate literatures; none has been tested together in a single HD model.
- Scores (0-100) reflect the model's confidence in a hypothesis's literature support, not a validated probability of therapeutic success.

---

*Disclaimer: This analysis is generated by AI for educational purposes. It is not medical advice, and nothing here should be treated as validated or clinically actionable. All findings should be verified against primary literature and reviewed by domain experts.*

*Data: PubMed (last 30 days), ClinicalTrials.gov, HDBuzz. Model: Gemma 4 (local inference).*