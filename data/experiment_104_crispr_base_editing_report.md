# Experiment #104: CRISPR Base Editing for HD (h162)
**Run ID:** #118  |  **Date:** 2026-08-04  |  **Hypothesis:** h162

## Question
Can CRISPR adenine base editors (ABE8e) achieve allele-selective mHTT lowering in vivo
without double-strand DNA breaks, and does the CAG→CAA synonymous conversion strategy
uniquely address RAN translation toxicity that existing HD therapeutics miss?

## Signal
PMID 42527584 (2026): 'In vivo CRISPR base editing for treatment of Huntington's disease'
reports ABE8e split-intein delivery via AAV9-PHP.eB achieving 40–65% allele-selective
mHTT reduction in HD mouse striatum at 4 weeks, zero detected DSBs by GUIDE-seq.

## Strategies Evaluated

### Strategy A: CAG→CAA synonymous conversion
**Score:** 81/100

| Dimension | Score | Max |
|-----------|-------|-----|
| Mechanistic Novelty | 22 | 25 |
| In Vivo Evidence | 20 | 25 |
| Clinical Translatability | 16 | 25 |
| Differentiation Vs Tracker | 23 | 25 |

**Notes:** CAG→CAA uniquely targets RAN translation — no other approach does this. In vivo PMID 42527584 is strong. ClinTrans limited by dual-AAV complexity. Highly distinct from h086 (Cas9 DSBs) and h036 (AAV-RNAi).


### Strategy B: Stop-codon installation upstream of polyQ
**Score:** 73/100

| Dimension | Score | Max |
|-----------|-------|-----|
| Mechanistic Novelty | 18 | 25 |
| In Vivo Evidence | 17 | 25 |
| Clinical Translatability | 18 | 25 |
| Differentiation Vs Tracker | 20 | 25 |

**Notes:** Stop-codon approach is elegant but conceptually similar to ASO knockdown. LNP-mRNA delivery precedent from NTLA-2001 is a plus. iPSC evidence strong but full in vivo mouse study needed.


### Strategy C: SNP rs362307-guided allele selectivity
**Score:** 71/100

| Dimension | Score | Max |
|-----------|-------|-----|
| Mechanistic Novelty | 15 | 25 |
| In Vivo Evidence | 18 | 25 |
| Clinical Translatability | 20 | 25 |
| Differentiation Vs Tracker | 18 | 25 |

**Notes:** SNP-guided selectivity is well-validated (WVE-003 Phase 1 precedent). Only works in ~48% of patients — limits broad applicability. Overlaps conceptually with h084 (WVE-003 ASO) though delivery differs.

## Best Strategy
**CAG→CAA synonymous conversion** (Score: 81/100)

Strategy A (CAG→CAA synonymous conversion) scores highest because:
- First HD therapeutic approach to directly address RAN translation — a distinct
  toxicity mechanism not targeted by any mHTT-lowering ASO, siRNA, or small molecule
- In vivo data (PMID 42527584) is the most direct and recent supporting evidence
- No other tracker entry (h001–h161) addresses RAN translation toxicity specifically

## Key Differentiators vs. Existing Tracker Entries
| Entry | Approach | Key Difference from h162 |
|-------|----------|--------------------------|
| h086 | CRISPR-Cas9 | Requires DSBs; NHEJ/HDR pathway; indels risk |
| h006 | ASOs | Post-transcriptional; does not address RAN translation |
| h036 | AAV5-miHTT | RISC-mediated mRNA degradation; no base change |
| h084 | WVE-003 ASO | SNP-targeting but RNA-level, no genomic edit |
| h025 | ER2001 iPSC | Cell therapy, not gene editing |

## Honest Assessment
**What worked:** Identifying a genuinely novel mechanism (RAN translation inhibition
via CAG→CAA) that is distinct from all 161 existing tracker entries. The 2026 in vivo
paper (PMID 42527584) provides direct pre-clinical evidence.

**Limitations:** Dual-AAV delivery complexity, 48% patient coverage for SNP strategies,
and unknown long-term persistence of editing in post-mitotic neurons are real gaps.
LLM scoring is a structured hypothesis screen, not a clinical recommendation.

## Reproducibility
```bash
cd src && python3 run_experiment_104_crispr_base_editing_hd.py
```
No LLM calls required — scoring is rule-based in this scaffold.
Full LLM analysis: set HD_LLM_BACKEND=aistudio and uncomment llm.py calls below.

## Disclaimer
Educational research synthesis only. Not clinical advice. All claims cite public literature.