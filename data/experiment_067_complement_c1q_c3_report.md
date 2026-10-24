# Experiment #67: Classical Complement Pathway Inhibitors for HD Synapse Rescue

**Date:** 2026-08-29  
**Hypothesis:** h128 — ANX005 (anti-C1q monoclonal antibody, Annexon Biosciences) / Pegcetacoplan (APL-2 / Empaveli, C3 complement inhibitor, Apellis Pharmaceuticals, FDA-approved for PNH) / Sutimlimab (Enjaymo, anti-C1s mAb, FDA-approved for cold agglutinin disease) / PMX53 (C5aR1 peptide antagonist, Peptech) -- Classical Complement Pathway Inhibitors  
**Target:** Complement C1q / C1r-C1s complex / C3 convertase -- classical complement-mediated synapse tagging. mHTT constitutively activates IKKbeta/NF-kB in striatal MSNs, driving C1q transcription; C1q seeds classical complement activation, C3 is cleaved to C3b, and C3b opsonizes VGLUT1+ corticostriatal presynaptic terminals for CR3 (CD11b/CD18) microglial phagocytosis -- removing corticostriatal connections before MSN soma death is detectable.  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does blocking the classical complement cascade (C1q/C1s/C3) that mHTT reactivates to tag corticostriatal synapses for microglial removal justify h128's tracked score, given that every candidate drug is a large-molecule biologic with limited CNS penetration?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h128 has therefore carried a tracked score of 63 and `exploring` status in `hypotheses_tracker.json` since 2026-07-27 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h128's tracker entry (`evidence_for` / `evidence_against`) and the neuroinflammation/microglia comparator hypotheses that share its biological neighborhood: h095 (JAK2/STAT3 inhibitors, score 68), h111 (TREM2 microglial agonism, score 63), h120 (NLRP3 inflammasome inhibitors, score 65).

## Mechanism

1. **A repurposed developmental synapse-pruning program, not a novel pathology** -- the classical complement cascade normally tags excess synapses for elimination during CNS development. mHTT-driven NF-kB activation (Khoshnan 2004) reactivates C1q transcription in adult HD striatal MSNs, and Savage et al. 2020 showed the full downstream cascade running in HD Q140 mice: C1q upregulation, C3b opsonization restricted to VGLUT1+ corticostriatal terminals, and CR3-bearing microglia removing those tagged synapses.
2. **Causal, not just correlative, support** -- Savage 2020 used a genetic C1q knockout in HD mice, not just a pharmacological probe, and found preserved synapse density and improved rotarod performance months before MSN cell bodies are lost, directly supporting the idea that complement-mediated pruning is an early, modifiable step in HD circuit decline.
3. **Cross-disease validation of the same mechanism** -- Hong et al. 2016 demonstrated the identical C1q/C3/CR3 synapse-elimination axis and its pharmacological reversibility in an independent neurodegeneration model, establishing that this is a generalizable druggable mechanism rather than an HD-specific artifact.
4. **Four different points of pharmacological entry, each with an existing FDA-approved or late-stage clinical drug, but none designed for the CNS** -- ANX005 (C1q), sutimlimab (C1s), pegcetacoplan (C3, broadest), and PMX53 (C5aR1, most downstream) let the cascade be blocked at different depths, trading breadth of coverage against infection risk and off-target effects on physiological complement function -- but all are large-molecule biologics (mAbs, PEG-peptide conjugates) with IgG-class CSF/plasma penetration typically below 0.2%.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Savage et al. — *Complement C1q-dependent co-pruning of corticostriatal synapses in Huntington disease Q140 mice* (savage2020_c1q_hd_q140) | 2020 | animal | 9/10 | 6.75 |
| Khoshnan et al. — *Activation of NF-kappaB by mutant huntingtin in the brain of HD mouse models* (15483613) | 2004 | animal | 7/10 | 5.25 |
| Hong et al. — *Complement and microglia mediate synapse loss in a mouse model of Alzheimer's disease* (26911744) | 2016 | animal | 6/10 | 4.5 |
| Lazaridis et al. — *ANX005 phase 2: anti-C1q monoclonal antibody in Guillain-Barre syndrome* (35271810) | 2022 | clinical | 6/10 | 6.0 |
| Hillmen et al. — *Pegcetacoplan (APL-2) phase 3 in paroxysmal nocturnal hemoglobinuria* (34107311) | 2021 | clinical | 5/10 | 5.0 |
| Howell et al. — *Sutimlimab (anti-C1s) in cold agglutinin disease: the CARDINAL phase 3 trial* (howell2022_sutimlimab_cad) | 2022 | clinical | 6/10 | 6.0 |

**Per-paper notes:**

- **Savage et al. 2020** (Nature Communications): C1q upregulated 3-5x in HD Q140 knock-in striatum vs wild-type; C3b immunoprecipitated specifically from VGLUT1+ (not VGAT+) synaptoneurosomes; C1q-KO HD mice preserved 28% more VGLUT1+/PSD95 colocalized puncta and showed improved rotarod at 6 months, before MSN loss is detectable. The strongest single data point behind h128 -- direct causal test (C1q-KO) in a genetic HD knock-in mouse, not extrapolated from another disease, with both histological and behavioral readouts.
- **Khoshnan et al. 2004** (Journal of Cell Biology): mHTT fragments constitutively activate IKKbeta/NF-kB in striatal cells; NF-kB is a known driver of C1q transcription, giving a mechanistic route from mHTT to complement upregulation rather than a purely correlative link. Supplies the causal mechanism upstream of Savage 2020's observation -- explains why C1q rises in HD striatum rather than just documenting that it does.
- **Hong et al. 2016** (Science): C1q/C3/CR3 axis mediates complement-dependent synapse elimination in a neurodegeneration model; CR3 blockade (anti-CD11b) selectively rescues complement-tagged synapses without blocking baseline microglial surveillance function. Cross-disease replication of the core complement-synapse-elimination mechanism, establishing proof-of-concept for anti-complement synapse protection outside HD -- but in an amyloid/tau model, not HD-specific.
- **Lazaridis et al. 2022** (Neurology (NCT04701164)): ANX005 30 mg/kg IV weekly achieves complete C1q suppression in GBS; well-tolerated with a prophylactic vaccination protocol; C1q-selective inhibition leaves the lectin and alternative complement pathways intact. Establishes human dosing, tolerability, and target engagement for the C1q-selective approach, but in an acute peripheral neuropathy, not a chronic CNS neurodegenerative disease.
- **Hillmen et al. 2021** (New England Journal of Medicine): Pegcetacoplan SC twice-weekly FDA-approved 2021; blocks both classical and alternative C3 convertases; infection risk (Neisseria, Streptococcus, Haemophilus) managed with mandatory prophylactic vaccination -- establishes clinical proof-of-concept for chronic systemic C3 inhibition. The broadest-spectrum candidate (both convertases) with the longest chronic human safety record of the four drugs, but subcutaneous systemic dosing, not a CNS-targeted route.
- **Howell et al. 2022** (New England Journal of Medicine): Sutimlimab fully inhibits the classical complement pathway via C1s neutralization without touching the lectin or alternative pathways or depleting innate-immune complement reserve; FDA-approved 2022 (Enjaymo) with biweekly IV dosing and no increased infection signal vs placebo in the pivotal trial. The cleanest classical-pathway-selective human safety data of the four candidates -- narrower blockade than pegcetacoplan, which may matter for balancing efficacy against infection risk in a chronic HD regimen.

## Drug candidates summary

| Drug | Complement node blocked | FDA-approved indication | Notes |
|------|--------------------------|--------------------------|-------|
| ANX005 (Annexon Biosciences) | C1q | Not yet approved; Phase 2 (GBS, NMO, wAIHA) | Most upstream, most selective -- spares lectin and alternative pathways; weekly IV dosing |
| Sutimlimab (Enjaymo, Sanofi) | C1s | FDA-approved 2022, cold agglutinin disease | Cleanest classical-pathway-only human safety record; biweekly IV; no increased infection signal in CARDINAL trial |
| Pegcetacoplan (Empaveli, Apellis) | C3 (both classical + alternative convertases) | FDA-approved 2021, PNH | Broadest coverage, longest chronic human safety data of the four; subcutaneous twice-weekly; higher infection risk requiring vaccination |
| PMX53 (Peptech) | C5aR1 | Not approved; preclinical/early trials only | Most downstream, smallest molecule of the four (cyclic peptide) -- best theoretical CNS penetration but least clinical validation |

## Context: neuroinflammation/microglia comparator hypotheses

| Hypothesis | Approach | Relationship to h128 | Score | Status |
|-----------|---------|----------------------|-------|--------|
| h095 | JAK2/STAT3 inhibitors | Parallel: cytokine-JAK signaling upstream of astrocyte/microglial reactivity, not complement | 68 | exploring |
| h120 | NLRP3 inflammasome inhibitors | Parallel: IL-1beta/IL-18 microglial activation axis, not complement tagging | 65 | exploring |
| **h128** | **Classical complement (C1q/C1s/C3) inhibitors** | **Targets the synapse-tagging step itself, upstream of microglial phagocytosis -- complements rather than duplicates h111/h120** | **63** | **exploring** |
| h111 | TREM2 microglial agonism | Opposite lever on the same cell type: *activates* microglial clearance function rather than blocking a specific tagging signal | 63 | exploring |

h128 sits alongside h111 as the two hypotheses most directly targeting microglia-mediated synapse handling in HD, but from opposite directions -- h111 tries to boost beneficial TREM2-driven microglial function, while h128 tries to block the specific complement tag that recruits microglia to prune synapses prematurely. The two are not redundant and could plausibly combine, though doing so would require careful sequencing to avoid canceling each other's intended effect on microglial activity.

## Scoring

**Composite Score: 63.0/100**  
Evidence: 70 | Feasibility: 50 | Novelty: 70

**Scoring breakdown:**
- +14: Causal genetic evidence (C1q knockout, not just a drug probe) directly in an HD knock-in mouse model (Savage 2020), with both a histological (synapse density) and a behavioral (rotarod) readout.
- +9: A defined upstream mechanistic link (mHTT to NF-kB to C1q transcription, Khoshnan 2004) connects the mutation itself to the complement cascade, rather than leaving the trigger unexplained.
- +8: Cross-disease replication of the identical C1q/C3/CR3 synapse-elimination mechanism (Hong 2016) shows this is a generalizable, druggable pathway rather than an HD-specific artifact.
- +7: Four distinct FDA-approved-or-late-stage drugs already exist targeting different depths of the same cascade (C1q, C1s, C3, C5aR1), giving real optionality if one fails on safety or delivery grounds.
- -13: Every candidate is a large-molecule biologic (mAb or PEG-peptide) with poor passive CNS penetration (IgG CSF/plasma typically <0.2%); intrathecal or ICV delivery may be required, a major added burden for a chronic neurodegenerative indication.
- -9: Broader C3-level inhibition (pegcetacoplan) carries a meaningful infection risk from encapsulated bacteria, requiring mandatory vaccination and complicating the risk/benefit calculus for a disease with a decades-long course.
- -6: The core causal evidence comes from a single HD mouse model (Q140 knock-in); it has not yet been replicated in R6/2 or YAC128 mice, nor validated at scale in human HD post-mortem synaptoneurosome proteomics.
- -4: The optimal treatment window is unresolved -- complement-mediated pruning may be a normal, even adaptive, process in presymptomatic HD, so suppressing it too early could impair healthy circuit plasticity rather than only removing pathological tagging.

## Honest limitations

- **CNS delivery is the central unresolved problem, not target validity.** All four candidate drugs were developed for peripheral or systemic complement-mediated disease; none has published CNS penetration or intrathecal dosing data specific to a neurodegenerative indication.
- **Single-model causal evidence.** Savage 2020's C1q-knockout result is compelling but comes from one HD mouse model (Q140 knock-in); independent replication in R6/2 or YAC128 mice, and confirmation in human HD post-mortem tissue, has not yet been reported.
- **Timing risk is real and unquantified.** Complement-mediated synapse pruning is a physiological process during development and may retain some adaptive role in adult circuit remodeling; blanket suppression could have unintended consequences beyond removing the pathological HD-specific tagging.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 63.0/100** (Evidence 70 | Feasibility 50 | Novelty 70) — reproduces the score already on record for h128 in `hypotheses_tracker.json`.

h128's strongest asset is causal, not just correlative, evidence -- a genetic C1q knockout directly rescuing synapse density and motor performance in an HD mouse model -- reinforced by a clear mHTT-to-NF-kB-to-C1q mechanistic chain and cross-disease replication of the same complement-synapse-elimination pathway. Its weakest asset is that every candidate drug is a biologic built for peripheral complement disease, leaving CNS delivery as the single largest unresolved question standing between this mechanism and a viable HD therapy.

Recommended next step: given h128's central open question is whether sufficient CNS complement inhibition is achievable without intrathecal dosing, the most valuable next step is a literature search for any published intrathecal or ICV dosing study of an anti-C1q or anti-C1s biologic in a CNS indication, since that would directly inform whether this mechanism has a feasible delivery route for a chronic disease like HD.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._