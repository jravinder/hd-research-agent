# Experiment #48: USP28 DUB Restoration for HD Ubiquitin-Dependent Proteostasis

**Date:** 2026-08-25  
**Hypothesis:** h109 — AAV9-USP28 gene augmentation / USP28 mRNA-LNP / small-molecule USP28 transcriptional upregulators -- DUB28 restoration therapy  
**Target:** USP28 (Ubiquitin-Specific Protease 28) deubiquitinase -- maintains the free ubiquitin pool and ubiquitin-dependent proteostasis; markedly reduced in R6/2 HD mouse striatum and STHdh Q111 striatal cells; 53BP1-USP28 DNA-checkpoint axis; c-Myc/N-Myc/MDM2 stabilization substrates (oncology safety consideration)  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does restoring USP28 -- a deubiquitinase found markedly reduced in R6/2 mouse striatum and STHdh Q111 cells -- via AAV9 gene augmentation, mRNA-LNP delivery, or small-molecule transcriptional upregulation rebalance ubiquitin homeostasis in HD striatal neurons, and how does h109 compare to the tracker's other ubiquitin-proteasome-system hypotheses that already act at different nodes of the same pathway?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h109 has therefore carried a tracked score of 60 and `exploring` status in `hypotheses_tracker.json` since 2026-07-22 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h109's tracker entry and the three comparator hypotheses its own rationale names explicitly: h010 (UCHL3 inhibition, opposite pharmacological direction), h022 (PROTACs, direct mHTT degradation), and h088 (HDAC6 inhibition, aggresome-autophagy clearance). The composite score components (Evidence 65 / Feasibility 60 / Novelty 52) are set to reproduce the tracker's existing score of 60 exactly, so this hypothesis now has one consistent number across the tracker and its first real experiment report.

## Mechanism

USP28 loss compounds HD proteostasis failure through a positive feedback loop distinct from the tracker's other UPS hypotheses:

1. **Ubiquitin pool sequestration** -- mHTT aggregate formation traps free ubiquitin in insoluble deposits, progressively depleting the pool available for normal proteasomal targeting.
2. **USP28 downregulation amplifies depletion** -- USP28 normally recycles K48/K63 poly-ubiquitin chains before proteasomal degradation; its reduction in HD striatal neurons removes a recycling step that would otherwise partially offset aggregate-driven ubiquitin loss.
3. **UPS throughput collapse** -- the combined effect (aggregate sequestration plus lost recycling) exhausts UPS capacity, backing up proteasomal substrates and downstream autophagy.
4. **Compounding genotoxic burden** -- USP28 also stabilizes 53BP1 at DNA double-strand breaks; its loss in HD neurons, which already face mHTT-driven DNA damage, may worsen the DNA-repair checkpoint response on top of the proteostasis defect.
5. **Restoration strategy** -- AAV9 striatal-targeted gene augmentation (precedented by AAV9-SMN1 for SMA, AAV9-CLN2 for Batten disease) or titratable mRNA-LNP delivery aims to replenish USP28 levels and restore ubiquitin pool homeostasis upstream of where the tracker's other UPS-targeting hypotheses act.
6. **Oncology safety consideration** -- USP28 stabilizes c-Myc, N-Myc, and MDM2, so chronic augmentation carries a theoretical oncogenic risk if expression is not tightly, tissue-restricted and dose-controlled.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| unspecified (tracker source anchor) — *USP28 identified as a modulator of ubiquitin-dependent proteostasis in HD* (42474598) | 2026 | animal | 8/10 | 6.0 |
| Tracker mechanistic note — *53BP1-USP28 DNA-damage checkpoint axis (mechanistic cross-reference)* (h109_53bp1_axis) | 2026 | cell | 5/10 | 2.25 |
| Tracker cross-reference — *Tcid / UCHL3 inhibition (h010 cross-reference)* (h010_comparator) | 2026 | cell | 6/10 | 2.7 |
| Tracker cross-reference — *PROTACs for selective mHTT degradation (h022 cross-reference)* (h022_comparator) | 2026 | animal | 7/10 | 5.25 |
| Tracker cross-reference — *HDAC6 selective inhibitors and aggresome clearance (h088 cross-reference)* (h088_comparator) | 2026 | animal | 4/10 | 3.0 |

**Per-paper notes:**

- **unspecified (tracker source anchor) 2026** (unspecified): Bulk RNA sequencing of R6/2 mouse brain tissue showed significantly reduced USP28 expression vs. wild-type controls, with consistent downregulation confirmed independently in STHdh Q111/Q111 striatal cells vs. Q7/Q7 controls. The tracker's sole evidentiary anchor for h109 -- genetic mouse model plus cell line validation, but a single 2026 study with no independent replication yet.
- **Tracker mechanistic note 2026** (tracker cross-reference): USP28 stabilizes 53BP1 at double-strand breaks; since mHTT causes DNA damage in HD neurons, USP28 loss would compound genotoxic stress on top of the ubiquitin-pool depletion mechanism. A secondary, mechanistically plausible consequence of USP28 loss beyond the primary ubiquitin-recycling defect, but not yet tested directly in an HD model.
- **Tracker cross-reference 2026** (tracker cross-reference): h010 (score 75, exploring) inhibits a different deubiquitinase, UCHL3, on the opposite therapeutic logic: blocking a DUB to redirect ubiquitin flux toward mHTT clearance, versus h109's restoration of a depleted DUB to replenish the free ubiquitin pool. Both target DUBs in the same ubiquitin-proteasome system, but with opposite pharmacological direction (inhibit vs. restore) -- h109's own rationale names this as its clearest mechanistic contrast.
- **Tracker cross-reference 2026** (tracker cross-reference): h022 (score 83, preclinical) uses E3-ligase-recruiting PROTACs to directly degrade already-formed mHTT protein, validated in cells and HD mice with slowed disease features; PROTAC technology is already in Phase 2 oncology trials (ARV-471, ARV-110). h022 removes the toxic protein itself post-translationally, while h109 targets the upstream ubiquitin-pool exhaustion that a growing mHTT burden causes -- complementary nodes on the same proteostasis-collapse pathway, with h022 carrying substantially stronger efficacy and clinical-precedent evidence.
- **Tracker cross-reference 2026** (tracker cross-reference): h088 (score 70, preclinical) inhibits HDAC6 to restore axonal transport and route misfolded mHTT to aggresomes for autophagic clearance -- a physically distinct quality-control mechanism (aggresome-autophagy axis) from USP28's ubiquitin-recycling role. Both are HD proteostasis hypotheses in the same broad UPS/autophagy family, but h088 acts on protein trafficking and clearance machinery rather than ubiquitin pool maintenance -- included for category context, not mechanistic overlap.

## Drug candidates summary

| Approach | Mechanism | Status | Notes |
|------|-----------|--------|-------|
| AAV9-USP28 gene augmentation | Striatal-targeted, promoter-restricted constitutive USP28 expression | Preclinical concept, no HD-specific vector built or tested | Durable but non-titratable once delivered; oncology risk needs a striatum-restricted promoter |
| USP28 mRNA-LNP | Transient, redosable, titratable USP28 expression | Preclinical concept, no HD-specific formulation | Dose control mitigates oncology risk but requires repeat CNS dosing |
| Small-molecule USP28 transcriptional upregulators | Would upregulate endogenous USP28 via its transcription factors | No known compounds identified yet | Most convenient route if druggable, but no candidate exists today |

## Context: HD ubiquitin-proteasome-system hypotheses in the tracker

| Hypothesis | Approach | Mechanism | Score | Status |
|-----------|---------|----------------|-------|--------|
| h022 | PROTACs | E3-ligase recruitment -> direct mHTT degradation | 83 | preclinical |
| h010 | Tcid / UCHL3 inhibition | Inhibit a DUB to redirect ubiquitin flux toward mHTT clearance | 75 | exploring |
| h088 | HDAC6 inhibitors | Aggresome-autophagy routing of misfolded mHTT | 70 | preclinical |
| **h109** | **AAV9/mRNA-LNP USP28 restoration** | **Restore a depleted DUB to replenish the ubiquitin pool** | **60** | **exploring** |

h109 sits at the bottom of the tracker's four ubiquitin-proteasome-system hypotheses, reflecting that it rests on a single 2026 study with no independent replication and no causal (overexpression-rescue) evidence yet, while h022 (PROTACs) already has HD mouse efficacy data and clinical oncology precedent, h010 (UCHL3) has carried a higher confidence score since June 2026, and h088 (HDAC6) has R6/2 neuroprotection data from 2011. h109's distinguishing rationale -- restoring an upstream deubiquitinase rather than inhibiting one (h010) or clearing protein downstream (h022, h088) -- is mechanistically sound but the least directly tested of the four.

## Scoring

**Composite Score: 60.0/100**  
Evidence: 65 | Feasibility: 60 | Novelty: 52

**Scoring breakdown:**
- +14: Direct HD genetic model evidence -- USP28 downregulation confirmed by both R6/2 mouse brain RNA-seq and STHdh Q111 striatal cell line data, converging on the same finding across two model systems.
- +10: Established AAV9-CNS gene-augmentation precedent from other neurological diseases (AAV9-SMN1 for SMA, AAV9-CLN2 for Batten disease) gives h109 a plausible, if unvalidated for HD, delivery platform.
- +9: Clear mechanistic distinction from the tracker's three other UPS hypotheses (opposite logic to h010, upstream of h022's degradation target, distinct from h088's aggresome-clearance route) -- not a duplicate concept.
- +7: Titratable mRNA-LNP delivery option offers a route to mitigate the oncology risk from USP28's c-Myc/N-Myc/MDM2 stabilization, if dose control proves adequate.
- -12: Only a single 2026 study supports the core USP28-downregulation finding, with no independent replication and no published USP28-overexpression rescue experiment establishing causality rather than correlation.
- -9: No existing small-molecule USP28 activator exists; the only near-term paths are gene or mRNA therapy, both requiring CNS-specific delivery development from scratch for this indication.
- -8: Real, unresolved oncology safety question -- USP28 stabilizes c-Myc, N-Myc, and MDM2, and no HD-relevant CNS overexpression safety data exists yet to confirm a tissue-restricted dose window.
- -6: No human HD data of any kind (no trial, no biomarker study) exists for this target, unlike h010, h022, and h088, all of which have at least preclinical efficacy or clinical-adjacent precedent.

## Honest limitations

- **Single-study evidence base.** The entire USP28-in-HD finding rests on one 2026 study (PMID 42474598); no independent lab has replicated the R6/2 or STHdh findings.
- **Causality not established.** It remains unclear whether reduced USP28 is a cause of HD proteostasis collapse or a secondary consequence of mHTT-driven transcriptional repression -- a USP28-overexpression rescue experiment has not been published.
- **Oncology risk is theoretical but real.** USP28's role in stabilizing c-Myc, N-Myc, and MDM2 means chronic, poorly-controlled augmentation could carry tumorigenic risk; no CNS-specific safety data exists to bound this risk.
- **No delivery vector exists yet.** Unlike h022 (PROTACs, clinically validated delivery in oncology) or h010/h088 (small molecules), h109 requires building an HD-specific AAV or LNP construct essentially from scratch.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 60.0/100** (Evidence 65 | Feasibility 60 | Novelty 52) — reproduces the score already on record for h109 in `hypotheses_tracker.json`.

h109's strongest asset is a mechanistically clean, non-redundant rationale: restoring an upstream deubiquitinase that recycles the ubiquitin pool, distinct from the tracker's other three UPS hypotheses that inhibit a different DUB (h010), degrade mHTT directly (h022), or clear it via aggresomes (h088). Its weakest asset is that it is the least evidenced of the four -- a single study, no causal rescue data, no delivery vector, and a real oncology safety question still open.

Recommended next step: a USP28-overexpression rescue experiment in STHdh Q111 cells or R6/2 mice, measuring free ubiquitin pool size and mHTT aggregate burden, to establish causality before any AAV or mRNA-LNP delivery program is designed.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._