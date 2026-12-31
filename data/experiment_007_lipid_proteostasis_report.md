# Experiment #7: Lipid-Proteostasis Cascade in HD

**Date:** June 27, 2026
**Model:** gemma4:latest
**Papers analyzed:** 30 (15 full text, 15 abstract)
**Research question:** Does lipid raft disruption precede and drive proteostasis failure in HD?

## Recorded Outcome

**Model's proposal: lipid first** (the model's own stated confidence: 85/100, not a measured probability)

What this run produced is a language model's reading of a paper corpus, not an experimental result. Nothing in the method could demonstrate what comes first or what causes what: a literature synthesis cannot establish timing or causal direction. The ordering below is the model's proposal, and it stays a research question.

The model proposed that mutant huntingtin (mHTT) starts cellular dysfunction by disrupting lipid membrane organization, specifically lipid rafts and cholesterol catabolism, compromising organelles and signaling platforms, and that the failure in proteostasis, meaning protein aggregation and impaired clearance, follows from that primary lipid and metabolic stress.

**Intervention window the model suggested:** Early (pre-aggregation, lipid raft stabilization). Whether such a window exists is exactly what this method cannot answer.

## What the Model Said

1. The model's central proposal: mHTT disrupting cellular membrane microdomains is the primary pathogenic event, giving a lipid to proteostasis failure cascade. Taken as a hypothesis it would reframe HD as a membrane organization disease, and it stays a hypothesis here.
2. The model read metabolic dysregulation, particularly cholesterol catabolism and mitochondrial stress such as cuproptosis, as an early, critical vulnerability. Calling it early is its inference from the papers, not a measurement of when it happens.
3. On that reading the model ranked targeting the initial lipid disruption as the highest-potential intervention point. That ranking rests on the proposed ordering, so it falls with it.
4. Where the model overreached: it answered a question about ordering with phrases like "strongly suggests" and "primary event" when its only input was 30 papers, 15 of them abstracts. Asked which comes first, the honest answer from this method is that it cannot tell.

## Top Intervention Targets

| Target | Stage | Rationale | Drug Candidates |
|--------|-------|-----------|-----------------|
| mHTT-mediated Lipid Raft Disruption | early | Targeting the initial molecular event (lipid disruption) is  | Cholesterol catabolism enhancers (e.g., CYP46A1 activators), Lipid raft stabilizers, mHTT-binding lipid mimetics |
| Mitochondrial/Cuproptosis Pathway | early|mid | Copper dyshomeostasis and subsequent mitochondrial failure a | Copper chelators, Mitochondrial antioxidants |
| Proteasomal/Autophagic Clearance Machinery (e.g., UCHL3) | mid | While downstream, enhancing clearance mechanisms remains cru | Proteasome enhancers, Autophagy inducers (e.g., UCHL3 modulators) |

## anle138b Assessment

Positive/High Priority. Given the model's proposed 'lipid first' ordering, anle138b's ability to modulate lipid metabolism or stabilize membrane microdomains (if applicable) would be highly valuable. Its efficacy should be tested in models where primary lipid stress is induced.

## UCHL3 Inhibition Assessment

Secondary Importance/Supportive Role. UCHL3 inhibition remains a critical supportive strategy for mitigating the *consequences* of mHTT toxicity (i.e., clearing aggregates). However, on the model's own reading it does not address what it proposed as the root cause (lipid disruption, never shown to be the root cause) and should be paired with early-stage lipid interventions.

## Novel Hypotheses

The scores below are the model's self-reported confidence on its own scale. They are not calibrated probabilities and were not checked against any outside standard.

- **[92/100]** mHTT disrupts specific lipid rafts, leading to impaired localization of key proteostasis enzymes (e.g., HSP70/HSP110), thereby causing secondary aggregation failure. *(Test: Co-localization studies using super-resolution microscopy in HD models: Track the spatial relationship between mHTT aggregates, specific lipid raft markers (e.g., GM1), and proteostasis machinery components (HSP70) following acute lipid perturbation.)*
- **[85/100]** The failure of cholesterol catabolism exacerbates mitochondrial dysfunction by altering membrane potential gradients necessary for copper handling. *(Test: Ex vivo Seahorse analysis: Measure oxygen consumption rate (OCR) and extracellular acidification rate (ECAR) in HD patient iPSC-derived neurons after simultaneous inhibition of CYP46A1 and a mitochondrial complex component.)*

## What Was Planned Next, on June 27, 2026

The plan recorded on the day of this run was: focus on the intersection of lipid rafts, copper handling, and proteostasis. Specifically: Test if restoring cholesterol catabolism (CYP46A1 activation) rescues mHTT-induced accumulation of copper/mitochondrial stress markers in a manner that preserves key proteostasis enzyme localization within defined membrane domains.

**What actually ran next:** Experiment #8 on June 29, 2026 (data/experiment_008_epigenetic_tet1_report.md) took up TET1 and epigenetic regulation instead. The CYP46A1 and copper plan was not run as described.

## Limitations

- Model confidence scores are not calibrated probabilities or independent verification.
- A literature synthesis cannot establish the timing or causal direction of these mechanisms.
- Proposed intervention targets require experimental testing; not medical advice.

---

*Disclaimer: AI-generated educational content. Not clinical advice.*
*Model: Gemma 4 local inference. Data: PubMed (last 12 months).*

## Limitations

- AI-assisted literature triage; hypotheses and scores are computational and unvalidated.
- Findings rely on available PubMed abstracts/papers at run time and have not been reviewed by HD clinicians or tested in wet-lab or clinical studies.
- Educational research record only, not medical advice.
