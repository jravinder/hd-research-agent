# Experiment #112 — Pan-HTT CRISPR Nuclease: Non-Allele-Selective Genome Editing in HD

**Date:** 2026-08-09  
**Hypothesis:** h178  
**Target:** HTT exon 1, pan-allelic (both mutant and wild-type alleles)  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

Tan et al. (Molecular Therapy, April 2026; originally posted to bioRxiv 2025.12.20.695720) screened 101 Cas9:sgRNA combinations targeting HTT exon 1 and identified a lead nuclease, tested as both SaCas9 and SpCas9-NG variants (plus SaCas9-KKH and SpCas9-NG PAM-flexible engineered variants), that when delivered intrastriatally via AAV to R6/2 and YAC128 mice produced frameshift-inducing indels lowering mutant HTT mRNA and protein by approximately 55-80%. Treated mice showed improved motor coordination and locomotor activity, decreased anxiety-like behavior, reduced clasping and weight loss, limited striatal atrophy, and fewer mHTT-immunoreactive intranuclear inclusions.

**Why this differs from mechanisms already tracked:** h086 already tracks CRISPR-Cas9 strategies for HD, including an allele-selective knockout approach (SNP-targeting guide RNAs that spare the wild-type allele) and CAG-excision / CRISPRi silencing. h162 tracks base editors, which avoid double-strand breaks entirely. The Tan et al. nuclease is distinct from both: it deliberately edits HTT exon 1 in a pan-allelic manner, disrupting the wild-type allele alongside the mutant one, in exchange for genotype-agnostic reach (no patient SNP-typing required) — the CRISPR-nuclease analog of the tominersen (h032, non-selective) vs. WVE-003 (h084, allele-selective) ASO trade-off, but now with published in vivo efficacy and behavioral rescue data rather than a purely conceptual framing.

**Honest limitation:** this is an academic publication (University of Illinois Urbana-Champaign, Gaj lab) with no company, IND timeline, or clinical-development plan disclosed. No off-target genome-editing profiling (e.g. GUIDE-seq/CIRCLE-seq) was surfaced in the sources reviewed, and the consequences of permanently disrupting wild-type HTT in the adult human brain remain unknown. Scores below reflect that gap.

## Strategies Evaluated

### Strategy A: Pan-HTT CRISPR nuclease (Gaj Lab / Hayden collaboration, AAV-SaCas9/SpCas9-NG)
**Composite Score: 51.8/100**  
Evidence: 55 | Feasibility: 40 | Novelty: 60

**Rationale:** A lead nuclease selected from a 101-candidate Cas9:sgRNA screen against HTT exon 1, delivered by intrastriatal AAV, reduced mutant HTT mRNA/protein by 55-80% in both R6/2 and YAC128 mice with corresponding motor, anxiety, and striatal-atrophy rescue. It edits both alleles rather than SNP-selecting the mutant one.

**Mechanism:** AAV-delivered SaCas9/SpCas9-NG + sgRNA targeting HTT exon 1 -> NHEJ-mediated frameshift indels in both alleles -> ~55-80% reduction in total HTT mRNA and protein -> reduced mHTT aggregation and intranuclear inclusions, at the cost of also disrupting the wild-type allele

**Scoring breakdown:**
- +22: Published in vivo efficacy AND behavioral rescue data in two independent mouse models (R6/2, YAC128) — not a conceptual hypothesis or corporate announcement
- +15: Genotype-agnostic — no patient SNP-typing required, unlike allele-selective competitors (h084, h086 approach 1, h162)
- +18: Single-treatment durability advantage over repeat-dosed ASO/RNAi therapies
- -25: Non-allele-selective — permanently disrupts wild-type HTT too; long-term consequences of partial wild-type HTT loss in adult human brain are unknown
- -20: No off-target genome-editing profiling (e.g. GUIDE-seq/CIRCLE-seq) reported; NHEJ indels are irreversible, unlike base editing
- -15: Academic publication only — no company, IND timeline, or clinical-development plan disclosed

### Strategy C: ABE base editing, DSB-free (h162, comparator)
**Composite Score: 43.8/100**  
Evidence: 45 | Feasibility: 45 | Novelty: 40

**Rationale:** The DSB-free comparator already tracked in h162: precise single-nucleotide edits (CAG->CAA synonymous conversion, stop-codon installation, or SNP-guided allele targeting) avoid the genotoxic indel risk of Cas9 nucleases entirely.

**Mechanism:** AAV9-PHP.eB-delivered split-intein ABE8e -> single A->G/C->T base conversions without double-strand breaks -> allele-selective mHTT reduction or RAN-translation suppression, with a substantially cleaner off-target profile than nuclease-induced indels

**Scoring breakdown:**
- +20: No double-strand breaks -> no NHEJ-driven indels, translocations, or large deletions, the dominant safety concern for the pan-HTT nuclease
- +10: Uniquely addresses RAN translation toxicity (CAG->CAA route), a mechanism the pan-HTT nuclease does not touch
- -15: Precision editing is technically harder to scale to 55-80% functional knockdown than a nuclease simply disrupting the reading frame
- -10: Still requires SNP-guided targeting for allele selectivity in most strategies, sharing the ~50%-coverage limitation of Strategy B

### Strategy B: Allele-selective SNP-guided knockout (h086 approach 1, comparator)
**Composite Score: 33.8/100**  
Evidence: 35 | Feasibility: 35 | Novelty: 30

**Rationale:** The already-tracked allele-selective alternative: guide RNAs target HD-linked SNPs present only on the expanded allele, sparing wild-type HTT function. Included here as the direct comparator to quantify the trade-off pan-HTT editing makes.

**Mechanism:** SNP-targeting sgRNA + Cas9 -> selective indel formation only on the SNP-marked mutant allele -> mutant HTT knockout while wild-type HTT is preserved -> avoids loss-of-function risk, but restricted to the ~50% of patients who carry a targetable SNP

**Scoring breakdown:**
- +15: Preserves wild-type HTT function, avoiding the main safety concern of the pan-HTT approach
- -15: Restricted to patients carrying a targetable HD-linked SNP (~50% coverage), unlike pan-HTT's genotype-agnostic reach
- -10: Already conceptually tracked in h086 as approach 1, with less specific published in vivo efficacy data than the new pan-HTT study
- +5: Same AAV delivery and packaging constraints apply, so feasibility is comparable rather than superior

## Conclusions

**Best strategy: Pan-HTT CRISPR nuclease (Gaj Lab / Hayden collaboration, AAV-SaCas9/SpCas9-NG) (Score: 51.8/100)**

The pan-HTT nuclease leads on composite score because it is the only strategy of the three with published in vivo behavioral and histological rescue data in two independent HD mouse models, and because its genotype-agnostic reach is a genuine practical advantage over the SNP-dependent alternatives (Strategy B, and most of h162's approaches). That said, its non-allele-selective mechanism carries the highest theoretical safety liability of the three — losing one functional wild-type HTT allele permanently, with no off-target editing profile yet published.

Recommended next steps:
1. Watch for off-target genome-editing profiling (GUIDE-seq/CIRCLE-seq) data from the Gaj lab or follow-on studies
2. Track whether any biotech licenses or advances this academic program toward IND-enabling toxicology studies
3. Compare long-term (>6 month) wild-type-HTT-loss consequences in the R6/2 and YAC128 models as longer follow-up data emerges
4. Re-score against h086 and h162 once any of the three approaches reports human safety or efficacy data

**Honest assessment:** this hypothesis rests on a single peer-reviewed academic publication with strong mouse-model efficacy and behavioral data, but no company, clinical timeline, or off-target safety profiling. It is included because it is a mechanistically distinct, published, genotype-agnostic alternative to the allele-selective CRISPR and base-editing approaches already tracked — not because it is closer to the clinic than they are.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._