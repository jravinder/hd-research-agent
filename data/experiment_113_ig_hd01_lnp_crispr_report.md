# Experiment #113 — IG-HD01: Non-Viral LNP/RNP CRISPR Delivery for Allele-Selective HD Editing

**Date:** 2026-08-09  
**Hypothesis:** h179  
**Target:** Mutant HTT allele (SNP-marked), non-viral LNP/RNP-delivered excision  
**Status:** rule-based scoring (no Ollama in cloud environment)

## Background

Incisive Genetics presented IG-HD01 at the Huntington's Disease Clinical Research Congress (2025) and describes it on its public pipeline page as a first-in-class investigational therapeutic that combines a pre-formed CRISPR ribonucleoprotein (RNP) complex with a proprietary lipid nanoparticle (LNP) delivery platform, using the body's own cholesterol-uptake pathway for cellular entry, to achieve allele-selective excision of the CAG-expanded portion of mutant HTT while sparing the wild-type copy. Development is supported by a collaboration with the Huntington Study Group (HSG), with a clinical trial targeted for 2027.

**Why this differs from mechanisms already tracked:** h086 already tracks allele-selective HTT gene knockout using SNP-targeting guide RNAs, but frames it entirely around AAV delivery. IG-HD01 uses the identical allele-selective excision concept but replaces the viral vector with a transient, non-integrating LNP/RNP complex — a genuinely different delivery modality with a different risk/benefit profile: no viral genome persistence or packaging-size ceiling, but also no durable single-dose guarantee, since the RNP complex degrades within days. h178 tracks a pan-allelic (non-selective) AAV-delivered nuclease with published in vivo efficacy data — the opposite end of the allele-selectivity trade-off from IG-HD01, and on a different delivery platform besides.

**Honest limitation:** no published in vivo efficacy, biodistribution, or behavioral data for IG-HD01 was located in the sources reviewed — only company pipeline communications and conference presentation summaries. LNP/RNP delivery to deep CNS structures like the striatum is considerably less clinically validated than AAV-based CNS delivery. Scores below reflect that IG-HD01 is earlier-stage and less evidenced than the already-tracked, peer-reviewed h178 pan-HTT nuclease, despite its safer allele-selective and non-viral design.

## Strategies Evaluated

### Strategy C: Pan-HTT CRISPR nuclease, non-allele-selective (h178, comparator)
**Composite Score: 48.0/100**  
Evidence: 55 | Feasibility: 40 | Novelty: 45

**Rationale:** The already-tracked non-allele-selective comparator: edits both HTT alleles via AAV-delivered nuclease, trading loss of wild-type HTT function for genotype-agnostic reach and published in vivo efficacy and behavioral rescue data in two mouse models.

**Mechanism:** AAV-delivered SaCas9/SpCas9-NG + sgRNA targeting HTT exon 1 -> NHEJ-mediated frameshift indels in both alleles -> ~55-80% reduction in total HTT mRNA/protein, at the cost of also disrupting the wild-type allele

**Scoring breakdown:**
- +22: Published in vivo efficacy AND behavioral rescue data in two independent mouse models (R6/2, YAC128) — stronger evidence base than IG-HD01's preclinical-only public disclosures
- +15: Genotype-agnostic — no SNP-typing ceiling, unlike IG-HD01 and h086's ~50%-of-patients SNP-dependent reach
- -25: Non-allele-selective — permanently disrupts wild-type HTT too, a risk IG-HD01's allele-selective design specifically avoids

### Strategy A: IG-HD01 (Incisive Genetics, LNP/RNP-delivered allele-selective CRISPR excision)
**Composite Score: 43.0/100**  
Evidence: 35 | Feasibility: 45 | Novelty: 55

**Rationale:** A first-in-class program combining a pre-formed CRISPR RNP complex with LNP delivery (using the body's cholesterol-uptake pathway) to achieve allele-selective excision of the CAG-expanded HTT allele, sparing wild-type HTT. Backed by a Huntington Study Group collaboration, targeting a 2027 first-in-human trial.

**Mechanism:** LNP-packaged, pre-formed Cas9 RNP + SNP-targeting guide RNA -> transient cellular uptake via endogenous cholesterol pathway -> allele-selective excision of the CAG-expanded HTT copy -> mutant HTT knockout while wild-type HTT is preserved, with the RNP complex degrading within days rather than persisting like a viral vector

**Scoring breakdown:**
- +15: Named company, named clinical lead (Dr. Blair Leavitt), and a formal HSG clinical-trial-network collaboration — not a purely conceptual hypothesis
- +15: Allele-selective by design, avoiding the wild-type HTT loss risk that h178's pan-HTT nuclease accepts
- +15: Non-viral LNP/RNP delivery avoids AAV packaging-size limits, viral genome persistence, and anti-capsid neutralizing-antibody redosing barriers already flagged in h086
- -20: No published in vivo efficacy, biodistribution, or behavioral data located — company/conference communications only, not a peer-reviewed dataset
- -15: LNP/RNP delivery to deep CNS structures like the striatum is far less clinically validated than AAV serotype-based CNS delivery
- -10: Transient RNP exposure raises an open question of whether single dosing achieves sufficient striatal coverage before RNP degradation

### Strategy B: AAV-delivered allele-selective SNP-guided knockout (h086 approach 1, comparator)
**Composite Score: 36.2/100**  
Evidence: 40 | Feasibility: 40 | Novelty: 25

**Rationale:** The already-tracked AAV-delivered version of the same allele-selective excision concept — durable, single-dose viral delivery, but subject to AAV packaging-size constraints and neutralizing-antibody redosing limits.

**Mechanism:** AAV-delivered SNP-targeting Cas9 + sgRNA -> selective, durable indel formation only on the SNP-marked mutant allele -> lifelong mutant HTT knockout from a single viral dose, at the cost of AAV packaging limits and potential immune/redosing barriers

**Scoring breakdown:**
- +15: Durable single-dose editing from a well-validated CNS gene therapy delivery route (AAV)
- -15: SpCas9 + sgRNA often exceeds single-AAV packaging capacity, forcing split-intein or smaller Cas variant workarounds
- -10: Pre-existing or treatment-induced anti-AAV-capsid antibodies can block redosing
- +10: More clinically precedented CNS delivery track record than LNP/RNP for striatal targeting

## Conclusions

**Best strategy: Pan-HTT CRISPR nuclease, non-allele-selective (h178, comparator) (Score: 48.0/100)**

The pan-HTT nuclease (h178) still leads on composite score in this three-way comparison because it is the only one of the three with published in vivo efficacy and behavioral rescue data. IG-HD01 scores competitively on feasibility and novelty — its non-viral delivery and allele-selective design are genuine engineering advantages over both comparators — but its evidence base is currently limited to company and conference disclosures rather than a peer-reviewed dataset. This is an honest reflection of pipeline stage, not a judgment on the underlying science: IG-HD01 is a preclinical program with a 2027 first-in-human target, while h178 already has a published paper behind it.

Recommended next steps:
1. Watch for a peer-reviewed preclinical paper or preprint from Incisive Genetics disclosing in vivo efficacy, biodistribution, and off-target data
2. Track LNP/RNP CNS biodistribution data as a general readout for whether this delivery class can reach deep striatal targets as reliably as AAV
3. Re-score once IND-enabling toxicology or a filed IND is disclosed
4. Compare durability data (single dose vs. redosing needs) against h086's AAV-delivered version once both report human or long-term animal follow-up

**Honest assessment:** this hypothesis rests on company pipeline communications and a conference presentation, not a peer-reviewed publication — a materially weaker evidence tier than h178. It is included because non-viral LNP/RNP delivery for allele-selective CRISPR editing is a genuinely new delivery-platform angle not yet represented anywhere in the tracker, not because it is closer to the clinic than the alternatives.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._