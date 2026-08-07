# Experiment #109 — Zinc Finger Transcription Factor (ZFP-TF) Allele-Selective HTT Repressor Gene Therapy

**Date:** 2026-08-07  
**Hypothesis:** h173  
**Target:** Expanded CAG repeat tract, exon 1 of mutant HTT  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

Sangamo Therapeutics engineered zinc finger protein transcription factors (ZFP-TFs) that bind preferentially to the expanded CAG repeat in mutant HTT and fuse to a KRAB (Kruppel-associated box) repressor domain, epigenetically silencing mutant HTT transcription while sparing the normal-length wild-type allele (Zeitler et al., Nature Medicine 2019, PMID 31263285).

**Why this differs from mechanisms already tracked:** unlike CRISPR-Cas9 editing (h086), ZFP-TFs do not cleave DNA — they act as reversible, dose-titratable transcriptional repressors. Unlike WVE-003 (h084), which requires heterozygosity at SNP rs362331 (~40-50% of HD patients), ZFP-TF allele selectivity is driven directly by CAG-repeat length, making it broadly applicable across the HD patient population regardless of SNP haplotype. Unlike ASOs (h014, h032, h056), a single AAV injection produced sustained mutant HTT lowering for 6-12+ months in preclinical models without repeat dosing.

## Strategies Evaluated

### Strategy A: AAV-delivered ZFP-TF (Sangamo) — durable single-injection repression
**Composite Score: 66.0/100**  
Evidence: 70 | Feasibility: 55 | Novelty: 72

**Rationale:** A single intrastriatal AAV injection delivers a zinc finger protein engineered to bind the expanded CAG repeat with higher affinity than the normal-length allele, fused to a KRAB repressor domain. In BACHD and zQ175 humanized HD mouse models this achieved allele-selective mutant HTT lowering (40-80%) sustained 6-12+ months from one dose, without detectable wild-type HTT repression or genome-wide off-target binding (PMID 31263285).

**Mechanism:** AAV2/1 intrastriatal injection → neuronal transduction → ZFP-TF expression → CAG-repeat-length-selective DNA binding → KRAB domain recruits heterochromatin machinery (SETDB1/HP1) → transcriptional silencing of mutant HTT allele only

**Scoring breakdown:**
- +25: Published allele-selective mHTT lowering in two HD mouse models with sustained durability (PMID 31263285)
- +18: Non-cleaving epigenetic mechanism avoids double-strand-break risk of CRISPR nuclease editing (h086)
- +15: Allele selectivity from CAG length, not SNP linkage — applicable to ~100% of HD patients vs ~40-50% for WVE-003 (h084)
- +12: Single-dose durability reduces redosing burden vs intrathecal ASOs (h014, h032, h056)
- -15: No public human clinical trial data as of this writing — program trails ASO and AAV-miHTT competitors in clinical stage
- -12: One-time neurosurgical AAV delivery carries the same procedural/immunogenicity risk profile as AMT-130 (h033)
- -8: Comprehensive human genome-wide off-target ChIP-seq/CUT&RUN data not yet published

### Strategy B: mRNA-LNP ZFP-TF — transient, non-integrating, redosable
**Composite Score: 56.3/100**  
Evidence: 42 | Feasibility: 58 | Novelty: 80

**Rationale:** Encoding the same ZFP-TF-KRAB repressor as mRNA delivered via lipid nanoparticle (LNP) trades durability for a fully reversible, redosable, non-integrating alternative — sidestepping AAV immunogenicity, permanent genome-resident transgene expression, and neurosurgical delivery. This mirrors the strategic logic of mRNA-LNP repurposing already explored for USP28 augmentation (hypothesis h109 in this tracker uses a comparable mRNA-LNP fallback delivery strategy).

**Mechanism:** IV or intrathecal LNP administration → mRNA uptake → transient ZFP-TF-KRAB translation (days) → transient CAG-repeat-selective transcriptional repression → repeat dosing sustains mHTT lowering without permanent genomic transgene

**Scoring breakdown:**
- +18: LNP-mRNA CNS delivery is clinically validated in other programs (rabies mRNA-LNP intrathecal trials)
- +15: Fully reversible — eliminates the permanent-transgene safety concern of AAV-ZFP-TF
- +12: Avoids AAV pre-existing immunity exclusion criteria that limit AMT-130/AB-1001 eligible populations
- -20: No published ZFP-TF mRNA-LNP CNS efficacy data in any model — extrapolated from AAV-ZFP-TF biology only
- -15: CNS LNP delivery efficiency for large mRNA payloads (ZFP-TF-KRAB fusion) is unproven at striatal MSN scale
- -10: Repeat dosing (likely needed every weeks-months) reintroduces the redosing burden ZFP-TF's durability was meant to avoid

### Strategy C: ZFP-TF + ASO bridging combination — acute knockdown while durable repression establishes
**Composite Score: 50.6/100**  
Evidence: 48 | Feasibility: 40 | Novelty: 68

**Rationale:** AAV-ZFP-TF transgene expression and full repressive effect take weeks to months to reach steady state after a single injection. Co-administering an ASO (tominersen, h032, or WVE-003, h084, in SNP-eligible patients) during this ramp-up window provides immediate mHTT lowering, then can be tapered once ZFP-TF-mediated repression is self-sustaining — combining the acute onset of ASOs with the long-term durability of gene therapy.

**Mechanism:** ASO co-administration → immediate RNase-H-mediated mHTT mRNA knockdown (weeks) concurrent with AAV-ZFP-TF transduction and repressor ramp-up (weeks-months) → ASO taper once ZFP-TF steady-state repression confirmed by CSF mHTT protein assay

**Scoring breakdown:**
- +16: Each individual component (ASO, ZFP-TF) has independent preclinical/clinical support
- +14: Bridging strategy addresses a genuine pharmacokinetic gap (AAV transgene ramp-up time) rather than a speculative synergy
- +10: CSF mHTT protein assay already validated as a trial endpoint from tominersen GENERATION HD program
- -22: No combination trial precedent for AAV gene therapy + ASO co-administration in any CNS indication — regulatory pathway is undefined
- -16: Two independent CNS-delivered biologics (intrathecal ASO + intrastriatal AAV) compounds cost, trial complexity, and adverse-event attribution difficulty
- -8: Simultaneous mHTT lowering from two mechanisms may make it impossible to isolate ZFP-TF's independent effect size in early trials

## Conclusions

**Best strategy: AAV-delivered ZFP-TF (Sangamo) — durable single-injection repression (Score: 66.0/100)**

AAV-delivered ZFP-TF is the most evidence-backed of the three strategies: it is the only one with published allele-selective mutant HTT lowering in two independent HD mouse models, and it solves a real limitation of SNP-dependent ASOs — applicability across the full patient population by targeting CAG-repeat length directly rather than a linked SNP.

Recommended next steps:
1. Track Sangamo's HD program IND-enabling status and any published human safety data
2. Request genome-wide off-target binding data (ChIP-seq/CUT&RUN) in human striatal organoids or iPSC-MSNs
3. Compare durability and cost-effectiveness against AMT-130 (h033) and AB-1001 (h028), the other AAV-delivered HD gene therapies already in this tracker
4. Model a bridging combination (Strategy C) only after AAV-ZFP-TF reaches human Phase 1 — currently too speculative for near-term prioritization

**Honest assessment:** this hypothesis is preclinical-stage and has not been validated in human trials. It is included because the mechanism (non-cleaving, CAG-length-selective, single-dose durable repression) is genuinely distinct from every gene-editing, ASO, and splice-modifier strategy already in this tracker, not because it is closer to the clinic than those programs.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._