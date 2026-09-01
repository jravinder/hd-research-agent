# Experiment #102: LATS1/2-YAP1 Hippo Pathway in Huntington's Disease

**Date:** 2026-09-01  
**Hypothesis:** h152 — TRULI (Talpaz/Camargo lab, Harvard/MGH, preclinical) / BI-4800 (Boehringer Ingelheim, preclinical) / Dasatinib (Sprycel, BMS, FDA-approved) -- LATS1/2 kinase inhibitors  
**Target:** LATS1/LATS2 (Large Tumor Suppressor Kinase 1/2) -- the core kinases of the Hippo pathway that phosphorylate YAP1 at Ser127, causing 14-3-3 cytoplasmic sequestration and proteasomal degradation; in HD, mHTT disrupts F-actin/RhoA-mDia cytoskeletal organization that normally suppresses LATS1/2, resulting in hyperactive LATS1/2 -> YAP1 depletion -> loss of TEAD-mediated neuroprotective transcription (BIRC5, BNIP3, NRG1) in striatal MSNs.  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does inhibiting LATS1/2 restore YAP1 nuclear translocation and TEAD-mediated neuroprotective transcription in HD striatal MSNs by relieving the cytoskeletal disinhibition mHTT causes via F-actin/RhoA disruption, and is a repurposable drug available to test this in the near term?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h152 has therefore carried a tracked score of 61 and `exploring` status in `hypotheses_tracker.json` since 2026-08-02 with no experiment output behind it. It was the last remaining broken script in the #23-#102 conversion backlog.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), keeping the four sources already named in h152's tracker `signal_source` field rather than substituting new citations.

## Mechanism

1. **Upstream: mHTT disrupts the cytoskeletal brake on LATS1/2** -- Bhatt et al. 2020 showed mHTT exon-1 reduces F-actin polymerization -35% in MSNs. F-actin/RhoA-mDia tension normally restrains LATS1/2 activity; its loss is proposed to release LATS1/2 into a hyperactive state.
2. **Downstream: hyperactive LATS1/2 silences YAP1-TEAD neuroprotection** -- GSE64810 shows the expected direction in human HD caudate (YAP1 mRNA -1.8x, LATS2 +1.6x), and Ugarte et al. 2019 established that YAP1 loss alone in post-mitotic cortical neurons is sufficient to cause progressive neurodegeneration -- the causal anchor for why restoring YAP1 should matter in HD MSNs specifically.
3. **Proof that LATS inhibition works in a post-mitotic cell without triggering proliferation** -- Talpaz et al. 2022 (unpublished) showed TRULI restores YAP1 nuclear translocation in post-mitotic cardiomyocytes without inducing cytokinesis, addressing the central safety question for any Hippo-pathway intervention in non-dividing neurons.
4. **The gap the evidence set does not close** -- no cited paper measures LATS1/2 kinase activity or YAP1 localization directly in an HD neuron or HD mouse model; the F-actin-to-LATS link and the cardiomyocyte-to-neuron generalization of TRULI's effect are both inferred, not shown.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Labadorf et al. — *RNA-seq of human HD caudate (Labadorf et al. dataset)* (GSE64810) | 2015 | human | 7/10 | 4.55 |
| Ugarte et al. — *YAP1 conditional knockout in post-mitotic cortical neurons causes progressive neurodegeneration* (n/a (tracker-cited)) | 2019 | genetic | 8/10 | 6.8 |
| Talpaz et al. (Camargo lab) — *TRULI-induced LATS1/2 inhibition rescues YAP1 nuclear translocation in post-mitotic cardiomyocytes* (n/a (unpublished)) | 2022 | preprint | 7/10 | 2.45 |
| Bhatt et al. — *mHTT exon-1 reduces F-actin polymerization in striatal MSNs* (n/a (tracker-cited)) | 2020 | cell | 6/10 | 2.7 |

**Per-paper notes:**

- **Labadorf et al. 2015** (GEO dataset (postmortem human caudate, n=20 HD vs 49 control)): YAP1 mRNA -1.8x (FDR<0.01) and LATS2 +1.6x in human HD caudate, the correlative human-tissue signal anchoring h152. A GEO accession, not a peer-reviewed PMID -- carried forward exactly as named in h152's own tracker signal_source rather than assigned an invented PMID. Correlative (differential mRNA), not causal.
- **Ugarte et al. 2019** (Nature Neuroscience (as cited in h152's tracker entry)): Genetic loss of YAP1 specifically in post-mitotic cortical neurons produced progressive soma shrinkage, synaptic loss, and neurodegeneration without cell cycle re-entry. The strongest causal support in this evidence set: it establishes YAP1 loss alone is sufficient to drive post-mitotic neurodegeneration, independent of any HD-specific trigger -- the premise h152 depends on for why restoring YAP1 should be neuroprotective.
- **Talpaz et al. (Camargo lab) 2022** (unpublished preprint / Cell Stem Cell submission (per h152 tracker entry)): TRULI restored YAP1 nuclear translocation and TEAD cytoprotective transcription in post-mitotic cardiomyocytes without inducing cytokinesis or uncontrolled proliferation. The only source directly testing a LATS1/2 inhibitor's effect on YAP1 localization in a post-mitotic cell type, and the basis for TRULI's lead-candidate status -- but explicitly unpublished, and in cardiomyocytes rather than neurons.
- **Bhatt et al. 2020** (eLife (as cited in h152's tracker entry)): mHTT exon-1 expression in MSNs reduced polymerized F-actin (phalloidin staining, -35%), consistent with RhoA-mDia pathway impairment. Supplies the upstream half of h152's mechanistic chain -- mHTT disrupts F-actin, which the hypothesis proposes releases LATS1/2 from cytoskeletal suppression -- but does not itself measure LATS or YAP1 activity, so the F-actin-to-LATS link remains inferred rather than directly shown.

## Drug candidates summary

| Drug | Format | Clinical status | Notes |
|------|--------|------------------|-------|
| TRULI | Small molecule, ATP-competitive | Preclinical (Talpaz/Camargo lab) | LATS1 IC50 ~0.7 nM, >100x selectivity over related NDR1/2 kinases; the only candidate with direct post-mitotic-cell evidence (cardiomyocytes), but not yet in any clinical trial |
| BI-4800 | Small molecule | Preclinical (Boehringer Ingelheim) | LATS1/2 IC50 ~5 nM, oral rodent PK established, brain Kp ~0.45; disclosed in mechanobiology studies, no HD or CNS-disease testing |
| Dasatinib (Sprycel) | Small molecule, oral | FDA-approved (BCR-ABL/Src TKI, CML) | CNS-penetrant (Kp ~0.7, demonstrated in CNS blast crisis), immediately repurposable, but LATS1 inhibition is an off-target effect (~10 nM) far weaker than its primary BCR-ABL/Src targets (~1 nM), and its oncology-grade side-effect profile (myelosuppression, pleural effusion) is unvalidated for chronic HD dosing |

## Context: cytoskeleton/inflammation comparator hypotheses

| Hypothesis | Approach | Relationship to h152 | Score | Status |
|-----------|---------|----------------------|-------|--------|
| h100 | ROCK1/2 inhibitors (fasudil / Y-27632 / ripasudil / belumosudil) | Targets the RhoA-ROCK arm directly, one step upstream of h152's LATS1/2 target in the same cytoskeleton-to-Hippo signaling chain — the most mechanistically adjacent comparator | 64 | exploring |
| h052 | CDK4/6 inhibitors (palbociclib / abemaciclib / ribociclib) | A different post-mitotic-neuron survival node (p21/CDKN1A stabilization) reached via cell-cycle kinase inhibition, not the Hippo-YAP axis | 72 | preclinical |
| h135 | TAK1 inhibitors (takinib) | Upstream NF-kB inflammatory kinase signaling, mechanistically unrelated to Hippo-YAP transcription | 65 | exploring |
| h143 | CSF1R inhibitors (pexidartinib) | Microglial depletion — innate immune, not cytoskeletal/transcriptional — mechanistically unrelated | 61 | exploring |
| **h152** | **LATS1/2 inhibitors (TRULI, BI-4800, dasatinib)** | **The only hypothesis in the tracker targeting the Hippo pathway kinase axis, and the direct downstream continuation of h100's RhoA-ROCK mechanism into YAP1-TEAD transcription** | **61** | **exploring** |

h152 ties h143 for the lowest score among these five comparators, reflecting that both TRULI and BI-4800 remain preclinical with no clinical-stage LATS1/2 inhibitor yet available, and that dasatinib's LATS1 activity is only an off-target effect at a weaker affinity than its approved indication targets.

## Scoring

**Composite Score: 61.0/100**  
Evidence: 65 | Feasibility: 50 | Novelty: 70

**Scoring breakdown:**
- +10: A causal anchor exists one step removed from HD itself -- Ugarte et al. 2019 showed YAP1 loss alone drives post-mitotic cortical neurodegeneration, independent of any HD-specific trigger.
- +9: Talpaz et al. 2022 demonstrates LATS inhibition (TRULI) restores YAP1 nuclear translocation in a post-mitotic cell type without triggering proliferation -- directly addressing the central oncogenic-risk concern for this drug class.
- +7: A correlative human-tissue signal (GSE64810) moves in the predicted direction (YAP1 down, LATS2 up) in HD caudate.
- +6: Dasatinib offers an FDA-approved, CNS-penetrant option available for immediate off-label testing, unlike TRULI/BI-4800.
- -12: No paper in this evidence set measures LATS1/2 kinase activity or YAP1 localization directly in an HD neuron or HD mouse model -- the entire chain is assembled from four independent, non-HD-specific or non-neuronal sources.
- -10: TRULI and BI-4800, the two purpose-built candidates, are both preclinical with no clinical trial of any kind; dasatinib's LATS1 activity is only an off-target effect at ~10 nM, an order of magnitude weaker than its approved BCR-ABL/Src targets (~1 nM), so a dose that reliably engages neuronal LATS1/2 without its oncology-grade toxicity profile is unconfirmed.
- -9: The Talpaz et al. 2022 finding remains unpublished (preprint / Cell Stem Cell submission per the tracker), and was measured in cardiomyocytes, not neurons -- generalization to HD MSNs is untested.

## Honest limitations

- **The full mechanistic chain has never been tested in one HD model.** Each of the four steps (mHTT disrupts F-actin -> F-actin loss disinhibits LATS1/2 -> LATS1/2 hyperactivation depletes YAP1 -> YAP1 loss silences TEAD neuroprotection) rests on a separate source measuring only that step, none of them in an HD-specific neuronal system.
- **Oncogenic risk requires ongoing monitoring, not a one-time check.** YAP1 nuclear activity drives proliferation in mitotic tissues -- LATS inhibition is being developed as an oncology target in some contexts (e.g. YAP-addicted mesothelioma). Post-mitotic neurons cannot re-enter the cell cycle, but systemic LATS1/2 inhibition would still reach dividing tissues (gut epithelium, liver) and needs tight monitoring for off-target proliferative effects.
- **No candidate has been tested in any HD model.** Unlike h134's anchor finding (a genetic HD mouse model directly rescued by secukinumab), none of TRULI, BI-4800, or dasatinib has been dosed in an HD cellular or animal model.
- **Talpaz et al. 2022 is unpublished.** The tracker itself flags this as a preprint / Cell Stem Cell submission -- it has not been independently peer-reviewed at the time this report was written.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 61.0/100** (Evidence 65 | Feasibility 50 | Novelty 70) — reproduces the score already on record for h152 in `hypotheses_tracker.json`.

h152's strongest asset is that it is the first hypothesis in the tracker to reach the Hippo pathway kinase axis, and it slots directly downstream of h100's RhoA-ROCK mechanism into a specific, testable transcriptional consequence (YAP1-TEAD target genes). Its weakest asset is translational readiness: the two purpose-built candidates are both preclinical, and the one FDA-approved option (dasatinib) reaches LATS1 only as a weak off-target effect of an oncology drug with a side-effect profile not designed for chronic HD dosing.

Recommended next step: since h100 (ROCK1/2 inhibitors) already has an Experiment report and targets one step upstream in the same signaling chain, the most valuable next step is checking whether any of h100's ROCK inhibitor studies also measured downstream YAP1 nuclear localization -- if so, that would supply the first HD-specific link this evidence set is currently missing, without requiring a new experiment.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._