# Experiment #7: Lipid-Proteostasis Cascade in HD

**Date:** June 27, 2026
**Model:** gemma4:latest
**Papers analyzed:** 30 (15 full text, 15 abstract)
**Research question:** Does lipid raft disruption precede and drive proteostasis failure in HD?

## Cascade Verdict

**Lipid First** (confidence: 85/100)

The evidence strongly suggests that mutant huntingtin (mHTT) initiates cellular dysfunction by disrupting fundamental lipid membrane organization, specifically targeting lipid rafts and cholesterol catabolism. This initial lipid disruption compromises the structural integrity of organelles and signaling platforms. The subsequent failure in proteostasis—manifested as protein aggregation and impaired clearance mechanisms—is viewed as a downstream consequence resulting from this primary metabolic/lipid stress.

**Intervention window:** Early (Pre-aggregation/Lipid Raft Stabilization)

## Top Findings

1. The primary pathogenic event is hypothesized to be the disruption of cellular membrane microdomains by mutant huntingtin (mHTT), establishing a lipid $\rightarrow$ proteostasis failure cascade.
2. Metabolic dysregulation, particularly involving cholesterol catabolism and mitochondrial stress (e.g., cuproptosis), represents an early, critical vulnerability point in HD pathogenesis.
3. The interplay between mHTT, lipids, and protein clearance is complex; targeting the initial lipid disruption offers the highest potential for therapeutic intervention.

## Top Intervention Targets

| Target | Stage | Rationale | Drug Candidates |
|--------|-------|-----------|-----------------|
| mHTT-mediated Lipid Raft Disruption | early | Targeting the initial molecular event (lipid disruption) is  | Cholesterol catabolism enhancers (e.g., CYP46A1 activators), Lipid raft stabilizers, mHTT-binding lipid mimetics |
| Mitochondrial/Cuproptosis Pathway | early|mid | Copper dyshomeostasis and subsequent mitochondrial failure a | Copper chelators, Mitochondrial antioxidants |
| Proteasomal/Autophagic Clearance Machinery (e.g., UCHL3) | mid | While downstream, enhancing clearance mechanisms remains cru | Proteasome enhancers, Autophagy inducers (e.g., UCHL3 modulators) |

## anle138b Assessment

Positive/High Priority. Given the 'lipid first' model, anle138b's ability to modulate lipid metabolism or stabilize membrane microdomains (if applicable) would be highly valuable. Its efficacy should be tested in models where primary lipid stress is induced.

## UCHL3 Inhibition Assessment

Secondary Importance/Supportive Role. UCHL3 inhibition remains a critical supportive strategy for mitigating the *consequences* of mHTT toxicity (i.e., clearing aggregates). However, it does not address the root cause (lipid disruption) and should be paired with early-stage lipid interventions.

## Novel Hypotheses

- **[92/100]** mHTT disrupts specific lipid rafts, leading to impaired localization of key proteostasis enzymes (e.g., HSP70/HSP110), thereby causing secondary aggregation failure. *(Test: Co-localization studies using super-resolution microscopy in HD models: Track the spatial relationship between mHTT aggregates, specific lipid raft markers (e.g., GM1), and proteostasis machinery components (HSP70) following acute lipid perturbation.)*
- **[85/100]** The failure of cholesterol catabolism exacerbates mitochondrial dysfunction by altering membrane potential gradients necessary for copper handling. *(Test: Ex vivo Seahorse analysis: Measure oxygen consumption rate (OCR) and extracellular acidification rate (ECAR) in HD patient iPSC-derived neurons after simultaneous inhibition of CYP46A1 and a mitochondrial complex component.)*

## Recommended: Experiment #8

Focus on the intersection of lipid rafts, copper handling, and proteostasis. Specifically: Test if restoring cholesterol catabolism (CYP46A1 activation) rescues mHTT-induced accumulation of copper/mitochondrial stress markers in a manner that preserves key proteostasis enzyme localization within defined membrane domains.

## Limitations

- The anle138b and UCHL3 "assessments" above are the model's qualitative reasoning about how existing drugs fit a hypothesized cascade — they are not results from dosing anle138b or inhibiting UCHL3 in a lipid-stress model.
- The proposed lipid-first ordering (lipid disruption before proteostasis/mitochondrial failure) is one plausible read of the literature, not an established causal sequence; the papers surveyed are largely correlational.
- Test proposals in the Novel Hypotheses section describe experiments that have not been run — they are suggestions for future wet-lab or computational work, not evidence.

---

*Disclaimer: AI-generated educational content. Not medical or clinical advice. Hypotheses are unvalidated and require expert review before any further use.*
*Model: Gemma 4 local inference. Data: PubMed (last 12 months).*