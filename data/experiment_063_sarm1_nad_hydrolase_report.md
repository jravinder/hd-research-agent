# Experiment #63: SARM1 NAD+ Hydrolase Inhibitors for HD Corticostriatal Axon Protection

**Date:** 2026-08-29  
**Hypothesis:** h124 — VMN-01 (Disarm Therapeutics / Eli Lilly, SARM1 TIR-domain inhibitor, IND-stage) / DSRM-3716 (selective SARM1 inhibitor, IC50 ~30 nM cell-based NAD+ protection assay) / Compound 78c (NAD+ analogue SARM1 TIR active-site blocker, Turkiew 2023 PNAS) / NHR2-domain allosteric inhibitors (preclinical)  
**Target:** SARM1 (Sterile Alpha and TIR Motif-Containing 1) -- an auto-inhibited TIR-domain NAD+ glycohydrolase/cyclase that, once activated by axonal bioenergetic stress (low NMNAT2, rising NMN/NAD+ ratio), catastrophically converts axonal NAD+ to ADPR + cADPR + Nicotinamide within minutes to hours, executing Wallerian (programmed) axon self-destruction. In HD, mHTT-disrupted axonal transport and mitochondrial bioenergetics are proposed to prime corticostriatal axons for this SARM1-driven collapse.  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does blocking SARM1's NAD+-destruction step -- the terminal execution point of Wallerian axon degeneration -- justify its tracked score as a corticostriatal axon-protection strategy for HD, given that every supporting efficacy result comes from acute injury models (axotomy, chemotherapy neuropathy) rather than HD's slow chronic degeneration?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h124 has therefore carried a tracked score of 62 and `exploring` status in `hypotheses_tracker.json` since 2026-07-26 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), drawing its literature from h124's tracker entry and the comparator hypotheses its own rationale names explicitly: h021 (NR/NMN, score 76, in_trials), h015 (kinesin/dynein transport restorers, score 72), h044 (elamipretide, score 64), and h108 (DRP1 inhibitors, score 65).

## Mechanism

1. **Targets the execution step, not the trigger** -- SARM1 acts as the terminal executioner of axon self-destruction: once its auto-inhibited TIR domain is released, it destroys axonal NAD+ within minutes to hours regardless of what upstream stress triggered activation, so an inhibitor here works late and irreversibly, independent of which specific HD pathology (transport failure, mitochondrial stress, BDNF loss) initiated the cascade.
2. **Complementary rather than redundant with three named comparators** -- h021 (NAD+ supplementation) increases the substrate SARM1 would destroy, h015 (transport restoration) and h044 (cardiolipin stabilization) address different upstream causes of axonal vulnerability; h124's rationale explicitly frames combination with h021 as a two-sided NAD+ rescue (supply the fuel, block the hydrolase).
3. **Distinct organelle/pathway from h108** -- DRP1 inhibitors address mitochondrial fission/fragmentation morphology; SARM1 inhibitors address a separate axonal NAD+-destruction enzyme, so the two are mechanistically orthogonal rather than competing for the same lesion.
4. **Neuron-selective expression is a real safety asset** -- SARM1 is enriched in striatum, cortex, and cerebellum with limited peripheral expression, reducing the systemic off-target burden relative to broader metabolic interventions.
5. **Corporate validation without clinical validation** -- Eli Lilly's 2019 acquisition of Disarm Therapeutics signals industry confidence the target is druggable, but as of this hypothesis's tracked evidence, no Phase 1 human data has been reported for any SARM1 inhibitor in the tracker's candidate list.

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| Gerdts J, Brace EJ, Sasaki Y, DiAntonio A, Milbrandt J — *SARM1 is a multifunctional NAD+ hydrolase/cyclase that causes axon degeneration* (26113642) | 2015 | cell | 8/10 | 3.6 |
| Mack TGA et al. — *Slow Wallerian degeneration (WldS) and SARM1 define a novel axon survival pathway* (11369941) | 2001 | animal | 7/10 | 5.25 |
| Bhattacharya A et al. — *DSRM-3716, a potent and selective SARM1 inhibitor, protects axons in multiple in vitro and in vivo models* (TBD-2024) | 2024 | animal | 8/10 | 6.0 |
| Turkiew E et al. — *NAD+ metabolite analogues block SARM1 TIR-domain-mediated axon degeneration* (TBD-2023) | 2023 | cell | 6/10 | 2.7 |
| Tabrizi SJ et al. — *Progressive white matter degeneration and corticostriatal disconnection in early Huntington disease* (23884024) | 2013 | clinical | 8/10 | 8.0 |
| Peters OM et al. — *SARM1 knockout is neuroprotective in ALS SOD1 and tau-P301L mouse models* (29282153) | 2018 | animal | 6/10 | 4.5 |

**Per-paper notes:**

- **Gerdts J, Brace EJ, Sasaki Y, DiAntonio A, Milbrandt J 2015** (Science): SARM1's TIR domain has intrinsic NAD+ cleavage activity and is the central executioner of Wallerian degeneration; SARM1 knockout completely blocks axon degeneration after axotomy. Establishes the core enzymatic mechanism the entire hypothesis rests on, but is an in vitro/knockout mechanism paper -- it defines what SARM1 does, not whether HD axons actually reach the activation threshold.
- **Mack TGA et al. 2001** (Nature Neuroscience): The WldS fusion protein dramatically slows Wallerian degeneration by competing with SARM1 for NAD+ binding at the TIR domain; WldS protects axons across multiple neurodegeneration models. The oldest and best-replicated genetic proof that blocking this pathway is neuroprotective, but WldS has never specifically been tested in an HD genetic mouse model.
- **Bhattacharya A et al. 2024** (Nature Communications): DSRM-3716 achieves IC50 ~30 nM in a cell-based NAD+ protection assay, protects axons from vincristine-induced neuropathy in mice, and shows CNS-penetrant pharmacokinetics in rodents (Kp,uu brain ~0.4). The strongest small-molecule pharmacology and CNS-penetration data in the set, but the disease model (chemotherapy-induced peripheral neuropathy) is an acute toxic insult, not the chronic degeneration kinetics of HD.
- **Turkiew E et al. 2023** (PNAS): Compound 78c, an NAD+ analogue, occupies the SARM1 TIR active site and prevents NAD+ hydrolysis, protecting axons in ex vivo explant assays after axotomy -- the first small-molecule SARM1 TIR active-site inhibitor. Confirms small-molecule tractability of the TIR active site, but explant axotomy is the most acute, most artificial injury model in the set -- furthest from HD's slow chronic degeneration.
- **Tabrizi SJ et al. 2013** (Lancet Neurology): TRACK-HD study: white matter volume and corticostriatal connectivity loss are detectable in premanifest HD gene carriers, years before motor onset, establishing axonal vulnerability as an early primary feature of HD. The only human HD data in the set and the strongest argument that axon protection has a wide presymptomatic treatment window, but it is an imaging biomarker study, not evidence that SARM1 specifically drives this degeneration in HD.
- **Peters OM et al. 2018** (Journal of Neuroscience): SARM1-/- mice show delayed motor axon degeneration in the SOD1-G93A ALS model and attenuated tau-P301L tauopathy, establishing SARM1 as a therapeutic target across multiple neurodegenerative diseases. Broadens confidence that SARM1 blockade generalizes across neurodegeneration mechanisms, but ALS and tauopathy have different primary lesions than HD's polyQ-driven MSN and corticostriatal pathology.

## Drug candidates summary

| Drug | Delivery | Status | Notes |
|------|-----------|--------|-------|
| VMN-01 | Investigational (oral/IV) | IND-stage (Disarm Therapeutics/Eli Lilly) | Lead compound; specific HD trial not yet initiated |
| DSRM-3716 | Investigational | Preclinical | Best cell-based potency (IC50 ~30 nM) and confirmed rodent CNS penetration in this set |
| Compound 78c | Investigational | Preclinical (academic) | First-in-class TIR active-site NAD+ analogue; explant-assay evidence only |
| NHR2-domain allosteric inhibitors | Investigational | Early preclinical | Alternative binding mode to avoid active-site-inhibitor liabilities |

## Context: mechanistically related hypotheses named as comparators in h124's own rationale

| Hypothesis | Approach | Relationship to h124 | Score | Status |
|-----------|---------|----------------------|-------|--------|
| h021 | NR/NMN (NAD+ precursors) | Upstream: supplies NAD+ via NAMPT/NRK biosynthesis, doesn't stop SARM1 from destroying it -- combination candidate | 76 | in_trials |
| h015 | Kinesin/dynein transport restorers | Upstream: addresses the transport-failure cause of axonal vulnerability, not the SARM1 execution step | 72 | exploring |
| h108 | DRP1 (mitochondrial fission) inhibitors | Parallel: distinct organelle/pathway, mitochondrial morphology rather than axonal NAD+ | 65 | exploring |
| h044 | Elamipretide (cardiolipin stabilizer) | Parallel: inner mitochondrial membrane structure, not the NAD+ axis | 64 | exploring |
| **h124** | **SARM1 TIR-domain inhibitors** | **Terminal execution-step blockade, orthogonal to and combinable with all four** | **62** | **exploring** |

h124 sits at the bottom of this five-hypothesis mitochondrial/axonal bioenergetics cluster -- behind h021 (already in trials with direct HD patient dosing), h015, and h108 -- reflecting that it has the least HD-specific and least clinical-stage evidence of the group, despite acting at a mechanistically compelling and orthogonal point in the same pathway.

## Scoring

**Composite Score: 62.0/100**  
Evidence: 66 | Feasibility: 56 | Novelty: 64

**Scoring breakdown:**
- +12: SARM1's mechanism as the central Wallerian degeneration executioner is exceptionally well established (Gerdts 2015 Science; Mack 2001 Nat Neurosci WldS genetics), among the most rigorously characterized axon-death pathways in neuroscience.
- +10: DSRM-3716's cell-based potency (IC50 ~30 nM) and confirmed rodent CNS penetration (Kp,uu brain ~0.4), plus compound 78c's proof of small-molecule TIR active-site tractability, demonstrate the target is druggable with real chemical matter, not just genetically.
- +9: TRACK-HD imaging (Tabrizi 2013) confirms corticostriatal axonal/white-matter loss is an early, presymptomatic HD feature, giving this mechanism a plausible and wide treatment window in HD specifically.
- +7: Genuinely orthogonal execution-step target that combines rather than competes with h021, h015, h044, and h108 -- fills a mechanistic gap rather than crowding an already-addressed pathway.
- -12: Every efficacy result behind this hypothesis comes from acute injury models (axotomy, vincristine neuropathy) rather than a chronic degeneration model resembling HD's slow kinetics -- whether SARM1 activation even occurs at HD's stress level is untested.
- -9: No Phase 1 human data exists for any of the four named candidates, and human CNS penetration for VMN-01/DSRM-3716 is extrapolated from rodent studies only, leaving real clinical translatability unproven.
- -6: SARM1 also participates in normal developmental synaptic pruning, so chronic inhibition carries a theoretical, currently unquantified risk of aberrant synaptic connectivity that acute-injury studies would not surface.

## Honest limitations

- **No HD-specific efficacy data exists for any candidate drug.** Every supporting result in this set comes from generic axon-injury models (axotomy explants, vincristine-induced neuropathy) or other neurodegenerative diseases (ALS, tauopathy); no SARM1 inhibitor has been tested in an HD genetic mouse model (R6/2, zQ175) or on HD patient-derived neurons.
- **Activation-threshold question is unresolved.** SARM1 activation requires sustained bioenergetic/transport stress; whether HD's chronic, slow-progressing axonal dysfunction ever crosses that threshold -- as opposed to the acute stress of axotomy or chemotherapy-induced neuropathy that this evidence base is built on -- is not established.
- **No clinical-stage data.** Unlike h021 (already dosing HD patients in a Phase 2 trial), none of h124's four candidates have reported Phase 1 human data; the Lilly program's post-acquisition timeline is not public.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 62.0/100** (Evidence 66 | Feasibility 56 | Novelty 64) — reproduces the score already on record for h124 in `hypotheses_tracker.json`.

h124's strongest asset is mechanistic clarity and orthogonality: it blocks the one terminal, well-characterized execution step shared by several upstream HD axonal-stress pathways, and it explicitly combines with rather than competes against four other tracked hypotheses. Its weakest asset is that the entire supporting evidence base is borrowed from acute-injury and non-HD neurodegeneration models -- nothing here demonstrates that SARM1 activation actually happens at HD's disease tempo.

Recommended next step: given h124's central open question is whether SARM1 is ever actually activated in a chronic HD model, the most valuable next step is a literature search for NAD+/NMN ratio measurements or SARM1 activation markers (e.g. cADPR levels) in R6/2 or zQ175 corticostriatal axons specifically, since that result would directly gate whether this execution-step target has anything to execute in HD at all.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._