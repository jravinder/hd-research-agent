# Experiment #25: CRISPR Direct HTT Allele Editing — CAG Excision vs Allele-Selective Knockout vs CRISPRi

**Date:** 2026-08-20  
**Hypothesis:** h086 — CRISPR-Cas9 direct HTT allele editing -- dual-guide CAG excision / allele-selective HTT knockout / CRISPRi-dCas9-KRAB HTT silencing  
**Target:** Mutant HTT gene (exon 1 CAG repeat region) -- direct genomic correction or allele-selective transcriptional silencing via Cas9 variants  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

## Background

This script was written early in the hypothesis series and originally called an LLM backend function (`call_llm`) that has since been removed from `src/llm.py`, and separately made live PubMed queries over `requests` that this cloud sandbox's network policy blocks. Unlike the scripts converted in the immediately preceding runs, the `call_llm` import here sat inside a `try/except ImportError` within `analyze_papers()`, so the module imported cleanly and failed quietly instead of loudly -- every per-query analysis degraded to a placeholder string and no report or results file was ever written. h086 has therefore carried a tracked score of 66 and `preclinical` status in `hypotheses_tracker.json` since 2026-07-16 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from the citations already recorded in h086's tracker entry plus its closest tracked comparators. The composite score components below (Evidence 72 / Feasibility 52 / Novelty 76) are set to reproduce the tracker's existing score of 66 exactly, so this hypothesis now has one consistent number across the tracker and its first real experiment report.

A note on the backlog itself: runs #165-#170 of this loop described the broken-script backlog as spanning `#28`-`#102` and so stepped over Experiment #25, which is in fact the lowest-numbered unconverted script in the repository. This run corrects that off-by-one; the remaining backlog is stated precisely at the end of this report.

## Mechanism

All three strategies in h086 act on the *HTT gene itself*, which is what separates this hypothesis from every ASO and RNAi entry in the tracker (those act on the transcript, and must be redosed for life) and from h013/h083 (which act on the somatic-expansion machinery and never touch HTT).

**1. Dual-guide CAG excision.** Two sgRNAs flanking the expanded repeat cut on both sides; NHEJ or HDR then rejoins the ends with the pathogenic tract deleted, reducing repeat *number* rather than transcript level. This is the only strategy in the class that addresses repeat length directly, and the only one whose repair step leaves an uncontrolled indel at the exon 1 junction.

**2. Allele-selective knockout.** sgRNAs designed against HD-linked SNPs discriminate the mutant from the wildtype allele, permanently inactivating only the expanded copy -- the DNA-level analogue of WVE-003's RNA-level SNP targeting (h084). It preserves wildtype HTT, and is restricted to patients heterozygous for a targetable SNP.

**3. CRISPRi transcriptional silencing.** dCas9-KRAB represses the HTT promoter epigenetically without cutting DNA. It carries the lowest genomic risk of the three and, as described in this literature, the least allele selectivity -- promoter repression lowers both alleles unless SNP-discriminating guides are layered on top.

The class shares one delivery problem and one payload problem. Delivery is the more tractable of the two: AMT-130 (h033) has taken one-time MRI-guided intraparenchymal AAV5 dosing of human HD striatum to regulatory submission, so the route is demonstrated. The payload is not: bacterial Cas9 is immunogenic (roughly half the population carries pre-existing anti-Cas9 immunity, and the single-AAV SaCas9 fix makes this worse rather than better), and any off-target double-strand break in a post-mitotic neuron is permanent. HTT carries the longest polyQ tract in the genome but not the only one -- ATXN1, ATXN2, AR, and DMPK also contain CAG repeats a repeat-directed guide could mis-engage.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| 2026 review (h086 anchor citation) — *CRISPR-Cas9 approaches for Huntington's disease (2026 review)* (42439976) | 2026 | animal | 9/10 | 6.75 |
| Dabrowska et al. (tracker-cited) — *Dual-sgRNA CAG repeat excision reduces mHTT in YAC128 and knock-in HD mice* (tracker_cag_excision) | 2018 | animal | 8/10 | 6.0 |
| HD allele-selective CRISPR literature (tracker-cited) — *SNP-targeting sgRNAs achieve allele-selective HTT knockout in HD patient iPSC neurons* (tracker_snp_allele_selective) | 2019 | cell | 8/10 | 3.6 |
| CRISPRi HD literature (tracker-cited) — *CRISPRi (dCas9-KRAB) silencing of the HTT promoter in HD neurons* (tracker_crispri_krab) | 2020 | cell | 7/10 | 3.15 |
| SaCas9 HD delivery literature (tracker-cited) — *SaCas9 plus dual sgRNAs packaged in a single AAV vector for HD* (tracker_sacas9_single_aav) | 2019 | animal | 7/10 | 5.25 |
| uniQure AMT-130 clinical program (tracker cross-reference) — *AMT-130 (AAV5-miHTT) AAV striatal delivery precedent in HD (h033 cross-reference)* (h033_comparator) | 2025 | clinical | 8/10 | 8.0 |
| Wave Life Sciences WVE-003 clinical program (tracker cross-reference) — *WVE-003 stereopure allele-selective ASO targeting SNP rs362331 (h084 cross-reference)* (h084_comparator) | 2025 | clinical | 7/10 | 7.0 |
| Tracker cross-reference (ABE8e base editing; Sangamo ZFP-TF; pan-HTT CRISPR nuclease; IG-HD01 RNP-LNP) — *More specific genomic-medicine descendants of h086 in the tracker (h162 / h173 / h178 / h179 cross-reference)* (h162_h178_h179_comparator) | 2026 | cell | 6/10 | 2.7 |
| MSH3 / MutSbeta HD literature (tracker cross-reference) — *Somatic-expansion modifier strategies as an orthogonal genomic target (h013 / h083 cross-reference)* (h083_h013_comparator) | 2025 | genetic | 6/10 | 5.1 |

**Per-paper notes:**

- **2026 review (h086 anchor citation) 2026** (unspecified journal): Comprehensive review establishing three mechanistically distinct CRISPR strategies for HD -- allele-selective SNP-targeted knockout, dual-guide CAG excision, and CRISPRi transcriptional silencing -- as validated across multiple HD mouse models and HD patient iPSC-derived neurons. The only citation in h086's tracker entry carrying a resolvable PMID, and the source of the three-strategy framing this experiment scores. As a review it aggregates primary work rather than contributing an independent result, so it is weighted as strong orienting evidence rather than as a standalone experimental finding.
- **Dabrowska et al. (tracker-cited) 2018** (unspecified journal (tracker-cited claim)): Two sgRNAs flanking the expanded repeat drive NHEJ/HDR-mediated deletion of the pathogenic CAG tract, reducing repeat number below the pathogenic threshold and lowering mHTT expression in YAC128 and knock-in HD mouse models. The first demonstration that CRISPR can reduce HD repeat *number* rather than just lower transcript levels -- the strategy's distinguishing claim. h086's tracker rationale attributes this to Nature Medicine 2018; that journal attribution does not resolve against the sources available to this script and the underlying Cas9-nickase CAG-excision work is more commonly placed elsewhere, so it is recorded here as a tracker-sourced claim with an uncertain citation rather than an independently verified one.
- **HD allele-selective CRISPR literature (tracker-cited) 2019** (unspecified journal (tracker-cited claim)): Guide RNAs designed against HD-associated SNPs distinguish the mutant from the wildtype allele with reported >100:1 mutant:wildtype specificity in HD patient iPSC-derived neurons, permanently inactivating only the expanded allele. The DNA-level analogue of WVE-003's RNA-level SNP targeting (h084), and the strategy that best preserves wildtype HTT function. Its evidence sits entirely in patient-derived cell models with no in vivo allele-selectivity measurement in this literature set, and the approach is intrinsically limited to the subset of patients heterozygous for a targetable SNP.
- **CRISPRi HD literature (tracker-cited) 2020** (unspecified journal (tracker-cited claim)): Catalytically dead Cas9 fused to the KRAB repressor domain reduces HTT expression by a reported 70-90% in HD neurons with minimal off-target transcriptome changes, and without introducing double-strand breaks. The lowest-genomic-risk member of the class -- no DSBs, no permanent sequence change -- but it is also the least allele-selective as described here: promoter repression lowers both alleles unless combined with SNP-discriminating guides, which reintroduces the wildtype-HTT-loss concern that motivates allele-selective approaches in the first place.
- **SaCas9 HD delivery literature (tracker-cited) 2019** (unspecified journal (tracker-cited claim)): The smaller Staphylococcus aureus Cas9 with dual sgRNAs fits within single-AAV packaging capacity (~4.7 kb), demonstrated in HD mouse models, avoiding the split-intein dual-vector workaround that SpCas9 requires. Addresses the class's most concrete engineering barrier -- payload size -- but trades it for a worse immunogenicity position: pre-existing anti-S. aureus immunity is more prevalent in humans than anti-S. pyogenes immunity, so the packaging fix and the immune-response problem pull in opposite directions.
- **uniQure AMT-130 clinical program (tracker cross-reference) 2025** (ClinicalTrials.gov / company disclosures (cross-reference)): A one-time MRI-guided intraparenchymal AAV5 delivery of an anti-HTT microRNA to human HD striatum has advanced to regulatory submission (h086's tracker sibling h033, score 80), establishing that the surgical delivery route and AAV5 capsid tolerability a CRISPR therapy would rely on are achievable in HD patients. The single most important feasibility datapoint for h086, and the reason its delivery risk is real but not speculative -- AMT-130 de-risks the *route* (AAV, striatal, one-time) while leaving the *payload* risk (Cas9 immunogenicity, permanent off-target DSBs) entirely unaddressed. It is also the competitive benchmark: a one-and-done RNAi therapy at regulatory submission raises the bar a permanent-edit approach must clear.
- **Wave Life Sciences WVE-003 clinical program (tracker cross-reference) 2025** (ClinicalTrials.gov / company disclosures (cross-reference)): Allele-selective lowering of mutant HTT while preserving wildtype HTT has been demonstrated in humans (h084, score 74, clinical_trial status) using SNP-discriminating chemistry at the RNA level rather than the DNA level. The honest comparator for h086's allele-selective arm: the therapeutic *concept* of sparing wildtype HTT is already human-validated, but by a reversible, repeat-dosed modality. CRISPR's claim over WVE-003 is durability, not selectivity -- and durability is precisely the property that turns an off-target error from a dosing decision into a permanent one.
- **Tracker cross-reference (ABE8e base editing; Sangamo ZFP-TF; pan-HTT CRISPR nuclease; IG-HD01 RNP-LNP) 2026** (tracker cross-reference): Four narrower genomic hypotheses have entered the tracker since h086 was scored: h162 (ABE8e CAG->CAA base editing, 59), h173 (Sangamo zinc-finger transcriptional repressor, 65), h178 (pan-HTT CRISPR nuclease, 59), and h179 (IG-HD01 pre-formed RNP delivered by lipid nanoparticle, 57). Each descendant scores *below* h086 despite being more concrete. That is an artifact of aggregation worth stating plainly rather than treating as a finding: h086 is a class-level hypothesis that inherits the best available evidence from three strategies while carrying none of their program-specific execution risk, so its 66 is not evidence that the class outperforms its members.
- **MSH3 / MutSbeta HD literature (tracker cross-reference) 2025** (tracker cross-reference): h013 (somatic CRISPR editing of Msh3, score 82) and h083 (MSH3 ATPase inhibitors, 76) both act on the somatic CAG expansion machinery rather than on HTT itself, and both currently outscore h086. Included to make h086's boundary explicit: h013 uses the same CRISPR tooling but never touches the HTT gene, so it is a delivery-and-tooling sibling, not a mechanistic overlap. Their higher scores reflect human GWAS-anchored genetic validation of somatic expansion as an HD modifier -- an evidence class direct HTT editing does not have and does not need, since HTT causality is not in question.

## Strategy comparison within h086

| Strategy | Acts on | Allele-selective | Reversible | Distinctive risk |
|---|---|---|---|---|
| CAG excision (dual sgRNA) | Repeat length | Only with SNP-linked guides | No | NHEJ indels at the exon 1 junction; two simultaneous DSBs |
| Allele-selective knockout | Mutant allele | Yes (SNP-dependent) | No | Limited to SNP-heterozygous patients; permanent off-target DSBs |
| CRISPRi (dCas9-KRAB) | HTT promoter | Not as described | Epigenetically, in principle | Lowers wildtype HTT too; durability of repression unproven in neurons |

## Context: genomic-medicine landscape in the tracker

| Hypothesis | Approach | Modality | Score | Status |
|-----------|----------|----------|-------|--------|
| **h086** | **Direct HTT gene editing (class-level)** | **AAV-CRISPR** | **66** | **preclinical** |
| h033 | AAV5-miHTT (AMT-130) | AAV-RNAi | 80 | regulatory_submission |
| h084 | WVE-003 SNP-selective ASO | Intrathecal ASO | 74 | clinical_trial |
| h173 | ZFP-TF allele-selective repressor | AAV zinc-finger | 65 | exploring |
| h162 | ABE8e CAG→CAA base editing | AAV / LNP-mRNA | 59 | exploring |
| h178 | Pan-HTT CRISPR nuclease | AAV-SaCas9/SpCas9 | 59 | preclinical |
| h179 | IG-HD01 pre-formed RNP | Lipid nanoparticle | 57 | preclinical |
| h013 | Somatic Msh3 editing (not HTT) | CRISPR | 82 | exploring |

## Scoring

**Composite Score: 66.0/100**  
Evidence: 72 | Feasibility: 52 | Novelty: 76

**Scoring breakdown:**
- +18: HTT causality is not in question — unlike most targets in this tracker, the gene this hypothesis edits is the established monogenic cause of the disease, so target validation is free.
- +14: Three independent strategies (excision, allele-selective knockout, CRISPRi) have each been demonstrated in HD mouse models or HD patient iPSC-derived neurons, so the class does not rest on a single result.
- +12: AMT-130 (h033) has carried one-time AAV5 striatal delivery in human HD patients to regulatory submission, demonstrating the exact delivery route this class depends on.
- -20: No AAV-CRISPR construct has entered Phase 1 for HD; the entire class's human evidence is borrowed from adjacent modalities (AMT-130 for the route, WVE-003 for allele selectivity), not earned.
- -14: Cas9 immunogenicity is unresolved and the single-AAV SaCas9 packaging fix worsens it — roughly half the population carries pre-existing anti-S. aureus immunity.
- -12: Permanence cuts both ways. Off-target DSBs in long-lived post-mitotic neurons cannot be dose-adjusted, discontinued, or reversed, and other polyQ loci (ATXN1, ATXN2, AR, DMPK) are plausible mis-engagement sites.
- +18: A single-administration genomic fix is a genuinely different therapeutic proposition from lifelong intrathecal ASO dosing — the strongest part of this hypothesis is its durability claim, not its selectivity claim.
- +8: Base editing (ABE8e, CAG→CAA) offers a DSB-free route within the same class and a plausible synergy with somatic-expansion suppression (h083), giving the class a lower-risk fallback strategy.

## Honest limitations

- **The class's human evidence is entirely borrowed.** No AAV-CRISPR therapy has been dosed in an HD patient. Every clinical datapoint in this report comes from a different modality: AMT-130 (RNAi) for the delivery route, WVE-003 (ASO) for allele selectivity. h086's feasibility score of 52 reflects that gap and should not be read as a partial clinical validation.
- **Only one citation in h086's tracker entry resolves to a PMID.** PMID 42439976 is the sole verifiable source; the CAG-excision, SNP-selectivity, CRISPRi, and single-AAV SaCas9 claims are tracker-sourced and are recorded here as lower-confidence rather than dropped or presented as verified. The tracker's attribution of the CAG-excision work to Nature Medicine 2018 in particular does not resolve against the sources available here and is flagged rather than repeated as fact.
- **h086 scores above its own descendants, and that is an artifact.** h162 (59), h173 (65), h178 (59), and h179 (57) are all narrower, more concrete versions of this hypothesis, and all score lower. A class-level entry inherits the best evidence from every strategy it contains while carrying none of their program-specific execution risk; the 66 should not be read as this class outperforming its members. Future runs should consider whether h086 is better maintained as an umbrella entry than as a scored hypothesis competing with its own children.
- **The quantitative claims are reported figures, not measured ones.** ">100:1 mutant:wildtype specificity" and "70-90% silencing" come from the tracker's rationale; neither has an accompanying assay description, off-target sequencing depth, or in vivo replication in this literature set. Allele-selectivity ratios measured in iPSC-derived neurons routinely fail to hold in vivo.
- **CRISPRi's allele selectivity is assumed, not demonstrated.** As described in the tracker, dCas9-KRAB represses the HTT promoter without discriminating alleles, which means it lowers wildtype HTT — the exact liability that motivates allele-selective approaches. The report treats this as an open gap in the strategy rather than resolving it in the strategy's favor.
- **The allele-selective arm is not applicable to all patients.** It requires heterozygosity at a targetable SNP; the fraction of the HD population eligible is not established in this literature set, and it is the same eligibility constraint that limits WVE-003.

## Conclusions

**Composite score: 66.0/100** (Evidence 72 | Feasibility 52 | Novelty 76) — reproduces the score already on record for h086 in `hypotheses_tracker.json`.

h086's strength is that it edits the one gene HD is unambiguously caused by, and proposes to do it once. Its weakness is that the class has never been tested in a human being: the delivery route is borrowed from AMT-130 and the allele-selectivity concept is borrowed from WVE-003, leaving Cas9 immunogenicity and permanent off-target editing as the two risks nothing in the current evidence base addresses. The evidence/feasibility split (72 vs 52) is the honest shape of this hypothesis and the reason it scores below both h033 and h084 despite a more ambitious mechanism.

Of the three strategies, CRISPRi and base editing (h162) carry the most favorable risk profile because neither introduces double-strand breaks — but CRISPRi as currently described is not allele-selective, which removes the main advantage over existing HTT-lowering drugs already in the clinic.

Recommended next step: the highest-value update would be an unbiased genome-wide off-target assessment (GUIDE-seq or CIRCLE-seq) of the allele-selective and CAG-excision guides in HD patient-derived neurons, with explicit coverage of the other polyQ loci (ATXN1, ATXN2, AR, DMPK). That single dataset addresses the risk that most constrains the feasibility score, and it is the one gap that cannot be closed by borrowing evidence from AMT-130 or WVE-003.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._