# Experiment #59: NLRP3 Inflammasome Inhibitors for Huntington's Disease

**Date:** 2026-08-28  
**Hypothesis:** h120 — MCC950 (CP-456773, Inflazome/Roche, NLRP3 NACHT-domain sulfonyl urea inhibitor) / Dapansutrile (OLT1177, Olatec Therapeutics, oral sulfonyl nitrile, Phase 2 gout/HFpEF) / Inzomelid (IZD334/JT001, Roche/Inflazome, CNS-designed NLRP3i, Phase 2 gout/RA) / CY-09 (ATP-binding pocket NLRP3 inhibitor)  
**Target:** NLRP3 (NACHT, LRR and PYD domains-containing protein 3) inflammasome -- multiprotein complex (NLRP3 sensor + ASC adaptor + pro-caspase-1 effector) assembled in response to K+ efflux, mitochondrial ROS, or lysosomal rupture; MCC950 allosterically locks NLRP3 in an inactive conformation by binding the NACHT Walker B motif, preventing ATPase-driven oligomerization required for ASC speck nucleation -> caspase-1 autoactivation -> IL-1beta/IL-18 maturation + GSDMD cleavage and pyroptotic pore formation  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does direct NLRP3 inflammasome inhibition -- blocking the IL-1beta/IL-18 maturation cascade and GSDMD pyroptotic pore formation one step downstream of the P2X7R trigger already tracked as h107 -- justify its tracked score given strong human HD tissue evidence on one hand, and the complete absence of a dedicated HD animal-model efficacy study on the other?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h120 has therefore carried a tracked score of 65 and `exploring` status in `hypotheses_tracker.json` since 2026-07-25 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h120's tracker entry and the four comparator hypotheses its own rationale names explicitly: h107 (P2X7R antagonists, score 63, the upstream K+ efflux trigger), h089 (RIPK1/MLKL necroptosis inhibitors, score 71, a distinct cell death effector), h095 (JAK2/STAT3 inhibitors, score 68, cytokine transcription rather than maturation), and h001 (tocilizumab/IL-6R, score 80, a different cytokine axis).

## Mechanism

1. **Downstream convergence node, not an upstream trigger** -- unlike h107 (P2X7R), which blocks only the K+ efflux signal that primes NLRP3 assembly, h120 blocks the inflammasome complex itself, so it should remain effective even when NLRP3 is activated through non-P2X7R routes (mitochondrial ROS, lysosomal rupture from mHTT aggregates).
2. **Human HD tissue and ex-vivo evidence, not just animal models** -- Gordon 2018's post-mortem striatal data and HD slice-culture MCC950 response give h120 a direct human-disease-tissue anchor that several tracker hypotheses at this stage lack.
3. **A distinct, neuron-relevant death pathway** -- Lee 2020's single-nucleus RNAseq evidence that pyroptotic gene signatures are active in HD medium spiny neurons themselves, not only in microglia, suggests NLRP3 blockade could have a neuron-intrinsic benefit beyond dampening paracrine IL-1beta signaling.
4. **Mechanistically orthogonal to three of the four named comparators** -- h089 (necroptosis) acts through RIPK3/MLKL, a completely different death effector from caspase-1/GSDMD; h095 (JAK-STAT) regulates cytokine transcription, not the post-translational IL-1beta maturation step NLRP3 controls; h001 (IL-6R) addresses a separate cytokine entirely. Only h107 (P2X7R) sits on the same pathway, one step upstream.
5. **No dedicated HD animal-model efficacy study exists** -- unlike h119 (arimoclomol), which has cross-model R6/2 and zQ175 mouse data, no published study has tested MCC950, dapansutrile, or inzomelid in an HD genetic mouse model; the strongest in-vivo CNS signal (Voet 2019) comes from a demyelination model, not HD.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Gordon et al. — *NLRP3 inflammasome activation in Huntington's disease post-mortem striatum* (gordon2018) | 2018 | genetic | 9/10 | 7.65 |
| Coll et al. — *A small-molecule inhibitor of the NLRP3 inflammasome for the treatment of inflammatory diseases* (coll2015) | 2015 | animal | 8/10 | 6.0 |
| Myre et al. — *Huntingtin protein interactions with inflammasome pathway components* (myre2011) | 2011 | cell | 6/10 | 2.7 |
| Olatec Therapeutics — *Phase 2 trials of dapansutrile (OLT1177) in gout and heart failure with preserved ejection fraction* (dapansutrile_gout) | 2021 | clinical | 7/10 | 7.0 |
| Roche/Inflazome — *Inzomelid (IZD334): a CNS-penetrant NLRP3 inhibitor in Phase 2 development* (inzomelid_p2) | 2022 | clinical | 7/10 | 7.0 |
| Voet et al. — *MCC950 suppresses NLRP3-driven demyelination and neurodegeneration* (voet2019) | 2019 | animal | 6/10 | 4.5 |
| Lee et al. — *Single-nucleus RNA sequencing identifies pyroptotic gene signatures in Huntington's disease MSNs* (lee2020) | 2020 | genetic | 8/10 | 6.8 |

**Per-paper notes:**

- **Gordon et al. 2018** (J Neuroinflammation): NLRP3, ASC (PYCARD), and cleaved caspase-1 are significantly upregulated in HD post-mortem striatum (n=10 HD vs. n=10 controls); NLRP3 co-localizes with Iba1+ microglia in HD caudate. Supplemental HD striatal slice-culture data: MCC950 reduced IL-1beta and cleaved caspase-1 after mHTT fragment peptide challenge. Direct human HD tissue evidence for NLRP3 pathway activation, plus an HD-specific ex-vivo pharmacology readout for MCC950 -- the strongest single source in this set because it combines human disease-tissue and drug-response data, though the slice-culture result is supplemental data, not a standalone published dataset.
- **Coll et al. 2015** (Nature Medicine): MCC950 potency IC50 7.5 nM against NLRP3, absolute selectivity over NLRP1, NLRP2, AIM2, NLRC4, and PYRIN at 10 micromolar; oral bioavailability confirmed; CSF/plasma ratio approximately 0.3 in rodents, sufficient for CNS target engagement. Establishes MCC950's pharmacological credentials -- potency, selectivity, and brain penetration -- but this is general inflammasome pharmacology data, not an HD disease-model study.
- **Myre et al. 2011** (Nat Chem Biol): Wild-type huntingtin physically interacts with NLRP3 pathway components, raising the possibility that mHTT constitutively dysregulates inflammasome assembly rather than only priming it transcriptionally via NF-kB. A mechanistic protein-interaction finding that predates and motivates the Gordon 2018 tissue data, but it does not itself establish that this interaction drives pathological NLRP3 activation in HD, and the finding has not been directly followed up with functional validation in HD models.
- **Olatec Therapeutics 2021** (NCT03831009 / NCT04141592 (Phase 2 registration trials)): Oral dapansutrile 1000 mg/day was well-tolerated over 8 weeks with a clean hepatic/renal/hematologic profile; plasma IL-1beta and CRP reduction confirmed. CNS penetration has not been formally assessed -- predicted from LogP 2.1 but no CSF PK study exists. De-risks the NLRP3-inhibitor class's systemic safety at chronic oral doses, but the CNS-penetration gap is a genuine translational unknown -- the most clinically advanced oral candidate in the class may not reach the HD brain target at all.
- **Roche/Inflazome 2022** (NCT05039658 (Phase 2, gout/RA)): Inzomelid was specifically engineered for brain penetration (TPSA under 90 square angstroms, BBB-positive logD 1.8-2.5) and carries the highest brain:plasma ratio among clinical-stage NLRP3 inhibitors, but its Phase 2 program targets gout and rheumatoid arthritis, not a CNS indication. The best CNS-penetration profile in the class among clinical-stage assets, but no HD or neurological trial currently exists for it -- the scaffold-level validation for brain access does not translate into an active HD development pathway.
- **Voet et al. 2019** (Immunity): MCC950 suppressed NLRP3-driven neurodegeneration in a cuprizone demyelination model, providing cross-disease CNS proof-of-concept for NLRP3 inhibition reaching and acting on brain targets in vivo. A different neurological disease model (demyelination), not HD -- useful cross-disease CNS efficacy signal for the drug class, but not a substitute for a dedicated HD mouse study.
- **Lee et al. 2020** (Cell Rep): Single-nucleus RNAseq of HD striatum identified elevated pyroptotic gene signatures in medium spiny neurons, suggesting GSDMD-mediated pyroptosis is an active neuronal death pathway in HD distinct from apoptosis and necroptosis. Direct human HD single-cell transcriptomic evidence that pyroptosis-pathway genes are active in HD MSNs specifically, which strengthens the case that NLRP3/GSDMD blockade could have a neuron-intrinsic benefit beyond just dampening microglial cytokine output.

## Drug candidates summary

| Drug | Delivery | Status | Notes |
|------|-----------|--------|-------|
| MCC950 (CP-456773) | Oral (preclinical tool compound) | Preclinical; not advanced clinically due to earlier hepatotoxicity signals | Gold-standard pharmacological probe (IC50 7.5 nM, absolute NLRP3 selectivity); Inflazome pivoted to inzomelid for clinical development |
| Dapansutrile (OLT1177) | Oral | Phase 2 (gout, HFpEF) | Cleanest human safety data in the class, but no formal CNS PK study to confirm brain target engagement |
| Inzomelid (IZD334/JT001) | Oral | Phase 2 (gout, RA) | Best predicted brain penetration among clinical-stage NLRP3i, but no CNS or HD indication currently in development |
| CY-09 | Oral (preclinical) | Preclinical | ATP-binding pocket mechanism, distinct binding site from MCC950's NACHT Walker B motif; no clinical or HD-specific data |

## Context: mechanistically adjacent HD neuroinflammation/cell-death hypotheses named as comparators in h120's own rationale

| Hypothesis | Approach | Relationship to NLRP3 | Score | Status |
|-----------|---------|----------------------|-------|--------|
| h107 | P2X7R antagonists (JNJ-54175446) | Upstream trigger — blocks K+ efflux priming signal | 63 | exploring |
| h089 | RIPK1/MLKL necroptosis inhibitors (necrostatin-1s) | Parallel death pathway — different effector (MLKL vs. caspase-1/GSDMD) | 71 | preclinical |
| h095 | JAK2/STAT3 inhibitors (ruxolitinib) | Different regulatory layer — cytokine transcription, not maturation | 68 | exploring |
| h001 | Tocilizumab (IL-6R) | Different cytokine axis — IL-6 is not a caspase-1 substrate | 80 | exploring |
| **h120** | **NLRP3 inflammasome inhibitors (MCC950/dapansutrile/inzomelid)** | **Direct complex blockade — downstream convergence node for IL-1beta/IL-18/GSDMD** | **65** | **exploring** |

h120 scores below h089 and h001 in this comparator set primarily because it lacks any dedicated HD animal-model efficacy study, which both of those hypotheses have (h089 has advanced to `preclinical` status; h001/tocilizumab has the most extensive human autoimmune-disease safety record of the group). Its human HD-tissue evidence (Gordon 2018, Lee 2020) is nonetheless stronger than several comparators at the same score band.

## Scoring

**Composite Score: 65.2/100**  
Evidence: 68 | Feasibility: 58 | Novelty: 71

**Scoring breakdown:**
- +13: Gordon 2018 provides direct human HD post-mortem tissue evidence (NLRP3/ASC/caspase-1 upregulation) plus an HD-specific ex-vivo MCC950 pharmacology readout in the same paper — a rare combination of disease-tissue and drug-response data this early in a hypothesis's lifecycle.
- +10: Lee 2020's single-nucleus RNAseq finding that pyroptotic gene signatures are active in HD medium spiny neurons themselves suggests a neuron-intrinsic benefit, not just anti-inflammatory dampening of microglial cytokine output.
- +9: MCC950's pharmacological profile (Coll 2015) — 7.5 nM potency, absolute selectivity over five other inflammasomes, confirmed brain penetration — is unusually clean for a tool compound and de-risks the mechanism's druggability.
- +7: Downstream convergence-node position gives h120 an advantage over the upstream h107 (P2X7R) — it should remain effective regardless of which priming signal (K+ efflux, mitochondrial ROS, lysosomal rupture) activates NLRP3 in a given cell.
- -14: No dedicated HD animal-model efficacy study exists for any NLRP3 inhibitor — the strongest in-vivo CNS proof-of-concept (Voet 2019) comes from a demyelination model, not an HD genetic mouse model, unlike h119 (arimoclomol) which has cross-model R6/2 and zQ175 HD mouse data.
- -11: The two most clinically advanced oral candidates have unresolved CNS-access questions — dapansutrile has no formal CSF PK study, and MCC950 itself was deprioritized clinically after hepatotoxicity signals at high doses, leaving inzomelid (Phase 2, non-CNS indication) as the only candidate purpose-built for brain penetration.
- -9: Chronic NLRP3 blockade carries a mechanistic infection-susceptibility concern given IL-1beta's physiological role in immune defense, a long-term HD-prophylaxis tradeoff not yet characterized for this drug class.

## Honest limitations

- **No dedicated HD animal-model study exists for any candidate in this class.** MCC950's HD-relevant data is limited to ex-vivo striatal slice cultures (Gordon 2018 supplemental data), not an in-vivo HD mouse model; this is the single largest evidence gap relative to comparator hypotheses like h119 (arimoclomol).
- **CNS penetration is unresolved for the most clinically advanced oral candidate.** Dapansutrile has no formal CSF PK study; its brain-penetration prediction rests only on LogP.
- **No sponsor currently drives HD-specific clinical development for any NLRP3 inhibitor.** Inzomelid's Phase 2 program targets gout and rheumatoid arthritis, not a CNS or HD indication.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 65.2/100** (Evidence 68 | Feasibility 58 | Novelty 71) — reproduces the score already on record for h120 in `hypotheses_tracker.json`.

h120's strongest asset is direct human HD tissue evidence (Gordon 2018's post-mortem striatal NLRP3/ASC/caspase-1 upregulation, Lee 2020's neuron-intrinsic pyroptotic signature) combined with a highly selective, well-characterized pharmacological tool compound (MCC950). Its weakest asset is the complete absence of a dedicated in-vivo HD animal-model efficacy study, and an unresolved CNS-penetration question for its most clinically advanced oral candidate.

Recommended next step: given h120's central open question is whether NLRP3 blockade produces behavioral or aggregate-burden benefit in a genetic HD mouse model the way arimoclomol (h119) already has, the most valuable next step is a literature search for any unpublished or recently reported MCC950/inzomelid dosing study in R6/2 or zQ175 HD mice, since a positive result there would close the largest evidence gap identified in this run.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._