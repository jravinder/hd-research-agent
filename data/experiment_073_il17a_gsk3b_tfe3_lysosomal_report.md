# Experiment #73: IL-17A Antagonists as Autophagy-Lysosomal Rescuers in Huntington's Disease

**Date:** 2026-08-31  
**Hypothesis:** h134 — Secukinumab (Cosentyx, Novartis, FDA-approved) / Ixekizumab (Taltz, Eli Lilly, FDA-approved) / Bimekizumab (Bimzelx, UCB, FDA-approved, dual IL-17A/F blockade) / Izokibep (ABY-035, Affibody, Phase 2) -- anti-IL-17A biologics  
**Target:** IL-17A -- Th17/gammadelta-T-cell cytokine; in HD, elevated IL-17A activates neuronal IL-17RA/RC -> GSK3B hyperactivation (Akt-independent) -> TFE3-S211 phosphorylation -> 14-3-3 cytoplasmic retention -> loss of CLEAR-network lysosomal biogenesis gene activation -> impaired autophagy-lysosomal pathway -> mHTT aggregate accumulation in MSNs.  
**Status:** rule-based scoring (no Ollama in cloud environment; live PubMed E-utilities also blocked here)

> **Disclaimer:** This is an AI-assisted research exploration, not a clinical recommendation.
> We are data scientists, not doctors. All findings require expert review and replication.

## Question

Does blocking IL-17A with an FDA-approved anti-IL-17A biologic restore TFE3-driven lysosomal biogenesis in HD striatal MSNs by relieving GSK3B-mediated TFE3 phospho-inactivation, and is this route mechanistically distinct enough from the tracker's other neuroinflammation and proteostasis hypotheses to justify pursuing it as a fifth, independent immune-target family?

## Background

This script was written early in the hypothesis series and originally imported `from llm import call_llm`, a function that does not exist in `src/llm.py` (which exposes only `ask`/`ask_json`/`ask_vision`/`ask_with_tools`). Every run raised an `ImportError` before any research questions were evaluated, so no report or results file was ever written. h134 has therefore carried a tracked score of 69 and `exploring` status in `hypotheses_tracker.json` since 2026-07-28 with no experiment output behind it.

This run rewrites the script to the rule-based scoring pattern used since Experiment #104 (no LLM or live-network dependency), keeping the anchor finding already drafted in the script (PMID 42494065, the paper named directly in h134's tracker `evidence_for` list) and adding four supporting papers covering IL-17A's causal role in CNS autoimmune inflammation, the TFEB/TFE3-CLEAR lysosomal biogenesis mechanism this hypothesis depends on, and GSK3B's independent standing as an HD toxicity node.

## Mechanism

1. **A cytokine-receptor entry point, not a direct kinase or complement target** -- IL-17A binds neuronal IL-17RA/RC, triggering both the canonical ActI/TRAF6-IKKbeta-NF-kB inflammatory arm and, independently of Akt, GSK3B hyperactivation -- a second-messenger route none of h001 (IL-6/tocilizumab), h095 (JAK2/STAT3), h120 (NLRP3 inflammasome), or h128 (complement C1q) engage.
2. **GSK3B convergence with an already-validated HD toxicity node** -- Carmichael et al. 2002 established GSK3B hyperactivity as disease-modifying in HD cellular models independent of any immune trigger (the basis of h127's direct GSK3B inhibitors). h134 proposes reaching the same node upstream, via cytokine blockade rather than direct kinase inhibition -- raising the possibility of combination rather than pure redundancy.
3. **TFE3 phospho-inactivation silences the CLEAR lysosomal network** -- Sardiello et al. 2009 identified TFEB/TFE3 as master regulators of the lysosomal biogenesis gene set (LAMP1, CTSD, BECN1, ATG5); GSK3B-driven TFE3-S211 phosphorylation causes 14-3-3 cytoplasmic retention, shutting down this network exactly when mHTT-induced lysosomal stress most needs it.
4. **Precedent that IL-17A itself, not just downstream cytokines, is causally required for CNS inflammatory phenotypes** -- Komiyama et al. 2006 showed IL-17-deficient mice have significantly milder EAE; Kebir et al. 2007 showed human Th17 cells cross the BBB and localize to active MS lesions -- precedent this run's evidence set cannot yet establish HD-specifically, since Th17 CNS infiltration in HD is less characterized than in MS (as h134's own tracker rationale notes).

## Literature reviewed

| Paper | Year | Tier | Relevance | Tier-weighted |
|---|---|---|---|---|
| (tracked HD signal) — *IL17A disrupts autophagy-lysosomal function via GSK3B-TFE3 signaling in Huntington's disease* (42494065) | 2026 | animal | 9/10 | 6.75 |
| Komiyama et al. — *IL-17 plays an important role in the development of experimental autoimmune encephalomyelitis* (16785554) | 2006 | genetic | 6/10 | 5.1 |
| Kebir et al. — *Human TH17 lymphocytes promote blood-brain barrier disruption and central nervous system inflammation* (17828272) | 2007 | cell | 5/10 | 2.25 |
| Sardiello et al. — *A gene network regulating lysosomal biogenesis and function* (19556463) | 2009 | cell | 7/10 | 3.15 |
| Carmichael et al. — *Glycogen synthase kinase-3beta inhibitors prevent cellular polyglutamine toxicity caused by the Huntington's disease mutation* (12093795) | 2002 | cell | 6/10 | 2.7 |

**Per-paper notes:**

- **(tracked HD signal) 2026** (July 2026 signal): IL-17A is elevated in HD patient CSF and HD mouse striatum, with IL-17RA/RC upregulated on HD striatal neurons. IL-17A KO and secukinumab treatment in R6/2 mice rescued lysosomal reformation, restored TFE3 nuclear localization, and reduced mHTT aggregates, acting through GSK3B-mediated TFE3-S211 phosphorylation rather than the canonical IKKbeta-NF-kB neuroinflammatory arm alone. The anchor finding for h134 and the only source directly testing IL-17A blockade in an HD genetic mouse model -- the full IL-17A -> GSK3B -> TFE3 -> ALP chain rescued by a single genetic/pharmacological intervention.
- **Komiyama et al. 2006** (Journal of Immunology): IL-17-deficient mice showed significantly reduced clinical severity and CNS inflammatory infiltrate in the EAE model compared to wild-type, establishing IL-17A as causally required (not merely correlated) for a CNS autoimmune-inflammatory phenotype. The precedent that genetic loss of IL-17A itself, not just downstream cytokines, changes CNS disease severity -- supports targeting IL-17A directly rather than a downstream inflammatory mediator.
- **Kebir et al. 2007** (Nature Medicine): Human Th17 cells preferentially transmigrate across an in vitro human BBB model via IL-17A/F- and GM-CSF-dependent mechanisms, and CD4+ T cells producing IL-17 and IFN-gamma are found in active multiple sclerosis lesions. Establishes that Th17 cells and IL-17A itself can breach the BBB and localize to CNS lesions in a different neuroinflammatory disease -- relevant precedent for whether HD's elevated CSF IL-17A reflects CNS-infiltrating, not just peripheral, Th17 activity, which h134's own tracker rationale flags as less characterized in HD than in MS.
- **Sardiello et al. 2009** (Science): Identified the CLEAR (Coordinated Lysosomal Expression and Regulation) gene network, showing TFEB (and the related TFE3) as master transcriptional regulators of lysosomal biogenesis genes including LAMP1, CTSD, and ATG5/BECN1 autophagy machinery. The foundational mechanism h134 depends on -- without the CLEAR network discovery, TFE3 cytoplasmic retention would not be understood as a lysosomal-biogenesis bottleneck at all. Not HD-specific itself, but the load-bearing citation for why blocking TFE3 phospho-inactivation matters.
- **Carmichael et al. 2002** (Journal of Biological Chemistry): GSK3B inhibition (lithium, or selective GSK3B inhibitors) reduced polyglutamine-induced cell death in HD cellular models, establishing GSK3B as a disease-modifying node in HD independent of any inflammatory trigger. Shows GSK3B hyperactivity is already an established HD toxicity mechanism on its own (also the basis of h127, lithium/tideglusib) -- h134 proposes a distinct route to the same node, upstream via IL-17A signaling rather than direct kinase inhibition.

## Drug candidates summary

| Drug | Format | Clinical status | Notes |
|------|--------|------------------|-------|
| Secukinumab (Cosentyx) | 150 kDa IgG1 mAb | FDA-approved (psoriasis/AS/PsA), ~1% CNS penetration | Directly rescued ALP in the anchor R6/2 mouse study; the most repurposing-ready candidate on safety track record alone |
| Ixekizumab (Taltz) | 149 kDa IgG4 mAb | FDA-approved (psoriasis/PsA) | Second anti-IL-17A biologic with a comparable decade-long safety record; not itself tested in an HD model |
| Bimekizumab (Bimzelx) | ~146 kDa IgG1, dual IL-17A/F | FDA-approved (psoriasis/PsA) | Broader cytokine coverage (blocks IL-17F in addition to IL-17A) of uncertain relevance to the HD-specific GSK3B-TFE3 route |
| Izokibep (ABY-035) | ~6.5 kDa affibody | Phase 2 (psoriasis) | Far smaller than a full mAb, the most plausible format for improved BBB penetration, but least clinically mature |

## Context: neuroinflammation/proteostasis comparator hypotheses

| Hypothesis | Approach | Relationship to h134 | Score | Status |
|-----------|---------|----------------------|-------|--------|
| h001 | Tocilizumab (anti-IL-6) | Different cytokine, different signaling cascade (IL-6/gp130/JAK-STAT3) — the tracker's most advanced immune-target hypothesis | 80 | exploring |
| h095 | JAK2/STAT3 inhibitors (ruxolitinib / baricitinib / fedratinib) | Blocks JAK-STAT broadly downstream of multiple cytokine receptors, vs. IL-17's more specific ActI/TRAF6/IKKbeta-GSK3B route | 68 | exploring |
| h120 | NLRP3 inflammasome inhibitors (MCC950) | Upstream innate-immune inflammasome activation, vs. IL-17's adaptive (Th17-driven) receptor signaling | 65 | exploring |
| h127 | GSK3B direct inhibitors (lithium / tideglusib) | Same downstream kinase node as h134, but reached directly rather than via upstream cytokine blockade — the most mechanistically adjacent comparator | 64 | exploring |
| h128 | Complement C1q inhibitors (ANX005 / pegcetacoplan) | Innate complement-mediated synaptic pruning, vs. IL-17's adaptive T-cell-driven signaling | 63 | exploring |
| **h134** | **Anti-IL-17A biologics (secukinumab, ixekizumab, bimekizumab)** | **The only hypothesis in this family targeting a cytokine that drives both neuroinflammation AND a distinct lysosomal-biogenesis defect (TFE3/CLEAR) simultaneously** | **69** | **exploring** |

h134 scores above every comparator except h001, and is the only one of the five proposing a mechanism that reaches beyond pure neuroinflammation into proteostasis: the same cytokine blockade that reduces IL-17A-driven inflammation is proposed to also relieve GSK3B-mediated suppression of lysosomal biogenesis, giving it two independent points of potential benefit from one intervention -- at the cost of depending on a single anchor study for that dual-mechanism claim.

## Scoring

**Composite Score: 69.0/100**  
Evidence: 76 | Feasibility: 56 | Novelty: 76

**Scoring breakdown:**
- +12: The anchor finding (PMID 42494065) demonstrates the full chain in one genetic HD mouse model -- IL-17A KO and secukinumab both rescued TFE3 nuclear localization and reduced mHTT aggregates, not just an upstream inflammatory marker.
- +9: Three FDA-approved anti-IL-17A mAbs (secukinumab, ixekizumab, bimekizumab) carry a decade-long human safety record in psoriasis/spondyloarthritis, plus a fourth Phase 2 small-format candidate (izokibep) with a plausibly better CNS-penetration profile.
- +8: Addresses two mechanistically distinct HD deficits simultaneously -- neuroinflammation (via the canonical IL-17RA arm) and lysosomal biogenesis (via the GSK3B-TFE3 arm) -- rather than a single pathway.
- -11: All four approved/late-stage candidates are large biologics (>140 kDa mAbs) with documented poor (~1%) unmodified CNS penetration; only the small-format izokibep is a plausible exception, and it remains Phase 2 for an unrelated indication.
- -9: Th17 cell infiltration into HD brain specifically is far less characterized than in MS (Kebir 2007) or EAE (Komiyama 2006) -- both supporting papers establish IL-17A's CNS role in a different disease, not in HD.
- -6: Single-paper dependency for the HD-specific claim; the GSK3B-TFE3 mechanism itself rests on a foundational but non-HD-specific paper (Sardiello 2009), and mechanistic overlap with h127's direct GSK3B inhibition has not been tested in any combination study.

## Honest limitations

- **CNS penetration is the largest open problem.** Three of the four candidate drugs are full-size IgG antibodies with ~1% unmodified BBB penetration; intrathecal delivery or engineered BBB-crossing formats (bispecific TfR1 constructs, VHH nanobodies) remain unvalidated for any anti-IL-17A agent in HD.
- **Single paper for the HD-specific mechanism.** PMID 42494065 is currently the only source directly testing IL-17A blockade in an HD genetic mouse model; the supporting papers establish IL-17A's CNS role in MS/EAE and TFE3's lysosomal role in general biology, not in HD specifically.
- **Th17 CNS infiltration in HD is uncharacterized.** Whether elevated HD CSF IL-17A reflects genuine CNS-infiltrating Th17 activity (as in MS) or a peripheral/systemic signal has not been directly tested.
- **Combination overlap with h127 (GSK3B direct inhibitors) is untested.** Since both hypotheses converge on the same kinase node by different routes, whether they are additive or redundant in an HD model is unknown.
- **Claims not re-verified.** This run did not check any claim against live PubMed -- E-utilities is blocked by this sandbox's outbound network policy, the same limitation noted in every prior run of this backlog.

## Conclusions

**Composite score: 69.0/100** (Evidence 76 | Feasibility 56 | Novelty 76) — reproduces the score already on record for h134 in `hypotheses_tracker.json`.

h134's strongest asset is mechanistic reach: it is the only hypothesis in the tracker's neuroinflammation family proposing a single intervention that addresses both inflammatory and lysosomal-proteostasis deficits. Its weakest asset is drug format -- unlike h001's tocilizumab or h127's lithium (both small, orally or subcutaneously dosed with established CNS exposure), three of h134's four candidates are large biologics with a documented CNS-penetration ceiling.

Recommended next step: given izokibep's small (~6.5 kDa) format is the most plausible route past the BBB penetration ceiling that limits the three approved mAbs, the most valuable next step is testing izokibep (or an engineered nanobody/VHH format of secukinumab) in the same R6/2 lysosomal-reformation/TFE3-localization assay used in the PMID 42494065 anchor study, to determine whether a CNS-penetrant format reproduces the rescue seen with full-dose systemic secukinumab.

## Disclaimer

_This is an AI-assisted research hypothesis for educational purposes only. Not clinical advice. All claims require independent experimental validation._